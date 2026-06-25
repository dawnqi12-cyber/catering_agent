import os
from typing import Any

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

DEFAULT_API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

OPTION_LABELS = {
    "vegetarian": "素食",
    "shellfish": "甲壳类海鲜",
    "gluten": "麸质",
    "fish": "鱼类",
    "high_protein": "高蛋白",
    "low_fat": "低脂",
}

STATUS_LABELS = {
    "approved": "已确认",
    "pending_review": "待人工确认",
    "ready": "可执行",
}

REVIEW_REASON_LABELS = {
    "Budget exceeded": "预算超标",
    "Inventory shortage": "库存不足",
}

TABLE_COLUMN_LABELS = {
    "dish_name": "菜品",
    "servings": "份数",
    "unit_price": "单价",
    "subtotal": "小计",
    "ingredient_name": "食材",
    "required_quantity": "需求数量",
    "stock_quantity": "当前库存",
    "shortage_quantity": "缺口数量",
    "unit": "单位",
    "is_enough": "是否充足",
    "supplier": "供应商",
    "quantity": "采购数量",
}


def api_request(method: str, path: str, **kwargs: Any) -> dict[str, Any] | list[dict[str, Any]]:
    url = f"{st.session_state.api_base_url}{path}"
    try:
        response = requests.request(method, url, timeout=30, **kwargs)
    except requests.RequestException as exc:
        st.error(f"无法连接 FastAPI 后端服务：{exc}")
        st.stop()

    if not response.ok:
        detail = response.text
        try:
            detail = response.json().get("detail", detail)
        except ValueError:
            pass
        st.error(f"API 请求失败 {response.status_code}：{detail}")
        st.stop()

    return response.json()


def translate_options(values: list[str]) -> str:
    return "、".join(OPTION_LABELS.get(value, value) for value in values)


def translate_review_reasons(values: list[str]) -> str:
    return "、".join(REVIEW_REASON_LABELS.get(value, value) for value in values)


def render_table(rows: list[dict[str, Any]]) -> None:
    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
        column_config={key: label for key, label in TABLE_COLUMN_LABELS.items()},
    )


def render_status_badge(status: str) -> None:
    if status == "approved":
        st.success("状态：已确认")
    elif status == "pending_review":
        st.warning("状态：待人工确认")
    else:
        st.info(f"状态：{STATUS_LABELS.get(status, status)}")


def render_menu(plan: dict[str, Any]) -> None:
    st.subheader("每日菜单")
    menu_plan = plan.get("menu_plan", {})
    planned_days = menu_plan.get("planned_days", [])
    if not planned_days:
        st.info("暂未生成菜单。")
        return

    for day in planned_days:
        with st.container(border=True):
            st.markdown(f"**第 {day.get('day')} 天**")
            st.write("份数：", day.get("servings"))
            st.write("菜品：", "、".join(day.get("dishes", [])))

    nutrition = menu_plan.get("nutrition", {})
    if nutrition:
        col1, col2, col3 = st.columns(3)
        col1.metric("人均热量", nutrition.get("calories_per_person", 0))
        col2.metric("人均蛋白质", nutrition.get("protein_per_person", 0))
        col3.metric("营养是否均衡", "是" if nutrition.get("is_balanced") else "需检查")
        for warning in nutrition.get("warnings", []):
            st.warning(warning)


def render_budget(plan: dict[str, Any]) -> None:
    st.subheader("预算明细")
    budget = plan.get("budget_result", {})
    col1, col2, col3 = st.columns(3)
    col1.metric("总预算", f"{plan.get('budget', 0):.2f}")
    col2.metric("预计总价", f"{budget.get('total_price', 0):.2f}")
    col3.metric("人均价格", f"{budget.get('price_per_person', 0):.2f}")

    lines = budget.get("lines", [])
    if lines:
        render_table(lines)


def render_inventory(plan: dict[str, Any]) -> None:
    st.subheader("库存检查")
    inventory = plan.get("inventory_result", {})
    if inventory.get("is_sufficient"):
        st.success("当前库存充足。")
    else:
        st.warning("部分食材库存不足，需要采购。")

    lines = inventory.get("lines", [])
    if lines:
        render_table(lines)


def render_procurement(plan: dict[str, Any]) -> None:
    st.subheader("采购清单")
    procurement = plan.get("procurement_result", {})
    items = procurement.get("items", [])
    if not items:
        st.success("无需额外采购。")
        return

    st.metric("采购总价", f"{procurement.get('total_price', 0):.2f}")
    render_table(items)


