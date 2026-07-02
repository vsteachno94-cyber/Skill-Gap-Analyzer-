# -------------------------------------------------
# Compare completed skills with all required skills
# -------------------------------------------------
for index, row in selected_data.iterrows():

    # Get current skill and required study hours
    skill = row["Skill"]
    hours = int(row["Hours"])

    # Check whether the user has completed this skill
    if skill.lower() in completed_skills:

        # Store completed skill
        completed.append(skill)

    else:

        # Store remaining skill
        remaining.append(skill)

        # Add remaining study hours
        remaining_hours_progress += hours

# -------------------------------------------------
# Display Completed Skills
# -------------------------------------------------
print("\nCompleted Skills:\n")

for skill in completed:
    print("✔", skill)

# -------------------------------------------------
# Display Remaining Skills
# -------------------------------------------------
print("\nRemaining Skills:\n")

for skill in remaining:
    print("❌", skill)

# -------------------------------------------------
# Calculate Progress Percentage
# -------------------------------------------------
progress = (len(completed) / total_skills) * 100

# -------------------------------------------------
# Display Progress Summary
# -------------------------------------------------
print("\n" + "-" * 50)
print(f"Overall Progress : {progress:.2f}%")
print(f"Completed Skills : {len(completed)}")
print(f"Remaining Skills : {len(remaining)}")
print(f"Remaining Hours  : {remaining_hours_progress}")
print("-" * 50)

# -------------------------------------------------
# End Message
# -------------------------------------------------
print("\nThank you for using Smart Skill Gap Analyzer!")