import streamlit as st
import time

# 1. 페이지 기본 설정
st.set_page_config(page_title="무너지면 다시 짓는 건축가", page_icon="🏗️", layout="centered")

# 2. 커스텀 CSS (디자인 업그레이드 + 전체화면 팝업 애니메이션)
st.markdown("""
<style>
    /* 카드형 컨테이너 스타일 */
    .info-card {
        background: linear-gradient(135deg, #f8fafc 0%, #eef2f6 100%);
        border-left: 5px solid #3b82f6;
        padding: 18px 22px;
        border-radius: 12px;
        margin-bottom: 18px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    /* 컬러 스와치(외장재 색상 미리보기) */
    .swatch-box {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 12px;
        border-radius: 8px;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        font-size: 0.9rem;
        margin-top: 6px;
    }
    .swatch-color {
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 1px solid rgba(0,0,0,0.15);
    }
    /* 전체 화면 성공/실패 스플래시 팝업 */
    .splash-overlay {
        position: fixed;
        top: 0; left: 0; width: 100vw; height: 100vh;
        display: flex; flex-direction: column;
        justify-content: center; align-items: center;
        z-index: 9999;
        backdrop-filter: blur(6px);
        animation: fadeIn 0.25s ease-out;
    }
    .splash-success {
        background: rgba(16, 185, 129, 0.92);
        color: white;
    }
    .splash-fail {
        background: rgba(239, 68, 68, 0.94);
        color: white;
    }
    .splash-title {
        font-size: 4.2rem;
        font-weight: 900;
        letter-spacing: -1px;
        margin-bottom: 10px;
        text-shadow: 0 4px 20px rgba(0,0,0,0.25);
    }
    .splash-sub {
        font-size: 1.5rem;
        font-weight: 600;
        opacity: 0.95;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: scale(0.95); }
        to { opacity: 1; transform: scale(1); }
    }
</style>
""", unsafe_allow_html=True)

# 3. 외장재 색상 및 질감 데이터
MATERIAL_STYLES = {
    "목재": {"color": "#C68B59", "stroke": "#7C4D2B", "desc": "따뜻한 내추럴 우드 톤"},
    "벽돌": {"color": "#B85C43", "stroke": "#7A3422", "desc": "클래식한 테라코타 브릭"},
    "노출 콘크리트": {"color": "#9CA3AF", "stroke": "#4B5563", "desc": "모던하고 차가운 그레이"},
    "코르텐강": {"color": "#9A4A2E", "stroke": "#5C2614", "desc": "시간이 만든 붉은 녹(파티나)"},
    "대리석": {"color": "#F3F4F6", "stroke": "#D1D5DB", "desc": "우아하고 깨끗한 화이트 스톤"},
    "구리(동판)": {"color": "#4E9A81", "stroke": "#2C6350", "desc": "산화되어 에메랄드빛 녹청"},
    "알루미늄 패널": {"color": "#CBD5E1", "stroke": "#64748B", "desc": "세련된 메탈릭 실버"}
}