def render_review(plan: dict[str, Any]) -> None:
    st.subheader("人工确认")
    if not plan.get("needs_human_review"):
        st.info("当前方案无需人工确认。")
        return

    reasons = plan.get("review_reason", [])
    st.warning("该方案需要人工确认，原因：" + translate_review_reasons(reasons))
    if st.button("确认通过该方案", type="primary"):
        result = api_request("POST", f"/api/plans/{plan['id']}/approve")
        st.success("方案已确认。")
        st.session_state.current_plan = api_request("GET", f"/api/plans/{plan['id']}")
        st.rerun()


def render_export(plan: dict[str, Any]) -> None:
    st.subheader("导出报告")
    markdown = plan.get("exported_plan", "")
    if not markdown:
        st.info("暂无可导出的报告内容。")
        return

    with st.expander("预览 Markdown 报告", expanded=False):
        st.markdown(markdown)
    st.download_button(
        "下载 Markdown 报告",
        data=markdown,
        file_name=f"menu_plan_{plan['id']}.md",
        mime="text/markdown",
    )


st.set_page_config(page_title="餐饮智能运营 Agent Demo", layout="wide")

if "api_base_url" not in st.session_state:
    st.session_state.api_base_url = DEFAULT_API_BASE_URL
if "current_plan" not in st.session_state:
    st.session_state.current_plan = None

st.title("餐饮智能运营 Agent")
st.caption("基于 LangGraph 的菜单生成、预算检查、库存检查和采购清单 Demo。")

with st.sidebar:
    st.header("后端服务")
    st.session_state.api_base_url = st.text_input("FastAPI 地址", st.session_state.api_base_url)
    if st.button("检查后端连接"):
        health = api_request("GET", "/api/health")
        st.success(f"{health['service']} 状态：{health['status']}")

    st.divider()
    st.header("菜品库")
    if st.button("加载菜品库"):
        dishes = api_request("GET", "/api/dishes")
        st.session_state.dishes = dishes

    if st.session_state.get("dishes"):
        st.write(f"当前共有 {len(st.session_state.dishes)} 个菜品")

left, right = st.columns([0.9, 1.4], gap="large")

with left:
    st.header("生成需求")
    with st.form("generate_plan_form"):
        people_count = st.number_input("用餐人数", min_value=1, value=4, step=1)
        days = st.number_input("菜单天数", min_value=1, max_value=30, value=1, step=1)
        per_person_daily_budget = st.number_input(
            "人均每日预算",
            min_value=1.0,
            value=40.0,
            step=5.0,
        )
        restrictions = st.multiselect(
            "忌口 / 过敏原",
            options=["vegetarian", "shellfish", "gluten", "fish"],
            format_func=lambda value: OPTION_LABELS.get(value, value),
            help="这些选项会作为硬性过滤条件传给 Agent。",
        )
        preferences = st.multiselect(
            "饮食偏好",
            options=["high_protein", "low_fat", "vegetarian"],
            default=["high_protein"],
            format_func=lambda value: OPTION_LABELS.get(value, value),
            help="这些选项会作为菜单偏好传给 Agent。",
        )
        total_budget = float(people_count * days * per_person_daily_budget)
        st.info(f"提交给后端的总预算：{total_budget:.2f}")

        submitted = st.form_submit_button("生成菜单计划", type="primary")

    if submitted:
        payload = {
            "people_count": people_count,
            "days": days,
            "budget": total_budget,
            "dietary_restrictions": restrictions,
            "tags": preferences,
        }
        with st.spinner("LangGraph Agent 正在生成方案..."):
            st.session_state.current_plan = api_request(
                "POST",
                "/api/plans/generate",
                json=payload,
            )
        st.success(f"菜单计划 #{st.session_state.current_plan['id']} 已生成。")

    if st.session_state.get("dishes"):
        with st.expander("查看菜品库", expanded=False):
            render_table(st.session_state.dishes)

with right:
    st.header("生成结果")
    plan = st.session_state.current_plan

    if not plan:
        st.info("请先提交左侧表单生成菜单计划。")
    else:
        top1, top2, top3, top4 = st.columns(4)
        top1.metric("计划 ID", plan["id"])
        top2.metric("人数", plan["people_count"])
        top3.metric("天数", plan["days"])
        top4.metric("总预算", f"{plan['budget']:.2f}")
        render_status_badge(plan["status"])

        tab_menu, tab_budget, tab_inventory, tab_procurement, tab_review, tab_export = st.tabs(
            ["菜单", "预算", "库存", "采购", "确认", "导出"]
        )

        with tab_menu:
            render_menu(plan)
        with tab_budget:
            render_budget(plan)
        with tab_inventory:
            render_inventory(plan)
        with tab_procurement:
            render_procurement(plan)
        with tab_review:
            render_review(plan)
        with tab_export:
            render_export(plan)
