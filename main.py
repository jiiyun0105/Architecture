import streamlit as st
import time

# 1. 페이지 기본 설정
st.set_page_config(page_title="무너지면 다시 짓는 건축가", page_icon="🏗️", layout="centered")

# 2. 커스텀 CSS
st.markdown("""
<style>
.info-card {
    background: linear-gradient(135deg, #f8fafc 0%, #eef2f6 100%);
    border-left: 5px solid #3b82f6;
    padding: 18px 22px;
    border-radius: 12px;
    margin-bottom: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.hint-card {
    background: linear-gradient(135deg, #fefce8 0%, #fef9c3 100%);
    border-left: 5px solid #eab308;
    padding: 12px 18px;
    border-radius: 10px;
    margin-bottom: 16px;
    color: #713f12;
    font-size: 0.95rem;
}
.result-card-success {
    background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
    border: 2px solid #10b981;
    padding: 24px;
    border-radius: 16px;
    text-align: center;
    margin-bottom: 20px;
}
.result-card-fail {
    background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
    border: 2px solid #ef4444;
    padding: 24px;
    border-radius: 16px;
    text-align: center;
    margin-bottom: 20px;
}
.swatch-box {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 12px;
    border-radius: 8px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    font-size: 0.85rem;
    margin-top: 6px;
}
.swatch-color {
    width: 16px;
    height: 16px;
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
    animation: fadeIn 0.2s ease-out;
}
.splash-success {
    background: rgba(16, 185, 129, 0.93);
    color: white;
}
.splash-fail {
    background: rgba(239, 68, 68, 0.95);
    color: white;
}
.splash-title {
    font-size: 4rem;
    font-weight: 900;
    margin-bottom: 10px;
    text-shadow: 0 4px 20px rgba(0,0,0,0.25);
}
.splash-sub {
    font-size: 1.4rem;
    font-weight: 600;
}
@keyframes fadeIn {
    from { opacity: 0; transform: scale(0.95); }
    to { opacity: 1; transform: scale(1); }
}
</style>
""", unsafe_allow_html=True)

# 3. 외장재 색상 및 질감 데이터
MATERIAL_STYLES = {
    "목재": {"color": "#C68B59", "stroke": "#7C4D2B", "desc": "따뜻한 내추럴 우드"},
    "벽돌": {"color": "#B85C43", "stroke": "#7A3422", "desc": "클래식 테라코타 브릭"},
    "노출 콘크리트": {"color": "#9CA3AF", "stroke": "#4B5563", "desc": "모던 그레이"},
    "코르텐강": {"color": "#9A4A2E", "stroke": "#5C2614", "desc": "붉은 녹(파티나) 강판"},
    "대리석": {"color": "#F3F4F6", "stroke": "#D1D5DB", "desc": "화이트 스톤"},
    "구리(동판)": {"color": "#4E9A81", "stroke": "#2C6350", "desc": "에메랄드빛 녹청"},
    "화강암": {"color": "#6B7280", "stroke": "#374151", "desc": "단단한 다크 스톤"},
    "알루미늄 패널": {"color": "#CBD5E1", "stroke": "#64748B", "desc": "메탈릭 실버"},
    "강화유리(로이유리)": {"color": "#7DD3FC", "stroke": "#0284C7", "desc": "투명 단열 글라스"},
    "복합 단열 패널(SIP)": {"color": "#E2E8F0", "stroke": "#475569", "desc": "초고단열 극지용 패널"},
}