# 4. 선택한 조합으로 건축물 일러스트(SVG)를 생성하는 함수
def generate_building_svg(stage, material, roof, is_failed=False):
    mat = MATERIAL_STYLES.get(material, MATERIAL_STYLES["노출 콘크리트"])
    wall_color = mat["color"]
    stroke_color = mat["stroke"]

    # 스테이지별 하늘/배경 테마
    bg_themes = {
        1: ("#BAE6FD", "#E0F2FE", "#86EFAC"),  # 교외 (맑은 하늘 + 잔디)
        2: ("#38BDF8", "#E0F2FE", "#0284C7"),  # 바닷가 (푸른 하늘 + 바다)
        3: ("#94A3B8", "#CBD5E1", "#64748B"),  # 도심 산성비 (흐린 하늘 + 아스팔트)
        4: ("#E2E8F0", "#F8FAFC", "#FFFFFF"),  # 설산 (눈 내리는 하늘 + 설원)
    }
    sky_top, sky_bot, ground = bg_themes.get(stage, bg_themes[1])

    # 실패 시 건물 기울어짐 & 금(크랙) 효과
    transform = "rotate(6, 200, 220)" if is_failed else ""
    crack_svg = ""
    if is_failed:
        crack_svg = """
        <path d="M160 120 L180 155 L165 185 L190 220" stroke="#1F2937" stroke-width="3.5" fill="none"/>
        <path d="M235 135 L220 170 L240 195" stroke="#1F2937" stroke-width="3" fill="none"/>
        <text x="200" y="65" font-size="22" font-weight="bold" fill="#DC2626" text-anchor="middle">⚠️ 붕괴 / 손상 발생!</text>
        """

    # 지붕 모양
    if "박공" in roof:
        roof_svg = f'<polygon points="105,130 200,65 295,130" fill="#334155" stroke="#1E293B" stroke-width="3"/>'
    elif "돔" in roof:
        roof_svg = f'<path d="M 115 130 A 85 65 0 0 1 285 130 Z" fill="#475569" stroke="#1E293B" stroke-width="3"/>'
    else:  # 평지붕
        roof_svg = f'<rect x="110" y="116" width="180" height="16" rx="2" fill="#334155" stroke="#1E293B" stroke-width="2"/>'

    # 스테이지별 날씨 포인트 (비/눈)
    weather_svg = ""
    if stage == 3:  # 산성비
        weather_svg = '<line x1="80" y1="20" x2="70" y2="50" stroke="#A3E635" stroke-width="2" opacity="0.8"/><line x1="150" y1="15" x2="140" y2="45" stroke="#A3E635" stroke-width="2" opacity="0.8"/><line x1="270" y1="25" x2="260" y2="55" stroke="#A3E635" stroke-width="2" opacity="0.8"/><line x1="330" y1="10" x2="320" y2="40" stroke="#A3E635" stroke-width="2" opacity="0.8"/>'
    elif stage == 4:  # 폭설
        weather_svg = '<circle cx="80" cy="40" r="4" fill="white"/><circle cx="140" cy="25" r="5" fill="white"/><circle cx="250" cy="35" r="4" fill="white"/><circle cx="320" cy="50" r="6" fill="white"/><circle cx="100" cy="90" r="3" fill="white"/><circle cx="300" cy="85" r="4" fill="white"/>'

    svg = f"""
    <div style="display:flex; justify-content:center; margin: 12px 0;">
    <svg width="100%" max-width="460" viewBox="0 0 400 260" style="border-radius:16px; box-shadow: 0 8px 24px rgba(0,0,0,0.12); background: linear-gradient(180deg, {sky_top} 0%, {sky_bot} 72%, {ground} 72%, {ground} 100%);">
        {weather_svg}
        <g transform="{transform}">
            <!-- 건물 본체 -->
            <rect x="120" y="130" width="160" height="90" fill="{wall_color}" stroke="{stroke_color}" stroke-width="3"/>
            <!-- 창문 및 문 (디자인 디테일) -->
            <rect x="142" y="150" width="36" height="32" rx="3" fill="#E0F2FE" stroke="#334155" stroke-width="2"/>
            <line x1="160" y1="150" x2="160" y2="182" stroke="#334155" stroke-width="1.5"/>
            <rect x="222" y="150" width="36" height="32" rx="3" fill="#E0F2FE" stroke="#334155" stroke-width="2"/>
            <line x1="240" y1="150" x2="240" y2="182" stroke="#334155" stroke-width="1.5"/>
            <rect x="184" y="175" width="32" height="45" rx="2" fill="#475569" stroke="#1E293B" stroke-width="2"/>
            <circle cx="210" cy="198" r="2.5" fill="#FDE047"/>
            {roof_svg}
            {crack_svg}
        </g>
        <!-- 하단 캡션 바 -->
        <rect x="0" y="226" width="400" height="34" fill="rgba(15,23,42,0.75)"/>
        <text x="200" y="248" font-size="13" fill="white" font-weight="600" text-anchor="middle">{material}  |  {roof}</text>
    </svg>
    </div>
    """
    return svg

# 5. 게임 상태 초기화
def init_game():
    st.session_state.stage = 1
    st.session_state.lives = 3
    st.session_state.score = 0
    st.session_state.title = "Lv.1 인턴 설계사"
    st.session_state.game_over = False
    st.session_state.cleared = False
    st.session_state.last_result = None
    st.session_state.unlocked_materials = ["목재", "벽돌", "노출 콘크리트"]
    st.session_state.disaster_archive = []

if "stage" not in st.session_state:
    init_game()

# 6. 스테이지 데이터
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

