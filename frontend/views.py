"""Page and stage views for Smart Skill Gap Analyzer."""

from __future__ import annotations

import html
import altair as alt
import pandas as pd
import streamlit as st

from frontend.components import (
    build_summary_markdown,
    render_hero,
    render_kpi_grid,
    render_stage_tracker,
    render_tag_row,
)
from frontend.data_service import (
    analyze_skill_gap,
    compare_roles,
    compute_progress_and_save,
    fetch_users_df,
    get_all_unique_skills,
    get_readiness_status,
    get_role_dataframe,
    get_role_summaries,
    lookup_user_records,
    parse_skills_input,
)
from frontend.icons import svg_icon
from frontend.theme import get_tokens


def _canonical_role_name(roles: pd.DataFrame, raw_role: str) -> str:
    """Resolve role name case-insensitively to canonical dataset title."""
    for r in roles["Role"].unique():
        if r.lower() == str(raw_role).strip().lower():
            return r
    return str(raw_role).strip()


def _configure_altair_chart(chart: alt.Chart) -> alt.Chart:
    """Style Altair chart cleanly for current Dark or Light theme."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    return (
        chart.configure_view(strokeWidth=0, fill="transparent")
        .configure(background="transparent")
        .configure_axis(
            labelColor=t["text_muted"],
            titleColor=t["text_secondary"],
            gridColor=t["border"],
            domainColor=t["border"],
            labelFont="Inter",
            titleFont="Plus Jakarta Sans",
        )
        .configure_legend(
            labelColor=t["text_secondary"],
            titleColor=t["text"],
            labelFont="Inter",
            titleFont="Plus Jakarta Sans",
        )
        .configure_title(
            color=t["text"],
            font="Plus Jakarta Sans",
            fontSize=14,
            anchor="start",
        )
    )


# ==========================================================
# MAIN ANALYZER FLOW
# ==========================================================
def render_analyzer_page(roles: pd.DataFrame) -> None:
    """Render the 5-stage Skill Gap Analyzer workflow."""
    stage = st.session_state.get("stage", "login")
    role_summaries = get_role_summaries(roles)

    render_hero(
        eyebrow="Career Readiness Platform",
        title_prefix="Bridge Your",
        title_highlight="Skill Gap Faster",
        description=(
            "Benchmark your current technical toolkit against real industry role requirements, "
            "generate a prioritized learning roadmap, and track your career readiness score."
        ),
        chips=[
            f"{len(role_summaries)} Target Roles",
            f"{len(get_all_unique_skills(roles))} Verified Skills",
            "Priority Learning Roadmap",
        ],
    )

    render_stage_tracker(stage)

    stage_slot = st.empty()
    with stage_slot.container(key=f"stage_view_{stage}"):
        if stage == "login":
            _render_login_stage(roles)
        elif stage == "welcome_back":
            _render_welcome_back_stage(roles)
        elif stage == "career_select":
            _render_career_select_stage(roles, role_summaries)
        elif stage == "skills_input":
            _render_skills_input_stage(roles)
        elif stage == "results":
            _render_results_stage(roles)


def _render_login_stage(roles: pd.DataFrame) -> None:
    """Stage 1: Sign in or quick-resume an existing learner profile."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)

    col_main, col_side = st.columns([1.35, 1], gap="large")

    with col_main:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("user", 14, t["accent"])} Sign In to Your Workspace</div>',
                unsafe_allow_html=True,
            )
            st.markdown("### Get Started")
            st.caption("Enter your username to start a new assessment or resume your saved progress.")

            with st.form("login_form", border=False):
                username_input = st.text_input(
                    "Username",
                    placeholder="e.g. abhay, aniket, or your name",
                    key="login_username_input",
                )
                submitted = st.form_submit_button("Continue to Assessment", type="primary", width="stretch")

            if submitted:
                cleaned = username_input.strip()
                if not cleaned:
                    st.warning("Please enter a username to continue.")
                    st.toast("Username cannot be empty.", icon="⚠️")
                else:
                    st.session_state.username = cleaned
                    user_records = lookup_user_records(cleaned)
                    if user_records.empty:
                        st.session_state.stage = "career_select"
                        st.toast(f"Welcome, {cleaned}! Choose your target career role.", icon="✨")
                    else:
                        st.session_state.last_record = user_records.iloc[-1].to_dict()
                        st.session_state.stage = "welcome_back"
                        st.toast(f"Welcome back, {cleaned}!", icon="👋")
                    st.rerun()

    with col_side:
        users_df = fetch_users_df()
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("users", 14, t["accent_cyan"])} Recent Learner Profiles</div>',
                unsafe_allow_html=True,
            )
            if users_df.empty:
                st.info("No saved profiles yet. Sign in on the left to create the first profile.")
            else:
                st.caption("Quick-select a saved learner profile from `data/users.csv`:")
                recent = users_df.tail(5).iloc[::-1]
                for idx, row in recent.iterrows():
                    uname = str(row["Username"])
                    career = _canonical_role_name(roles, str(row["Career"]))
                    prog = float(row["Progress"])
                    rec = row.to_dict()

                    def _load_quick_user(u=uname, r=rec) -> None:
                        st.session_state.username = u
                        st.session_state.last_record = r
                        st.session_state.stage = "welcome_back"
                        st.toast(f"Loaded profile for {u}", icon="👋")

                    st.button(
                        f"{uname} · {career} ({prog:.0f}%)",
                        key=f"quick_user_{idx}_{uname}",
                        width="stretch",
                        on_click=_load_quick_user,
                    )


