import streamlit as st
import time

# 1. 페이지 기본 설정
st.set_page_config(page_title="무너지면 다시 짓는 건축가", page_icon="🏗️", layout="centered")

# 2. 게임 상태(Session State) 초기화
def init_game():
    st.session_state.stage = 1
    st.session_state.lives = 3
    st.session_state.score = 0
    st.session_state.title = "Lv.1 인턴 설계사"
    st.session_state.game_over = False
    st.session_state.cleared = False
    st.session_state.last_result = None  # ("success"|"fail", 메시지, 디테일)
    st.session_state.unlocked_materials = ["목재", "벽돌", "노출 콘크리트"]
    st.session_state.disaster_archive = []  # 실패(붕괴) 도감

if "stage" not in st.session_state:
    init_game()

# 3. 스테이지 데이터 정의 (디자인 + 가벼운 화학 원리)
STAGES = {
    1: {
        "name": "Stage 1. 교외의 평화로운 작은 집",
        "title_reward": "Lv.2 신인 건축가",
        "unlock_reward": ["코르텐강", "대리석"],
        "env": "맑은 날씨, 완만한 바람, 특별한 악천후 없음",
        "goal": "기본 재료의 질감을 익히고 튼튼하고 예쁜 첫 집을 지어보세요!",
        "desc": "튜토리얼 스테이지입니다. 기본적인 디자인 조합만 맞추면 통과할 수 있습니다.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)"],
            "coating": ["무코팅 (자연 그대로)", "기본 방수 코팅"],
        }
    },
    2: {
        "name": "Stage 2. 바닷가 절벽 위 휴양지 카페",
        "title_reward": "Lv.3 중견 건축가",
        "unlock_reward": ["구리(동판)"],
        "env": "강한 바닷바람, 염분(NaCl) 많음, 높은 습기",
        "goal": "염분과 습기를 견디면서 낭만적인 해안가 카페를 디자인하세요!",
        "desc": "바닷바람의 염분은 금속을 빠르게 녹슬게 하고, 습기는 목재를 썩게 만듭니다.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)"],
            "coating": ["무코팅 (자연 그대로)", "기본 방수 코팅", "특수 발수·방청 코팅"],
        }
    },
    3: {
        "name": "Stage 3. 산성비가 잦은 도심 속 현대미술관",
        "title_reward": "Lv.4 스타 건축가",
        "unlock_reward": ["알루미늄 패널"],
        "env": "산성비(낮은 pH), 대기오염, 채광과 디자인이 중요",
        "goal": "도심의 산성비에 변색되거나 녹아내리지 않는 현대미술관을 지으세요!",
        "desc": "일부 석재는 산성비와 화학 반응을 일으켜 표면이 녹고 얼룩집니다.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
        }
    },
    4: {
        "name": "Stage 4. 폭설과 일교차가 큰 산악 감성 숙소",
        "title_reward": "Lv.5 프리츠커상 후보 (마스터)",
        "unlock_reward": [],
        "env": "엄청난 폭설, 영하~영상을 오가는 큰 일교차, 강풍",
        "goal": "폭설의 무게와 추위를 버티는 최종 건축 프로젝트를 완수하세요!",
        "desc": "눈이 지붕에 쌓이면 붕괴 위험이 커지고, 수분이 얼었다 녹기를 반복하면 외벽이 갈라집니다.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
        }
    }
}