# 7. 판정 로직
def evaluate_design(stage, material, roof, coating):
    if stage == 1:
        return True, "아늑하고 감각적인 첫 집 완성!", "기본 환경에서는 어떤 재료도 멋지게 어울립니다. 새로운 재료가 해금됩니다!", 100
    elif stage == 2:
        if material == "코르텐강" and coating != "특수 발수·방청 코팅":
            return False, "녹슨 강철의 비극", "바닷바람의 염분(NaCl)이 코르텐강의 산화(부식) 속도를 폭주시켰습니다! 5년 만에 구멍이 뚫려 붕괴했습니다.", 0
        if material == "목재" and coating == "무코팅 (자연 그대로)":
            return False, "습기에 무너진 오두막", "바다의 높은 습기를 코팅 없는 목재가 그대로 흡수해 썩고 뒤틀렸습니다.", 0
        if material == "대리석" and coating == "무코팅 (자연 그대로)":
            return False, "소금기에 얼룩진 대리석", "해풍에 실린 염분이 대리석 틈새에서 결정화되며 표면이 갈라지고 부식되었습니다.", 0
        return True, "10년 뒤에도 핫플레이스 해안 카페!", "염분과 습기를 잘 막아내어 세련된 외관을 유지했습니다.", 150
    elif stage == 3:
        if material == "대리석" and coating != "내산성 보호 코팅":
            return False, "산성비에 녹아내린 미술관", "대리석(탄산칼슘)이 산성비와 화학 반응을 일으켜 표면이 하얗게 녹고 얼룩졌습니다!", 0
        if material == "코르텐강" and coating == "무코팅 (자연 그대로)":
            return False, "산성비에 붉게 번진 외벽", "산성비가 금속을 부식시켜 미술관 주변이 붉은 녹물로 물들었습니다.", 0
        return True, "도시의 랜드마크가 된 현대미술관!", "대기오염과 산성비에도 끄떡없는 아름다운 파사드를 완성했습니다.", 200
    elif stage == 4:
        if roof == "평지붕 (미니멀)":
            return False, "폭설에 주저앉은 평지붕", "미니멀한 평지붕을 고집하다가 쌓인 눈의 무게를 버티지 못하고 지붕이 붕괴했습니다!", 0
        if material == "노출 콘크리트" and coating == "무코팅 (자연 그대로)":
            return False, "동결융해로 갈라진 콘크리트", "미세 틈의 수분이 얼고 녹기를 반복(팽창)하며 외벽이 쩍쩍 갈라졌습니다.", 0
        if coating == "무코팅 (자연 그대로)":
            return False, "극한의 일교차를 버티지 못한 외장재", "큰 일교차로 인한 수축·팽창과 습기를 버티지 못하고 외벽 마감이 떨어져 나갔습니다.", 0
        return True, "설산 위의 마스터피스 완성!", "폭설은 경사/돔 지붕으로 흘려보내고, 코팅으로 동결융해를 완벽히 막아냈습니다!", 300

# 8. 화면 상단 HUD
st.title("🏗️ 무너지면 다시 짓는 건축가")
st.caption("환경과 화학 원리를 고려해 최고의 건축 디자인을 완성하세요!")

col1, col2, col3, col4 = st.columns(4)
col1.metric("현재 등급", st.session_state.title.split(" ")[0])
col2.metric("스테이지", f"{st.session_state.stage} / 4")
col3.metric("누적 점수", f"{st.session_state.score}점")
col4.metric("남은 기회", "❤️" * st.session_state.lives + "🤍" * (3 - st.session_state.lives))

st.divider()

# 9. 게임 오버 / 최종 클리어 화면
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

