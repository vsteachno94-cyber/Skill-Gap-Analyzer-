"""Reusable UI components for Smart Skill Gap Analyzer."""

from __future__ import annotations

import html
import streamlit as st

from frontend.icons import svg_icon
from frontend.theme import get_tokens


NAV_ITEMS = [
    ("analyzer", "Skill Gap Analyzer", "target"),
    ("compare", "Career Comparison", "git-compare"),
    ("explorer", "Role Explorer", "compass"),
    ("profiles", "Learner Profiles", "users"),
]


def render_sidebar(roles_count: int, skills_count: int) -> None:
    """Render responsive sidebar navigation, theme switcher, and session summary."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)

    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-brand">
                <div class="sidebar-logo">{svg_icon("target", size=20, color="#FFFFFF")}</div>
                <div>
                    <div class="sidebar-title">SkillGap AI</div>
                    <div class="sidebar-sub">Career Intelligence Studio</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="sidebar-section-label">Workspace</div>', unsafe_allow_html=True)
        current_page = st.session_state.get("active_page", "analyzer")
        for key, label, _icon in NAV_ITEMS:
            btn_type = "primary" if current_page == key else "secondary"
            st.button(
                label,
                key=f"nav_{key}",
                type=btn_type,
                width="stretch",
                on_click=lambda k=key: st.session_state.update({"active_page": k}),
            )

        st.markdown('<div class="sidebar-section-label">Appearance</div>', unsafe_allow_html=True)
        is_light = st.toggle(
            "Light Mode",
            value=(theme_mode == "light"),
            key="sidebar_theme_toggle",
            help="Switch between Dark and Light SaaS themes",
        )
        new_theme = "light" if is_light else "dark"
        if new_theme != theme_mode:
            st.session_state.theme = new_theme
            st.rerun()

        username = st.session_state.get("username", "").strip()
        selected_role = st.session_state.get("selected_role")
        if username:
            safe_user = html.escape(username)
            safe_role = html.escape(selected_role) if selected_role else "Not selected"
            st.markdown(
                f"""
                <div class="sidebar-profile-card">
                    <div class="card-eyebrow" style="margin-bottom:0.35rem;">
                        {svg_icon("user", size=13, color=t["accent"])} Active Learner
                    </div>
                    <div style="font-weight:700;font-size:0.95rem;color:{t['text']};margin-bottom:0.2rem;">
                        {safe_user}
                    </div>
                    <div style="font-size:0.78rem;color:{t['text_muted']};">
                        Target: <strong style="color:{t['text_secondary']};">{safe_role}</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")
            def _go_new_role() -> None:
                st.session_state.active_page = "analyzer"
                st.session_state.stage = "career_select"

            def _do_signout() -> None:
                st.session_state.stage = "login"
                st.session_state.username = ""
                st.session_state.selected_role = None
                st.session_state.user_skills = []
                st.session_state.active_page = "analyzer"
                st.session_state.last_progress_report = None
                st.toast("Signed out cleanly.")

            col_a, col_b = st.columns(2)
            with col_a:
                st.button("New Role", key="sb_new_role", width="stretch", on_click=_go_new_role)
            with col_b:
                st.button("Sign Out", key="sb_signout", width="stretch", on_click=_do_signout)

        st.markdown('<div class="sidebar-section-label">Dataset Scope</div>', unsafe_allow_html=True)
        st.caption(f"{roles_count} career roles · {skills_count} unique skills")


