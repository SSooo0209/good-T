import streamlit as st
import re

# Page Config
st.set_page_config(page_title="서·논술형 자동 채점 시스템", layout="wide")

st.title("📝 국어과 서·논술형 문항 자동 채점 및 피드백 시스템")
st.caption("성취기준 [9국03-01], [9국06-03] 기반 자동 채점 로직")

# Sidebar - 세트 선택
set_choice = st.sidebar.selectbox("채점할 문항 세트를 선택하세요", ["실전 적용-1 (학습 환경)", "실전 적용-2 (정전기)", "실전 적용-3 (AI 예술)"])

# ------------------------------------------------------------------------------
# [채점 로직 함수 정의]
# ------------------------------------------------------------------------------

def grade_set_1(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_a, q3_1_eff, q3_2_b, q3_2_eff):
    scores = {}
    feedbacks = {}
    
    # --- [서·논술형 1] ---
    # ㉠ : 쉬운 과제 / 친숙한 과목 (의미 인정)
    if any(k in q1_1 for k in ["쉬운", "친숙", "낮은 노력", "쉬운 과제"]):
        scores['1-1'] = 2
        feedbacks['1-1'] = "정답입니다."
    elif "과제" in q1_1 or "공부" in q1_1:
        scores['1-1'] = 1
        feedbacks['1-1'] = "부분 점수: 과제의 난이도(쉬운/친숙한) 특성이 더 명확해야 합니다."
    else:
        scores['1-1'] = 0
        feedbacks['1-1'] = "오답: '쉬운 과제' 또는 '친숙한 과목'의 의미가 포함되어야 합니다."

    # ㉡ : 혼자 + 차분/집중/연습
    has_alone = any(k in q1_2 for k in ["혼자", "스스로", "단독"])
    has_focus = any(k in q1_2 for k in ["집중", "차분", "연습", "익숙"])
    if has_alone and has_focus:
        scores['1-2'] = 2
        feedbacks['1-2'] = "정답입니다."
    elif has_alone or has_focus:
        scores['1-2'] = 1
        feedbacks['1-2'] = "부분 점수: '혼자'라는 환경과 '차분히 집중/연습한다'는 수행 방식이 모두 담겨야 합니다."
    else:
        scores['1-2'] = 0
        feedbacks['1-2'] = "오답: '차분하게 혼자 집중하는 시간을 가짐'의 의미가 들어있어야 합니다."

    # ㉢ : 사회적 억제 (개념 용어 필수)
    if "사회적 억제" in q1_3.replace(" ", ""):
        scores['1-3'] = 2
        feedbacks['1-3'] = "정답입니다."
    else:
        scores['1-3'] = 0
        feedbacks['1-3'] = "오답: 정확한 용어인 '사회적 억제'가 명시되어야 합니다."

    # --- [서·논술형 2] ---
    # (1) 문장 및 (2) 문장 채점 (기법 및 오개념 검증)
    def check_q2_sentence(text, required_topic):
        # 설명 방법 추출
        method_match = re.search(r'\((예시|대조|비교|인과|정의|분석|분류|구분)\)', text)
        if not method_match:
            return 0, "문장 끝 괄호 안에 사용한 설명 방법 명칭(예: (예시), (대조))을 누락했습니다."
        
        method = method_match.group(1)
        score = 3
        fb = []
        
        # 외부 배경지식 오개념 차단 (지문 기반 검증)
        if any(k in text for k in ["포모도로", "타임키퍼", "스톱워치"]):
            return 0, "오답: 지문에 없는 외부 배경지식을 활용했습니다."

        # 기법 특성 반영 여부 검증
        if method == "예시" and not any(k in text for k in ["예를 들어", "예로", "처럼", "모임", "카페"]):
            score -= 1
            fb.append("선택한 '예시' 기법의 특성(구체적 사례 제시)이 문장에 충분히 드러나지 않았습니다.")
        elif method == "대조" and not any(k in text for k in ["반면", "달리", "아니라", "차이"]):
            score -= 1
            fb.append("선택한 '대조' 기법의 특성(차이점 대비)이 문장에 선명하지 않습니다.")

        return score, " / ".join(fb) if fb else "정답입니다."

    s2_1, fb2_1 = check_q2_sentence(q2_1, "쉬운 과제")
    s2_2, fb2_2 = check_q2_sentence(q2_2, "어려운 과제")
    
    # 두 문장 간 설명 방법 중복 체크
    m1 = re.search(r'\((.*?)\)', q2_1)
    m2 = re.search(r'\((.*?)\)', q2_2)
    if m1 and m2 and m1.group(1) == m2.group(1):
        s2_2 = max(0, s2_2 - 1)
        fb2_2 += " (경고: (1)과 (2)에 서로 다른 설명 방법을 사용해야 합니다.)"

    scores['2-1'] = s2_1
    feedbacks['2-1'] = fb2_1
    scores['2-2'] = s2_2
    feedbacks['2-2'] = fb2_2

    # --- [서·논술형 3] ---
    # 연출 및 효과 (지문 근거 + 결론 방향성 체크)
    # Ⓐ 시각: 혼자/독서실/집중 + 효과: 혼자 몰입 특성 강조
    if any(k in q3_1_a for k in ["혼자", "개인", "독서실", "공부방"]) and any(k in q3_1_eff for k in ["집중", "억제", "방해", "몰입"]):
        scores['3-1'] = 3
        feedbacks['3-1'] = "정답입니다."
    else:
        scores['3-1'] = 1
        feedbacks['3-1'] = "부분 점수: 혼자 공부하는 시각적 연출과 이에 따른 '혼자 몰입' 효과 서술이 지문 근거와 더 밀접해야 합니다."

    # Ⓑ 청각: 고요/정적/초침 + 효과: 분위기 연출 및 효과 전달
    if any(k in q3_2_b for k in ["고요", "정적", "초침", "연필", "무음"]) and any(k in q3_2_eff for k in ["분위기", "집중", "몰입"]):
        scores['3-2'] = 3
        feedbacks['3-2'] = "정답입니다."
    else:
        scores['3-2'] = 1
        feedbacks['3-2'] = "부분 점수: 고요하거나 정적인 청각 연출과 사회적 억제를 줄이는 연출 효과가 반영되어야 합니다."

    return scores, feedbacks