def _render_welcome_back_stage(roles: pd.DataFrame) -> None:
    """Stage 2: Returning user summary with instant resume options."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    last_record = st.session_state.get("last_record", {})

    username = str(last_record.get("Username", st.session_state.get("username", "")))
    canonical_career = _canonical_role_name(roles, str(last_record.get("Career", "")))
    skill_match = float(last_record.get("Skill Match", 0))
    progress = float(last_record.get("Progress", 0))
    remaining_hrs = int(float(last_record.get("Remaining Hours", 0)))
    status = str(last_record.get("Status", "Beginner"))
    last_date = str(last_record.get("Date", "—"))

    _, badge_cls = get_readiness_status((skill_match + progress) / 2)
    if status == "Job Ready":
        badge_cls = "status-ready"
    elif status == "Intermediate":
        badge_cls = "status-mid"
    elif status == "Beginner":
        badge_cls = "status-begin"

    with st.container(border=True):
        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.75rem;">
                <div>
                    <div class="card-eyebrow">{svg_icon("sparkles", 14, t["accent"])} Returning Learner</div>
                    <h2 style="margin:0 0 0.2rem 0;">Welcome back, {html.escape(username)}</h2>
                    <div style="font-size:0.86rem;color:{t['text_muted']};">
                        Last updated on {html.escape(last_date)}
                    </div>
                </div>
                <span class="status-badge {badge_cls}">{html.escape(status)}</span>
            </div>
            <div class="bar-track" style="margin-top:1.1rem;">
                <div class="bar-fill" style="width:{min(max(progress, 0), 100):.1f}%;"></div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:0.78rem;color:{t['text_muted']};margin-bottom:1rem;">
                <span>Saved Learning Progress</span>
                <strong style="color:{t['text']};">{progress:.1f}%</strong>
            </div>
            <div class="stat-row"><span class="k">Target Career</span><span class="v">{html.escape(canonical_career)}</span></div>
            <div class="stat-row"><span class="k">Initial Skill Match</span><span class="v">{skill_match:.1f}%</span></div>
            <div class="stat-row"><span class="k">Remaining Study Hours</span><span class="v">{remaining_hrs} hrs</span></div>
            """,
            unsafe_allow_html=True,
        )

        def _continue_career() -> None:
            st.session_state.selected_role = canonical_career
            st.session_state.stage = "skills_input"
            st.session_state.last_progress_report = None

        def _new_analysis() -> None:
            st.session_state.stage = "career_select"
            st.session_state.last_progress_report = None

        def _switch_account() -> None:
            st.session_state.stage = "login"
            st.session_state.username = ""
            st.session_state.selected_role = None
            st.session_state.last_progress_report = None

        st.write("")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.button("Continue Career", type="primary", width="stretch", on_click=_continue_career)
        with c2:
            st.button("New Analysis", width="stretch", on_click=_new_analysis)
        with c3:
            st.button("Switch Account", width="stretch", on_click=_switch_account)