def render_top_navbar() -> None:
    """Render glassmorphic top header bar with quick context and theme badge."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    current_page = st.session_state.get("active_page", "analyzer")
    page_titles = dict((k, lbl) for k, lbl, _ in NAV_ITEMS)
    active_label = html.escape(page_titles.get(current_page, "Skill Gap Analyzer"))

    username = st.session_state.get("username", "").strip()
    user_pill = (
        f'<span class="nav-user-pill"><span class="status-dot-live"></span>{html.escape(username)}</span>'
        if username
        else f'<span class="nav-user-pill" style="color:{t["text_muted"]};">{svg_icon("user", 13, t["text_muted"])} Guest Session</span>'
    )
    theme_icon = svg_icon("sun" if theme_mode == "light" else "moon", size=14, color=t["accent"])
    theme_label = "Light" if theme_mode == "light" else "Dark"

    st.markdown(
        f"""
        <div class="top-navbar">
            <div class="nav-brand">
                <span class="nav-badge">{svg_icon("sparkles", size=13, color=t["accent"])} {active_label}</span>
            </div>
            <div style="display:flex;align-items:center;gap:0.55rem;flex-wrap:wrap;">
                <span class="nav-user-pill" style="font-size:0.74rem;color:{t['text_muted']};">
                    {theme_icon} {theme_label} Theme
                </span>
                {user_pill}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(eyebrow: str, title_prefix: str, title_highlight: str, description: str, chips: list[str] | None = None) -> None:
    """Render a polished SaaS hero banner."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    chips_html = ""
    if chips:
        chip_spans = "".join(
            f'<span class="hero-meta-chip">{svg_icon("check-circle", 13, t["green"])} {html.escape(c)}</span>'
            for c in chips
        )
        chips_html = f'<div class="hero-meta-row">{chip_spans}</div>'

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-eyebrow">{svg_icon("rocket", size=13, color=t["accent"])} {html.escape(eyebrow)}</div>
            <h1 class="hero-heading">
                {html.escape(title_prefix)} <span class="hero-gradient-text">{html.escape(title_highlight)}</span>
            </h1>
            <p class="hero-desc">{html.escape(description)}</p>
            {chips_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stage_tracker(active_stage: str) -> None:
    """Render the 4-stage interactive workflow tracker."""
    stages = ["Sign In", "Target Role", "Your Skills", "Gap & Roadmap"]
    stage_map = {
        "login": 0,
        "welcome_back": 0,
        "career_select": 1,
        "skills_input": 2,
        "results": 3,
    }
    active_index = stage_map.get(active_stage, 0)

    parts = ['<div class="tracker-wrap"><div class="tracker">']
    for i, name in enumerate(stages):
        cls = "done" if i < active_index else ("active" if i == active_index else "")
        mark = "✓" if i < active_index else str(i + 1)
        parts.append(
            f'<div class="tracker-step {cls}">'
            f'<div class="tracker-dot">{mark}</div>'
            f'<span>{html.escape(name)}</span></div>'
        )
        if i < len(stages) - 1:
            line_cls = "done" if i < active_index else ""
            parts.append(f'<div class="tracker-line {line_cls}"></div>')
    parts.append("</div></div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_kpi_grid(cards: list[dict]) -> None:
    """Render a 4-column responsive KPI grid."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)

    tone_map = {
        "accent": (t["accent"], t["accent_dim"]),
        "green": (t["green"], t["green_dim"]),
        "yellow": (t["yellow"], t["yellow_dim"]),
        "red": (t["red"], t["red_dim"]),
    }

    html_cards = ['<div class="kpi-grid">']
    for card in cards:
        fg, bg = tone_map.get(card.get("tone", "accent"), (t["accent"], t["accent_dim"]))
        icon_svg = svg_icon(card.get("icon", "target"), size=16, color=fg)
        html_cards.append(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">{html.escape(str(card["label"]))}</span>
                    <div class="kpi-icon-box" style="background:{bg};">{icon_svg}</div>
                </div>
                <div class="kpi-val">{html.escape(str(card["value"]))}</div>
                <div class="kpi-sub">{html.escape(str(card.get("sub", "")))}</div>
            </div>
            """
        )
    html_cards.append("</div>")
    st.markdown("".join(html_cards), unsafe_allow_html=True)


def render_tag_row(items: list[str], kind: str = "matched") -> str:
    """Return HTML for a pill badge list."""
    if not items:
        return '<span style="color:var(--text-muted);font-size:0.86rem;">None</span>'

    cls_map = {
        "matched": ("tag-green", "✓"),
        "missing": ("tag-muted", "○"),
        "high": ("tag-red", "●"),
        "medium": ("tag-amber", "●"),
        "low": ("tag-accent", "●"),
        "accent": ("tag-accent", "✦"),
    }
    cls, mark = cls_map.get(kind, ("tag-muted", "•"))
    spans = "".join(f'<span class="tag {cls}">{mark} {html.escape(str(s))}</span>' for s in items)
    return f'<div class="tag-row">{spans}</div>'


def render_footer() -> None:
    """Render clean SaaS footer."""
    st.markdown(
        """
        <div class="app-footer">
            <span><strong>Smart Skill Gap Analyzer</strong> · Career Readiness & Learning Roadmap Platform</span>
            <span>Powered by Role Skill Intelligence · Data synced with local profile store</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_summary_markdown(
    username: str,
    role: str,
    analysis: dict,
    report: dict,
    daily_hours: int,
) -> str:
    """Generate a clean Markdown Career Readiness Report for download."""
    est_days = report["remaining_hours"] / daily_hours if daily_hours > 0 else 0
    lines = [
        f"# Career Readiness Report — {role}",
        "",
        f"- **Learner:** {username}",
        f"- **Target Role:** {role}",
        f"- **Readiness Score:** {report['readiness_score']:.1f}% ({report['status']})",
        f"- **Initial Skill Match:** {analysis['percentage']:.2f}%",
        f"- **Learning Progress:** {report['progress']:.2f}%",
        f"- **Completed Skills:** {len(report['completed'])} / {report['total_skills']}",
        f"- **Remaining Study Hours:** {report['remaining_hours']} hrs (~{est_days:.1f} days at {daily_hours} hrs/day)",
        "",
        "## Completed / Matched Skills",
        ", ".join(report["completed"]) if report["completed"] else "None yet",
        "",
        "## Top Skills to Learn Next",
    ]
    if report["top_next"]:
        for idx, skill in enumerate(report["top_next"], start=1):
            lines.append(f"{idx}. {skill}")
    else:
        lines.append("All required skills completed!")
    return "\n".join(lines)