# 4. 판정 로직 함수
def evaluate_design(stage, material, roof, coating):
    # Stage 1: 교외 작은 집 (기본 통과, 단 무코팅 목재+평지붕만 가벼운 경고 대신 통과)
    if stage == 1:
        return True, "성공! 아늑하고 감각적인 첫 집이 완성되었습니다.", "기본적인 환경에서는 어떤 재료를 써도 멋지게 어울립니다. 이제 새로운 재료가 해금됩니다!", 100

    # Stage 2: 바닷가 카페 (염분 + 습기)
    elif stage == 2:
        if material == "코르텐강" and coating != "특수 발수·방청 코팅":
            return False, "녹슨 강철의 비극", "바닷바람의 염분(NaCl)이 코르텐강의 산화(부식) 속도를 폭주시켰습니다! 낭만적인 녹인 줄 알았으나 5년 만에 구멍이 뚫려 붕괴했습니다.", 0
        if material == "목재" and coating == "무코팅 (자연 그대로)":
            return False, "습기에 무너진 오두막", "바다의 높은 습기를 코팅 없는 목재가 그대로 흡수해 썩고 뒤틀렸습니다. 결국 건물이 기울어졌습니다.", 0
        if material == "대리석" and coating == "무코팅 (자연 그대로)":
            return False, "소금기에 얼룩진 대리석", "해풍에 실린 염분이 대리석 틈새로 스며들어 결정화되면서 표면이 갈라지고 부식되었습니다.", 0
        return True, "성공! 10년 뒤에도 핫플레이스인 해안가 카페!", "염분과 습기를 잘 막아내어 세련된 외관을 유지했습니다.", 150

    # Stage 3: 도심 현대미술관 (산성비)
    elif stage == 3:
        if material == "대리석" and coating != "내산성 보호 코팅":
            return False, "산성비에 녹아내린 미술관", "대리석의 주성분(탄산칼슘)이 산성비와 화학 반응을 일으켜 표면이 하얗게 녹고 얼룩졌습니다! 디자인 점수 0점!", 0
        if material == "코르텐강" and coating == "무코팅 (자연 그대로)":
            return False, "산성비에 붉게 번진 외벽", "산성비가 금속을 부식시켜 미술관 주변 보도블록까지 붉은 녹물로 물들어 민원이 폭주했습니다.", 0
        return True, "성공! 도시의 랜드마크가 된 현대미술관!", "대기오염과 산성비에도 끄떡없는 아름다운 파사드를 완성했습니다.", 200

    # Stage 4: 산악 감성 숙소 (폭설 + 일교차)
    elif stage == 4:
        if roof == "평지붕 (미니멀)":
            return False, "폭설에 주저앉은 평지붕", "미니멀한 평지붕을 고집하다가 쌓인 눈의 무게를 버티지 못하고 지붕이 그대로 붕괴했습니다!", 0
        if material == "노출 콘크리트" and coating == "무코팅 (자연 그대로)":
            return False, "동결융해로 갈라진 콘크리트", "콘크리트 미세 틈에 들어간 수분이 밤에 얼고 낮에 녹기를 반복(팽창)하며 외벽이 쩍쩍 갈라졌습니다.", 0
        if coating == "무코팅 (자연 그대로)":
            return False, "극한의 일교차를 버티지 못한 외장재", "큰 일교차로 인한 수축·팽창과 습기를 코팅 없이 버티지 못하고 외벽 마감이 떨어져 나갔습니다.", 0
        return True, "🎉 최종 클리어! 설산 위의 마스터피스!", "폭설은 경사(또는 돔) 지붕으로 흘려보내고, 코팅으로 동결융해를 완벽히 막아냈습니다!", 300

# 5. 화면 상단 HUD (상태 바)
st.title("🏗️ 무너지면 다시 짓는 건축가")
st.caption("환경과 화학 원리를 고려해 최고의 건축 디자인을 완성하세요!")

col1, col2, col3, col4 = st.columns(4)
col1.metric("현재 등급", st.session_state.title.split(" ")[0])
col2.metric("스테이지", f"{st.session_state.stage} / 4")
col3.metric("누적 점수", f"{st.session_state.score}점")
hearts = "❤️" * st.session_state.lives + "🤍" * (3 - st.session_state.lives)
col4.metric("남은 기회", hearts)

st.divider()

# 6. 게임 오버 / 최종 클리어 화면
if st.session_state.game_over:
    st.error("💥 GAME OVER! 건축가 면허가 정지되었습니다.")
    st.write(f"최종 점수: **{st.session_state.score}점** | 도달 스테이지: **Stage {st.session_state.stage}**")
    if st.button("처음부터 다시 도전하기", type="primary", use_container_width=True):
        init_game()
        st.rerun()