# 10. 일반 게임 진행 화면
else:
    stage_data = STAGES[st.session_state.stage]
    st.subheader(stage_data["name"])
    st.markdown(f"""
    <div class="info-card">
        <b>🌍 환경 조건:</b> {stage_data['env']}<br>
        <b>🎯 미션:</b> {stage_data['goal']}<br>
        <span style="color:#475569; font-size:0.92rem;">💡 <i>힌트: {stage_data['desc']}</i></span>
    </div>
    """, unsafe_allow_html=True)

    # 디자인 선택 UI
    st.markdown("#### 🎨 디자인 & 재료 조합 선택")
    c1, c2, c3 = st.columns(3)
    with c1:
        material = st.selectbox("1. 외장재 (해금된 재료)", st.session_state.unlocked_materials)
        m_info = MATERIAL_STYLES[material]
        st.markdown(f"""
        <div class="swatch-box">
            <div class="swatch-color" style="background:{m_info['color']};"></div>
            <span><b>{m_info['color']}</b> · {m_info['desc']}</span>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        roof = st.selectbox("2. 지붕 디자인", stage_data["options"]["roof"])
    with c3:
        coating = st.selectbox("3. 화학 코팅/마감", stage_data["options"]["coating"])

    # 실시간 건축물 미리보기 이미지
    st.markdown("##### 👀 실시간 설계 미리보기")
    preview_svg = generate_building_svg(st.session_state.stage, material, roof, is_failed=False)
    st.markdown(preview_svg, unsafe_allow_html=True)

    st.write("")
    if st.button("🔨 설계 확정 및 건설하기 (시뮬레이션)", type="primary", use_container_width=True):
        progress_bar = st.progress(0, text="기초 공사 중...")
        for percent, msg in [(30, "1년 경과: 건물이 세워졌습니다..."), (65, "5년 경과: 기후의 영향을 받는 중..."), (100, "10년 경과: 내구성 최종 검사 완료!")]:
            time.sleep(0.3)
            progress_bar.progress(percent, text=msg)
        
        success, headline, detail, pts = evaluate_design(st.session_state.stage, material, roof, coating)

        # ✨ 화면 전체에 크게 떴다가 사라지는 성공/실패 팝업!
        splash = st.empty()
        if success:
            splash.markdown(f"""
            <div class="splash-overlay splash-success">
                <div class="splash-title">✨ SUCCESS! ✨</div>
                <div class="splash-sub">{headline}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            splash.markdown(f"""
            <div class="splash-overlay splash-fail">
                <div class="splash-title">💥 FAIL! 붕괴! 💥</div>
                <div class="splash-sub">{headline}</div>
            </div>
            """, unsafe_allow_html=True)
        time.sleep(1.6)  # 1.6초 동안 크게 보여주고
        splash.empty()   # 스르륵 사라짐

        # 결과 저장 및 상태 업데이트
        result_svg = generate_building_svg(st.session_state.stage, material, roof, is_failed=(not success))
        if success:
            st.session_state.score += pts
            st.session_state.title = stage_data["title_reward"]
            newly_unlocked = []
            for mat in stage_data["unlock_reward"]:
                if mat not in st.session_state.unlocked_materials:
                    st.session_state.unlocked_materials.append(mat)
                    newly_unlocked.append(mat)
            extra = f"\n\n🔓 **새 재료 해금:** {', '.join(newly_unlocked)}" if newly_unlocked else ""
            st.session_state.last_result = ("success", headline, detail + extra, result_svg)
            if st.session_state.stage == 4:
                st.session_state.cleared = True
            else:
                st.session_state.stage += 1
        else:
            st.session_state.lives -= 1
            if headline not in [x.split(":")[0] for x in st.session_state.disaster_archive]:
                st.session_state.disaster_archive.append(f"{headline}: {detail}")
            st.session_state.last_result = ("fail", headline, detail, result_svg)
            if st.session_state.lives <= 0:
                st.session_state.game_over = True
        
        st.rerun()

# 11. 직전 시뮬레이션 결과 + 완성/붕괴 이미지 표시
if st.session_state.last_result and not st.session_state.game_over and not st.session_state.cleared:
    r_type, r_head, r_detail, r_svg = st.session_state.last_result
    st.divider()
    st.markdown("#### 📋 직전 시뮬레이션 결과")
    if r_type == "success":
        st.success(f"**{r_head}**\n\n{r_detail}")
    else:
        st.error(f"**💥 붕괴/실패! [{r_head}]**\n\n{r_detail}")
    st.markdown(r_svg, unsafe_allow_html=True)

# 12. 사이드바: 건축가 수첩
with st.sidebar:
    st.header("🧰 건축가 수첩")
    st.write(f"**현재 칭호:** {st.session_state.title}")
    st.write("**해금된 외장재:**")
    for m in st.session_state.unlocked_materials:
        c = MATERIAL_STYLES[m]["color"]
        st.markdown(f"<span style='display:inline-block;width:12px;height:12px;background:{c};border-radius:3px;margin-right:6px;border:1px solid #999;'></span> {m}", unsafe_allow_html=True)
    
    st.divider()
    st.subheader("📖 붕괴/실패 도감")
    if not st.session_state.disaster_archive:
        st.caption("아직 기록된 붕괴 사고가 없습니다.")
    else:
        for item in st.session_state.disaster_archive:
            st.warning(item)
