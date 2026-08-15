import streamlit as st
import re

# Page Config
st.set_page_config(page_title="서·논술형 자동 채점 시스템", layout="wide")

# CSS를 활용한 화면 구분 상자 스타일링 (파란 상자, 회색 상자)
st.markdown("""
    <style>
    .blue-box {
        background-color: #eef6ff;
        border-left: 5px solid #2b6cb0;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 20px;
        color: #1a365d;
    }
    .grey-box {
        background-color: #f7fafc;
        border: 1px solid #e2e8f0;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 20px;
    }
    .condition-item {
        margin-bottom: 8px;
        color: #2d3748;
    }
    </style>
""", unsafe_allow_html=True)

st.title("국어과 서·논술형 문항 자동 채점 및 피드백 시스템")
st.caption("성취기준 [9국03-01], [9국06-03] 기반 자동 채점 및 검증 로직")

# Sidebar - 세트 선택
set_choice = st.sidebar.selectbox("채점할 문항 세트를 선택하세요", ["실전 적용-1 (학습 환경)", "실전 적용-2 (정전기)", "실전 적용-3 (AI 예술)"])

# ------------------------------------------------------------------------------
# [채점 로직 함수]
# ------------------------------------------------------------------------------

def grade_set_1(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_a, q3_1_eff, q3_2_b, q3_2_eff):
    scores = {}
    feedbacks = {}
    
    # --- [서·논술형 1] ---
    if any(k in q1_1 for k in ["쉬운", "친숙", "낮은 노력", "쉬운 과제"]):
        scores['1-1'] = 2
        feedbacks['1-1'] = "정답입니다."
    elif "과제" in q1_1 or "공부" in q1_1:
        scores['1-1'] = 1
        feedbacks['1-1'] = "부분 점수: 과제의 난이도(쉬운/친숙한) 특성이 더 명확해야 합니다."
    else:
        scores['1-1'] = 0
        feedbacks['1-1'] = "오답: 쉬운 과제 또는 친숙한 과목의 의미가 포함되어야 합니다."

    has_alone = any(k in q1_2 for k in ["혼자", "스스로", "단독"])
    has_focus = any(k in q1_2 for k in ["집중", "차분", "연습", "익숙"])
    if has_alone and has_focus:
        scores['1-2'] = 2
        feedbacks['1-2'] = "정답입니다."
    elif has_alone or has_focus:
        scores['1-2'] = 1
        feedbacks['1-2'] = "부분 점수: 혼자라는 환경과 차분히 집중/연습한다는 수행 방식이 모두 담겨야 합니다."
    else:
        scores['1-2'] = 0
        feedbacks['1-2'] = "오답: 차분하게 혼자 집중하는 시간을 가짐의 의미가 들어있어야 합니다."

    if "사회적 억제" in q1_3.replace(" ", ""):
        scores['1-3'] = 2
        feedbacks['1-3'] = "정답입니다."
    else:
        scores['1-3'] = 0
        feedbacks['1-3'] = "오답: 정확한 용어인 사회적 억제가 명시되어야 합니다."

    # --- [서·논술형 2] ---
    def check_q2_sentence(text):
        method_match = re.search(r'\((예시|대조|비교|인과|정의|분석|분류|구분)\)', text)
        if not method_match:
            return 0, "문장 끝 괄호 안에 사용한 설명 방법 명칭(예: (예시), (대조))을 누락했습니다."
        
        method = method_match.group(1)
        score = 3
        fb = []
        
        if any(k in text for k in ["포모도로", "타임키퍼", "스톱워치"]):
            return 0, "오답: 지문에 없는 외부 배경지식을 활용했습니다."

        if method == "예시" and not any(k in text for k in ["예를 들어", "예로", "처럼", "모임", "카페"]):
            score -= 1
            fb.append("선택한 예시 기법의 특성(구체적 사례 제시)이 문장에 충분히 드러나지 않았습니다.")
        elif method == "대조" and not any(k in text for k in ["반면", "달리", "아니라", "차이"]):
            score -= 1
            fb.append("선택한 대조 기법의 특성(차이점 대비)이 문장에 선명하지 않습니다.")

        return score, " / ".join(fb) if fb else "정답입니다."

    s2_1, fb2_1 = check_q2_sentence(q2_1)
    s2_2, fb2_2 = check_q2_sentence(q2_2)
    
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
    if any(k in q3_1_a for k in ["혼자", "개인", "독서실", "공부방"]) and any(k in q3_1_eff for k in ["집중", "억제", "방해", "몰입"]):
        scores['3-1'] = 3
        feedbacks['3-1'] = "정답입니다."
    else:
        scores['3-1'] = 1
        feedbacks['3-1'] = "부분 점수: 혼자 공부하는 시각적 연출과 이에 따른 혼자 몰입 효과 서술이 지문 근거와 더 밀접해야 합니다."

    if any(k in q3_2_b for k in ["고요", "정적", "초침", "연필", "무음"]) and any(k in q3_2_eff for k in ["분위기", "집중", "몰입"]):
        scores['3-2'] = 3
        feedbacks['3-2'] = "정답입니다."
    else:
        scores['3-2'] = 1
        feedbacks['3-2'] = "부분 점수: 고요하거나 정적인 청각 연출과 사회적 억제를 줄이는 연출 효과가 반영되어야 합니다."

    return scores, feedbacks