# 4. 외장재별 SVG 무늬(패턴) 정의 생성 함수
def get_material_pattern(material):
    if material == "벽돌":
        return (
            '<pattern id="wallPat" width="24" height="16" patternUnits="userSpaceOnUse">'
            '<rect width="24" height="16" fill="#E5DCD3"/>'
            '<rect x="1" y="1" width="10" height="6" fill="#B85C43" rx="0.5"/>'
            '<rect x="13" y="1" width="10" height="6" fill="#A84F38" rx="0.5"/>'
            '<rect x="-5" y="9" width="10" height="6" fill="#A84F38" rx="0.5"/>'
            '<rect x="7" y="9" width="10" height="6" fill="#C4664D" rx="0.5"/>'
            '<rect x="19" y="9" width="10" height="6" fill="#B85C43" rx="0.5"/>'
            '</pattern>'
        )
    elif material == "목재":
        return (
            '<pattern id="wallPat" width="40" height="18" patternUnits="userSpaceOnUse">'
            '<rect width="40" height="18" fill="#C68B59"/>'
            '<line x1="0" y1="9" x2="40" y2="9" stroke="#8C5630" stroke-width="1.2"/>'
            '<line x1="0" y1="18" x2="40" y2="18" stroke="#8C5630" stroke-width="1.2"/>'
            '<path d="M0 4 Q 10 2, 20 5 T 40 4" stroke="#B07443" stroke-width="1" fill="none"/>'
            '<path d="M0 14 Q 12 16, 24 12 T 40 14" stroke="#A66B3A" stroke-width="1" fill="none"/>'
            '</pattern>'
        )
    elif material == "노출 콘크리트":
        return (
            '<pattern id="wallPat" width="40" height="30" patternUnits="userSpaceOnUse">'
            '<rect width="40" height="30" fill="#9CA3AF"/>'
            '<rect x="0" y="0" width="40" height="30" fill="none" stroke="#6B7280" stroke-width="1"/>'
            '<circle cx="7" cy="7" r="1.4" fill="#4B5563"/>'
            '<circle cx="33" cy="7" r="1.4" fill="#4B5563"/>'
            '<circle cx="7" cy="23" r="1.4" fill="#4B5563"/>'
            '<circle cx="33" cy="23" r="1.4" fill="#4B5563"/>'
            '</pattern>'
        )
    elif material == "대리석":
        return (
            '<pattern id="wallPat" width="48" height="48" patternUnits="userSpaceOnUse">'
            '<rect width="48" height="48" fill="#F8FAFC"/>'
            '<path d="M0 12 Q 16 4, 28 20 T 48 16" stroke="#CBD5E1" stroke-width="1.4" fill="none"/>'
            '<path d="M0 36 Q 20 26, 36 42 T 48 34" stroke="#E2E8F0" stroke-width="1.8" fill="none"/>'
            '<path d="M12 0 Q 18 18, 8 34 T 16 48" stroke="#94A3B8" stroke-width="0.9" fill="none" opacity="0.6"/>'
            '</pattern>'
        )
    elif material == "화강암":
        return (
            '<pattern id="wallPat" width="20" height="20" patternUnits="userSpaceOnUse">'
            '<rect width="20" height="20" fill="#6B7280"/>'
            '<circle cx="4" cy="4" r="1.2" fill="#374151"/>'
            '<circle cx="14" cy="5" r="1" fill="#D1D5DB"/>'
            '<circle cx="9" cy="11" r="1.5" fill="#4B5563"/>'
            '<circle cx="16" cy="15" r="1.2" fill="#1F2937"/>'
            '<circle cx="3" cy="16" r="1" fill="#E5E7EB"/>'
            '<circle cx="12" cy="17" r="0.8" fill="#9CA3AF"/>'
            '</pattern>'
        )
    elif material == "코르텐강":
        return (
            '<pattern id="wallPat" width="32" height="32" patternUnits="userSpaceOnUse">'
            '<rect width="32" height="32" fill="#9A4A2E"/>'
            '<rect x="0" y="0" width="32" height="32" fill="none" stroke="#5C2614" stroke-width="1"/>'
            '<path d="M4 0 L4 32 M16 0 L16 32 M28 0 L28 32" stroke="#7C361E" stroke-width="2" opacity="0.5"/>'
            '<circle cx="10" cy="12" r="5" fill="#B45309" opacity="0.35"/>'
            '<circle cx="24" cy="24" r="6" fill="#7C2D12" opacity="0.3"/>'
            '</pattern>'
        )
    elif material == "구리(동판)":
        return (
            '<pattern id="wallPat" width="24" height="36" patternUnits="userSpaceOnUse">'
            '<rect width="24" height="36" fill="#4E9A81"/>'
            '<line x1="12" y1="0" x2="12" y2="36" stroke="#2C6350" stroke-width="1.5"/>'
            '<line x1="24" y1="0" x2="24" y2="36" stroke="#2C6350" stroke-width="1.5"/>'
            '<rect x="0" y="0" width="12" height="36" fill="#6EE7B7" opacity="0.12"/>'
            '<line x1="0" y1="18" x2="24" y2="18" stroke="#367A63" stroke-width="0.8" opacity="0.6"/>'
            '</pattern>'
        )
    elif material == "알루미늄 패널":
        return (
            '<pattern id="wallPat" width="32" height="24" patternUnits="userSpaceOnUse">'
            '<rect width="32" height="24" fill="#CBD5E1"/>'
            '<rect x="0" y="0" width="32" height="24" fill="none" stroke="#64748B" stroke-width="1"/>'
            '<line x1="0" y1="0" x2="32" y2="24" stroke="#F8FAFC" stroke-width="4" opacity="0.25"/>'
            '<circle cx="4" cy="4" r="0.9" fill="#475569"/>'
            '<circle cx="28" cy="4" r="0.9" fill="#475569"/>'
            '<circle cx="4" cy="20" r="0.9" fill="#475569"/>'
            '<circle cx="28" cy="20" r="0.9" fill="#475569"/>'
            '</pattern>'
        )
    elif material == "강화유리(로이유리)":
        return (
            '<pattern id="wallPat" width="28" height="28" patternUnits="userSpaceOnUse">'
            '<rect width="28" height="28" fill="#7DD3FC"/>'
            '<line x1="0" y1="28" x2="28" y2="0" stroke="#E0F2FE" stroke-width="3" opacity="0.7"/>'
            '<line x1="14" y1="28" x2="28" y2="14" stroke="#BAE6FD" stroke-width="1.5" opacity="0.6"/>'
            '<rect x="0" y="0" width="28" height="28" fill="none" stroke="#0284C7" stroke-width="0.8"/>'
            '</pattern>'
        )
    else:  # 복합 단열 패널(SIP)
        return (
            '<pattern id="wallPat" width="30" height="20" patternUnits="userSpaceOnUse">'
            '<rect width="30" height="20" fill="#E2E8F0"/>'
            '<rect x="0" y="0" width="30" height="20" fill="none" stroke="#475569" stroke-width="1.2"/>'
            '<line x1="0" y1="10" x2="30" y2="10" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3,2"/>'
            '<circle cx="15" cy="5" r="1" fill="#64748B"/>'
            '<circle cx="15" cy="15" r="1" fill="#64748B"/>'
            '</pattern>'
        )

