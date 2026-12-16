import os
import random
import streamlit as st

st.set_page_config(page_title="리센느 포토카드 팩 개봉", page_icon="✨", layout="centered")

# 포켓몬 카드팩 & 홀로그램 연출용 CSS
st.markdown("""
<style>
@keyframes holoGlow {
    0% { box-shadow: 0 0 15px #ff0080, 0 0 30px #ff8c00; border-color: #ffd700; }
    50% { box-shadow: 0 0 25px #00f2fe, 0 0 40px #4facfe; border-color: #00f2fe; }
    100% { box-shadow: 0 0 15px #ff0080, 0 0 30px #ff8c00; border-color: #ffd700; }
}
.booster-pack {
    background: linear-gradient(135deg, #1a1a2e 0%, #3a1c71 45%, #d76d77 80%, #ffaf7b 100%);
    border: 3px solid #ffd700;
    border-radius: 18px;
    padding: 36px 20px;
    text-align: center;
    color: white;
    box-shadow: 0 12px 30px rgba(0,0,0,0.35);
    margin: 10px auto 20px auto;
    max-width: 340px;
}
.tear-line {
    border-top: 2px dashed rgba(255, 255, 255, 0.7);
    margin: -16px -20px 24px -20px;
    padding-top: 6px;
    font-size: 12px;
    letter-spacing: 3px;
    color: #ffeaa7;
}
.poke-card {
    background: linear-gradient(145deg, #2b2d42, #1d1e2c);
    border-radius: 16px;
    padding: 14px;
    color: white;
    max-width: 340px;
    margin: 0 auto 16px auto;
    border: 5px solid #a0a0a0;
}
.rarity-R {
    border-color: #b0bec5;
    box-shadow: 0 6px 18px rgba(0,0,0,0.25);
}
.rarity-SR {
    border-color: #ba68c8;
    box-shadow: 0 0 20px rgba(186, 104, 200, 0.75);
}
.rarity-SSR {
    border: 5px solid #ffd700;
    animation: holoGlow 2.5s infinite alternate;
}
.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: bold;
    margin-bottom: 10px;
    font-size: 16px;
}
.badge {
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 13px;
    font-weight: 800;
}
.badge-R { background: #607d8b; color: white; }
.badge-SR { background: #9c27b0; color: white; }
.badge-SSR { background: linear-gradient(90deg, #f7971e, #ffd200); color: #111; }
</style>
""", unsafe_allow_html=True)

# 멤버 + 단체사진 매핑 추가
MEMBER_MAP = {
    "woni": "원이",
    "liv": "리브",
    "minami": "미나미",
    "may": "메이",
    "zena": "제나",
    "group": "단체 (RESCENE)",
    "rescene": "단체 (RESCENE)",
    "all": "단체 (RESCENE)",
}

RARITY_WEIGHTS = {"SSR": 8, "SR": 22, "R": 70}
RARITY_ORDER = {"R": 1, "SR": 2, "SSR": 3}

def load_photocards():
    cards = []
    if not os.path.exists("images"):
        return cards
    for filename in sorted(os.listdir("images")):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            parts = filename.rsplit(".", 1)[0].split("_")
            member_key = parts[0].lower()
            member_name = MEMBER_MAP.get(member_key, member_key)
            album_name = parts[1].upper() if len(parts) > 2 else "SPECIAL"
            num = parts[-1] if parts[-1].isdigit() else "0"

            # 단체사진은 모두 SSR 등급으로 설정
            if member_key in ("group", "rescene", "all"):
                rarity = "SSR"
            else:
                rarity = "SSR" if num.endswith("1") else ("SR" if num.endswith(("2", "3")) else "R")

            cards.append({
                "id": filename,
                "member": member_name,
                "album": album_name,
                "rarity": rarity,
                "image": os.path.join("images", filename),
            })
    return cards

PHOTOCARDS = load_photocards()

if "collection" not in st.session_state:
    st.session_state.collection = []
if "pack_cards" not in st.session_state:
    st.session_state.pack_cards = []
if "reveal_idx" not in st.session_state:
    st.session_state.reveal_idx = 0

def open_new_pack():
    weights = [RARITY_WEIGHTS[c["rarity"]] for c in PHOTOCARDS]
    drawn = random.choices(PHOTOCARDS, weights=weights, k=5)
    drawn.sort(key=lambda c: RARITY_ORDER[c["rarity"]])
    st.session_state.pack_cards = drawn
    st.session_state.reveal_idx = 0
    st.session_state.collection.extend(drawn)

st.title("✨ RESCENE 포토카드 팩 개봉")

if not PHOTOCARDS:
    st.info("아직 images 폴더에 사진이 없습니다. 공동 개발자가 사진을 올리면 바로 팩을 뜯을 수 있어요!")
else:
    if not st.session_state.pack_cards:
        st.markdown("""
        <div class="booster-pack">
            <div class="tear-line">✂ - - - - - TEAR HERE - - - - - ✂</div>
            <div style="font-size: 13px; opacity: 0.85;">OFFICIAL PHOTOCARD PACK</div>
            <h2 style="margin: 8px 0; letter-spacing: 2px;">RESCENE</h2>
            <p style="font-size: 14px; color: #ffeaa7;">1팩 5장 구성 · 단체 SSR 홀로그램 봉입</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("✂️ 팩 뜯기 (5장 개봉)", type="primary", use_container_width=True):
            open_new_pack()
            st.rerun()

    elif st.session_state.reveal_idx < len(st.session_state.pack_cards):
        idx = st.session_state.reveal_idx
        total = len(st.session_state.pack_cards)
        card = st.session_state.pack_cards[idx]

        st.progress((idx + 1) / total, text=f"카드 확인 중: {idx + 1} / {total}번째 장")

        if idx == total - 1 and card["rarity"] == "SSR":
            st.balloons()

        st.markdown(f"""
        <div class="poke-card rarity-{card['rarity']}">
            <div class="card-header">
                <span><span class="badge badge-{card['rarity']}">{card['rarity']}</span> {card['member']}</span>
                <span style="font-size: 12px; color: #ffd700;">{card['album']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.image(card["image"], use_container_width=True)

        col1, col2 = st.columns([3, 1])
        with col1:
            btn_label = "👉 다음 카드 넘기기" if idx < total - 2 else ("🔥 마지막 5번째 카드 확인!" if idx == total - 2 else "📋 이번 팩 결과 한눈에 보기")
            if st.button(btn_label, type="primary", use_container_width=True):
                st.session_state.reveal_idx += 1
                st.rerun()
        with col2:
            if st.button("전체 스킵", use_container_width=True):
                st.session_state.reveal_idx = total
                st.rerun()

    else:
        st.subheader("🎉 이번 팩 개봉 결과 (5장)")
        cols = st.columns(5)
        for i, card in enumerate(st.session_state.pack_cards):
            with cols[i]:
                st.markdown(f"**[{card['rarity']}] {card['member']}**")
                st.image(card["image"], use_container_width=True)
                st.caption(card["album"])

        if st.button("🎁 새로운 팩 뜯기", type="primary", use_container_width=True):
            open_new_pack()
            st.rerun()

    st.divider()
    owned = {c["id"] for c in st.session_state.collection}
    st.subheader(f"📖 내 포카 도감 ({len(owned)} / {len(PHOTOCARDS)}종 수집)")
