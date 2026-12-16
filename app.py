import os
import random
import streamlit as st

st.set_page_config(page_title="리센느 포토카드깡", page_icon="✨", layout="centered")

MEMBER_MAP = {
    "woni": "원이",
    "liv": "리브",
    "minami": "미나미",
    "may": "메이",
    "zena": "제나",
}

RARITY_WEIGHTS = {"SSR": 5, "SR": 20, "R": 75}

def load_photocards():
    cards = []
    if not os.path.exists("images"):
        return cards
    for filename in sorted(os.listdir("images")):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            parts = filename.rsplit(".", 1)[0].split("_")
            member_key = parts[0].lower()
            member_name = MEMBER_MAP.get(member_key, member_key)
            album_name = parts[1].upper() if len(parts) > 1 else "SPECIAL"
            num = parts[-1] if parts[-1].isdigit() else "0"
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

def draw_cards(count):
    weights = [RARITY_WEIGHTS[c["rarity"]] for c in PHOTOCARDS]
    return random.choices(PHOTOCARDS, weights=weights, k=count)

st.title("✨ 리센느(RESCENE) 포토카드깡")

if not PHOTOCARDS:
    st.info("아직 images 폴더에 사진이 없습니다. 공동 개발자가 사진을 올리면 바로 뽑을 수 있어요!")
else:
    st.caption(f"현재 총 {len(PHOTOCARDS)}종의 포토카드가 등록되어 있습니다.")
    col1, col2 = st.columns(2)
    with col1:
        btn1 = st.button("🎴 1장 뽑기", use_container_width=True)
    with col2:
        btn3 = st.button("🎉 3연속 뽑기", use_container_width=True)

    if btn1:
        card = draw_cards(1)[0]
        st.session_state.collection.append(card)
        if card["rarity"] == "SSR":
            st.balloons()
        st.subheader(f"[{card['rarity']}] {card['member']} - {card['album']}")
        st.image(card["image"], use_container_width=True)

    if btn3:
        cards = draw_cards(3)
        st.session_state.collection.extend(cards)
        if any(c["rarity"] == "SSR" for c in cards):
            st.balloons()
        cols = st.columns(3)
        for i, card in enumerate(cards):
            with cols[i]:
                st.markdown(f"**[{card['rarity']}] {card['member']}**")
                st.caption(card["album"])
                st.image(card["image"], use_container_width=True)

    st.divider()
    owned = {c["id"] for c in st.session_state.collection}
    st.subheader(f"📖 내 포카 도감 ({len(owned)} / {len(PHOTOCARDS)}종 수집)")