# 5. 스테이지 1~8 데이터 정의
TOTAL_STAGES = 8

STAGES = {
    1: {
        "name": "Stage 1. 교외의 평화로운 작은 집",
        "title_reward": "Lv.2 신인 건축가",
        "unlock_reward": ["코르텐강", "대리석"],
        "env": "맑은 날씨, 완만한 바람, 가벼운 소나기",
        "goal": "따뜻하고 튼튼한 첫 전원주택을 완성하세요!",
        "hint": "비가 스며들지 않게 '기본 방수 코팅'은 꼭 챙기세요.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)"],
            "coating": ["무코팅 (자연 그대로)", "기본 방수 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초"]
        }
    },
    2: {
        "name": "Stage 2. 바닷가 절벽 위 휴양지 카페",
        "title_reward": "Lv.3 해안 설계사",
        "unlock_reward": ["구리(동판)", "화강암"],
        "env": "강한 바닷바람, 염분(NaCl) 많음, 매우 높은 습기",
        "goal": "염분 부식과 습기 팽창을 견디는 해안 카페를 지으세요!",
        "hint": "'특수 발수·방청 코팅'이 필수이며, 코르텐강과 목재는 해안가에서 쉽게 부식/변형됩니다.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)"],
            "coating": ["무코팅 (자연 그대로)", "기본 방수 코팅", "특수 발수·방청 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초"]
        }
    },
    3: {
        "name": "Stage 3. 산성비가 잦은 도심 속 현대미술관",
        "title_reward": "Lv.4 도시 건축가",
        "unlock_reward": ["알루미늄 패널"],
        "env": "산성비(pH 4.2), 대기오염, 세련된 외관 필수",
        "goal": "산성비에 녹거나 얼룩지지 않는 미술관을 완성하세요!",
        "hint": "'내산성 보호 코팅'을 선택하고, 산성비와 반응하는 대리석과 코르텐강은 피하세요.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초"]
        }
    },
    4: {
        "name": "Stage 4. 폭설과 강풍의 산악 감성 숙소",
        "title_reward": "Lv.5 중견 건축가",
        "unlock_reward": ["강화유리(로이유리)"],
        "env": "엄청난 폭설, 영하~영상 일교차(동결융해), 강풍",
        "goal": "눈 무게로 무너지지 않고 외벽이 갈라지지 않는 숙소를 지으세요!",
        "hint": "평지붕과 무코팅, 기본 목조/조적 구조는 모두 위험합니다. 경사/돔 지붕과 코팅, 보강 기초를 쓰세요.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·강풍 보강 골조"]
        }
    },
    5: {
        "name": "Stage 5. 사막 한가운데의 오아시스 리조트",
        "title_reward": "Lv.6 기후 건축가",
        "unlock_reward": [],
        "env": "50°C 폭염, 강한 자외선(UV), 모래바람, 극심한 일교차",
        "goal": "열기를 차단하고 자외선에 변색되지 않는 사막 리조트를 지으세요!",
        "hint": "'UV 차단·열반사 코팅'이 필수! 열을 흡수하거나 갈라지는 코르텐강·구리·목재는 피하세요.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "UV 차단·열반사 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·강풍 보강 골조"]
        }
    },
    6: {
        "name": "Stage 6. 지진 다발지 도심의 복합문화센터",
        "title_reward": "Lv.7 구조 마스터",
        "unlock_reward": ["복합 단열 패널(SIP)"],
        "env": "규모 7.0 이상의 강진 위험, 연약 지반",
        "goal": "무거운 석재 붕괴를 막고 지진파를 흡수하는 안전한 건물을 지으세요!",
        "hint": "'내진·면진 보강 골조'를 쓰고, 무거운 벽돌·대리석·화강암 대신 가벼운 재료를 고르세요.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "기본 방수 코팅", "내진 탄성 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·면진 보강 골조"]
        }
    },
    7: {
        "name": "Stage 7. 집중호우와 침수가 잦은 강변 도서관",
        "title_reward": "Lv.8 스타 건축가",
        "unlock_reward": [],
        "env": "집중호우, 잦은 침수, 높은 습도, 강물 범람 위험",
        "goal": "물이 차올라도 썩거나 무너지지 않는 강변 도서관을 지으세요!",
        "hint": "'필로티(지면 이격) 구조'가 필수이며, 무코팅이나 목재는 물에 썩습니다.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
            "structure": ["철근 콘크리트 기초", "내진·면진 보강 골조", "필로티(지면 이격) 구조"]
        }
    },
    8: {
        "name": "Stage 8. [최종] 극지방 빙하 연구기지",
        "title_reward": "Lv.9 프리츠커상 수상자 (전설)",
        "unlock_reward": [],
        "env": "영하 50°C 혹한, 초속 40m 눈보라, 극심한 동결융해",
        "goal": "인류 최후의 극한 환경에서 살아남는 완벽한 연구기지를 완성하세요!",
        "hint": "'복합 단열 패널(SIP)' + '곡선 돔 지붕' + '극한 방수·방청·단열 코팅' + '내진·강풍 보강 골조' 조합!",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "UV 차단·열반사 코팅", "극한 방수·방청·단열 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·강풍 보강 골조"]
        }
    }
}

