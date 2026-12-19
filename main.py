import streamlit as st
import time

# 1. 페이지 기본 설정
st.set_page_config(page_title="무너지면 다시 짓는 건축가", page_icon="🏗️", layout="centered")

# 2. 커스텀 CSS (디자인 업그레이드 + 전체화면 팝업 애니메이션)
st.markdown("""
<style>
.info-card {
    background: linear-gradient(135deg, #f8fafc 0%, #eef2f6 100%);
    border-left: 5px solid #3b82f6;
    padding: 18px 22px;
    border-radius: 12px;
    margin-bottom: 18px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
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

    bg_themes = {
        1: ("#BAE6FD", "#E0F2FE", "#86EFAC"),  # 교외
        2: ("#38BDF8", "#E0F2FE", "#0284C7"),  # 바닷가
        3: ("#94A3B8", "#CBD5E1", "#64748B"),  # 도심 산성비
        4: ("#E2E8F0", "#F8FAFC", "#FFFFFF"),  # 설산
    }
    sky_top, sky_bot, ground = bg_themes.get(stage, bg_themes[1])

    transform = "rotate(6, 200, 220)" if is_failed else ""
    crack_svg = ""
    if is_failed:
        crack_svg = """
<path d="M160 120 L180 155 L165 185 L190 220" stroke="#1F2937" stroke-width="3.5" fill="none"/>
<path d="M235 135 L220 170 L240 195" stroke="#1F2937" stroke-width="3" fill="none"/>
<text x="200" y="65" font-size="22" font-weight="bold" fill="#DC2626" text-anchor="middle">⚠️ 붕괴 / 손상 발생!</text>
"""

    if "박공" in roof:
        roof_svg = f'<polygon points="105,130 200,65 295,130" fill="#334155" stroke="#1E293B" stroke-width="3"/>'
    elif "돔" in roof:
        roof_svg = f'<path d="M 115 130 A 85 65 0 0 1 285 130 Z" fill="#475569" stroke="#1E293B" stroke-width="3"/>'
    else:
        roof_svg = f'<rect x="110" y="116" width="180" height="16" rx="2" fill="#334155" stroke="#1E293B" stroke-width="2"/>'

    weather_svg = ""
    if stage == 3:
        weather_svg = '<line x1="80" y1="20" x2="70" y2="50" stroke="#A3E635" stroke-width="2" opacity="0.8"/><line x1="150" y1="15" x2="140" y2="45" stroke="#A3E635" stroke-width="2" opacity="0.8"/><line x1="270" y1="25" x2="260" y2="55" stroke="#A3E635" stroke-width="2" opacity="0.8"/><line x1="330" y1="10" x2="320" y2="40" stroke="#A3E635" stroke-width="2" opacity="0.8"/>'
    elif stage == 4:
        weather_svg = '<circle cx="80" cy="40" r="4" fill="white"/><circle cx="140" cy="25" r="5" fill="white"/><circle cx="250" cy="35" r="4" fill="white"/><circle cx="320" cy="50" r="6" fill="white"/><circle cx="100" cy="90" r="3" fill="white"/><circle cx="300" cy="85" r="4" fill="white"/>'

    svg = f"""
<div style="display:flex; justify-content:center; margin: 12px 0;">
<svg width="100%" style="max-width:460px; border-radius:16px; box-shadow: 0 8px 24px rgba(0,0,0,0.12); background: linear-gradient(180deg, {sky_top} 0%, {sky_bot} 72%, {ground} 72%, {ground} 100%);" viewBox="0 0 400 260">
{weather_svg}
<g transform="{transform}">
<rect x="120" y="130" width="160" height="90" fill="{wall_color}" stroke="{stroke_color}" stroke-width="3"/>
<rect x="142" y="150" width="36" height="32" rx="3" fill="#E0F2FE" stroke="#334155" stroke-width="2"/>
<line x1="160" y1="150" x2="160" y2="182" stroke="#334155" stroke-width="1.5"/>
<rect x="222" y="150" width="36" height="32" rx="3" fill="#E0F2FE" stroke="#334155" stroke-width="2"/>
<line x1="240" y1="150" x2="240" y2="182" stroke="#334155" stroke-width="1.5"/>
<rect x="184" y="175" width="32" height="45" rx="2" fill="#475569" stroke="#1E293B" stroke-width="2"/>
<circle cx="210" cy="198" r="2.5" fill="#FDE047"/>
{roof_svg}
{crack_svg}
</g>
<rect x="0" y="226" width="400" height="34" fill="rgba(15,23,42,0.75)"/>
<text x="200" y="248" font-size="13" fill="white" font-weight="600" text-anchor="middle">{material}  |  {roof}</text>
</svg>
</div>
"""
    return "\n".join(line.strip() for line in svg.splitlines() if line.strip())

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

if "stage" not in st.session
