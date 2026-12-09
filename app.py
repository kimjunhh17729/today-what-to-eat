import json
import random
from datetime import datetime

import streamlit as st

st.set_page_config(
    page_title="오늘 뭐 먹지?",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 기본 메뉴 데이터: 가격과 조리 시간은 예시 정보입니다.
DEFAULT_MENUS = [
    {"name": "김치찌개", "category": "한식", "price": 9000, "spicy": "매콤", "time": 20, "tag": "든든한 한 끼", "description": "얼큰한 국물과 밥이 잘 어울리는 메뉴예요."},
    {"name": "불고기덮밥", "category": "한식", "price": 10000, "spicy": "안 매움", "time": 15, "tag": "든든한 한 끼", "description": "달콤짭짤한 불고기를 밥 위에 올린 메뉴예요."},
    {"name": "비빔밥", "category": "한식", "price": 9500, "spicy": "보통", "time": 15, "tag": "균형 잡힌 식사", "description": "여러 가지 채소와 고추장을 함께 즐길 수 있어요."},
    {"name": "돈가스", "category": "일식", "price": 11000, "spicy": "안 매움", "time": 20, "tag": "바삭한 메뉴", "description": "바삭한 튀김옷과 소스가 매력적인 메뉴예요."},
    {"name": "초밥", "category": "일식", "price": 15000, "spicy": "안 매움", "time": 25, "tag": "가볍고 깔끔하게", "description": "다양한 생선과 밥을 함께 즐기는 메뉴예요."},
    {"name": "우동", "category": "일식", "price": 8500, "spicy": "안 매움", "time": 15, "tag": "따뜻한 국물", "description": "따뜻한 국물과 쫄깃한 면이 잘 어울려요."},
    {"name": "마라탕", "category": "중식", "price": 12000, "spicy": "매콤", "time": 25, "tag": "취향대로 골라 먹기", "description": "맵기와 재료를 취향에 맞게 고를 수 있어요."},
    {"name": "짜장면", "category": "중식", "price": 8000, "spicy": "안 매움", "time": 15, "tag": "친숙한 메뉴", "description": "달콤 짭짤한 춘장 소스가 특징이에요."},
    {"name": "짬뽕", "category": "중식", "price": 9500, "spicy": "매콤", "time": 20, "tag": "얼큰한 국물", "description": "해물과 채소가 들어간 얼큰한 국물 요리예요."},
    {"name": "파스타", "category": "양식", "price": 13000, "spicy": "안 매움", "time": 25, "tag": "분위기 있는 식사", "description": "소스에 따라 다양한 맛으로 즐길 수 있어요."},
    {"name": "햄버거", "category": "양식", "price": 8500, "spicy": "안 매움", "time": 10, "tag": "빠르게 먹기", "description": "시간이 부족할 때 간편하게 먹기 좋아요."},
    {"name": "샐러드", "category": "양식", "price": 9000, "spicy": "안 매움", "time": 10, "tag": "가벼운 식사", "description": "채소와 토핑을 곁들인 산뜻한 메뉴예요."},
    {"name": "떡볶이", "category": "분식", "price": 6000, "spicy": "매콤", "time": 15, "tag": "간단한 한 끼", "description": "매콤달콤한 양념이 생각날 때 좋은 메뉴예요."},
    {"name": "김밥", "category": "분식", "price": 4500, "spicy": "안 매움", "time": 5, "tag": "가성비 메뉴", "description": "간편하게 먹기 좋은 대표적인 분식 메뉴예요."},
    {"name": "라면", "category": "분식", "price": 5000, "spicy": "보통", "time": 10, "tag": "초간단 메뉴", "description": "짧은 시간 안에 따뜻하게 먹을 수 있어요."},
    {"name": "쌀국수", "category": "아시아", "price": 10000, "spicy": "안 매움", "time": 20, "tag": "깔끔한 국물", "description": "향긋한 육수와 쌀면이 특징인 메뉴예요."},
    {"name": "팟타이", "category": "아시아", "price": 12000, "spicy": "보통", "time": 20, "tag": "색다른 메뉴", "description": "새콤달콤한 소스의 볶음 쌀국수예요."},
]

CATEGORY_OPTIONS = ["한식", "일식", "중식", "양식", "분식", "아시아", "기타"]
SPICY_OPTIONS = ["안 매움", "보통", "매콤"]

if "menus" not in st.session_state:
    st.session_state.menus = [item.copy() for item in DEFAULT_MENUS]
if "favorites" not in st.session_state:
    st.session_state.favorites = []
if "recommendation" not in st.session_state:
    st.session_state.recommendation = None
if "history" not in st.session_state:
    st.session_state.history = []
if "last_loaded_file_id" not in st.session_state:
    st.session_state.last_loaded_file_id = None


def export_state_json() -> str:
    payload = {
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "menus": st.session_state.menus,
        "favorites": st.session_state.favorites,
        "history": st.session_state.history,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def import_state_json(raw_text: str) -> tuple[bool, str]:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return False, "올바른 JSON 파일 형식이 아니에요."

    if not isinstance(data, dict) or not isinstance(data.get("menus"), list):
        return False, "메뉴 데이터 구조가 맞지 않아요."

    valid_menus = []
    for item in data["menus"]:
        if not isinstance(item, dict) or not str(item.get("name", "")).strip():
            continue
        valid_menus.append({
            "name": str(item["name"]).strip(),
            "category": str(item.get("category", "기타")),
            "price": int(item.get("price", 10000)),
            "spicy": str(item.get("spicy", "안 매움")) if item.get("spicy") in SPICY_OPTIONS else "안 매움",
            "time": int(item.get("time", 15)),
            "tag": str(item.get("tag", "저장된 메뉴")),
            "description": str(item.get("description", "저장된 메뉴예요.")),
        })

    if not valid_menus:
        return False, "불러올 수 있는 유효한 메뉴가 없어요."

    menu_names = {m["name"] for m in valid_menus}
    favorites = [str(f) for f in data.get("favorites", []) if str(f) in menu_names]
    history = [str(h) for h in data.get("history", []) if str(h) in menu_names][:5]

    st.session_state.menus = valid_menus
    st.session_state.favorites = list(dict.fromkeys(favorites))
    st.session_state.history = history
    st.session_state.recommendation = None
    return True, f"메뉴 {len(valid_menus)}개와 즐겨찾기 {len(st.session_state.favorites)}개를 불러왔어요."


st.markdown(
    """
    <style>
    .main {background: #fbfaf7;}
    .hero {
        padding: 1.4rem 1.6rem; border-radius: 18px;
        background: linear-gradient(120deg, #fff0d9, #ffe5dc);
        margin-bottom: 1rem;
    }
    .hero h1 {margin: 0; color: #3a302b; font-size: 2.2rem;}
    .hero p {margin: .45rem 0 0; color: #66564c;}
    .result-card {
        padding: 1.3rem; border: 1px solid #f0dfd1;
        border-radius: 16px; background: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>🍽️ 오늘 뭐 먹지?</h1>
      <p>고민은 줄이고, 오늘의 메뉴는 간단하게 골라보세요.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("🔎 메뉴 조건")
    categories = ["전체"] + sorted({m["category"] for m in st.session_state.menus})
    category = st.selectbox("음식 종류", categories, key="recommend_category")
    budget = st.slider(
        "예산 (1인 기준)",
        4000,
        50000,
        20000,
        step=1000,
        format="%d원",
        key="recommend_budget",
    )
    spicy = st.selectbox(
        "맵기",
        ["상관없음"] + SPICY_OPTIONS,
        key="recommend_spicy",
    )
    max_time = st.slider(
        "준비·식사 시간",
        5,
        40,
        30,
        step=5,
        format="%d분 이내",
        key="recommend_max_time",
    )
    st.caption("조건을 바꾸면 추천 가능한 메뉴가 달라져요.")

    st.divider()
    st.subheader("💾 데이터 저장·불러오기")
    st.download_button(
        label="⬇️ JSON으로 내보내기",
        data=export_state_json(),
        file_name=f"what_to_eat_{datetime.now().strftime('%Y%m%d')}.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded_json = st.file_uploader(
        "⬆️ JSON 파일 불러오기",
        type=["json"],
        key="json_uploader",
    )
    if uploaded_json is not None and uploaded_json.file_id != st.session_state.last_loaded_file_id:
        ok, msg = import_state_json(uploaded_json.getvalue().decode("utf-8"))
        st.session_state.last_loaded_file_id = uploaded_json.file_id
        if ok:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)


def filter_menus():
    result = []
    for menu in st.session_state.menus:
        if category != "전체" and menu["category"] != category:
            continue
        if menu["price"] > budget:
            continue
        if spicy != "상관없음" and menu["spicy"] != spicy:
            continue
        if menu["time"] > max_time:
            continue
        result.append(menu)
    return result


available = filter_menus()
tab1, tab2, tab3 = st.tabs(["🎲 메뉴 추천", "⭐ 즐겨찾기", "➕ 메뉴 추가·관리"])

with tab1:
    st.subheader("오늘의 메뉴 찾기")
    c1, c2, c3 = st.columns(3)
    c1.metric("전체 메뉴", f"{len(st.session_state.menus)}개")
    c2.metric("조건에 맞는 메뉴", f"{len(available)}개")
    c3.metric("즐겨찾기", f"{len(st.session_state.favorites)}개")

    st.write("왼쪽에서 음식 종류, 예산, 맵기, 시간을 선택한 뒤 추천받아 보세요.")
    if st.button("🎯 조건에 맞는 메뉴 추천받기", type="primary", use_container_width=True):
        if available:
            picked = random.choice(available)
            st.session_state.recommendation = picked
            st.session_state.history.insert(0, picked["name"])
            st.session_state.history = st.session_state.history[:5]
        else:
            st.session_state.recommendation = None

    if st.session_state.recommendation:
        item = st.session_state.recommendation
        st.markdown(
            f"""
            <div class="result-card">
              <div style="font-size: .9rem; color: #9a7258;">✨ 오늘의 추천 메뉴</div>
              <h2 style="margin: .3rem 0; color: #3a302b;">{item['name']}</h2>
              <p style="color: #76665b;">{item['description']}</p>
              <div style="font-size: .95rem;">
                <b>{item['price']:,}원</b> · {item['category']} · {item['spicy']} · 약 {item['time']}분
              </div>
              <p style="margin: .7rem 0 0; color: #a06e4e;">#{item['tag']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if item["name"] not in st.session_state.favorites:
            if st.button("⭐ 즐겨찾기에 추가", key="fav_recommendation"):
                st.session_state.favorites.append(item["name"])
                st.success(f"{item['name']}을(를) 즐겨찾기에 추가했어요!")
        else:
            st.info("이미 즐겨찾기에 저장된 메뉴예요.")
    elif not available:
        st.warning("선택한 조건에 맞는 메뉴가 없어요. 예산이나 시간 조건을 조금 넓혀보세요.")

    st.divider()
    st.subheader("추천 가능한 메뉴")
    if available:
        cols = st.columns(2)
        for index, menu in enumerate(available):
            with cols[index % 2]:
                with st.container(border=True):
                    st.markdown(f"**{menu['name']}**")
                    st.caption(f"{menu['category']} · {menu['price']:,}원 · {menu['spicy']} · {menu['time']}분")
                    st.write(menu["description"])
                    if menu["name"] in st.session_state.favorites:
                        st.caption("⭐ 즐겨찾기 저장됨")
    else:
        st.info("조건을 바꾸면 추천 가능한 메뉴가 여기에 표시돼요.")

    if st.session_state.history:
        st.caption("최근 추천: " + " → ".join(st.session_state.history))

with tab2:
    st.subheader("내가 저장한 메뉴")
    if st.session_state.favorites:
        for idx, name in enumerate(st.session_state.favorites[:]):
            menu = next((m for m in st.session_state.menus if m["name"] == name), None)
            col1, col2 = st.columns([4, 1])
            with col1:
                if menu:
                    st.write(f"⭐ **{name}**  ·  {menu['price']:,}원 · {menu['category']}")
                else:
                    st.write(f"⭐ **{name}**")
            with col2:
                if st.button("삭제", key=f"remove_{idx}_{name}"):
                    st.session_state.favorites.remove(name)
                    st.rerun()
    else:
        st.info("아직 저장한 메뉴가 없어요. 메뉴 추천 탭에서 마음에 드는 메뉴를 저장해 보세요.")

with tab3:
    st.subheader("나만의 메뉴 등록")
    st.write("기본 목록에 없는 메뉴를 직접 추가할 수 있어요.")
    with st.form("add_menu_form", clear_on_submit=True):
        new_name = st.text_input("메뉴 이름", placeholder="예: 닭갈비")
        col1, col2 = st.columns(2)
        with col1:
            new_category = st.selectbox("음식 종류", CATEGORY_OPTIONS)
            new_price = st.number_input("가격 (원)", min_value=1000, max_value=100000, value=10000, step=500)
        with col2:
            new_spicy = st.selectbox("맵기", SPICY_OPTIONS)
            new_time = st.number_input("예상 시간 (분)", min_value=1, max_value=180, value=20, step=5)
        new_description = st.text_input("간단한 설명", placeholder="어떤 메뉴인지 적어주세요.")
        submitted = st.form_submit_button("메뉴 등록하기", type="primary")
        if submitted:
            clean_name = new_name.strip()
            if not clean_name:
                st.error("메뉴 이름을 입력해 주세요.")
            elif any(m["name"].lower() == clean_name.lower() for m in st.session_state.menus):
                st.error("이미 등록된 메뉴예요.")
            else:
                st.session_state.menus.append({
                    "name": clean_name,
                    "category": new_category,
                    "price": int(new_price),
                    "spicy": new_spicy,
                    "time": int(new_time),
                    "tag": "직접 등록한 메뉴",
                    "description": new_description.strip() or "직접 추가한 메뉴예요.",
                })
                st.success(f"'{clean_name}' 메뉴를 등록했어요. 메뉴 추천 탭에서 확인해 보세요!")
                st.rerun()

    st.divider()
    st.subheader("기존 메뉴 수정 및 삭제")
    if st.session_state.menus:
        menu_names = [m["name"] for m in st.session_state.menus]
        selected_name = st.selectbox("수정하거나 삭제할 메뉴 선택", menu_names, key="edit_target_menu")
        target_idx = next(i for i, m in enumerate(st.session_state.menus) if m["name"] == selected_name)
        target = st.session_state.menus[target_idx]

        with st.form("edit_menu_form"):
            edit_name = st.text_input("메뉴 이름", value=target["name"])
            col1, col2 = st.columns(2)
            with col1:
                cat_choices = CATEGORY_OPTIONS if target["category"] in CATEGORY_OPTIONS else CATEGORY_OPTIONS + [target["category"]]
                edit_category = st.selectbox("음식 종류", cat_choices, index=cat_choices.index(target["category"]))
                edit_price = st.number_input(
                    "가격 (원)",
                    min_value=1000,
                    max_value=100000,
                    value=int(target["price"]),
                    step=500,
                )
            with col2:
                edit_spicy = st.selectbox("맵기", SPICY_OPTIONS, index=SPICY_OPTIONS.index(target["spicy"]))
                edit_time = st.number_input(
                    "예상 시간 (분)",
                    min_value=1,
                    max_value=180,
                    value=int(target["time"]),
                    step=5,
                )
            edit_description = st.text_input("간단한 설명", value=target["description"])
            save_edit = st.form_submit_button("변경사항 저장", type="primary")

            if save_edit:
                clean_edit_name = edit_name.strip()
                if not clean_edit_name:
                    st.error("메뉴 이름을 입력해 주세요.")
                elif any(
                    i != target_idx and m["name"].lower() == clean_edit_name.lower()
                    for i, m in enumerate(st.session_state.menus)
                ):
                    st.error("같은 이름의 메뉴가 이미 있어요.")
                else:
                    old_name = target["name"]
                    updated_item = {
                        **target,
                        "name": clean_edit_name,
                        "category": edit_category,
                        "price": int(edit_price),
                        "spicy": edit_spicy,
                        "time": int(edit_time),
                        "description": edit_description.strip() or "직접 수정한 메뉴예요.",
                    }
                    st.session_state.menus[target_idx] = updated_item
                    st.session_state.favorites = [
                        clean_edit_name if f == old_name else f for f in st.session_state.favorites
                    ]
                    st.session_state.history = [
                        clean_edit_name if h == old_name else h for h in st.session_state.history
                    ]
                    if st.session_state.recommendation and st.session_state.recommendation["name"] == old_name:
                        st.session_state.recommendation = updated_item
                    st.success(f"'{clean_edit_name}' 메뉴 정보를 수정했어요.")
                    st.rerun()

        if st.button("🗑️ 선택한 메뉴 삭제", key=f"delete_menu_{selected_name}"):
            st.session_state.menus.pop(target_idx)
            st.session_state.favorites = [f for f in st.session_state.favorites if f != selected_name]
            st.session_state.history = [h for h in st.session_state.history if h != selected_name]
            if st.session_state.recommendation and st.session_state.recommendation["name"] == selected_name:
                st.session_state.recommendation = None
            st.success(f"'{selected_name}' 메뉴를 삭제했어요.")
            st.rerun()
    else:
        st.info("등록된 메뉴가 없어요. 위에서 새 메뉴를 추가해 보세요.")

st.divider()
st.caption("※ 메뉴와 가격은 예시이며, 실제 판매 가격과 조리 시간은 가게·상황에 따라 다를 수 있습니다.")
st.caption(f"오늘 날짜: {datetime.now().strftime('%Y년 %m월 %d일')}")