def _render_career_select_stage(roles: pd.DataFrame, role_summaries: list[dict]) -> None:
    """Stage 3: Searchable career role cards + direct selection."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)

    all_categories = sorted({cat for r in role_summaries for cat in r["categories"]})

    with st.container(border=True):
        st.markdown(
            f'<div class="card-eyebrow">{svg_icon("compass", 14, t["accent"])} Step 2 · Choose Target Role</div>',
            unsafe_allow_html=True,
        )
        fcol1, fcol2 = st.columns([1.6, 1])
        with fcol1:
            search_q = st.text_input(
                "Search career roles or skills",
                placeholder="Search e.g. AI Engineer, Python, Kubernetes, SQL...",
                key="career_search_query",
            )
        with fcol2:
            cat_filter = st.selectbox(
                "Filter by Skill Category",
                options=["All Categories"] + all_categories,
                key="career_cat_filter",
            )

    filtered = []
    q = search_q.strip().lower()
    for item in role_summaries:
        role_df = get_role_dataframe(roles, item["role"])
        matches_cat = cat_filter == "All Categories" or cat_filter in item["categories"]
        matches_q = (
            not q
            or q in item["role"].lower()
            or any(q in s.lower() for s in role_df["Skill"].tolist())
        )
        if matches_cat and matches_q:
            filtered.append(item)

    if not filtered:
        st.info("No career roles match your current search or category filter. Try clearing the search box.")
        return

    cols = st.columns(2, gap="medium")
    for idx, item in enumerate(filtered):
        with cols[idx % 2]:
            is_selected = st.session_state.get("selected_role") == item["role"]
            sel_cls = "role-card-selected" if is_selected else ""
            top_tags = render_tag_row(item["top_skills"], "accent")
            st.markdown(
                f"""
                <div class="role-card {sel_cls}">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
                        <div class="role-title">{html.escape(item["role"])}</div>
                        <span class="tag tag-muted" style="font-size:0.72rem;padding:0.18rem 0.55rem;">
                            {item["total_hours"]} hrs
                        </span>
                    </div>
                    <div class="role-meta">
                        {item["skill_count"]} required skills · {item["high_priority_count"]} high-priority core skills
                    </div>
                    {top_tags}
                </div>
                """,
                unsafe_allow_html=True,
            )
            def _select_role(rname=item["role"]) -> None:
                st.session_state.selected_role = rname
                st.session_state.stage = "skills_input"
                st.session_state.last_progress_report = None
                st.toast(f"Selected target role: {rname}", icon="🎯")

            st.button(
                f"Select {item['role']}",
                key=f"select_role_btn_{item['role']}",
                type="primary" if is_selected else "secondary",
                width="stretch",
                on_click=_select_role,
            )
            st.write("")


def _render_skills_input_stage(roles: pd.DataFrame) -> None:
    """Stage 4: Interactive skill selection (pills + comma-separated input)."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    selected_role = _canonical_role_name(roles, st.session_state.get("selected_role") or "")
    role_df = get_role_dataframe(roles, selected_role)
    role_skills = role_df["Skill"].tolist()
    all_skills = get_all_unique_skills(roles)
    extra_skills = [s for s in all_skills if s not in role_skills]

    with st.container(border=True):
        top_l, top_r = st.columns([3, 1])
        with top_l:
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("layers", 14, t["accent"])} Step 3 · Current Skill Inventory</div>',
                unsafe_allow_html=True,
            )
            st.markdown(f"### Target Role: {selected_role}")
            st.caption(
                f"{len(role_skills)} required skills · {int(role_df['Hours'].sum())} total learning hours"
            )
        with top_r:
            st.button(
                "Change Role",
                key="skills_back_role",
                width="stretch",
                on_click=lambda: st.session_state.update({"stage": "career_select"}),
            )

        st.divider()

        st.markdown("**Quick-select skills you already know**")
        st.caption("Tap any skill badge below, or type comma-separated skills in the field underneath.")

        previous_lower = {s.lower() for s in st.session_state.get("user_skills", [])}
        default_role_pills = [s for s in role_skills if s.lower() in previous_lower]

        picked_role_skills = st.pills(
            f"Core skills for {selected_role}",
            options=role_skills,
            default=default_role_pills,
            selection_mode="multi",
            key=f"pills_role_{selected_role}",
        )

        picked_extra_skills = []
        if extra_skills:
            with st.expander("Add skills from other domains (optional)"):
                default_extra = [s for s in extra_skills if s.lower() in previous_lower]
                picked_extra_skills = st.pills(
                    "Additional dataset skills",
                    options=extra_skills,
                    default=default_extra,
                    selection_mode="multi",
                    key=f"pills_extra_{selected_role}",
                )

        typed_skills_text = st.text_input(
            "Additional skills (comma separated)",
            placeholder="e.g. python, sql, excel",
            key=f"typed_skills_{selected_role}",
        )

        merged_lower = []
        seen = set()
        for s in list(picked_role_skills or []) + list(picked_extra_skills or []) + parse_skills_input(typed_skills_text):
            low = s.strip().lower()
            if low and low not in seen:
                seen.add(low)
                merged_lower.append(low)

        st.caption(f"Currently selected: **{len(merged_lower)}** skill(s)")

        def _on_analyze() -> None:
            picked_r = list(st.session_state.get(f"pills_role_{selected_role}") or [])
            picked_e = list(st.session_state.get(f"pills_extra_{selected_role}") or [])
            typed_r = parse_skills_input(st.session_state.get(f"typed_skills_{selected_role}", ""))
            final_list, seen_set = [], set()
            for item_s in picked_r + picked_e + typed_r:
                low_s = item_s.strip().lower()
                if low_s and low_s not in seen_set:
                    seen_set.add(low_s)
                    final_list.append(low_s)
            st.session_state.user_skills = final_list
            st.session_state.selected_role = selected_role
            st.session_state.stage = "results"
            st.session_state.last_progress_report = None
            st.toast("Skill gap analysis complete!", icon="🚀")

        def _on_clear_skills() -> None:
            st.session_state.user_skills = []
            st.session_state[f"pills_role_{selected_role}"] = []
            if f"pills_extra_{selected_role}" in st.session_state:
                st.session_state[f"pills_extra_{selected_role}"] = []
            st.session_state[f"typed_skills_{selected_role}"] = ""

        btn_col1, btn_col2 = st.columns([2, 1])
        with btn_col1:
            st.button("Analyze Skill Gap", type="primary", width="stretch", on_click=_on_analyze)
        with btn_col2:
            st.button("Clear Selection", width="stretch", on_click=_on_clear_skills)


