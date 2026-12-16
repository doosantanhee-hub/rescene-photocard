import base64
import json
import mimetypes
import os
import random
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="리센느 포토카드 팩 개봉", page_icon="✨", layout="centered")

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
            is_group = member_key in ("group", "rescene", "all")

            if is_group:
                rarity = "SSR"
            else:
                rarity = "SSR" if num.endswith("1") else ("SR" if num.endswith(("2", "3")) else "R")

            cards.append({
                "id": filename,
                "member": member_name,
                "album": album_name,
                "rarity": rarity,
                "is_group": is_group,
                "image": os.path.join("images", filename),
            })
    return cards

def img_to_data_uri(filepath):
    mime, _ = mimetypes.guess_type(filepath)
    if not mime:
        mime = "image/jpeg"
    with open(filepath, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"

PHOTOCARDS = load_photocards()

if "collection" not in st.session_state:
    st.session_state.collection = []
if "pack_cards" not in st.session_state:
    st.session_state.pack_cards = []

def prepare_new_pack():
    weights = [RARITY_WEIGHTS[c["rarity"]] for c in PHOTOCARDS]
    drawn = random.choices(PHOTOCARDS, weights=weights, k=5)
    drawn.sort(key=lambda c: RARITY_ORDER[c["rarity"]])
    st.session_state.pack_cards = drawn
    st.session_state.collection.extend(drawn)

st.title("✨ RESCENE 포토카드 팩 개봉")

if not PHOTOCARDS:
    st.info("아직 images 폴더에 사진이 없습니다. 공동 개발자가 사진을 올리면 바로 팩을 뜯을 수 있어요!")
else:
    if not st.session_state.pack_cards:
        prepare_new_pack()

    payload = []
    for c in st.session_state.pack_cards:
        payload.append({
            "member": c["member"],
            "album": c["album"],
            "rarity": c["rarity"],
            "is_group": c["is_group"],
            "src": img_to_data_uri(c["image"]),
        })
    cards_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    interactive_pack_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <style>
      * {{ box-sizing: border-box; user-select: none; -webkit-user-select: none; }}
      body {{
        margin: 0;
        padding: 6px 0 12px 0;