elif st.session_state.cleared:
    st.balloons()
    st.success("🏆 축하합니다! 모든 스테이지를 클리어했습니다!")
    st.markdown(f"### 최종 칭호: **{st.session_state.title}**")
    st.write(f"최종 점수: **{st.session_state.score}점**")
    if st.button("새 게임 시작하기", type="primary", use_container_width=True):
        init_game()
        st.rerun()

# 7. 일반 게임 진행 화면
else:
    stage_data = STAGES[st.session_state.stage]
    
    st.subheader(stage_data["name"])
    st.info(f"**🌍 환경 조건:** {stage_data['env']}\n\n**🎯 미션:** {stage_data['goal']}\n\n💡 *힌트: {stage_data['desc']}*")

    # 사용자 디자인 선택 UI
    st.markdown("#### 🎨 디자인 & 재료 조합 선택")
    c1, c2, c3 = st.columns(3)
    with c1:
        material = st.selectbox("1. 외장재 (해금된 재료)", st.session_state.unlocked_materials)
    with c2:
        roof = st.selectbox("2. 지붕 디자인", stage_data["options"]["roof"])
    with c3:
        coating = st.selectbox("3. 화학 코팅/마감", stage_data["options"]["coating"])

    st.write("")
    if st.button("🔨 설계 확정 및 건설하기 (시뮬레이션)", type="primary", use_container_width=True):
        # 시간 경과 연출
        progress_bar = st.progress(0, text="기초 공사 중...")
        for percent, msg in [(25, "1년 경과: 건물이 세워졌습니다..."), (55, "5년 경과: 기후의 영향을 받는 중..."), (85, "10년 경과: 내구성 최종 검사 중..."), (100, "시뮬레이션 완료!")]:
            time.sleep(0.35)
            progress_bar.progress(percent, text=msg)
        
        # 결과 판정
        success, headline, detail, pts = evaluate_design(st.session_state.stage, material, roof, coating)
        
        if success:
            st.session_state.last_result = ("success", headline, detail)
            st.session_state.score += pts
            st.session_state.title = stage_data["title_reward"]
            
            # 새 재료 해금
            newly_unlocked = []
            for mat in stage_data["unlock_reward"]:
                if mat not in st.session_state.unlocked_materials:
                    st.session_state.unlocked_materials.append(mat)
                    newly_unlocked.append(mat)
            if newly_unlocked:
                st.session_state.last_result = ("success", headline, detail + f"\n\n🔓 **새 재료 해금:** {', '.join(newly_unlocked)}")
            
            if st.session_state.stage == 4:
                st.session_state.cleared = True
            else:
                st.session_state.stage += 1
        else:
            st.session_state.last_result = ("fail", headline, detail)
            st.session_state.lives -= 1
            if headline not in st.session_state.disaster_archive:
                st.session_state.disaster_archive.append(f"{headline}: {detail}")
            if st.session_state.lives <= 0:
                st.session_state.game_over = True
        
        st.rerun()

# 8. 직전 시뮬레이션 결과 표시
if st.session_state.last_result and not st.session_state.game_over and not st.session_state.cleared:
    r_type, r_head, r_detail = st.session_state.last_result
    st.divider()
    if r_type == "success":
        st.success(f"**{r_head}**\n\n{r_detail}")
    else:
        st.error(f"**💥 붕괴/실패! [{r_head}]**\n\n{r_detail}")

# 9. 사이드바: 실패(붕괴) 도감 & 해금된 재료 목록
with st.sidebar:
    st.header("🧰 건축가 수첩")
    st.write(f"**현재 칭호:** {st.session_state.title}")
    st.write("**해금된 외장재:**")
    for m in st.session_state.unlocked_materials:
        st.write(f"- {m}")
    
    st.divider()
    st.subheader("📖 붕괴/실패 도감")
    if not st.session_state.disaster_archive:
        st.caption("아직 기록된 붕괴 사고가 없습니다.")
    else:
        for item in st.session_state.disaster_archive:
            st.warning(item)
