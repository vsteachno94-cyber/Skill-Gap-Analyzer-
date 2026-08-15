"""
SMART SKILL GAP ANALYZER
------------------------
"""

import pandas as pd
from datetime import date

from user_manager import load_users, find_user, save_user

# ==========================================================
# FUNCTION : Skill Difficulty
# ==========================================================

def get_skill_difficulty(skill):

    difficulty = {
        "Python": "⭐ Easy",
        "SQL": "⭐ Easy",
        "Excel": "⭐ Easy",
        "Pandas": "⭐⭐ Medium",
        "NumPy": "⭐⭐ Medium",
        "Power BI": "⭐⭐ Medium",
        "Statistics": "⭐⭐⭐ Hard",
        "Machine Learning": "⭐⭐⭐ Hard",
        "Deep Learning": "⭐⭐⭐⭐ Expert"
    }

    return difficulty.get(skill, "Not Defined")

# ==========================================================
# STEP 1 : LOAD DATA
# ==========================================================

roles = pd.read_csv("data/roles.csv")

# Load all saved users
users = load_users()

# Clean up whitespace so "Python " and "Python" aren't treated as different values
roles["Role"] = roles["Role"].str.strip()
roles["Skill"] = roles["Skill"].str.strip()

print("=" * 50)
print("SMART SKILL GAP ANALYZER")
print("=" * 50)

# ==========================================================
# USER LOGIN
# ==========================================================

username = input("\nEnter Username : ").strip()

user = find_user(users, username)

# This will control whether Step 3 asks for a career name or not
skip_career_input = False

if user.empty:

    print("✨ New User")

else:

    print("\n" + "=" * 50)
    print("WELCOME BACK")
    print("=" * 50)

    last_record = user.iloc[-1]

    print(f"Username : {last_record['Username']}")
    print(f"Career   : {last_record['Career']}")
    print(f"Progress : {last_record['Progress']}%")

    print("\n" + "-" * 35)
    print("1. Continue Previous Career")
    print("2. Start New Analysis")
    print("3. Exit")
    print("-" * 35)

    choice = input("\nEnter Choice : ")

    # Fixed (Day 18): this block now sits INSIDE the "else" branch,
    # so it only runs for EXISTING users. New users skip it entirely
    # and continue straight to Step 2 below.
    if choice == "1":

        selected_role = user.iloc[0]["Career"]

        print("\n✅ Previous Career Loaded")
        print(f"Career : {selected_role}")

    elif choice == "2":

        print("\nStarting a new analysis...")

    else:

        print("\nThank you for using Smart Skill Gap Analyzer!")
        exit()


# ==========================================================
# STEP 2 : SHOW AVAILABLE CAREER ROLES
# ==========================================================
career_roles = sorted(roles["Role"].unique())

print("\nAvailable Career Roles:\n")
for i, role in enumerate(career_roles, start=1):
    print(f"{i}. {role}")


# -----------------------------
# User Select Career
# -----------------------------

# If this is a new user, or an existing user chose "Start New
# Analysis", ask for career. If "Continue Previous Career" was
# selected, selected_role is already loaded above.
if 'selected_role' not in locals():

    selected_role = input(
        "\nEnter Career Name: "
    ).strip()

# Filter the dataset down to only rows matching the chosen role
selected_data = roles[
    roles["Role"].str.lower() == selected_role.lower()
]

# Remove duplicate skill entries for that role
selected_data = selected_data.drop_duplicates(subset=["Skill"])

# Priority Order
priority_order = {
    "High": 1,
    "Medium": 2,
    "Low": 3
}

# Create a temporary column for sorting
selected_data["Priority_Number"] = (
    selected_data["Priority"]
    .map(priority_order)
)

# Sort according to priority
selected_data = selected_data.sort_values(
    by="Priority_Number"
)

if selected_data.empty:
    print("\n❌ Career not found!")
    exit()

# ==========================================================
# STEP 4 : ASK USER FOR THEIR CURRENT SKILLS
# ==========================================================
user_input = input("\nEnter your skills (comma separated): ")

user_skills = [
    skill.strip().lower()
    for skill in user_input.split(",")
]


# ==========================================================
# STEP 5 : COMPARE USER SKILLS VS REQUIRED SKILLS
# ==========================================================
print("\n" + "=" * 50)
print("RESULT")
print("=" * 50)

matched = []
missing = []
remaining_hours = 0

for index, row in selected_data.iterrows():
    skill = row["Skill"]
    hours = int(row["Hours"])

    if skill.lower() in user_skills:
        if skill not in matched:
            matched.append(skill)
    else:
        if skill not in missing:
            missing.append(skill)
            remaining_hours += hours

# --- Print matched skills ---
print("\nMatched Skills:\n")
for skill in matched:
    print("✔", skill)

# --- Print missing skills ---
print("\nMissing Skills:\n")
for skill in missing:
    print("❌", skill)