# 6. 동적 건축물 일러스트(SVG) 생성 함수 (무늬 패턴 적용)
def generate_building_svg(stage, material, roof, is_failed=False):
    mat = MATERIAL_STYLES.get(material, MATERIAL_STYLES["노출 콘크리트"])
    stroke_color = mat["stroke"]
    pattern_def = get_material_pattern(material)

    bg_themes = {
        1: ("#BAE6FD", "#E0F2FE", "#86EFAC"),
        2: ("#38BDF8", "#E0F2FE", "#0284C7"),
        3: ("#94A3B8", "#CBD5E1", "#64748B"),
        4: ("#CBD5E1", "#F1F5F9", "#FFFFFF"),
        5: ("#FBBF24", "#FEF3C7", "#D97706"),
        6: ("#9CA3AF", "#E5E7EB", "#4B5563"),
        7: ("#60A5FA", "#BFDBFE", "#1D4ED8"),
        8: ("#1E293B", "#475569", "#F8FAFC"),
    }
    sky_top, sky_bot, ground = bg_themes.get(stage, bg_themes[1])

    transform = "rotate(7, 200, 220)" if is_failed else ""
    crack_svg = ""
    if is_failed:
        crack_svg = """
<path d="M160 120 L180 155 L165 185 L190 220" stroke="#1F2937" stroke-width="3.5" fill="none"/>
<path d="M235 135 L220 170 L240 195" stroke="#1F2937" stroke-width="3" fill="none"/>
<text x="200" y="60" font-size="22" font-weight="bold" fill="#DC2626" text-anchor="middle">⚠️ 붕괴 / 손상 발생!</text>
"""

    if "박공" in roof:
        roof_svg = '<polygon points="105,130 200,65 295,130" fill="#334155" stroke="#1E293B" stroke-width="3"/>'
    elif "돔" in roof:
        roof_svg = '<path d="M 115 130 A 85 65 0 0 1 285 130 Z" fill="#475569" stroke="#1E293B" stroke-width="3"/>'
    else:
        roof_svg = '<rect x="110" y="116" width="180" height="16" rx="2" fill="#334155" stroke="#1E293B" stroke-width="2"/>'

    weather_svg = ""
    if stage == 3:
        weather_svg = '<line x1="80" y1="20" x2="70" y2="50" stroke="#A3E635" stroke-width="2"/><line x1="160" y1="15" x2="150" y2="45" stroke="#A3E635" stroke-width="2"/><line x1="270" y1="25" x2="260" y2="55" stroke="#A3E635" stroke-width="2"/>'
    elif stage in (4, 8):
        weather_svg = '<circle cx="80" cy="40" r="4" fill="white"/><circle cx="140" cy="25" r="5" fill="white"/><circle cx="250" cy="35" r="4" fill="white"/><circle cx="320" cy="50" r="6" fill="white"/>'
    elif stage == 5:
        weather_svg = '<circle cx="330" cy="45" r="24" fill="#FDE047" opacity="0.9"/>'
    elif stage == 7:
        weather_svg = '<line x1="60" y1="20" x2="50" y2="60" stroke="#DBEAFE" stroke-width="2"/><line x1="130" y1="10" x2="120" y2="50" stroke="#DBEAFE" stroke-width="2"/><line x1="290" y1="15" x2="280" y2="55" stroke="#DBEAFE" stroke-width="2"/>'

    svg = f"""
<div style="display:flex; justify-content:center; margin: 12px 0;">
<svg width="100%" style="max-width:460px; border-radius:16px; box-shadow: 0 8px 24px rgba(0,0,0,0.12); background: linear-gradient(180deg, {sky_top} 0%, {sky_bot} 72%, {ground} 72%, {ground} 100%);" viewBox="0 0 400 260">
<defs>{pattern_def}</defs>
{weather_svg}
<g transform="{transform}">
<rect x="120" y="130" width="160" height="90" fill="url(#wallPat)" stroke="{stroke_color}" stroke-width="3"/>
<rect x="142" y="150" width="36" height="32" rx="3" fill="#E0F2FE" stroke="#334155" stroke-width="2"/>
<line x1="160" y1="150" x2="160" y2="182" stroke="#334155" stroke-width="1.5"/>
<rect x="222" y="150" width="36" height="32" rx="3" fill="#E0F2FE" stroke="#334155" stroke-width="2"/>
<line x1="240" y1="150" x2="240" y2="182" stroke="#334155" stroke-width="1.5"/>
<rect x="184" y="175" width="32" height="45" rx="2" fill="#475569" stroke="#1E293B" stroke-width="2"/>
<circle cx="210" cy="198" r="2.5" fill="#FDE047"/>
{roof_svg}
{crack_svg}
</g>
<rect x="0" y="226" width="400" height="34" fill="rgba(15,23,42,0.78)"/>
<text x="200" y="248" font-size="13" fill="white" font-weight="600" text-anchor="middle">{material}  |  {roof}</text>
</svg>
</div>
"""
    return "\n".join(line.strip() for line in svg.splitlines() if line.strip())

