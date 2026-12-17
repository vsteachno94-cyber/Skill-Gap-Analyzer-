"""Data access and career analysis helpers wrapping existing project logic."""

from __future__ import annotations

from datetime import date
import pandas as pd
import streamlit as st

from user_manager import find_user, load_users, save_user

PRIORITY_ORDER = {"High": 1, "Medium": 2, "Low": 3}

SKILL_DIFFICULTY = {
    "Python": "Easy",
    "SQL": "Easy",
    "Excel": "Easy",
    "Pandas": "Medium",
    "NumPy": "Medium",
    "Power BI": "Medium",
    "Statistics": "Hard",
    "Machine Learning": "Hard",
    "Deep Learning": "Expert",
}

SKILL_RESOURCES = {
    "Python": "Python Official Docs",
    "SQL": "W3Schools SQL",
    "Statistics": "Khan Academy",
    "NumPy": "NumPy Documentation",
    "Pandas": "Pandas Documentation",
    "Machine Learning": "Andrew Ng ML Course",
    "Deep Learning": "DeepLearning.AI",
    "Power BI": "Microsoft Learn",
    "Excel": "Microsoft Excel Learn",
}


@st.cache_data
def load_roles() -> pd.DataFrame:
    """Load and normalize career role requirements from data/roles.csv."""
    roles = pd.read_csv("data/roles.csv")
    roles["Role"] = roles["Role"].astype(str).str.strip()
    roles["Skill"] = roles["Skill"].astype(str).str.strip()
    roles["Category"] = roles["Category"].astype(str).str.strip()
    roles["Priority"] = roles["Priority"].astype(str).str.strip()
    return roles


def get_skill_difficulty(skill: str) -> str:
    """Return defined difficulty tier for a skill."""
    return SKILL_DIFFICULTY.get(skill, "Standard")


def get_skill_resource(skill: str) -> str:
    """Return recommended learning resource if defined."""
    return SKILL_RESOURCES.get(skill, "Official Documentation & Practice Projects")


def calculate_readiness(skill_match: float, progress: float) -> float:
    """Compute readiness score identically to app.py and main2.py."""
    return (skill_match + progress) / 2


def get_readiness_status(readiness_score: float) -> tuple[str, str]:
    """Return (status label, css class suffix) based on readiness score."""
    if readiness_score >= 80:
        return "Job Ready", "status-ready"
    if readiness_score >= 60:
        return "Intermediate", "status-mid"
    return "Beginner", "status-begin"


def get_role_dataframe(roles: pd.DataFrame, role_name: str) -> pd.DataFrame:
    """Return deduplicated, priority-sorted skills DataFrame for a given role."""
    selected = roles[roles["Role"].str.lower() == role_name.lower()].drop_duplicates(subset=["Skill"]).copy()
    selected["Priority_Number"] = selected["Priority"].map(PRIORITY_ORDER).fillna(99)
    return selected.sort_values(by=["Priority_Number", "Hours"], ascending=[True, False]).reset_index(drop=True)


def get_role_summaries(roles: pd.DataFrame) -> list[dict]:
    """Summarize all career roles for selection and explorer cards."""
    summaries = []
    for role_name in sorted(roles["Role"].unique()):
        df = get_role_dataframe(roles, role_name)
        high_count = int((df["Priority"] == "High").sum())
        summaries.append(
            {
                "role": role_name,
                "skill_count": len(df),
                "total_hours": int(df["Hours"].sum()),
                "high_priority_count": high_count,
                "categories": sorted(df["Category"].unique().tolist()),
                "top_skills": df["Skill"].head(4).tolist(),
            }
        )
    return summaries


def get_all_unique_skills(roles: pd.DataFrame) -> list[str]:
    """Return sorted list of all unique skills across the dataset."""
    return sorted(roles["Skill"].unique().tolist())


def parse_skills_input(skills_text: str) -> list[str]:
    """Parse comma-separated skills into deduplicated lowercase tokens."""
    seen = set()
    parsed = []
    for raw in skills_text.split(","):
        cleaned = raw.strip().lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            parsed.append(cleaned)
    return parsed


