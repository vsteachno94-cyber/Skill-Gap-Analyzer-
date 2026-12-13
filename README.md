# Smart Skill Gap Analyzer

A command-line career planning tool that compares your current skills with the skills required for a chosen career role. It generates a prioritized learning roadmap, estimates study time, tracks learning progress, calculates a career readiness score, and compares two career paths.

## Features

- Choose from multiple career roles, including AI Engineer, Data Scientist, ML Engineer, Software Engineer, Cloud Engineer, DevOps Engineer, Full Stack Developer, and more
- Compare your known skills against role requirements
- View missing skills in priority order
- Receive an estimated daily, weekly, and monthly study plan
- Track completed and remaining skills
- Save and continue progress for a username
- Calculate a career readiness score and readiness status
- Compare the required skills and study hours for two career roles

## Requirements

- Python 3.10 or newer
- `pip`

The project uses pandas and a number of related packages listed in `requirements.txt`.

## Installation

From the repository root:

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the analyzer from the repository root:

```bash
python main2.py
```

Follow the prompts to:

1. Enter a username.
2. Continue a previous analysis or start a new one.
3. Select a career role.
4. Enter your current skills as a comma-separated list.
5. Enter your daily study capacity.
6. Enter the skills you have completed so far.
7. Compare your selected career with another role.

Example skill input:

```text
Python, SQL, Excel, Pandas
```

Skill names are matched without regard to capitalization.

## How It Works

- Career and skill requirements are loaded from `data/roles.csv`.
- Required skills are matched against the user's input.
- Missing skills are sorted by `High`, `Medium`, and `Low` priority.
- Remaining study time is calculated from the estimated hours for missing skills.
- Study duration is estimated from the user's hours of study per day.
- Progress is calculated from the skills marked as completed.
- Career readiness is the average of initial skill match and learning progress.
- Readiness statuses are:
  - `Job Ready`: 80% or higher
  - `Intermediate`: 60% to 79.99%
  - `Beginner`: below 60%

## Project Structure

```text
Skill-Gap-Analyzer-/
├── main2.py          # Interactive CLI application
├── user_manager.py   # CSV user loading and progress persistence
├── requirements.txt  # Python dependencies
├── data/
│   ├── roles.csv     # Career roles, required skills, hours, and priorities
│   └── users.csv     # Saved user progress
└── README.md
```

## User Data

The application stores progress in `data/users.csv` automatically. If the file does not exist, `user_manager.py` creates it.

Each saved record includes:

- Username
- Career
- Skill match percentage
- Learning progress
- Remaining study hours
- Readiness status
- Analysis date

Do not add or edit a user record while the application is running.

## Adding Career Roles

Add or update role requirements in `data/roles.csv`. Each row must use the following columns:

```text
Role,Skill,Category,Hours,Priority
```

`Priority` should be `High`, `Medium`, or `Low`. The application calculates priorities using this ordering.