# 7. 난이도 상향된 판정 로직 (Stage 1~8)
def evaluate_design(stage, material, roof, coating, structure):
    if stage == 1:
        if coating == "무코팅 (자연 그대로)":
            return False, "빗물에 젖은 첫 집", "아무리 평화로운 교외라도 무코팅이면 소나기와 습기에 외벽이 금방 얼룩지고 썩습니다.", 0
        return True, "아늑하고 튼튼한 첫 집 완성!", "기본 방수를 잘 챙겨 10년 뒤에도 쾌적한 집을 유지했습니다.", 100
    elif stage == 2:
        if coating != "특수 발수·방청 코팅":
            return False, "염분 부식으로 무너진 해안 카페", "바닷바람의 염분(NaCl)을 막으려면 반드시 '특수 발수·방청 코팅'이 필요합니다!", 0
        if material in ["코르텐강", "목재"]:
            return False, "해풍을 버티지 못한 외장재", f"{material}은(는) 강한 염분과 습기가 있는 절벽 해안가에서 변형·부식 위험이 너무 큽니다.", 0
        return True, "10년 뒤에도 핫플레이스 해안 카페!", "염분과 습기를 완벽하게 차단해 세련된 해안 카페를 완성했습니다.", 150
    elif stage == 3:
        if coating != "내산성 보호 코팅":
            return False, "산성비에 부식된 미술관", "산성비(pH 4.2) 환경에서는 반드시 '내산성 보호 코팅'으로 표면을 보호해야 합니다!", 0
        if material in ["대리석", "코르텐강"]:
            return False, "화학 반응으로 얼룩진 외벽", "대리석(탄산칼슘)과 코르텐강은 산성비와 반응해 외벽이 녹아내리거나 녹물이 번졌습니다!", 0
        return True, "도시의 랜드마크 현대미술관!", "대기오염과 산성비에도 끄떡없는 아름다운 파사드를 완성했습니다.", 200
    elif stage == 4:
        if roof == "평지붕 (미니멀)":
            return False, "폭설에 주저앉은 평지붕", "쌓인 눈의 무게를 버티지 못하고 평지붕이 그대로 붕괴했습니다!", 0
        if coating == "무코팅 (자연 그대로)":
            return False, "동결융해로 갈라진 외벽", "미세 틈의 수분이 얼고 녹기를 반복하며 외벽이 쩍쩍 갈라졌습니다!", 0
        if structure == "기본 목조/조적 구조":
            return False, "강풍에 흔들린 산악 숙소", "산악의 강풍과 적설 하중을 버티려면 기초를 더 튼튼하게 보강해야 합니다.", 0
        return True, "설산 위의 아늑한 감성 숙소!", "폭설은 지붕으로 흘려보내고, 동결융해와 강풍까지 완벽히 막아냈습니다.", 250
    elif stage == 5:
        if coating != "UV 차단·열반사 코팅":
            return False, "열기와 자외선에 무너진 리조트", "50°C 폭염과 자외선을 버티려면 'UV 차단·열반사 코팅'이 필수입니다!", 0
        if material in ["코르텐강", "구리(동판)", "목재"]:
            return False, "열 흡수 및 변형 사고", f"{material}은(는) 사막의 극심한 열기와 일교차에 과열되거나 갈라졌습니다.", 0
        return True, "시원하고 감각적인 오아시스 리조트!", "열반사 코팅과 적절한 외장재로 쾌적한 사막 리조트를 완성했습니다.", 250
    elif stage == 6:
        if structure != "내진·면진 보강 골조":
            return False, "강진에 붕괴된 문화센터", "규모 7.0 이상의 강진에서는 반드시 '내진·면진 보강 골조'가 필요합니다!", 0
        if material in ["벽돌", "대리석", "화강암"]:
            return False, "무거운 석재 외벽 탈락 사고", f"{material} 같은 무거운 조적/석재는 지진 시 깨져 떨어지며 큰 인명 피해를 냅니다.", 0
        return True, "강진에도 끄떡없는 안전 랜드마크!", "가벼운 외장재와 면진 골조로 지진 에너지를 완벽히 분산시켰습니다.", 300
    elif stage == 7:
        if structure != "필로티(지면 이격) 구조":
            return False, "침수로 마비된 강변 도서관", "범람 위험 지역에서는 건물을 띄우는 '필로티(지면 이격) 구조'가 필수입니다!", 0
        if coating == "무코팅 (자연 그대로)" or material == "목재":
            return False, "습기와 물에 썩어버린 건물", "높은 습도와 홍수 환경에서 목재나 무코팅 마감은 금방 썩어 무너집니다.", 0
        return True, "홍수를 이겨낸 강변 명소 도서관!", "필로티 구조와 방수 설계로 안전한 수변 건축을 완성했습니다.", 350
    elif stage == 8:
        if material != "복합 단열 패널(SIP)":
            return False, "혹한에 얼어붙은 연구기지", "영하 50°C 극지방에서는 초고단열 소재인 '복합 단열 패널(SIP)'만 생존할 수 있습니다!", 0
        if roof != "곡선 돔 지붕":
            return False, "초속 40m 눈보라에 날아간 지붕", "극지방 강풍과 눈보라를 공기역학적으로 흘려보내는 '곡선 돔 지붕'을 선택하세요!", 0
        if coating != "극한 방수·방청·단열 코팅" or structure != "내진·강풍 보강 골조":
            return False, "극한 환경 설계 미달", "코팅과 구조 보강 중 하나라도 부족하면 극지방 연구기지는 버틸 수 없습니다!", 0
        return True, "🏆 전설의 극지방 빙하 연구기지 완성!", "인류 최후의 극한 환경을 완벽한 건축 과학과 디자인으로 정복했습니다!", 500