# --- Calculate match percentage ---
total_skills = len(selected_data)
matched_count = len(matched)
percentage = (matched_count / total_skills) * 100

print("\n" + "-" * 50)
print(f"Skill Match       : {percentage:.2f}%")
print(f"Matched Skills    : {matched_count}")
print(f"Missing Skills    : {len(missing)}")
print("-" * 50)


# ==========================================================
# PERSONALIZED LEARNING ROADMAP
# ==========================================================

print("\n" + "=" * 50)
print("PERSONALIZED LEARNING ROADMAP")
print("=" * 50)

# Dictionary for learning resources
resources = {
    "Python": "Python Official Docs",
    "SQL": "W3Schools SQL",
    "Statistics": "Khan Academy",
    "NumPy": "NumPy Documentation",
    "Pandas": "Pandas Documentation",
    "Machine Learning": "Andrew Ng ML Course",
    "Deep Learning": "DeepLearning.AI",
    "Power BI": "Microsoft Learn",
    "Excel": "Microsoft Excel Learn"
}

if len(missing) == 0:

    print("🎉 Congratulations!")
    print("You already have all required skills.")

else:

    week = 1

    for index, row in selected_data.iterrows():

        if row["Skill"] in missing:

            print("\n" + "-" * 40)
            print(f"Week {week}")

            print(f"📘 Skill      : {row['Skill']}")
            print(f"📂 Category   : {row['Category']}")
            print(f"⭐ Priority   : {row['Priority']}")
            print(f"⏱ Hours      : {row['Hours']}")

            print(
                f"Difficulty : {get_skill_difficulty(row['Skill'])}"
            )

            week += 1

# ==========================================================
# STEP 7 : STUDY TIME ESTIMATOR
# ==========================================================
print("\n" + "=" * 50)
print("STUDY TIME ESTIMATOR")
print("=" * 50)

while True:
    try:
        study_hours = int(input("How many hours can you study per day? "))

        if study_hours <= 0:
            print("❌ Please enter a number greater than 0.")
            continue

        break
    except ValueError:
        print("❌ Please enter numbers only.")

estimated_days = remaining_hours / study_hours
estimated_weeks = estimated_days / 7
estimated_months = estimated_days / 30

print("\n" + "-" * 50)
print(f"Remaining Study Hours : {remaining_hours}")
print(f"Daily Study Hours     : {study_hours}")
print(f"Estimated Days        : {estimated_days:.1f}")
print(f"Estimated Weeks       : {estimated_weeks:.1f}")
print(f"Estimated Months      : {estimated_months:.1f}")

# ==========================================================
# FUNCTION : Career Readiness Score
# ==========================================================

def calculate_readiness(skill_match, progress):

    score = (skill_match + progress) / 2

    return score

# ==========================================================
# STEP 8 : PROGRESS TRACKER
# ==========================================================

print("\n" + "=" * 50)
print("PROGRESS TRACKER")
print("=" * 50)

# Ask user for completed skills
completed_input = input(
    "\nEnter completed skills (comma separated): "
)

# Convert input into a list
completed_skills = [
    skill.strip().lower()
    for skill in completed_input.split(",")
]

# Add previously matched skills automatically
for skill in matched:

    if skill.lower() not in completed_skills:
        completed_skills.append(skill.lower())

# Create empty lists
completed = []
remaining = []

remaining_hours_progress = 0

# ----------------------------------------------------------
# Compare completed skills with required skills
# ----------------------------------------------------------
for index, row in selected_data.iterrows():

    skill = row["Skill"]
    hours = int(row["Hours"])

    if skill.lower() in completed_skills:

        completed.append(skill)

    else:

        remaining.append(skill)
        remaining_hours_progress += hours

# ----------------------------------------------------------
# Display Completed Skills
# ----------------------------------------------------------
print("\nCompleted Skills:\n")

if len(completed) == 0:

    print("No completed skills.")

else:

    for skill in completed:
        print("✔", skill)

# ----------------------------------------------------------
# Display Remaining Skills
# ----------------------------------------------------------
print("\nRemaining Skills:\n")

if len(remaining) == 0:

    print("No remaining skills.")

else:

    for skill in remaining:
        print("❌", skill)

# ----------------------------------------------------------
# Calculate Progress
# ----------------------------------------------------------
# NOTE (Day 18): This is the user's LEARNING PROGRESS
# (skills completed so far), which is different from
# "percentage" above (skills they already knew at the start).
progress = (len(completed) / total_skills) * 100

# ----------------------------------------------------------
# Display Progress Summary
# ----------------------------------------------------------
print("\n" + "-" * 50)
print("PROGRESS SUMMARY")
print("-" * 50)

print(f"Overall Progress : {progress:.2f}%")
print(f"Completed Skills : {len(completed)} / {total_skills}")
print(f"Remaining Skills : {len(remaining)} / {total_skills}")
print(f"Remaining Hours  : {remaining_hours_progress}")