# ------------------------------------------------------------------------------
# [UI 구성]
# ------------------------------------------------------------------------------

if set_choice == "실전 적용-1 (학습 환경)":
    
    # 1. 제시 자료 (파란 상자)
    st.markdown("""
        <div class="blue-box">
            <b>[제시문]</b><br>
            타인의 존재는 우리의 작업 수행에 영향을 미친다. 누군가 곁에 있을 때 익숙하거나 쉬운 과제를 수행하면 평소보다 더 좋은 성과를 내는데, 이를 '사회적 촉진'이라고 한다. 반면 지나치게 어렵거나 생소한 과제를 수행할 때 타인이 있으면 오히려 집중력이 떨어지고 수행 능력이 낮아지는 현상이 발생하는데, 이를 '사회적 억제'라고 한다. 따라서 학습 효과를 극대화하기 위해서는 과제의 특성과 난이도에 따라 공부하는 환경과 방식을 다르게 설정해야 한다.
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # 문항 1
        st.write("1. 다음은 지문의 내용을 바탕으로 정리한 표입니다. 빈칸 ㉠, ㉡, ㉢에 들어갈 알맞은 내용을 작성하시오.")
        
        st.markdown("""
            <div class="grey-box">
                <div class="condition-item">⚠️ ㉠과 ㉡은 지문의 문맥에 맞게 핵심 의미를 담아 서술할 것</div>
                <div class="condition-item">⚠️ ㉢은 지문에 제시된 정확한 심리학 개념 용어를 쓸 것</div>
            </div>
        """, unsafe_allow_html=True)
        
        q1_1 = st.text_input("㉠ 답안:")
        q1_2 = st.text_input("㉡ 답안:")
        q1_3 = st.text_input("㉢ 답안:")

        st.divider()

        # 문항 2
        st.write("2. 다음 문장에 이어질 적절한 내용의 두 문장 (1), (2)를 설명 방법을 활용하여 작성하시오.")
        st.write("주어진 문장: 과제의 특성과 난이도에 따라 우리의 학습 효율을 높이는 방법은 다르게 적용되어야 한다.")

        st.markdown("""
            <div class="grey-box">
                <div class="condition-item">⚠️ (1)문장은 쉬운 과제를 공부할 때의 효과적인 환경 및 방식을 쓸 것</div>
                <div class="condition-item">⚠️ (2)문장은 어려운 과제를 공부할 때의 효과적인 환경 및 방식을 쓸 것</div>
                <div class="condition-item">⚠️ 각 문장 끝 괄호 안에 활용한 설명 방법을 명시할 것 (예: (예시), (대조))</div>
                <div class="condition-item">⚠️ (1)과 (2)문장에 서로 다른 설명 방법을 활용할 것</div>
            </div>
        """, unsafe_allow_html=True)

        q2_1 = st.text_area("(1) 문장 작성:")
        q2_2 = st.text_area("(2) 문장 작성:")

    with col2:
        # 문항 3
        st.write("3. 지문의 내용을 바탕으로 학습법 안내 영상을 제작하고자 합니다. 장면 2에 들어갈 연출 요소와 그 효과를 작성하시오.")

        st.markdown("""
            <div class="grey-box">
                <div class="condition-item">⚠️ 장면 1(쉬운 과제 학습)과 대비되는 장면 2(어려운 과제 학습)의 시·청각 연출을 구상할 것</div>
                <div class="condition-item">⚠️ Ⓐ에는 시각 연출 요소를, Ⓑ에는 청각 연출 요소를 작성할 것</div>
                <div class="condition-item">⚠️ 각 연출 요소가 지문의 어떤 내용과 연결되는지 연출 효과를 명확히 밝힐 것</div>
            </div>
        """, unsafe_allow_html=True)

        q3_1_a = st.text_input("(1) 시각 요소 Ⓐ:")
        q3_1_eff = st.text_input("    시각 요소 Ⓐ의 연출 효과:")
        q3_2_b = st.text_input("(2) 청각 요소 Ⓑ:")
        q3_2_eff = st.text_input("    청각 요소 Ⓑ의 연출 효과:")

    st.divider()

    if st.button("🚀 자동 채점 실행"):
        scores, feedbacks = grade_set_1(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_a, q3_1_eff, q3_2_b, q3_2_eff)
        total_score = sum(scores.values())
        
        st.header(f"📊 채점 결과: {total_score}점 / 18점")
        
        for q_id, score in scores.items():
            st.write(f"[{q_id}] 획득 점수: {score}점 - {feedbacks[q_id]}")

else:
    st.info("실전 적용-2 및 실전 적용-3 문항 세트도 동일한 화면 구조 및 채점 엔진으로 구성할 수 있습니다.")