def _render_results_stage(roles: pd.DataFrame) -> None:
    """Stage 5: Full Skill Gap Dashboard, Charts, Roadmap, Estimator & Readiness Report."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)

    selected_role = _canonical_role_name(roles, st.session_state.get("selected_role") or "")
    role_df = get_role_dataframe(roles, selected_role)
    user_skills = st.session_state.get("user_skills", [])
    analysis = analyze_skill_gap(role_df, user_skills)

    # Top action strip
    head_l, head_r = st.columns([2.2, 1.8])
    with head_l:
        st.markdown(f"## {selected_role} — Diagnostic Report")
        st.caption(f"Learner: **{st.session_state.get('username', 'Guest')}** · {analysis['total_skills']} required skills evaluated")
    with head_r:
        def _res_start_over() -> None:
            st.session_state.stage = "login"
            st.session_state.username = ""
            st.session_state.selected_role = None
            st.session_state.user_skills = []
            st.session_state.last_progress_report = None

        b1, b2, b3 = st.columns(3)
        with b1:
            st.button(
                "Edit Skills",
                key="res_edit_skills",
                width="stretch",
                on_click=lambda: st.session_state.update({"stage": "skills_input"}),
            )
        with b2:
            st.button(
                "Change Role",
                key="res_change_role",
                width="stretch",
                on_click=lambda: st.session_state.update({"stage": "career_select"}),
            )
        with b3:
            st.button("Start Over", key="res_start_over", width="stretch", on_click=_res_start_over)

    # KPI Grid
    match_pct = analysis["percentage"]
    match_tone = "green" if match_pct >= 70 else ("yellow" if match_pct >= 40 else "red")
    render_kpi_grid(
        [
            {
                "label": "Skill Match",
                "value": f"{match_pct:.1f}%",
                "sub": f"{len(analysis['matched'])} of {analysis['total_skills']} required skills",
                "icon": "target",
                "tone": match_tone,
            },
            {
                "label": "Matched Skills",
                "value": str(len(analysis["matched"])),
                "sub": f"{analysis['matched_hours']} hrs already covered",
                "icon": "check-circle",
                "tone": "green",
            },
            {
                "label": "Skill Gaps",
                "value": str(len(analysis["missing"])),
                "sub": "Prioritized in roadmap",
                "icon": "layers",
                "tone": "yellow" if len(analysis["missing"]) > 0 else "green",
            },
            {
                "label": "Remaining Study",
                "value": f"{analysis['remaining_hours']} hrs",
                "sub": f"Out of {analysis['total_hours']} total role hours",
                "icon": "clock",
                "tone": "accent",
            },
        ]
    )

    # Visual Analytics Charts
    c_chart1, c_chart2 = st.columns(2, gap="medium")
    matched_set = set(analysis["matched"])
    chart_df = role_df.copy()
    chart_df["Status"] = chart_df["Skill"].apply(lambda s: "Matched" if s in matched_set else "Missing")

    with c_chart1:
        with st.container(border=True):
            cat_summary = (
                chart_df.groupby(["Category", "Status"], as_index=False)["Skill"]
                .count()
                .rename(columns={"Skill": "Count"})
            )
            cat_chart = (
                alt.Chart(cat_summary, title="Skill Coverage by Category")
                .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                .encode(
                    x=alt.X("Count:Q", title="Skills"),
                    y=alt.Y("Category:N", sort="-x", title=None),
                    color=alt.Color(
                        "Status:N",
                        scale=alt.Scale(domain=["Matched", "Missing"], range=[t["green"], t["border_strong"]]),
                        legend=alt.Legend(orient="top"),
                    ),
                    tooltip=["Category", "Status", "Count"],
                )
                .properties(height=230)
            )
            st.altair_chart(_configure_altair_chart(cat_chart), width="stretch")

    with c_chart2:
        with st.container(border=True):
            missing_df = chart_df[chart_df["Status"] == "Missing"]
            if missing_df.empty:
                st.markdown(
                    f'<div class="card-eyebrow">{svg_icon("award", 14, t["green"])} Zero Remaining Hours</div>',
                    unsafe_allow_html=True,
                )
                st.success("You already cover 100% of required hours across all priority tiers!")
            else:
                prio_summary = (
                    missing_df.groupby("Priority", as_index=False)["Hours"]
                    .sum()
                )
                prio_chart = (
                    alt.Chart(prio_summary, title="Remaining Study Hours by Priority")
                    .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=42)
                    .encode(
                        x=alt.X("Priority:N", sort=["High", "Medium", "Low"], title=None),
                        y=alt.Y("Hours:Q", title="Hours Needed"),
                        color=alt.Color(
                            "Priority:N",
                            scale=alt.Scale(
                                domain=["High", "Medium", "Low"],
                                range=[t["red"], t["yellow"], t["accent"]],
                            ),
                            legend=None,
                        ),
                        tooltip=["Priority", "Hours"],
                    )
                    .properties(height=230)
                )
                st.altair_chart(_configure_altair_chart(prio_chart), width="stretch")

    # Tabbed Workspace
    tab_gap, tab_roadmap, tab_study, tab_progress = st.tabs(
        [
            "Skill Gap Breakdown",
            "Learning Roadmap",
            "Study Time Estimator",
            "Progress & Readiness",
        ]
    )

    with tab_gap:
        gcol1, gcol2 = st.columns(2, gap="medium")
        with gcol1:
            with st.container(border=True):
                st.markdown(
                    f'<div class="card-eyebrow">{svg_icon("check-circle", 14, t["green"])} Matched Skills ({len(analysis["matched"])})</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(render_tag_row(analysis["matched"], "matched"), unsafe_allow_html=True)
        with gcol2:
            with st.container(border=True):
                st.markdown(
                    f'<div class="card-eyebrow">{svg_icon("circle-dashed", 14, t["yellow"])} Missing Skills ({len(analysis["missing"])})</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(render_tag_row(analysis["missing"], "missing"), unsafe_allow_html=True)

        if analysis["roadmap"]:
            st.write("")
            with st.container(border=True):
                st.markdown(
                    f'<div class="card-eyebrow">{svg_icon("bar-chart", 14, t["accent"])} Missing Skills Detail Matrix</div>',
                    unsafe_allow_html=True,
                )
                roadmap_df = pd.DataFrame(analysis["roadmap"])
                st.dataframe(
                    roadmap_df[["Week", "Skill", "Category", "Priority", "Hours", "Difficulty"]],
                    hide_index=True,
                    width="stretch",
                )

    with tab_roadmap:
        roadmap_items = analysis["roadmap"]
        if not roadmap_items:
            with st.container(border=True):
                st.success("🎉 Congratulations! You already have every required skill for this role.")
        else:
            prio_choice = st.segmented_control(
                "Filter Roadmap by Priority",
                options=["All", "High", "Medium", "Low"],
                default="All",
                key="roadmap_prio_filter",
            )
            visible_items = [
                r for r in roadmap_items if prio_choice in (None, "All") or r["Priority"] == prio_choice
            ]
            if not visible_items:
                st.info(f"No missing skills under {prio_choice} priority.")
            for item in visible_items:
                with st.expander(f"Week {item['Week']} — {item['Skill']} ({item['Priority']} Priority · {item['Hours']} hrs)"):
                    st.markdown(
                        f"""
                        <div class="stat-row"><span class="k">Category</span><span class="v">{html.escape(item['Category'])}</span></div>
                        <div class="stat-row"><span class="k">Priority</span><span class="v">{html.escape(item['Priority'])}</span></div>
                        <div class="stat-row"><span class="k">Estimated Hours</span><span class="v">{item['Hours']} hrs</span></div>
                        <div class="stat-row"><span class="k">Difficulty</span><span class="v">{html.escape(item['Difficulty'])}</span></div>
                        <div class="stat-row"><span class="k">Recommended Resource</span><span class="v">{html.escape(item['Resource'])}</span></div>
                        """,
                        unsafe_allow_html=True,
                    )

    with tab_study:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("clock", 14, t["accent"])} Study Pace Simulator</div>',
                unsafe_allow_html=True,
            )
            study_hours = st.number_input(
                "Hours you can study per day",
                min_value=1,
                max_value=16,
                value=int(st.session_state.get("study_hours", 2)),
                step=1,
                key="study_hours_input",
            )
            st.session_state.study_hours = study_hours

            rem_hours = analysis["remaining_hours"]
            est_days = rem_hours / study_hours if study_hours > 0 else 0
            est_weeks = est_days / 7
            est_months = est_days / 30

            sc1, sc2, sc3, sc4 = st.columns(4)
            sc1.metric("Remaining Hours", f"{rem_hours} hrs")
            sc2.metric("Estimated Days", f"{est_days:.1f}")
            sc3.metric("Estimated Weeks", f"{est_weeks:.1f}")
            sc4.metric("Estimated Months", f"{est_months:.1f}")

            if rem_hours > 0:
                st.caption(
                    f"At **{study_hours} hr(s)/day**, you can close all **{len(analysis['missing'])}** skill gaps "
                    f"in approximately **{est_weeks:.1f} weeks** ({est_days:.0f} days)."
                )
            else:
                st.success("0 remaining study hours — you're already covered!")

    with tab_progress:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("trending-up", 14, t["accent"])} Update Learning Progress</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                "Select newly completed skills below or enter them comma-separated. "
                "Previously matched skills are included automatically."
            )

            missing_skills = analysis["missing"]
            completed_pills = []
            if missing_skills:
                completed_pills = st.pills(
                    "Mark missing skills as completed",
                    options=missing_skills,
                    selection_mode="multi",
                    key=f"progress_pills_{selected_role}",
                )

            completed_text = st.text_input(
                "Or enter completed skills (comma separated)",
                placeholder="e.g. python, sql, statistics",
                key=f"progress_text_{selected_role}",
            )

            if st.button("Update & Save Progress", type="primary", width="stretch"):
                combined_completed = list(completed_pills or []) + parse_skills_input(completed_text)
                with st.spinner("Updating readiness score and saving to profile..."):
                    report = compute_progress_and_save(
                        username=st.session_state.get("username", ""),
                        selected_role=selected_role,
                        role_df=role_df,
                        matched_skills=analysis["matched"],
                        initial_percentage=analysis["percentage"],
                        completed_skills_lower=combined_completed,
                        persist=True,
                    )
                    st.session_state.last_progress_report = report
                st.toast("Progress saved to your profile!", icon="💾")

        report = st.session_state.get("last_progress_report")
        if report:
            st.write("")
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.75rem;">
                        <div>
                            <div class="card-eyebrow">{svg_icon("award", 14, t["accent"])} Career Readiness Report</div>
                            <div style="display:flex;align-items:baseline;gap:0.65rem;">
                                <span style="font-family:'Plus Jakarta Sans',sans-serif;font-size:2.3rem;font-weight:800;color:{t['text']};">
                                    {report['readiness_score']:.0f}%
                                </span>
                                <span style="color:{t['text_muted']};font-size:0.9rem;">readiness score</span>
                            </div>
                        </div>
                        <span class="status-badge {report['status_class']}">{html.escape(report['status'])}</span>
                    </div>
                    <div class="bar-track">
                        <div class="bar-fill" style="width:{min(max(report['progress'], 0), 100):.1f}%;"></div>
                    </div>
                    <div style="font-size:0.8rem;color:{t['text_muted']};margin-bottom:1rem;">
                        {report['progress']:.1f}% learning progress · saved to <code>data/users.csv</code>
                    </div>
                    <div class="stat-row"><span class="k">Username</span><span class="v">{html.escape(st.session_state.get('username', 'Guest'))}</span></div>
                    <div class="stat-row"><span class="k">Career Role</span><span class="v">{html.escape(selected_role)}</span></div>
                    <div class="stat-row"><span class="k">Completed Skills</span><span class="v">{len(report['completed'])} / {report['total_skills']}</span></div>
                    <div class="stat-row"><span class="k">Remaining Skills</span><span class="v">{len(report['remaining'])}</span></div>
                    <div class="stat-row"><span class="k">Study Hours Left</span><span class="v">{report['remaining_hours']} hrs</span></div>
                    """,
                    unsafe_allow_html=True,
                )

                st.write("")
                st.markdown(
                    f'<div class="card-eyebrow">{svg_icon("book-open", 14, t["accent_cyan"])} Top Skills to Learn Next</div>',
                    unsafe_allow_html=True,
                )
                if not report["top_next"]:
                    st.success("🎉 You've completed every required skill for this role!")
                else:
                    st.markdown(render_tag_row(report["top_next"], "accent"), unsafe_allow_html=True)

                st.write("")
                md_report = build_summary_markdown(
                    username=st.session_state.get("username", "Guest"),
                    role=selected_role,
                    analysis=analysis,
                    report=report,
                    daily_hours=int(st.session_state.get("study_hours", 2)),
                )
                st.download_button(
                    "Download Readiness Report (.md)",
                    data=md_report,
                    file_name=f"readiness_{selected_role.lower().replace(' ', '_')}.md",
                    mime="text/markdown",
                    width="stretch",
                )


