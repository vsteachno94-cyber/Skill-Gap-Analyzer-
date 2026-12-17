"""
SMART SKILL GAP ANALYZER - Streamlit Web Application
----------------------------------------------------
Modular SaaS-grade frontend preserving all existing CSV data
and user_manager persistence logic.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st

from frontend.components import render_footer, render_sidebar, render_top_navbar
from frontend.data_service import get_all_unique_skills, load_roles
from frontend.theme import inject_theme
from frontend.views import (
    render_analyzer_page,
    render_comparison_page,
    render_explorer_page,
    render_profiles_page,
)

st.set_page_config(
    page_title="SkillGap AI · Smart Skill Gap Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    defaults = {
        "theme": "dark",
        "active_page": "analyzer",
        "stage": "login",
        "username": "",
        "selected_role": None,
        "user_skills": [],
        "study_hours": 2,
        "last_record": {},
        "last_progress_report": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def main() -> None:
    _init_session_state()
    inject_theme(st.session_state.theme)

    roles = load_roles()
    roles_count = int(roles["Role"].nunique())
    skills_count = len(get_all_unique_skills(roles))

    render_sidebar(roles_count=roles_count, skills_count=skills_count)
    render_top_navbar()

    active_page = st.session_state.active_page
    if active_page == "analyzer":
        render_analyzer_page(roles)
    elif active_page == "compare":
        render_comparison_page(roles)
    elif active_page == "explorer":
        render_explorer_page(roles)
    elif active_page == "profiles":
        render_profiles_page(roles)
    else:
        render_analyzer_page(roles)

    render_footer()


if __name__ == "__main__":
    main()
