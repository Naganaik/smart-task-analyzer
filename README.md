# Smart Task Analyzer 
# Smart Task Analyzer

## 1. Overview

This project is a mini task management system that helps users decide what to work on first.
It scores each task based on urgency (due date), importance, effort, and dependencies, then
returns the tasks sorted by priority.

Tech stack: Python, Django, HTML, CSS, JavaScript.

## 2. Setup Instructions

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
cd YOUR-REPO-NAME

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # on Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py migrate

# 5. Start server
python manage.py runserver