# ==========================================================
# CAREER COMPARISON VIEW (from main2.py)
# ==========================================================
def render_comparison_page(roles: pd.DataFrame) -> None:
    """Side-by-side comparison of two career roles."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    role_names = sorted(roles["Role"].unique().tolist())

    render_hero(
        eyebrow="Role Intelligence",
        title_prefix="Compare",
        title_highlight="Career Paths",
        description=(
            "Evaluate skill overlap, unique requirements, and total study hours across any two roles "
            "to pick the smartest transition path."
        ),
    )

    default_a = st.session_state.get("selected_role")
    idx_a = role_names.index(default_a) if default_a in role_names else 0
    idx_b = 1 if idx_a == 0 and len(role_names) > 1 else 0

    with st.container(border=True):
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            role_a = st.selectbox("First Career Role", role_names, index=idx_a, key="cmp_role_a")
        with c2:
            role_b = st.selectbox("Second Career Role", role_names, index=idx_b, key="cmp_role_b")

    if role_a == role_b:
        st.info("Select two different career roles to compare their skill requirements and study hours.")
        return

    cmp = compare_roles(roles, role_a, role_b)

    render_kpi_grid(
        [
            {
                "label": "Common Skills",
                "value": str(len(cmp["common"])),
                "sub": f"{cmp['overlap_pct']:.0f}% skill overlap",
                "icon": "git-compare",
                "tone": "green",
            },
            {
                "label": role_a,
                "value": f"{cmp['hours_a']} hrs",
                "sub": f"{len(cmp['df_a'])} total skills",
                "icon": "layers",
                "tone": "accent",
            },
            {
                "label": role_b,
                "value": f"{cmp['hours_b']} hrs",
                "sub": f"{len(cmp['df_b'])} total skills",
                "icon": "layers",
                "tone": "yellow",
            },
            {
                "label": "Recommendation",
                "value": "Lighter Load" if cmp["hours_a"] != cmp["hours_b"] else "Balanced",
                "sub": cmp["recommendation"],
                "icon": "sparkles",
                "tone": "green",
            },
        ]
    )

    with st.container(border=True):
        hours_df = pd.DataFrame(
            [
                {"Role": role_a, "Total Hours": cmp["hours_a"], "Skills": len(cmp["df_a"])},
                {"Role": role_b, "Total Hours": cmp["hours_b"], "Skills": len(cmp["df_b"])},
            ]
        )
        bar = (
            alt.Chart(hours_df, title="Total Study Hours Comparison")
            .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, size=34)
            .encode(
                x=alt.X("Total Hours:Q", title="Total Study Hours"),
                y=alt.Y("Role:N", title=None),
                color=alt.Color("Role:N", scale=alt.Scale(range=[t["accent"], t["accent_cyan"]]), legend=None),
                tooltip=["Role", "Total Hours", "Skills"],
            )
            .properties(height=150)
        )
        st.altair_chart(_configure_altair_chart(bar), width="stretch")

    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("check-circle", 14, t["green"])} Common ({len(cmp["common"])})</div>',
                unsafe_allow_html=True,
            )
            st.markdown(render_tag_row(cmp["common"], "matched"), unsafe_allow_html=True)
    with col2:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("target", 14, t["accent"])} Only {html.escape(role_a)} ({len(cmp["only_a"])})</div>',
                unsafe_allow_html=True,
            )
            st.markdown(render_tag_row(cmp["only_a"], "accent"), unsafe_allow_html=True)
    with col3:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-eyebrow">{svg_icon("compass", 14, t["yellow"])} Only {html.escape(role_b)} ({len(cmp["only_b"])})</div>',
                unsafe_allow_html=True,
            )
            st.markdown(render_tag_row(cmp["only_b"], "medium"), unsafe_allow_html=True)


# ==========================================================
# ROLE EXPLORER VIEW
# ==========================================================
def render_explorer_page(roles: pd.DataFrame) -> None:
    """Searchable database explorer for all roles and skills."""
    render_hero(
        eyebrow="Skill Catalog",
        title_prefix="Explore",
        title_highlight="Role Requirements",
        description="Search across all 10 tech career paths, filter by category or priority, and inspect study hour benchmarks.",
    )

    with st.container(border=True):
        c1, c2, c3 = st.columns([1.6, 1, 1])
        with c1:
            q = st.text_input("Search role or skill", placeholder="e.g. Docker, SQL, Cloud...", key="exp_search")
        with c2:
            cat = st.selectbox("Category", ["All"] + sorted(roles["Category"].unique().tolist()), key="exp_cat")
        with c3:
            prio = st.selectbox("Priority", ["All", "High", "Medium", "Low"], key="exp_prio")

    df = roles.copy()
    if q.strip():
        ql = q.strip().lower()
        df = df[df["Role"].str.lower().str.contains(ql) | df["Skill"].str.lower().str.contains(ql)]
    if cat != "All":
        df = df[df["Category"] == cat]
    if prio != "All":
        df = df[df["Priority"] == prio]

    if df.empty:
        st.info("No skills match your filters.")
        return

    m1, m2, m3 = st.columns(3)
    m1.metric("Matching Entries", len(df))
    m2.metric("Roles Covered", df["Role"].nunique())
    m3.metric("Total Hours", int(df["Hours"].sum()))

    st.write("")
    st.dataframe(
        df,
        hide_index=True,
        width="stretch",
        column_config={
            "Hours": st.column_config.NumberColumn("Study Hours", format="%d hrs"),
        },
    )


# ==========================================================
# LEARNER PROFILES VIEW
# ==========================================================
def render_profiles_page(roles: pd.DataFrame) -> None:
    """View saved learner progress records from data/users.csv."""
    theme_mode = st.session_state.get("theme", "dark")
    t = get_tokens(theme_mode)
    users_df = fetch_users_df()

    render_hero(
        eyebrow="Saved Progress",
        title_prefix="Learner",
        title_highlight="Profiles Directory",
        description="Browse saved assessments from your profile database and jump directly back into any learner's roadmap.",
    )

    if users_df.empty:
        st.info("No saved learner profiles found in `data/users.csv`.")
        return

    c1, c2 = st.columns([1.6, 1])
    with c1:
        q = st.text_input("Search by username or career", placeholder="Search learner...", key="prof_search")
    with c2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Job Ready", "Intermediate", "Beginner"],
            key="prof_status",
        )

    filtered = users_df.copy()
    if q.strip():
        ql = q.strip().lower()
        filtered = filtered[
            filtered["Username"].astype(str).str.lower().str.contains(ql)
            | filtered["Career"].astype(str).str.lower().str.contains(ql)
        ]
    if status_filter != "All":
        filtered = filtered[filtered["Status"].astype(str) == status_filter]

    if filtered.empty:
        st.info("No profiles match your filter.")
        return

    cols = st.columns(2, gap="medium")
    for idx, row in filtered.reset_index().iterrows():
        with cols[idx % 2]:
            uname = str(row["Username"])
            career = _canonical_role_name(roles, str(row["Career"]))
            prog = float(row["Progress"])
            match = float(row["Skill Match"])
            status = str(row["Status"])
            rem = int(float(row["Remaining Hours"]))
            dt = str(row["Date"])
            _, badge_cls = get_readiness_status((match + prog) / 2)
            if status == "Job Ready":
                badge_cls = "status-ready"
            elif status == "Intermediate":
                badge_cls = "status-mid"
            elif status == "Beginner":
                badge_cls = "status-begin"

            st.markdown(
                f"""
                <div class="saas-card card-interactive">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.45rem;">
                        <strong style="font-size:1.02rem;color:{t['text']};">{html.escape(uname)}</strong>
                        <span class="status-badge {badge_cls}" style="font-size:0.74rem;padding:0.22rem 0.6rem;">{html.escape(status)}</span>
                    </div>
                    <div style="font-size:0.84rem;color:{t['text_muted']};margin-bottom:0.6rem;">
                        {html.escape(career)} · Updated {html.escape(dt)}
                    </div>
                    <div class="bar-track" style="height:8px;">
                        <div class="bar-fill" style="width:{min(max(prog, 0), 100):.1f}%;"></div>
                    </div>
                    <div style="display:flex;justify-content:space-between;font-size:0.78rem;color:{t['text_muted']};">
                        <span>Match: {match:.1f}% · Progress: {prog:.1f}%</span>
                        <span>{rem} hrs left</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            rec = row.to_dict()

            def _load_prof(u=uname, c=career, r=rec) -> None:
                st.session_state.username = u
                st.session_state.last_record = r
                st.session_state.selected_role = c
                st.session_state.active_page = "analyzer"
                st.session_state.stage = "welcome_back"
                st.toast(f"Switched to {u}", icon="👋")

            st.button(
                f"Load {uname}'s Workspace",
                key=f"load_prof_{idx}_{uname}",
                width="stretch",
                on_click=_load_prof,
            )
            st.write("")
