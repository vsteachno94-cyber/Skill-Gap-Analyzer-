"""
USER MANAGER

This file handles:
1. Create users.csv
2. Load users.csv
3. Find a user
4. Save (or update) a user profile
"""

import pandas as pd
import os


# ==========================================================
# CREATE USERS FILE
# ==========================================================
def create_users_file():

    # Check if users.csv exists
    if not os.path.exists("data/users.csv"):

        # Create empty DataFrame with column names
        users = pd.DataFrame(
            columns=[
                "Username",
                "Career",
                "Skill Match",
                "Progress",
                "Remaining Hours",
                "Status",
                "Date"
            ]
        )

        # Save CSV
        users.to_csv("data/users.csv", index=False)


# ==========================================================
# LOAD USERS
# ==========================================================
def load_users():

    # Create file if it doesn't exist
    create_users_file()

    # Read CSV
    users = pd.read_csv("data/users.csv")

    return users


# ==========================================================
# FIND USER
# ==========================================================
def find_user(users, username):

    # Search for a matching username (case-insensitive)
    match = users[
        users["Username"].str.lower() == username.lower()
    ]

    return match


# ==========================================================
# SAVE USER (Day 17 : update existing row instead of duplicating)
# ==========================================================
def save_user(
    username,
    career,
    skill_match,
    progress,
    remaining_hours,
    status,
    date
):

    # Load all existing users
    users = load_users()

    # Check if this username already has a saved row
    existing = users[
        users["Username"].str.lower() == username.lower()
    ]

    if existing.empty:

        # New user -> add a new row
        new_user = pd.DataFrame(
            [
                {
                    "Username": username,
                    "Career": career,
                    "Skill Match": skill_match,
                    "Progress": progress,
                    "Remaining Hours": remaining_hours,
                    "Status": status,
                    "Date": date
                }
            ]
        )

        users = pd.concat(
            [users, new_user],
            ignore_index=True
        )

    else:

        # Existing user -> update their row instead of duplicating
        index = existing.index[0]

        users.loc[index, "Career"] = career
        users.loc[index, "Skill Match"] = skill_match
        users.loc[index, "Progress"] = progress
        users.loc[index, "Remaining Hours"] = remaining_hours
        users.loc[index, "Status"] = status
        users.loc[index, "Date"] = date

    # Save updated data
    users.to_csv(
        "data/users.csv",
        index=False
    )