# 8. 게임 상태 초기화
def init_game():
    st.session_state.stage = 1
    st.session_state.lives = 3
    st.session_state.hints_left = 3
    st.session_state.hints_used_stages = []
    st.session_state.score = 0
    st.session_state.title = "Lv.1 인턴 설계사"
    st.session_state.page = "play"
    st.session_state.last_result = None
    st.session_state.unlocked_materials = ["목재", "벽돌", "노출 콘크리트"]
    st.session_state.disaster_archive = []

if "stage" not in st.session_state or "page" not in st.session_state or "hints_left" not in st.session_state:
    init_game()

# 9. 상단 공통 HUD
st.title("🏗️ 무너지면 다시 짓는 건축가")
st.caption("환경과 화학 원리를 고려해 극한의 건축 미션 8단계를 정복하세요!")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("현재 등급", st.session_state.title.split(" ")[0])
col2.metric("스테이지", f"{st.session_state.stage} / {TOTAL_STAGES}")
col3.metric("누적 점수", f"{st.session_state.score}점")
col4.metric("남은 기회", "❤️" * st.session_state.lives + "🤍" * (3 - st.session_state.lives))
col5.metric("남은 힌트", f"💡 {st.session_state.hints_left} / 3")

st.divider()

# 10. 화면 분기
if st.session_state.page == "game_over":
    st.markdown("""
    <div class="result-card-fail">
        <h1>💥 GAME OVER</h1>
        <p style="font-size:1.1rem;">건축가 면허가 정지되었습니다. 다시 도전해 보세요!</p>
    </div>
    """, unsafe_allow_html=True)
    st.write(f"최종 점수: **{st.session_state.score}점** | 도달 스테이지: **Stage {st.session_state.stage}**")
    if st.button("🔄 처음부터 다시 도전하기", type="primary", use_container_width=True):
        init_game()
        st.rerun()