def analyze_skill_gap(role_df: pd.DataFrame, user_skills_lower: list[str]) -> dict:
    """Compare user skills against role requirements."""
    user_set = {s.strip().lower() for s in user_skills_lower if s.strip()}
    matched, missing = [], []
    remaining_hours = 0
    matched_hours = 0
    roadmap_rows = []

    for _, row in role_df.iterrows():
        skill = row["Skill"]
        hours = int(row["Hours"])
        is_matched = skill.lower() in user_set
        if is_matched:
            if skill not in matched:
                matched.append(skill)
                matched_hours += hours
        else:
            if skill not in missing:
                missing.append(skill)
                remaining_hours += hours
                roadmap_rows.append(
                    {
                        "Week": len(roadmap_rows) + 1,
                        "Skill": skill,
                        "Category": row["Category"],
                        "Priority": row["Priority"],
                        "Hours": hours,
                        "Difficulty": get_skill_difficulty(skill),
                        "Resource": get_skill_resource(skill),
                    }
                )

    total_skills = len(role_df)
    total_hours = int(role_df["Hours"].sum()) if total_skills else 0
    percentage = (len(matched) / total_skills) * 100 if total_skills else 0.0

    return {
        "matched": matched,
        "missing": missing,
        "total_skills": total_skills,
        "total_hours": total_hours,
        "matched_hours": matched_hours,
        "remaining_hours": remaining_hours,
        "percentage": percentage,
        "roadmap": roadmap_rows,
    }


def compute_progress_and_save(
    username: str,
    selected_role: str,
    role_df: pd.DataFrame,
    matched_skills: list[str],
    initial_percentage: float,
    completed_skills_lower: list[str],
    persist: bool = True,
) -> dict:
    """Calculate learning progress, readiness score, and optionally persist via save_user."""
    completed_set = {s.strip().lower() for s in completed_skills_lower if s.strip()}
    for skill in matched_skills:
        completed_set.add(skill.lower())

    completed, remaining = [], []
    remaining_hours = 0

    for _, row in role_df.iterrows():
        skill = row["Skill"]
        hours = int(row["Hours"])
        if skill.lower() in completed_set:
            completed.append(skill)
        else:
            remaining.append(skill)
            remaining_hours += hours

    total_skills = len(role_df)
    progress = (len(completed) / total_skills) * 100 if total_skills else 0.0
    readiness_score = calculate_readiness(initial_percentage, progress)
    status, status_class = get_readiness_status(readiness_score)

    if persist and username.strip():
        save_user(
            username=username.strip(),
            career=selected_role,
            skill_match=round(initial_percentage, 2),
            progress=round(progress, 2),
            remaining_hours=remaining_hours,
            status=status,
            date=str(date.today()),
        )

    return {
        "completed": completed,
        "remaining": remaining,
        "total_skills": total_skills,
        "remaining_hours": remaining_hours,
        "progress": progress,
        "readiness_score": readiness_score,
        "status": status,
        "status_class": status_class,
        "top_next": remaining[:3],
    }


def compare_roles(roles: pd.DataFrame, role_a: str, role_b: str) -> dict:
    """Compare two career roles identically to main2.py Career Comparison."""
    df_a = get_role_dataframe(roles, role_a)
    df_b = get_role_dataframe(roles, role_b)

    skills_a = set(df_a["Skill"])
    skills_b = set(df_b["Skill"])

    common = sorted(skills_a & skills_b)
    only_a = sorted(skills_a - skills_b)
    only_b = sorted(skills_b - skills_a)

    hours_a = int(df_a["Hours"].sum())
    hours_b = int(df_b["Hours"].sum())

    if hours_a < hours_b:
        recommendation = f"{role_a} requires {hours_b - hours_a} fewer study hours."
    elif hours_b < hours_a:
        recommendation = f"{role_b} requires {hours_a - hours_b} fewer study hours."
    else:
        recommendation = "Both careers require the same total study hours."

    overlap_pct = (len(common) / len(skills_a | skills_b) * 100) if (skills_a | skills_b) else 0.0

    return {
        "role_a": role_a,
        "role_b": role_b,
        "df_a": df_a,
        "df_b": df_b,
        "common": common,
        "only_a": only_a,
        "only_b": only_b,
        "hours_a": hours_a,
        "hours_b": hours_b,
        "overlap_pct": overlap_pct,
        "recommendation": recommendation,
    }


def fetch_users_df() -> pd.DataFrame:
    """Load saved users DataFrame via user_manager."""
    return load_users()


def lookup_user_records(username: str) -> pd.DataFrame:
    """Find records for a username via user_manager."""
    users = load_users()
    return find_user(users, username)
