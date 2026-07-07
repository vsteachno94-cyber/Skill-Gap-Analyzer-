"""
USER MANAGER

This file handles:
1. Create users.csv
2. Load users.csv
3. Save user profile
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
# SAVE USER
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

    # Create one new user record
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

    # Add new record to existing records
    users = pd.concat(
        [users, new_user],
        ignore_index=True
    )

    # Save updated data
    users.to_csv(
        "data/users.csv",
        index=False
    )