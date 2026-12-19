import streamlit as st
import streamlit.components.v1 as components
import time
import json
import os

# 1. 페이지 기본 설정
st.set_page_config(page_title="무너지면 다시 짓는 건축가", page_icon="🏗️", layout="centered")

RANK_FILE = "ranking.json"

# 랭킹 불러오기 / 저장하기
def load_rankings():
    if os.path.exists(RANK_FILE):
        try:
            with open(RANK_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return [
        {"name": "김건축", "score": 1650, "title": "Lv.9 프리츠커상 수상자", "stage": 8},
        {"name": "박설계", "score": 950, "title": "Lv.6 기후 건축가", "stage": 5},
        {"name": "이초보", "score": 250, "title": "Lv.3 해안 설계사", "stage": 2},
    ]

def save_ranking(name, score, title, stage):
    rankings = load_rankings()
    rankings.append({
        "name": name,
        "score": score,
        "title": title.split(" ")[0] + " " + title.split(" ")[1] if " " in title else title,
        "stage": stage
    })
    rankings = sorted(rankings, key=lambda x: (-x["score"], -x["stage"]))[:15]
    try:
        with open(RANK_FILE, "w", encoding="utf-8") as f:
            json.dump(rankings, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    st.session_state.rankings_cache = rankings

# 지붕 테두리 색상을 지붕 색보다 자연스럽게 어둡게 계산하는 함수
def darken_hex(hex_color, factor=0.68):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return "#1E293B"
    r = max(0, int(int(hex_color[0:2], 16) * factor))
    g = max(0, int(int(hex_color[2:4], 16) * factor))
    b = max(0, int(int(hex_color[4:6], 16) * factor))
    return f"#{r:02x}{g:02x}{b:02x}"

# 포근하고 귀여운 오르골풍 BGM 재생/정지 (Web Audio API)
def render_bgm(enabled=True):
    if not enabled:
        js = """
        <script>
        if (window.top.__bgmTimer) {
            clearInterval(window.top.__bgmTimer);
            window.top.__bgmTimer = null;
        }
        </script>
        """
    else:
        js = """
        <script>
        try {
            if (!window.top.__bgmCtx) {
                window.top.__bgmCtx = new (window.top.AudioContext || window.top.webkitAudioContext)();
            }
            const ctx = window.top.__bgmCtx;
            if (ctx.state === 'suspended') { ctx.resume(); }

            if (!window.top.__bgmTimer) {
                // 포근하고 귀여운 오르골 멜로디 (C major 펜타토닉 느낌)
                const melody = [
                    523.25, 659.25, 783.99, 659.25,
                    587.33, 659.25, 523.25, 392.00,
                    440.00, 523.25, 659.25, 587.33,
                    523.25, 0,      392.00, 0
                ];
                let step = 0;
                const playNote = () => {
                    const freq = melody[step % melody.length];
                    step++;
                    if (freq <= 0) return;
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = 'sine';
                    osc.frequency.setValueAtTime(freq, ctx.currentTime);
                    gain.gain.setValueAtTime(0.001, ctx.currentTime);
                    gain.gain.linearRampToValueAtTime(0.045, ctx.currentTime + 0.03);
                    gain.gain.exponentialRampToValueAtTime(0.0008, ctx.currentTime + 0.65);
                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start();
                    osc.stop(ctx.currentTime + 0.7);
                };
                playNote();
                window.top.__bgmTimer = setInterval(playNote, 480);
            }
        } catch(e) {}
        </script>
        """
    components.html(js, height=0, width=0)

# 성공 / 실패 효과음 재생 함수 (건물 붕괴·파편 소리 강화!)
def play_sfx(is_success=True):
    if is_success:
        js = """
        <script>
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const notes = [523.25, 659.25, 783.99, 1046.50]; // 도-미-솔-도
            notes.forEach((freq, i) => {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(freq, ctx.currentTime + i * 0.11);
                gain.gain.setValueAtTime(0.18, ctx.currentTime + i * 0.11);
                gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + i * 0.11 + 0.35);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(ctx.currentTime + i * 0.11);
                osc.stop(ctx.currentTime + i * 0.11 + 0.35);
            });
        } catch(e) {}
        </script>
        """
    else:
        js = """
        <script>
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const now = ctx.currentTime;

            // 1. 묵직한 저음 붕괴 럼블
            const subOsc = ctx.createOscillator();
            const subGain = ctx.createGain();
            subOsc.type = 'triangle';
            subOsc.frequency.setValueAtTime(110, now);
            subOsc.frequency.exponentialRampToValueAtTime(28, now + 0.9);
            subGain.gain.setValueAtTime(0.45, now);
            subGain.gain.exponentialRampToValueAtTime(0.001, now + 0.95);
            subOsc.connect(subGain);
            subGain.connect(ctx.destination);
            subOsc.start(now);
            subOsc.stop(now + 0.95);

            // 2. 콘크리트·벽돌이 와르르 부서지는 노이즈 버퍼
            const bufferSize = ctx.sampleRate * 1.1;
            const noiseBuffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
            const output = noiseBuffer.getChannelData(0);
            for (let i = 0; i < bufferSize; i++) {
                output[i] = Math.random() * 2 - 1;
            }

            const crash = ctx.createBufferSource();
            crash.buffer = noiseBuffer;
            const filter = ctx.createBiquadFilter();
            filter.type = 'lowpass';
            filter.frequency.setValueAtTime(1400, now);
            filter.frequency.exponentialRampToValueAtTime(180, now + 1.0);
            const crashGain = ctx.createGain();
            crashGain.gain.setValueAtTime(0.38, now);
            crashGain.gain.exponentialRampToValueAtTime(0.001, now + 1.05);
            crash.connect(filter);
            filter.connect(crashGain);
            crashGain.connect(ctx.destination);
            crash.start(now);
            crash.stop(now + 1.05);

            // 3. 파편(돌조각/유리)이 불규칙하게 튀는 소리
            const debrisTimes = [0.08, 0.19, 0.31, 0.44, 0.58, 0.72];
            debrisTimes.forEach((t, idx) => {
                const dSrc = ctx.createBufferSource();
                dSrc.buffer = noiseBuffer;
                const dFilter = ctx.createBiquadFilter();
                dFilter.type = 'bandpass';
                dFilter.frequency.setValueAtTime(1800 + Math.random() * 2200, now + t);
                dFilter.Q.setValueAtTime(2.5, now + t);
                const dGain = ctx.createGain();
                dGain.gain.setValueAtTime(0.22 - idx * 0.025, now + t);
                dGain.gain.exponentialRampToValueAtTime(0.001, now + t + 0.12);
                dSrc.connect(dFilter);
                dFilter.connect(dGain);
                dGain.connect(ctx.destination);
                dSrc.start(now + t);
                dSrc.stop(now + t + 0.14);
            });
        } catch(e) {}
        </script>
        """
    components.html(js, height=0, width=0)

# 2. 커스텀 CSS (실사풍 SVG 건축가 책상 소품 + 동물 애니메이션)
st.markdown("""
<style>
.stApp {
    background-color: #ebe0cf;
    background-image:
        radial-gradient(circle at 88% 84%, transparent 52px, rgba(110, 72, 38, 0.10) 53px, rgba(110, 72, 38, 0.10) 59px, transparent 60px),
        linear-gradient(rgba(128, 102, 72, 0.14) 1px, transparent 1px),
        linear-gradient(90deg, rgba(128, 102, 72, 0.14) 1px, transparent 1px),
        linear-gradient(rgba(128, 102, 72, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(128, 102, 72, 0.05) 1px, transparent 1px);
    background-size: 100% 100%, 60px 60px, 60px 60px, 12px 12px, 12px 12px;
}

.block-container {
    position: relative;
    z-index: 2;
    background: rgba(255, 253, 249, 0.97);
    border: 1.5px solid #d5c7b2;
    border-radius: 14px;
    padding: 2rem 2.2rem !important;
    margin-top: 1.8rem;
    margin-bottom: 2.5rem;
    box-shadow: 0 18px 42px rgba(72, 54, 34, 0.18);
    max-width: 760px;
}

.desk-svg {
    position: fixed;
    pointer-events: none;
    z-index: 1;
    filter: drop-shadow(5px 9px 7px rgba(55, 38, 22, 0.28));
    user-select: none;
}

.svg-hammer    { top: 7%;  left: 248px; width: 130px; transform: rotate(-34deg); }
.svg-blueprint { top: 38%; left: 235px; width: 120px; transform: rotate(19deg); }
.svg-wrench    { bottom: 13%; left: 272px; width: 105px; transform: rotate(-62deg); }

.svg-ruler     { top: 6%;  right: 34px; width: 138px; transform: rotate(21deg); }
.svg-pencil    { top: 27%; right: 64px; width: 118px; transform: rotate(-42deg); }
.svg-coffee    { bottom: 6%; right: 26px; width: 110px; transform: rotate(-8deg); }

.desk-note {
    position: fixed;
    pointer-events: none;
    z-index: 1;
    background: linear-gradient(180deg, #fef08a 0%, #fde047 100%);
    color: #713f12;
    font-size: 0.76rem;
    font-weight: 700;
    padding: 12px 14px;
    border-radius: 2px;
    box-shadow: 4px 6px 12px rgba(60, 40, 20, 0.18);
    transform: rotate(-11deg);
    line-height: 1.45;
    top: 51%;
    right: 24px;
    width: 116px;
}
.desk-note::before {
    content: "";
    position: absolute;
    top: -8px; left: 32px; width: 46px; height: 15px;
    background: rgba(255, 255, 255, 0.55);
    border: 1px solid rgba(200, 180, 150, 0.35);
    transform: rotate(4deg);
}

@media (max-width: 1220px) {
    .desk-svg, .desk-note { opacity: 0.32; }
}

section[data-testid="stSidebar"] {
    background-color: #e7ddd0;
    border-right: 1.5px solid #d4c5ad;
    z-index: 4;
}

.hud-bar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 8px;
    background: #1e293b;
    color: #f8fafc;
    padding: 12px 16px;
    border-radius: 12px;
    margin-bottom: 14px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.15);
}
.hud-item { display: flex; flex-direction: column; align-items: center; min-width: 78px; flex: 1; }
.hud-label { font-size: 0.72rem; color: #94a3b8; margin-bottom: 2px; }
.hud-value { font-size: 1.02rem; font-weight: 800; white-space: nowrap; }

.info-card {
    background: linear-gradient(135deg, #f8fafc 0%, #eef2f6 100%);
    border-left: 5px solid #2563eb;
    padding: 16px 20px;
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
    font-size: 0.94rem;
}
.result-card-success {
    background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
    border: 2px solid #10b981;
    padding: 22px;
    border-radius: 16px;
    text-align: center;
    margin-bottom: 18px;
}
.result-card-fail {
    background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
    border: 2px solid #ef4444;
    padding: 22px;
    border-radius: 16px;
    text-align: center;
    margin-bottom: 18px;
}
.swatch-box {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 10px;
    border-radius: 8px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    font-size: 0.82rem;
    margin-top: 4px;
}
.swatch-color { width: 15px; height: 15px; border-radius: 4px; border: 1px solid rgba(0,0,0,0.15); }

.rank-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    margin-bottom: 6px;
    border-radius: 8px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    font-size: 0.92rem;
}
.rank-top {
    background: linear-gradient(90deg, #fef9c3 0%, #fefce8 100%);
    border-color: #facc15;
    font-weight: 700;
}

.splash-overlay {
    position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
    display: flex; flex-direction: column; justify-content: center; align-items: center;
    z-index: 9999; backdrop-filter: blur(6px); animation: fadeIn 0.2s ease-out;
}
.splash-success { background: rgba(16, 185, 129, 0.93); color: white; }
.splash-fail { background: rgba(239, 68, 68, 0.95); color: white; }
.splash-title { font-size: 3.8rem; font-weight: 900; margin-bottom: 10px; text-shadow: 0 4px 20px rgba(0,0,0,0.25); }
.splash-sub { font-size: 1.35rem; font-weight: 600; }

/* 붕괴 애니메이션 */
@keyframes quakeShake {
    0%, 100% { transform: translate(0, 0) rotate(0deg); }
    15% { transform: translate(-6px, 2px) rotate(-1.5deg); }
    30% { transform: translate(6px, -2px) rotate(1.5deg); }
    45% { transform: translate(-5px, 3px) rotate(-2deg); }
    60% { transform: translate(5px, 0px) rotate(2deg); }
    75% { transform: translate(-3px, 2px) rotate(-1deg); }
}
@keyframes roofFly {
    0% { transform: translate(0, 0) rotate(0deg); opacity: 1; }
    100% { transform: translate(115px, -52px) rotate(38deg); opacity: 0.9; }
}
@keyframes snowCrush {
    0% { transform: translateY(-28px) scaleY(0.8); opacity: 0.5; }
    100% { transform: translateY(0) scaleY(1); opacity: 1; }
}
@keyframes floodWave {
    0%, 100% { transform: translateX(0); }
    50% { transform: translateX(-18px); }
}
@keyframes bubbleRise {
    0% { transform: translateY(0); opacity: 0.85; }
    100% { transform: translateY(-24px); opacity: 0; }
}
@keyframes heatPulse {
    0%, 100% { opacity: 0.14; }
    50% { opacity: 0.32; }
}
/* 귀여운 동물 움직임 애니메이션 */
@keyframes animalHop {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-6px); }
}
@keyframes animalWalk {
    0%, 100% { transform: translateX(0); }
    50% { transform: translateX(14px); }
}
@keyframes animalFlutter {
    0% { transform: translate(0, 0); }
    25% { transform: translate(8px, -10px); }
    50% { transform: translate(18px, -2px); }
    75% { transform: translate(10px, 6px); }
    100% { transform: translate(0, 0); }
}
@keyframes fadeIn { from { opacity: 0; transform: scale(0.95); } to { opacity: 1; transform: scale(1); } }
</style>

<!-- 1. 왼쪽: 실사풍 나무 망치 SVG -->
<svg class="desk-svg svg-hammer" viewBox="0 0 120 120">
  <defs>
    <linearGradient id="woodG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#8D5524"/><stop offset="45%" stop-color="#C68642"/><stop offset="100%" stop-color="#704214"/>
    </linearGradient>
    <linearGradient id="steelG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#E2E8F0"/><stop offset="50%" stop-color="#64748B"/><stop offset="100%" stop-color="#334155"/>
    </linearGradient>
  </defs>
  <rect x="52" y="34" width="14" height="78" rx="6" fill="url(#woodG)"/>
  <path d="M22,22 L76,22 C86,22 92,28 96,42 L84,42 C82,36 78,34 72,34 L22,34 Z" fill="url(#steelG)"/>
  <rect x="16" y="19" width="10" height="18" rx="2" fill="#475569"/>
</svg>

<!-- 2. 왼쪽: 말린 청사진(도면) SVG -->
<svg class="desk-svg svg-blueprint" viewBox="0 0 120 90">
  <rect x="10" y="24" width="96" height="44" rx="4" fill="#1D4ED8"/>
  <rect x="10" y="24" width="96" height="14" rx="2" fill="#3B82F6"/>
  <ellipse cx="106" cy="46" rx="8" ry="22" fill="#EFF6FF" stroke="#1E3A8A" stroke-width="2"/>
  <ellipse cx="106" cy="46" rx="4" ry="11" fill="#1E40AF"/>
  <rect x="54" y="22" width="6" height="48" fill="#DC2626"/>
</svg>

<!-- 3. 왼쪽: 실사풍 스패너(렌치) SVG -->
<svg class="desk-svg svg-wrench" viewBox="0 0 120 60">
  <defs>
    <linearGradient id="metalW" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F1F5F9"/><stop offset="50%" stop-color="#94A3B8"/><stop offset="100%" stop-color="#475569"/>
    </linearGradient>
  </defs>
  <path d="M28,22 L88,22 L88,38 L28,38 Z" fill="url(#metalW)"/>
  <circle cx="24" cy="30" r="16" fill="url(#metalW)"/>
  <polygon points="8,24 24,24 24,36 8,36" fill="#ebe0cf"/>
  <circle cx="96" cy="30" r="14" fill="url(#metalW)"/>
  <circle cx="96" cy="30" r="6" fill="#ebe0cf"/>
</svg>

<!-- 4. 오른쪽: 반투명 아크릴 삼각자 SVG -->
<svg class="desk-svg svg-ruler" viewBox="0 0 120 120">
  <polygon points="10,110 110,110 10,10" fill="rgba(255, 255, 255, 0.58)" stroke="#94A3B8" stroke-width="2"/>
  <polygon points="28,92 68,92 28,52" fill="#ebe0cf" stroke="#CBD5E1" stroke-width="1.5"/>
  <g stroke="#475569" stroke-width="1.2">
    <line x1="20" y1="110" x2="20" y2="103"/><line x1="30" y1="110" x2="30" y2="105"/>
    <line x1="40" y1="110" x2="40" y2="103"/><line x1="50" y1="110" x2="50" y2="105"/>
    <line x1="60" y1="110" x2="60" y2="103"/><line x1="70" y1="110" x2="70" y2="105"/>
    <line x1="80" y1="110" x2="80" y2="103"/><line x1="90" y1="110" x2="90" y2="105"/>
  </g>
</svg>

<!-- 5. 오른쪽: 실사풍 노란 육각 연필 SVG -->
<svg class="desk-svg svg-pencil" viewBox="0 0 120 30">
  <rect x="20" y="9" width="76" height="12" fill="#F59E0B"/>
  <rect x="20" y="9" width="76" height="4" fill="#FCD34D"/>
  <rect x="20" y="17" width="76" height="4" fill="#D97706"/>
  <polygon points="96,9 114,15 96,21" fill="#FDE68A"/>
  <polygon points="108,13 114,15 108,17" fill="#1F2937"/>
  <rect x="13" y="9" width="7" height="12" fill="#CBD5E1"/>
  <rect x="4" y="9" width="9" height="12" rx="2" fill="#F472B6"/>
</svg>

<!-- 6. 오른쪽: 위에서 본 따뜻한 커피 머그잔 SVG -->
<svg class="desk-svg svg-coffee" viewBox="0 0 110 110">
  <rect x="76" y="45" width="22" height="16" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="3"/>
  <circle cx="50" cy="53" r="34" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="3"/>
  <circle cx="50" cy="53" r="27" fill="#5C3A21"/>
  <path d="M36,42 Q46,32 58,36" stroke="#8B5A2B" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.6"/>
  <circle cx="42" cy="48" r="2.5" fill="#A07246" opacity="0.5"/>
</svg>

<div class="desk-note">CHECK LIST<br>• 코팅 확인!<br>• 지붕 색상<br>• 창호 단열</div>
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

# 4. 외장재별 SVG 무늬(패턴) 정의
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
            '<circle cx="7" cy="7" r="1.4" fill="#4B5563"/><circle cx="33" cy="7" r="1.4" fill="#4B5563"/>'
            '<circle cx="7" cy="23" r="1.4" fill="#4B5563"/><circle cx="33" cy="23" r="1.4" fill="#4B5563"/>'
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
            '<circle cx="4" cy="4" r="1.2" fill="#374151"/><circle cx="14" cy="5" r="1" fill="#D1D5DB"/>'
            '<circle cx="9" cy="11" r="1.5" fill="#4B5563"/><circle cx="16" cy="15" r="1.2" fill="#1F2937"/>'
            '<circle cx="3" cy="16" r="1" fill="#E5E7EB"/><circle cx="12" cy="17" r="0.8" fill="#9CA3AF"/>'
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
            '<circle cx="4" cy="4" r="0.9" fill="#475569"/><circle cx="28" cy="4" r="0.9" fill="#475569"/>'
            '<circle cx="4" cy="20" r="0.9" fill="#475569"/><circle cx="28" cy="20" r="0.9" fill="#475569"/>'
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
    else:
        return (
            '<pattern id="wallPat" width="30" height="20" patternUnits="userSpaceOnUse">'
            '<rect width="30" height="20" fill="#E2E8F0"/>'
            '<rect x="0" y="0" width="30" height="20" fill="none" stroke="#475569" stroke-width="1.2"/>'
            '<line x1="0" y1="10" x2="30" y2="10" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3,2"/>'
            '<circle cx="15" cy="5" r="1" fill="#64748B"/><circle cx="15" cy="15" r="1" fill="#64748B"/>'
            '</pattern>'
        )

# 5. 스테이지 1~8 데이터
TOTAL_STAGES = 8
FAIL_PENALTY = 50  # 실패 시 감점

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
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초"],
            "window": None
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
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초"],
            "window": None
        }
    },
    3: {
        "name": "Stage 3. 산성비가 잦은 도심 속 현대미술관",
        "title_reward": "Lv.4 도시 건축가",
        "unlock_reward": ["알루미늄 패널"],
        "env": "산성비(pH 4.2), 대기오염, 세련된 외관 & 채광 필수",
        "goal": "산성비에 녹거나 얼룩지지 않는 미술관을 완성하세요!",
        "hint": "'내산성 보호 코팅' + 대리석/코르텐강 제외 + 창문은 '강화유리' 또는 '이중 복층유리'를 쓰세요!",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초"],
            "window": ["일반 단판유리", "강화유리", "이중 복층유리(페어글라스)"]
        }
    },
    4: {
        "name": "Stage 4. 폭설과 강풍의 산악 감성 숙소",
        "title_reward": "Lv.5 중견 건축가",
        "unlock_reward": ["강화유리(로이유리)"],
        "env": "엄청난 폭설, 영하~영상 일교차(동결융해), 강풍",
        "goal": "눈 무게로 무너지지 않고 단열까지 잡은 숙소를 지으세요!",
        "hint": "경사/돔 지붕 + 코팅 + 보강 기초 + 단열을 위한 '이중 복층유리' 또는 '로이(Low-E) 단열유리'!",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·강풍 보강 골조"],
            "window": ["일반 단판유리", "강화유리", "이중 복층유리(페어글라스)", "로이(Low-E) 단열유리"]
        }
    },
    5: {
        "name": "Stage 5. 사막 한가운데의 오아시스 리조트",
        "title_reward": "Lv.6 기후 건축가",
        "unlock_reward": [],
        "env": "50°C 폭염, 강한 자외선(UV), 모래바람, 극심한 일교차",
        "goal": "열기와 자외선을 완벽 차단하는 사막 리조트를 지으세요!",
        "hint": "'UV 차단·열반사 코팅' + '로이(Low-E) 단열유리' 필수! 코르텐강·구리·목재는 피하세요.",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "UV 차단·열반사 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·강풍 보강 골조"],
            "window": ["일반 단판유리", "강화유리", "이중 복층유리(페어글라스)", "로이(Low-E) 단열유리"]
        }
    },
    6: {
        "name": "Stage 6. 지진 다발지 도심의 복합문화센터",
        "title_reward": "Lv.7 구조 마스터",
        "unlock_reward": ["복합 단열 패널(SIP)"],
        "env": "규모 7.0 이상의 강진 위험, 연약 지반",
        "goal": "무거운 석재·유리 파편 붕괴를 막는 안전한 건물을 지으세요!",
        "hint": "'내진·면진 보강 골조' + 가벼운 외장재(벽돌·대리석·화강암 제외) + 깨져도 안전한 '강화유리' 또는 '접합 안전유리'!",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "기본 방수 코팅", "내진 탄성 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·면진 보강 골조"],
            "window": ["일반 단판유리", "강화유리", "접합 안전유리(비산방지)"]
        }
    },
    7: {
        "name": "Stage 7. 집중호우와 침수가 잦은 강변 도서관",
        "title_reward": "Lv.8 스타 건축가",
        "unlock_reward": [],
        "env": "집중호우, 잦은 침수, 높은 습도, 강물 범람 위험",
        "goal": "물이 차올라도 썩거나 유리가 깨지지 않는 강변 도서관을 지으세요!",
        "hint": "'필로티(지면 이격) 구조' + 방수 코팅 + 목재 제외 + 수압을 견디는 '접합 안전유리(비산방지)'!",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "특수 발수·방청 코팅", "내산성 보호 코팅"],
            "structure": ["철근 콘크리트 기초", "내진·면진 보강 골조", "필로티(지면 이격) 구조"],
            "window": ["일반 단판유리", "이중 복층유리(페어글라스)", "접합 안전유리(비산방지)"]
        }
    },
    8: {
        "name": "Stage 8. [최종] 극지방 빙하 연구기지",
        "title_reward": "Lv.9 프리츠커상 수상자 (전설)",
        "unlock_reward": [],
        "env": "영하 50°C 혹한, 초속 40m 눈보라, 극심한 동결융해",
        "goal": "인류 최후의 극한 환경에서 살아남는 완벽한 연구기지를 완성하세요!",
        "hint": "'복합 단열 패널(SIP)' + '곡선 돔 지붕' + '극한 방수·방청·단열 코팅' + '내진·강풍 보강 골조' + '방탄·삼중 극지유리'!",
        "options": {
            "roof": ["박공지붕 (경사형)", "평지붕 (미니멀)", "곡선 돔 지붕"],
            "coating": ["무코팅 (자연 그대로)", "UV 차단·열반사 코팅", "극한 방수·방청·단열 코팅"],
            "structure": ["기본 목조/조적 구조", "철근 콘크리트 기초", "내진·강풍 보강 골조"],
            "window": ["일반 단판유리", "이중 복층유리(페어글라스)", "로이(Low-E) 단열유리", "방탄·삼중 극지유리"]
        }
    }
}

# 6. 동적 건축물 일러스트(SVG) 생성 함수 (움직이는 귀여운 동물들!)
def generate_building_svg(stage, material, roof, coating, roof_color="#334155", window=None, is_failed=False, fail_type=None):
    mat = MATERIAL_STYLES.get(material, MATERIAL_STYLES["노출 콘크리트"])
    stroke_color = mat["stroke"]
    roof_border = darken_hex(roof_color, 0.65)
    pattern_def = get_material_pattern(material)

    is_coated = (coating != "무코팅 (자연 그대로)")
    gloss_svg = ""
    if is_coated and not is_failed:
        gloss_svg = (
            '<polygon points="122,132 185,132 145,218 122,218" fill="white" opacity="0.22"/>'
            '<polygon points="195,132 215,132 175,218 155,218" fill="white" opacity="0.16"/>'
            '<text x="272" y="143" font-size="11" fill="#FDE047" text-anchor="end">✨</text>'
        )

    win_color = "#E0F2FE"
    if window:
        if "로이" in window: win_color = "#99F6E4"
        elif "접합" in window or "방탄" in window: win_color = "#93C5FD"
        elif "강화" in window: win_color = "#BAE6FD"

    # 스테이지별 배경 + 살아 움직이는 동물 친구들
    if stage == 1:
        bg_sky = ("#7DD3FC", "#E0F2FE")
        bg_art = (
            '<circle cx="330" cy="48" r="22" fill="#FDE047"/>'
            '<ellipse cx="90" cy="52" rx="34" ry="13" fill="white" opacity="0.88"/>'
            '<ellipse cx="120" cy="205" rx="140" ry="38" fill="#86EFAC"/>'
            '<ellipse cx="300" cy="210" rx="140" ry="34" fill="#4ADE80"/>'
            '<rect x="52" y="170" width="8" height="32" fill="#78350F"/><circle cx="56" cy="158" r="18" fill="#16A34A"/>'
            '<text x="315" y="216" font-size="22" style="animation: animalHop 1.4s ease-in-out infinite;">🐕</text>'
            '<text x="88" y="145" font-size="15" style="animation: animalFlutter 3.2s ease-in-out infinite;">🦋</text>'
        )
    elif stage == 2:
        bg_sky = ("#0EA5E9", "#BAE6FD")
        bg_art = (
            '<circle cx="70" cy="46" r="20" fill="#FEF08A"/>'
            '<path d="M220 45 Q228 38 236 45 Q244 38 252 45" stroke="white" stroke-width="2" fill="none"/>'
            '<rect x="0" y="182" width="400" height="48" fill="#0284C7"/>'
            '<path d="M0 198 Q25 191 50 198 T100 198 T150 198 T200 198 T250 198 T300 198 T350 198 T400 198" stroke="#E0F2FE" stroke-width="2" fill="none" opacity="0.7"/>'
            '<rect x="65" y="185" width="270" height="45" fill="#D6D3D1"/>'
            '<text x="78" y="218" font-size="18" style="animation: animalWalk 2.6s ease-in-out infinite;">🦀</text>'
            '<text x="312" y="76" font-size="18" style="animation: animalFlutter 3.6s ease-in-out infinite;">🕊️</text>'
        )
    elif stage == 3:
        bg_sky = ("#64748B", "#CBD5E1")
        bg_art = (
            '<rect x="18" y="95" width="42" height="100" fill="#475569" opacity="0.65"/>'
            '<rect x="305" y="85" width="48" height="110" fill="#475569" opacity="0.65"/>'
            '<rect x="0" y="188" width="400" height="42" fill="#334155"/>'
            '<line x1="80" y1="20" x2="70" y2="55" stroke="#BEF264" stroke-width="2"/>'
            '<line x1="160" y1="15" x2="150" y2="50" stroke="#BEF264" stroke-width="2"/>'
            '<line x1="270" y1="25" x2="260" y2="60" stroke="#BEF264" stroke-width="2"/>'
            '<text x="305" y="218" font-size="20" style="animation: animalWalk 3.2s ease-in-out infinite;">🐈</text>'
            '<text x="72" y="216" font-size="16" style="animation: animalHop 1.8s ease-in-out infinite;">🐦</text>'
        )
    elif stage == 4:
        bg_sky = ("#94A3B8", "#E2E8F0")
        bg_art = (
            '<polygon points="0,195 85,78 175,195" fill="#64748B"/><polygon points="64,108 85,78 106,108" fill="white"/>'
            '<polygon points="225,195 320,68 400,195" fill="#475569"/><polygon points="295,102 320,68 345,102" fill="white"/>'
            '<rect x="0" y="188" width="400" height="42" fill="#F8FAFC"/>'
            '<circle cx="70" cy="40" r="4" fill="white"/><circle cx="240" cy="36" r="4.5" fill="white"/>'
            '<text x="58" y="216" font-size="22" style="animation: animalWalk 3.8s ease-in-out infinite;">🦌</text>'
            '<text x="315" y="217" font-size="20" style="animation: animalHop 1.6s ease-in-out infinite;">🦊</text>'
        )
    elif stage == 5:
        bg_sky = ("#F59E0B", "#FEF3C7")
        bg_art = (
            '<circle cx="325" cy="50" r="26" fill="#FEF08A" opacity="0.95"/>'
            '<path d="M0 190 Q100 155 210 185 T400 175 L400 230 L0 230 Z" fill="#FCD34D"/>'
            '<rect x="52" y="156" width="8" height="36" rx="4" fill="#15803D"/>'
            '<path d="M52 170 Q42 170 42 160" stroke="#15803D" stroke-width="5" fill="none" stroke-linecap="round"/>'
            '<text x="302" y="216" font-size="24" style="animation: animalWalk 4.5s ease-in-out infinite;">🐪</text>'
            '<text x="82" y="218" font-size="16" style="animation: animalWalk 2.2s ease-in-out infinite;">🦎</text>'
        )
    elif stage == 6:
        bg_sky = ("#6B7280", "#D1D5DB")
        bg_art = (
            '<rect x="25" y="100" width="40" height="90" fill="#4B5563" opacity="0.5"/>'
            '<rect x="330" y="90" width="46" height="100" fill="#4B5563" opacity="0.5"/>'
            '<rect x="0" y="188" width="400" height="42" fill="#374151"/>'
            '<path d="M40 208 L68 198 L95 212 L118 202" stroke="#111827" stroke-width="2.5" fill="none"/>'
            '<text x="310" y="216" font-size="20" style="animation: animalHop 1.7s ease-in-out infinite;">🐈‍⬛</text>'
        )
    elif stage == 7:
        bg_sky = ("#3B82F6", "#BFDBFE")
        bg_art = (
            '<ellipse cx="100" cy="44" rx="42" ry="15" fill="#64748B" opacity="0.8"/>'
            '<rect x="0" y="182" width="400" height="48" fill="#1D4ED8"/>'
            '<path d="M0 198 Q25 190 50 198 T100 198 T150 198 T200 198 T250 198 T300 198 T350 198 T400 198" stroke="#93C5FD" stroke-width="2" fill="none"/>'
            '<text x="58" y="212" font-size="20" style="animation: animalWalk 3.2s ease-in-out infinite;">🦆</text>'
            '<text x="312" y="212" font-size="16" style="animation: animalWalk 2.7s ease-in-out infinite;">🦆</text>'
        )
    else:
        bg_sky = ("#0F172A", "#334155")
        bg_art = (
            '<path d="M0 78 Q100 22 200 68 T400 42" stroke="#34D399" stroke-width="14" fill="none" opacity="0.28"/>'
            '<polygon points="0,192 55,112 118,192" fill="#E0F2FE" opacity="0.85"/>'
            '<polygon points="292,192 345,98 400,192" fill="#BAE6FD" opacity="0.85"/>'
            '<rect x="0" y="188" width="400" height="42" fill="#F8FAFC"/>'
            '<text x="64" y="216" font-size="20" style="animation: animalHop 1.5s ease-in-out infinite;">🐧</text>'
            '<text x="308" y="216" font-size="22" style="animation: animalWalk 4s ease-in-out infinite;">🐻‍❄️</text>'
        )

    if "박공" in roof:
        roof_svg = f'<polygon points="105,130 200,65 295,130" fill="{roof_color}" stroke="{roof_border}" stroke-width="3.5" stroke-linejoin="round"/>'
    elif "돔" in roof:
        roof_svg = f'<path d="M 115 130 A 85 65 0 0 1 285 130 Z" fill="{roof_color}" stroke="{roof_border}" stroke-width="3.5"/>'
    else:
        roof_svg = f'<rect x="110" y="116" width="180" height="16" rx="2" fill="{roof_color}" stroke="{roof_border}" stroke-width="3"/>'

    building_body = (
        f'<rect x="120" y="130" width="160" height="90" fill="url(#wallPat)" stroke="{stroke_color}" stroke-width="3"/>'
        f'{gloss_svg}'
        f'<rect x="142" y="150" width="36" height="32" rx="3" fill="{win_color}" stroke="#334155" stroke-width="2"/>'
        f'<line x1="160" y1="150" x2="160" y2="182" stroke="#334155" stroke-width="1.5"/>'
        f'<rect x="222" y="150" width="36" height="32" rx="3" fill="{win_color}" stroke="#334155" stroke-width="2"/>'
        f'<line x1="240" y1="150" x2="240" y2="182" stroke="#334155" stroke-width="1.5"/>'
        f'<rect x="184" y="175" width="32" height="45" rx="2" fill="#475569" stroke="#1E293B" stroke-width="2"/>'
        f'<circle cx="210" cy="198" r="2.5" fill="#FDE047"/>'
        f'{roof_svg}'
    )

    if is_failed:
        if fail_type == "snow":
            building_body = (
                f'<g style="animation: quakeShake 0.4s ease-out;">'
                f'<polygon points="116,138 200,162 284,138 296,220 104,220" fill="url(#wallPat)" stroke="{stroke_color}" stroke-width="3"/>'
                f'<polygon points="102,128 200,164 298,128 292,146 200,176 108,146" fill="{roof_color}" stroke="{roof_border}" stroke-width="2.5"/>'
                f'<path d="M104,126 Q150,72 200,104 Q250,72 296,126 Q248,154 200,164 Q152,154 104,126 Z" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2" style="animation: snowCrush 0.8s ease-out forwards;"/>'
                f'<path d="M150,172 L168,196 L154,220" stroke="#1F2937" stroke-width="3.5" fill="none"/>'
                f'<path d="M248,168 L232,194 L250,220" stroke="#1F2937" stroke-width="3.5" fill="none"/>'
                f'</g>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">❄️ 콰직! 폭설 하중으로 지붕 함몰!</text>'
            )
        elif fail_type == "quake":
            building_body = (
                f'<g style="animation: quakeShake 0.45s infinite;">'
                f'<g transform="translate(-18,10) rotate(-18, 155, 220)">'
                f'<rect x="118" y="138" width="76" height="82" fill="url(#wallPat)" stroke="{stroke_color}" stroke-width="3"/>'
                f'<rect x="135" y="155" width="30" height="28" fill="{win_color}" stroke="#1E293B" stroke-width="2"/>'
                f'</g>'
                f'<g transform="translate(22,12) rotate(22, 245, 220)">'
                f'<rect x="204" y="132" width="78" height="88" fill="url(#wallPat)" stroke="{stroke_color}" stroke-width="3"/>'
                f'<rect x="225" y="152" width="30" height="28" fill="{win_color}" stroke="#1E293B" stroke-width="2"/>'
                f'</g>'
                f'<rect x="165" y="192" width="24" height="16" fill="{mat["color"]}" transform="rotate(35,176,200)"/>'
                f'<rect x="210" y="202" width="20" height="14" fill="{roof_color}" stroke="{roof_border}" transform="rotate(-30,219,210)"/>'
                f'<circle cx="105" cy="210" r="22" fill="#E5E7EB" opacity="0.85"/>'
                f'<circle cx="295" cy="212" r="26" fill="#D1D5DB" opacity="0.85"/>'
                f'</g>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">🫨 우르릉! 강진으로 완전 분열!</text>'
            )
        elif fail_type == "wind":
            building_body = (
                f'<g transform="rotate(-5, 200, 220)">'
                f'<rect x="120" y="132" width="160" height="88" fill="url(#wallPat)" stroke="{stroke_color}" stroke-width="3"/>'
                f'<rect x="142" y="152" width="36" height="32" fill="{win_color}" stroke="#334155" stroke-width="2"/>'
                f'<rect x="222" y="152" width="36" height="32" fill="{win_color}" stroke="#334155" stroke-width="2"/>'
                f'</g>'
                f'<g style="animation: roofFly 1.1s ease-out forwards;">{roof_svg}</g>'
                f'<path d="M18,108 Q85,92 145,112 T265,102" stroke="white" stroke-width="4" fill="none" opacity="0.85"/>'
                f'<path d="M8,148 Q75,128 135,152" stroke="white" stroke-width="3" fill="none" opacity="0.75"/>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">💨 휘이잉! 지붕이 날아갔습니다!</text>'
            )
        elif fail_type == "flood":
            building_body = (
                f'<g transform="rotate(6, 200, 220)">{building_body}</g>'
                f'<g style="animation: floodWave 2s ease-in-out infinite;">'
                f'<rect x="-20" y="160" width="440" height="72" fill="#2563EB" opacity="0.78"/>'
                f'<path d="M-20 160 Q10 148 40 160 T100 160 T160 160 T220 160 T280 160 T340 160 T420 160" stroke="#93C5FD" stroke-width="3.5" fill="none"/>'
                f'</g>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">🌊 철퍽! 침수·수압으로 마비!</text>'
            )
        elif fail_type == "corrosion":
            building_body = (
                f'<g transform="rotate(5, 200, 220)">{building_body}'
                f'<path d="M135,130 L135,198 M165,130 L165,208 M205,130 L205,184 M250,130 L250,214" stroke="#7F1D1D" stroke-width="7" opacity="0.6"/>'
                f'<circle cx="150" cy="172" r="12" fill="#1F2937" opacity="0.7"/>'
                f'<circle cx="240" cy="192" r="15" fill="#3F6212" opacity="0.65"/>'
                f'<circle cx="150" cy="155" r="4" fill="#A3E635" style="animation: bubbleRise 1.4s infinite;"/>'
                f'<circle cx="235" cy="170" r="5" fill="#A3E635" style="animation: bubbleRise 1.8s infinite;"/>'
                f'</g>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">🧪 보글보글! 화학 부식으로 붕괴!</text>'
            )
        elif fail_type == "heat":
            building_body = (
                f'<g transform="skewX(-8) translate(20,0)">{building_body}'
                f'<path d="M150,140 L170,175 L155,215" stroke="#991B1B" stroke-width="3.5" fill="none"/>'
                f'<path d="M230,145 L218,180 L238,210" stroke="#991B1B" stroke-width="3.5" fill="none"/>'
                f'</g>'
                f'<rect x="0" y="0" width="400" height="226" fill="#EF4444" style="animation: heatPulse 1.3s infinite;"/>'
                f'<path d="M130,90 Q145,65 130,40" stroke="#F97316" stroke-width="4" fill="none" opacity="0.85"/>'
                f'<path d="M265,95 Q280,70 265,45" stroke="#F97316" stroke-width="4" fill="none" opacity="0.85"/>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">🔥 이글이글! 폭염 열변형 붕괴!</text>'
            )
        else:
            building_body = (
                f'<g transform="rotate(9, 200, 220)" style="animation: quakeShake 0.4s ease-out;">{building_body}'
                f'<path d="M160 120 L180 155 L165 185 L190 220" stroke="#1F2937" stroke-width="4" fill="none"/>'
                f'<path d="M235 135 L220 170 L240 195" stroke="#1F2937" stroke-width="3.5" fill="none"/>'
                f'</g>'
                f'<text x="200" y="50" font-size="20" font-weight="bold" fill="#DC2626" text-anchor="middle">⚠️ 쩍! 외벽 균열 및 붕괴!</text>'
            )

    coat_badge = "✨코팅(유광)" if is_coated else "무코팅(무광)"
    caption_text = f"{material} | {coat_badge}" + (f" | {window.split('(')[0]}" if window else "")

    svg = f"""
<div style="display:flex; justify-content:center; margin: 10px 0;">
<svg width="100%" style="max-width:480px; border-radius:16px; box-shadow: 0 8px 24px rgba(0,0,0,0.14); background: linear-gradient(180deg, {bg_sky[0]} 0%, {bg_sky[1]} 82%);" viewBox="0 0 400 260">
<defs>{pattern_def}</defs>
{bg_art}
{building_body}
<rect x="0" y="226" width="400" height="34" fill="rgba(15,23,42,0.84)"/>
<text x="200" y="248" font-size="12.5" fill="white" font-weight="600" text-anchor="middle">{caption_text}</text>
</svg>
</div>
"""
    return "\n".join(line.strip() for line in svg.splitlines() if line.strip())

# 7. 판정 로직
def evaluate_design(stage, material, roof, coating, structure, window=None):
    if stage == 1:
        if coating == "무코팅 (자연 그대로)":
            return False, "빗물에 젖은 첫 집", "아무리 평화로운 교외라도 무코팅이면 소나기와 습기에 외벽이 금방 얼룩지고 썩습니다.", 0, "corrosion"
        return True, "아늑하고 튼튼한 첫 집 완성!", "기본 방수를 잘 챙겨 10년 뒤에도 쾌적한 집을 유지했습니다.", 100, None
    elif stage == 2:
        if coating != "특수 발수·방청 코팅":
            return False, "염분 부식으로 무너진 해안 카페", "바닷바람의 염분(NaCl)을 막으려면 반드시 '특수 발수·방청 코팅'이 필요합니다!", 0, "corrosion"
        if material in ["코르텐강", "목재"]:
            return False, "해풍을 버티지 못한 외장재", f"{material}은(는) 강한 염분과 습기가 있는 절벽 해안가에서 변형·부식 위험이 너무 큽니다.", 0, "corrosion"
        return True, "10년 뒤에도 핫플레이스 해안 카페!", "염분과 습기를 완벽하게 차단해 세련된 해안 카페를 완성했습니다.", 150, None
    elif stage == 3:
        if coating != "내산성 보호 코팅":
            return False, "산성비에 부식된 미술관", "산성비(pH 4.2) 환경에서는 반드시 '내산성 보호 코팅'으로 표면을 보호해야 합니다!", 0, "corrosion"
        if material in ["대리석", "코르텐강"]:
            return False, "화학 반응으로 얼룩진 외벽", "대리석(탄산칼슘)과 코르텐강은 산성비와 반응해 외벽이 녹아내리거나 녹물이 번졌습니다!", 0, "corrosion"
        if window == "일반 단판유리":
            return False, "강도 부족한 미술관 창문", "대형 미술관에서는 일반 단판유리가 바람과 열손실을 버티지 못합니다. 강화유리 또는 이중 복층유리를 쓰세요!", 0, "crack"
        return True, "도시의 랜드마크 현대미술관!", "대기오염과 산성비에도 끄떡없는 아름다운 파사드와 창호를 완성했습니다.", 200, None
    elif stage == 4:
        if roof == "평지붕 (미니멀)":
            return False, "폭설에 주저앉은 평지붕", "쌓인 눈의 무게를 버티지 못하고 평지붕이 그대로 붕괴했습니다!", 0, "snow"
        if coating == "무코팅 (자연 그대로)":
            return False, "동결융해로 갈라진 외벽", "미세 틈의 수분이 얼고 녹기를 반복하며 외벽이 쩍쩍 갈라졌습니다!", 0, "crack"
        if structure == "기본 목조/조적 구조":
            return False, "강풍에 흔들린 산악 숙소", "산악의 강풍과 적설 하중을 버티려면 기초를 더 튼튼하게 보강해야 합니다.", 0, "wind"
        if window in ["일반 단판유리", "강화유리"]:
            return False, "혹한에 결로·냉기 폭탄!", "폭설과 추위 속에서는 '이중 복층유리'나 '로이(Low-E) 단열유리'가 아니면 실내가 얼어붙습니다!", 0, "crack"
        return True, "설산 위의 아늑한 감성 숙소!", "폭설은 지붕으로 흘려보내고, 단열 창호와 코팅으로 완벽히 방어했습니다.", 250, None
    elif stage == 5:
        if coating != "UV 차단·열반사 코팅":
            return False, "열기와 자외선에 무너진 리조트", "50°C 폭염과 자외선을 버티려면 'UV 차단·열반사 코팅'이 필수입니다!", 0, "heat"
        if material in ["코르텐강", "구리(동판)", "목재"]:
            return False, "열 흡수 및 변형 사고", f"{material}은(는) 사막의 극심한 열기와 일교차에 과열되거나 갈라졌습니다.", 0, "heat"
        if window != "로이(Low-E) 단열유리":
            return False, "실내 온실 효과 폭발!", "사막의 복사열을 차단하려면 특수 금속막이 입혀진 '로이(Low-E) 단열유리'가 필수입니다!", 0, "heat"
        return True, "시원하고 감각적인 오아시스 리조트!", "열반사 코팅과 로이유리로 쾌적한 사막 리조트를 완성했습니다.", 250, None
    elif stage == 6:
        if structure != "내진·면진 보강 골조":
            return False, "강진에 붕괴된 문화센터", "규모 7.0 이상의 강진에서는 반드시 '내진·면진 보강 골조'가 필요합니다!", 0, "quake"
        if material in ["벽돌", "대리석", "화강암"]:
            return False, "무거운 석재 외벽 탈락 사고", f"{material} 같은 무거운 조적/석재는 지진 시 깨져 떨어지며 큰 인명 피해를 냅니다.", 0, "quake"
        if window == "일반 단판유리":
            return False, "지진 유리 파편 비산 사고!", "일반 단판유리는 지진 진동에 날카로운 파편으로 깨집니다. 강화유리나 접합 안전유리를 쓰세요!", 0, "quake"
        return True, "강진에도 끄떡없는 안전 랜드마크!", "가벼운 외장재, 면진 골조, 안전유리로 지진 에너지를 완벽히 분산시켰습니다.", 300, None
    elif stage == 7:
        if structure != "필로티(지면 이격) 구조":
            return False, "침수로 마비된 강변 도서관", "범람 위험 지역에서는 건물을 띄우는 '필로티(지면 이격) 구조'가 필수입니다!", 0, "flood"
        if coating == "무코팅 (자연 그대로)" or material == "목재":
            return False, "습기와 물에 썩어버린 건물", "높은 습도와 홍수 환경에서 목재나 무코팅 마감은 금방 썩어 무너집니다.", 0, "flood"
        if window != "접합 안전유리(비산방지)":
            return False, "수압·부유물에 창문 파손!", "침수와 강풍으로 날아오는 부유물을 막으려면 필름이 들어간 '접합 안전유리'가 필수입니다!", 0, "flood"
        return True, "홍수를 이겨낸 강변 명소 도서관!", "필로티 구조와 방수 설계, 접합 안전유리로 완벽한 수변 건축을 완성했습니다.", 350, None
    elif stage == 8:
        if material != "복합 단열 패널(SIP)":
            return False, "혹한에 얼어붙은 연구기지", "영하 50°C 극지방에서는 초고단열 소재인 '복합 단열 패널(SIP)'만 생존할 수 있습니다!", 0, "snow"
        if roof != "곡선 돔 지붕":
            return False, "초속 40m 눈보라에 날아간 지붕", "극지방 강풍과 눈보라를 공기역학적으로 흘려보내는 '곡선 돔 지붕'을 선택하세요!", 0, "wind"
        if coating != "극한 방수·방청·단열 코팅" or structure != "내진·강풍 보강 골조":
            return False, "극한 환경 설계 미달", "코팅과 구조 보강 중 하나라도 부족하면 극지방 연구기지는 버틸 수 없습니다!", 0, "wind"
        if window != "방탄·삼중 극지유리":
            return False, "극한 눈보라에 창문 파손!", "영하 50°C 강풍 속에서는 오직 '방탄·삼중 극지유리'만 버틸 수 있습니다!", 0, "wind"
        return True, "🏆 전설의 극지방 빙하 연구기지 완성!", "인류 최후의 극한 환경을 완벽한 건축 과학과 디자인으로 정복했습니다!", 500, None

# 8. 게임 상태 초기화
def init_game(keep_name=False):
    saved_name = st.session_state.get("player_name", "")
    st.session_state.stage = 1
    st.session_state.lives = 3
    st.session_state.hints_left = 3
    st.session_state.hints_used_stages = []
    st.session_state.score = 0
    st.session_state.title = "Lv.1 인턴 설계사"
    st.session_state.page = "play" if (keep_name and saved_name) else "start"
    st.session_state.last_result = None
    st.session_state.unlocked_materials = ["목재", "벽돌", "노출 콘크리트"]
    st.session_state.disaster_archive = []
    st.session_state.score_saved = False
    if keep_name and saved_name:
        st.session_state.player_name = saved_name

if "stage" not in st.session_state or "page" not in st.session_state:
    init_game(keep_name=False)
if "bgm_on" not in st.session_state:
    st.session_state.bgm_on = True
if "rankings_cache" not in st.session_state:
    st.session_state.rankings_cache = load_rankings()

# BGM 상태 반영
render_bgm(st.session_state.bgm_on)

# 9. 상단 공통 타이틀
st.title("🏗️ 무너지면 다시 짓는 건축가")
st.caption("건축가의 설계 책상 위에서 환경과 화학 원리를 고려해 8단계를 정복하세요!")

# 10. 시작 화면 (이름 기입 + 랭킹 보기)
if st.session_state.page == "start":
    st.markdown("""
    <div class="info-card">
        <b>👋 예비 건축가님, 환영합니다!</b><br>
        이름을 입력하고 8단계 극한 환경 건축 챌린지에 도전하세요.<br>
        <small>• 성공 시 점수 획득 & 새 외장재 해금 · 실패 시 목숨 1개 감소 & <b>-50점 감점</b></small>
    </div>
    """, unsafe_allow_html=True)

    name_input = st.text_input("건축가 이름을 입력하세요", placeholder="예: 김지윤", max_chars=12)
    if st.button("🚀 설계 시작하기!", type="primary", use_container_width=True):
        clean_name = name_input.strip()
        if not clean_name:
            st.warning("이름을 먼저 입력해 주세요!")
        else:
            st.session_state.player_name = clean_name
            st.session_state.page = "play"
            st.rerun()

    st.divider()
    st.subheader("🏆 명예의 전당 (TOP 랭킹)")
    rankings = st.session_state.rankings_cache
    for idx, r in enumerate(rankings[:7], start=1):
        medal = "🥇" if idx == 1 else ("🥈" if idx == 2 else ("🥉" if idx == 3 else f"{idx}위"))
        cls = "rank-row rank-top" if idx <= 3 else "rank-row"
        st.markdown(
            f'<div class="{cls}"><span>{medal} &nbsp;<b>{r["name"]}</b> ({r["title"]})</span>'
            f'<span><b>{r["score"]}점</b> · Stage {r["stage"]}</span></div>',
            unsafe_allow_html=True
        )

else:
    # 플레이 중 / 결과 화면 공통 상단 HUD
    hearts_str = "❤️" * st.session_state.lives + "🤍" * (3 - st.session_state.lives)
    player_name = st.session_state.get("player_name", "건축가")
    st.markdown(f"""
    <div class="hud-bar">
        <div class="hud-item"><span class="hud-label">건축가</span><span class="hud-value">{player_name}</span></div>
        <div class="hud-item"><span class="hud-label">현재 등급</span><span class="hud-value">{st.session_state.title.split(" ")[0]}</span></div>
        <div class="hud-item"><span class="hud-label">스테이지</span><span class="hud-value">{st.session_state.stage} / {TOTAL_STAGES}</span></div>
        <div class="hud-item"><span class="hud-label">누적 점수</span><span class="hud-value">{st.session_state.score}점</span></div>
        <div class="hud-item"><span class="hud-label">남은 목숨</span><span class="hud-value">{hearts_str}</span></div>
        <div class="hud-item"><span class="hud-label">남은 힌트</span><span class="hud-value">💡 {st.session_state.hints_left} / 3</span></div>
    </div>
    """, unsafe_allow_html=True)

    # 11. 화면 분기
    if st.session_state.page == "game_over":
        if not st.session_state.score_saved:
            save_ranking(player_name, st.session_state.score, st.session_state.title, st.session_state.stage)
            st.session_state.score_saved = True
        play_sfx(is_success=False)
        st.markdown(f"""
        <div class="result-card-fail">
            <h1>💥 GAME OVER</h1>
            <p style="font-size:1.1rem;"><b>{player_name}</b>님의 건축가 면허가 정지되었습니다. 랭킹에 기록되었습니다!</p>
        </div>
        """, unsafe_allow_html=True)
        if st.session_state.last_result:
            st.markdown(st.session_state.last_result["svg"], unsafe_allow_html=True)
        st.write(f"최종 점수: **{st.session_state.score}점** | 도달 스테이지: **Stage {st.session_state.stage}**")

        st.subheader("🏆 현재 랭킹")
        for idx, r in enumerate(st.session_state.rankings_cache[:7], start=1):
            medal = "🥇" if idx == 1 else ("🥈" if idx == 2 else ("🥉" if idx == 3 else f"{idx}위"))
            cls = "rank-row rank-top" if idx <= 3 else "rank-row"
            st.markdown(
                f'<div class="{cls}"><span>{medal} &nbsp;<b>{r["name"]}</b> ({r["title"]})</span>'
                f'<span><b>{r["score"]}점</b> · Stage {r["stage"]}</span></div>',
                unsafe_allow_html=True
            )

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔄 같은 이름으로 다시 도전", type="primary", use_container_width=True):
                init_game(keep_name=True)
                st.rerun()
        with col_b:
            if st.button("👤 다른 이름으로 시작", use_container_width=True):
                init_game(keep_name=False)
                st.rerun()

    elif st.session_state.page == "cleared":
        if not st.session_state.score_saved:
            save_ranking(player_name, st.session_state.score, st.session_state.title, TOTAL_STAGES)
            st.session_state.score_saved = True
        play_sfx(is_success=True)
        st.balloons()
        st.markdown(f"""
        <div class="result-card-success">
            <h1>🏆 모든 스테이지 정복!</h1>
            <h3>축하합니다, {player_name}님! ({st.session_state.title})</h3>
            <p style="font-size:1.2rem;">최종 점수: <b>{st.session_state.score}점</b></p>
        </div>
        """, unsafe_allow_html=True)
        if st.session_state.last_result:
            st.markdown(st.session_state.last_result["svg"], unsafe_allow_html=True)

        st.subheader("🏆 명예의 전당")
        for idx, r in enumerate(st.session_state.rankings_cache[:7], start=1):
            medal = "🥇" if idx == 1 else ("🥈" if idx == 2 else ("🥉" if idx == 3 else f"{idx}위"))
            cls = "rank-row rank-top" if idx <= 3 else "rank-row"
            st.markdown(
                f'<div class="{cls}"><span>{medal} &nbsp;<b>{r["name"]}</b> ({r["title"]})</span>'
                f'<span><b>{r["score"]}점</b> · Stage {r["stage"]}</span></div>',
                unsafe_allow_html=True
            )

        if st.button("🆕 새 게임 시작하기", type="primary", use_container_width=True):
            init_game(keep_name=False)
            st.rerun()

    elif st.session_state.page == "result":
        res = st.session_state.last_result
        play_sfx(is_success=res["success"])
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
                <p style="font-weight:bold; color:#b91c1c;">점수 감점: -{FAIL_PENALTY}점 | 남은 목숨: {'❤️' * st.session_state.lives}{'🤍' * (3 - st.session_state.lives)}</p>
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

        st.markdown("#### 🎨 건축 설계 조합")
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
            roof_color = st.color_picker("🎨 지붕 색깔 선택", "#334155")

        c3, c4 = st.columns(2)
        with c3:
            coating = st.selectbox("3. 화학 코팅 / 마감 (광택 변화)", stage_data["options"]["coating"])
        with c4:
            structure = st.selectbox("4. 구조 보강", stage_data["options"]["structure"])

        window = None
        if stage_data["options"]["window"] is not None:
            window = st.selectbox("5. 🪟 창문(유리) 자재 [난이도 UP]", stage_data["options"]["window"])

        st.markdown("##### 👀 실시간 설계 미리보기")
        st.markdown(generate_building_svg(cur_stage, material, roof, coating, roof_color, window, is_failed=False), unsafe_allow_html=True)

        st.write("")
        if st.button("🔨 설계 확정 및 건설 시뮬레이션 시작", type="primary", use_container_width=True):
            progress_bar = st.progress(0, text="기초 공사 중...")
            for percent, msg in [(35, "1년 경과: 건물이 세워졌습니다..."), (70, "5년 경과: 환경 시험 진행 중..."), (100, "10년 경과: 최종 안전 진단 완료!")]:
                time.sleep(0.25)
                progress_bar.progress(percent, text=msg)

            success, headline, detail, pts, fail_type = evaluate_design(cur_stage, material, roof, coating, structure, window)
            play_sfx(is_success=success)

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
                    f'<div class="splash-sub">{headline} (-{FAIL_PENALTY}점)</div></div>',
                    unsafe_allow_html=True
                )
            time.sleep(1.4)
            splash.empty()

            result_svg = generate_building_svg(cur_stage, material, roof, coating, roof_color, window, is_failed=(not success), fail_type=fail_type)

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
                st.session_state.score = max(0, st.session_state.score - FAIL_PENALTY)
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

# 12. 사이드바: 건축가 수첩 + BGM 토글 + 랭킹
with st.sidebar:
    st.header("🧰 건축가 수첩")
    st.session_state.bgm_on = st.toggle("🎵 포근한 배경음 ON / OFF", value=st.session_state.bgm_on)
    if st.session_state.get("player_name"):
        st.write(f"**건축가:** {st.session_state.player_name}")
    st.write(f"**현재 칭호:** {st.session_state.title}")
    st.write(f"**남은 힌트:** 💡 {st.session_state.hints_left} / 3")
    st.write("**해금된 외장재:**")
    for m in st.session_state.unlocked_materials:
        c = MATERIAL_STYLES[m]["color"]
        st.markdown(f"<span style='display:inline-block;width:12px;height:12px;background:{c};border-radius:3px;margin-right:6px;border:1px solid #999;'></span> {m}", unsafe_allow_html=True)

    st.divider()
    st.subheader("🏆 TOP 랭킹")
    for idx, r in enumerate(st.session_state.rankings_cache[:5], start=1):
        st.caption(f"{idx}위. **{r['name']}** — {r['score']}점 (Stage {r['stage']})")

    st.divider()
    st.subheader("📖 붕괴/실패 도감")
    if not st.session_state.disaster_archive:
        st.caption("아직 기록된 붕괴 사고가 없습니다.")
    else:
        for item in st.session_state.disaster_archive:
            st.warning(item)