# ------------------------------------------------------------------------------
# [UI 및 입력 폼]
# ------------------------------------------------------------------------------

if set_choice == "실전 적용-1 (학습 환경)":
    st.subheader("📌 [실전 적용-1] 학습 환경과 심리 현상 답안 작성")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 1. 표 빈칸 채우기 [서·논술형 1]")
        q1_1 = st.text_input("(1) ㉠ 답안:", placeholder="예: 비교적 쉬운 취미 생활이나 과제")
        q1_2 = st.text_input("(2) ㉡ 답안:", placeholder="예: 차분하게 혼자 집중하는 시간을 가짐")
        q1_3 = st.text_input("(3) ㉢ 답안:", placeholder="예: 사회적 억제")

        st.markdown("### 2. 설명문 작성하기 [서·논술형 2]")
        st.caption("주어진 문장: 과제의 특성과 난이도에 따라 우리의 학습 효율을 높이는 방법은 다르게 적용되어야 한다.")
        q2_1 = st.text_area("(1) 문장 작성 (설명방법 명시):", placeholder="예: 예를 들어, 쉬운 과제는 카페나 도서관에서 함께 하는 것이 좋다. (예시)")
        q2_2 = st.text_area("(2) 문장 작성 (설명방법 명시):", placeholder="예: 반면 어려운 과제는 혼자 차분히 집중해야 효과적이다. (대조)")

    with col2:
        st.markdown("### 3. 영상 기획안 작성하기 [서·논술형 3]")
        q3_1_a = st.text_input("(1) 시각 요소(Ⓐ):", placeholder="예: 독서실에서 학생 혼자 문제에 몰입하는 모습")
        q3_1_eff = st.text_input("   시각 요소의 효과:", placeholder="예: 혼자 차분히 집중할 수 있는 최적의 환경을 시각화함")
        q3_2_b = st.text_input("(2) 청각 요소(Ⓑ):", placeholder="예: 배경음 없이 잔잔한 시계 초침 소리만 들려줌")
        q3_2_eff = st.text_input("   청각 요소의 효과:", placeholder="예: 고요한 분위기를 조성하여 혼자 몰입하는 필요성을 전달함")

    if st.button("🚀 자동 채점 실행"):
        scores, feedbacks = grade_set_1(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_a, q3_1_eff, q3_2_b, q3_2_eff)
        total_score = sum(scores.values())
        
        st.divider()
        st.header(f"📊 채점 결과: {total_score}점 / 18점")
        
        # 결과 상세 표출
        for q_id, score in scores.items():
            st.write(f"**[{q_id}] 획득 점수:** {score}점 - {feedbacks[q_id]}")

        # 선택지별 모범 답안 안내
        with st.expander("💡 [선택지별 모범 답안 참고]"):
            st.markdown("""
            * **[서·논술형 1]**
              * (1) ㉠: 비교적 쉬운 취미 생활이나 큰 노력이 들지 않는 과제
              * (2) ㉡: 차분하게 혼자 집중하는 시간을 가짐
              * (3) ㉢: 사회적 억제
            * **[서·논술형 2] 모범 조합 예시**:
              * **조합 A (예시 + 대조)**: (1) 예를 들어 쉬운 과제는 도서관에서 함께 공부할 때 효율적이다. (예시) / (2) 반면 어려운 과제는 혼자 집중해야 학습 효과가 높다. (대조)
              * **조합 B (정의 + 인과)**: (1) 쉬운 과제란 큰 노력이 필요 없는 과제를 의미한다. (정의) / (2) 어려운 과제 시 혼자 집중하면 타인의 시선이 차단되므로 효과가 높아진다. (인과)[cite: 2]
            """)

else:
    st.info("실전 적용-2 및 실전 적용-3 문항 세트도 동일한 채점 엔진 모듈 구조로 확장하여 이용하실 수 있습니다.")