# ==========================================================
# CAREER READINESS REPORT
# ==========================================================

readiness_score = calculate_readiness(
    percentage,
    progress
)

print("\n" + "=" * 50)
print("CAREER READINESS REPORT")
print("=" * 50)

print(f"Skill Match       : {percentage:.2f}%")
print(f"Learning Progress : {progress:.2f}%")
print(f"Readiness Score   : {readiness_score:.2f}%")

print()

if readiness_score >= 80:

    status = "Job Ready"
    print("🟢 Status : Job Ready")

elif readiness_score >= 60:

    status = "Intermediate"
    print("🟡 Status : Intermediate")

else:

    status = "Beginner"
    print("🔴 Status : Beginner")

# ----------------------------------------------------------
# Save this user's result into users.csv
# ----------------------------------------------------------
# NOTE (Day 18): progress=progress (i.e. skills COMPLETED),
# NOT percentage (skills already known at the start).
save_user(
    username=username,
    career=selected_role,
    skill_match=round(percentage, 2),
    progress=round(progress, 2),
    remaining_hours=remaining_hours_progress,
    status=status,
    date=str(date.today())
)

print("\n💾 Your progress has been saved!")

# ----------------------------------------------------------
# Progress Bar
# ----------------------------------------------------------
bar_length = 20
filled = int(progress / 100 * bar_length)

progress_bar = "█" * filled + "░" * (bar_length - filled)

print(f"\nProgress : [{progress_bar}] {progress:.1f}%")

# ==========================================================
# DAY 20 : FINAL CAREER SUMMARY
# ==========================================================

print("\n" + "=" * 50)
print("FINAL CAREER SUMMARY")
print("=" * 50)

# ----------------------------------------------------------
# USER INFORMATION
# ----------------------------------------------------------

print(f"\nUsername       : {username}")
print(f"Career         : {selected_role}")

# ----------------------------------------------------------
# SKILL INFORMATION
# ----------------------------------------------------------

print(f"\nSkill Match    : {percentage:.2f}%")
print(f"Learning       : {progress:.2f}%")

print(
    f"\nCompleted      : "
    f"{len(completed)} / {len(selected_data)}"
)

print(
    f"Remaining      : "
    f"{len(remaining)}"
)

# ----------------------------------------------------------
# STUDY INFORMATION
# ----------------------------------------------------------

print(f"\nStudy Hours    : {remaining_hours_progress}")
print(f"Daily Study    : {study_hours} hours")

# ----------------------------------------------------------
# READINESS STATUS
# ----------------------------------------------------------

print(f"\nReadiness      : {status}")

# ----------------------------------------------------------
# TOP SKILLS TO LEARN
# ----------------------------------------------------------

print("\nTop Skills to Learn:")

if len(remaining) == 0:

    print("🎉 You have completed all required skills!")

else:

    # Show up to 3 remaining skills
    top_skills = remaining[:3]

    for i, skill in enumerate(top_skills, start=1):

        print(f"{i}. {skill}")

# ----------------------------------------------------------
# END OF SUMMARY
# ----------------------------------------------------------

print("\n" + "=" * 50)

# ----------------------------------------------------------
# End Message
# ----------------------------------------------------------
print("Thank you for using Smart Skill Gap Analyzer!")
print("=" * 50)

#-----------------------------------------------------------
# Comparision with other courses
#------------------------------------------------------------

print("\n" + "=" * 50)
print("CAREER COMPARISON")
print("=" * 50)

second_role = input(
    "\nEnter another career to compare: "
).strip()

second_data = roles[
    roles["Role"].str.lower() == second_role.lower()
]

second_data = second_data.drop_duplicates(
    subset=["Skill"]
)

if second_data.empty:

    print("\nCareer not found!")

    exit()

first_skills = set(selected_data["Skill"])

second_skills = set(second_data["Skill"])

common = sorted(first_skills & second_skills)
only_first = sorted(first_skills - second_skills)

only_second = sorted(second_skills - first_skills)

print("\n" + "-" * 50)

print(f"\nCommon Skills ({len(common)})\n")

for skill in common:

    print("✔", skill)

print(f"\nOnly {selected_role}\n")

for skill in only_first:

    print("✔", skill)

print(f"\nOnly {second_role}\n")

for skill in only_second:

    print("✔", skill)

    hours_first = selected_data["Hours"].sum()

hours_second = second_data["Hours"].sum()

print("\n" + "-" * 50)

print(f"{selected_role} Hours : {hours_first}")

print(f"{second_role} Hours : {hours_second}")

print("\nRecommendation\n")

if hours_first < hours_second:

    print(f"{selected_role} requires less study time.")

elif hours_second < hours_first:

    print(f"{second_role} requires less study time.")

else:

    print("Both careers require similar study time.")