elif st.session_state.page == "cleared":
    st.balloons()
    st.markdown(f"""
    <div class="result-card-success">
        <h1>🏆 모든 스테이지 정복!</h1>
        <h3>최종 칭호: {st.session_state.title}</h3>
        <p style="font-size:1.2rem;">최종 점수: <b>{st.session_state.score}점</b></p>
    </div>
    """, unsafe_allow_html=True)
    if st.session_state.last_result:
        st.markdown(st.session_state.last_result["svg"], unsafe_allow_html=True)
    if st.button("🆕 새 게임 시작하기", type="primary", use_container_width=True):
        init_game()
        st.rerun()

elif st.session_state.page == "result":
    res = st.session_state.last_result
    if res["success"]:
        st.markdown(f"""
        <div class="result-card-success">
            <h2>✨ Stage {res['stage']} 클리어!</h2>
            <h3>{res['headline']}</h3>
            <p>{res['detail']}</p>
            <p style="font-weight:bold; color:#047857;">+{res['pts']}점 획득! | 승급: {res['new_title']}</p>
        </div>
        """, unsafe_allow_html=True)
        if res["unlocked"]:
            st.info(f"🔓 **새로 해금된 외장재:** {', '.join(res['unlocked'])}")
        st.markdown(res["svg"], unsafe_allow_html=True)
        if st.button(f"➡️ Stage {st.session_state.stage} (다음 스테이지)로 이동", type="primary", use_container_width=True):
            st.session_state.page = "play"
            st.rerun()
    else:
        st.markdown(f"""
        <div class="result-card-fail">
            <h2>💥 Stage {res['stage']} 붕괴 / 실패!</h2>
            <h3>{res['headline']}</h3>
            <p>{res['detail']}</p>
            <p style="font-weight:bold; color:#b91c1c;">남은 기회: {'❤️' * st.session_state.lives}{'🤍' * (3 - st.session_state.lives)}</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(res["svg"], unsafe_allow_html=True)
        if st.button(f"🔁 Stage {st.session_state.stage} 다시 설계하기", type="primary", use_container_width=True):
            st.session_state.page = "play"
            st.rerun()

else:
    cur_stage = st.session_state.stage
    stage_data = STAGES[cur_stage]
    st.subheader(stage_data["name"])
    st.markdown(
        f'<div class="info-card"><b>🌍 환경 조건:</b> {stage_data["env"]}<br>'
        f'<b>🎯 미션:</b> {stage_data["goal"]}</div>',
        unsafe_allow_html=True
    )

    # 💡 선택형 힌트 영역 (총 3회, 원하는 스테이지에서만 사용)
    if cur_stage in st.session_state.hints_used_stages:
        st.markdown(
            f'<div class="hint-card"><b>💡 힌트 열람 완료:</b> {stage_data["hint"]}</div>',
            unsafe_allow_html=True
        )
    else:
        if st.session_state.hints_left > 0:
            if st.button(f"💡 이 스테이지 힌트 사용하기 (남은 횟수: {st.session_state.hints_left}회)"):
                st.session_state.hints_left -= 1
                st.session_state.hints_used_stages.append(cur_stage)
                st.rerun()
        else:
            st.caption("💡 힌트 3회를 모두 사용했습니다. 스스로 설계해 보세요!")

    st.markdown("#### 🎨 4단계 건축 설계 조합")
    c1, c2 = st.columns(2)
    with c1:
        material = st.selectbox("1. 외장재 (해금된 재료)", st.session_state.unlocked_materials)
        m_info = MATERIAL_STYLES[material]
        st.markdown(
            f'<div class="swatch-box"><div class="swatch-color" style="background:{m_info["color"]};"></div>'
            f'<span><b>{m_info["color"]}</b> · {m_info["desc"]}</span></div>',
            unsafe_allow_html=True
        )
    with c2:
        roof = st.selectbox("2. 지붕 디자인", stage_data["options"]["roof"])

    c3, c4 = st.columns(2)
    with c3:
        coating = st.selectbox("3. 화학 코팅 / 마감", stage_data["options"]["coating"])
    with c4:
        structure = st.selectbox("4. 구조 보강", stage_data["options"]["structure"])

    st.markdown("##### 👀 실시간 설계 미리보기")
    st.markdown(generate_building_svg(cur_stage, material, roof, is_failed=False), unsafe_allow_html=True)

    st.write("")
    if st.button("🔨 설계 확정 및 건설 시뮬레이션 시작", type="primary", use_container_width=True):
        progress_bar = st.progress(0, text="기초 공사 중...")
        for percent, msg in [(35, "1년 경과: 건물이 세워졌습니다..."), (70, "5년 경과: 환경 시험 진행 중..."), (100, "10년 경과: 최종 안전 진단 완료!")]:
            time.sleep(0.25)
            progress_bar.progress(percent, text=msg)

        success, headline, detail, pts = evaluate_design(cur_stage, material, roof, coating, structure)

        splash = st.empty()
        if success:
            splash.markdown(
                f'<div class="splash-overlay splash-success">'
                f'<div class="splash-title">✨ SUCCESS! ✨</div>'
                f'<div class="splash-sub">{headline}</div></div>',
                unsafe_allow_html=True
            )
        else:
            splash.markdown(
                f'<div class="splash-overlay splash-fail">'
                f'<div class="splash-title">💥 FAIL! 붕괴! 💥</div>'
                f'<div class="splash-sub">{headline}</div></div>',
                unsafe_allow_html=True
            )
        time.sleep(1.4)
        splash.empty()

        result_svg = generate_building_svg(cur_stage, material, roof, is_failed=(not success))

        if success:
            st.session_state.score += pts
            st.session_state.title = stage_data["title_reward"]
            newly_unlocked = []
            for mat in stage_data["unlock_reward"]:
                if mat not in st.session_state.unlocked_materials:
                    st.session_state.unlocked_materials.append(mat)
                    newly_unlocked.append(mat)

            st.session_state.last_result = {
                "success": True, "stage": cur_stage, "headline": headline,
                "detail": detail, "pts": pts, "new_title": stage_data["title_reward"],
                "unlocked": newly_unlocked, "svg": result_svg
            }

            if cur_stage == TOTAL_STAGES:
                st.session_state.page = "cleared"
            else:
                st.session_state.stage += 1
                st.session_state.page = "result"
        else:
            st.session_state.lives -= 1
            if headline not in [x.split(":")[0] for x in st.session_state.disaster_archive]:
                st.session_state.disaster_archive.append(f"{headline}: {detail}")
            st.session_state.last_result = {
                "success": False, "stage": cur_stage, "headline": headline,
                "detail": detail, "svg": result_svg
            }
            if st.session_state.lives <= 0:
                st.session_state.page = "game_over"
            else:
                st.session_state.page = "result"

        st.rerun()

# 11. 사이드바: 건축가 수첩
with st.sidebar:
    st.header("🧰 건축가 수첩")
    st.write(f"**현재 칭호:** {st.session_state.title}")
    st.write(f"**남은 힌트:** 💡 {st.session_state.hints_left} / 3")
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
