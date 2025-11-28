from datetime import date, datetime


def parse_due_date(value):
    """Accepts string 'YYYY-MM-DD' or date object or None."""
    if value is None:
        return None

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).date()
        except ValueError:
            return None

    return None


def calculate_task_score(task_data: dict) -> int:
    """
    Calculates a priority score for a task.
    Higher score = Higher priority.
    Expected keys:
      - title
      - due_date (date or string or None)
      - importance
      - estimated_hours
      - dependencies
    """
    today = date.today()

    due = parse_due_date(task_data.get("due_date"))
    importance = int(task_data.get("importance") or 5)
    estimated_hours = int(task_data.get("estimated_hours") or 1)
    dependencies = task_data.get("dependencies") or []

    score = 0

    # 1) Urgency
    if due:
        days_until_due = (due - today).days
        if days_until_due < 0:
            score += 100  # overdue
        elif days_until_due <= 1:
            score += 70   # today/tomorrow
        elif days_until_due <= 3:
            score += 50
        elif days_until_due <= 7:
            score += 30
        else:
            score += 10
    else:
        score += 5  # no due date

    # 2) Importance
    score += importance * 5

    # 3) Effort (quick wins)
    if estimated_hours <= 2:
        score += 15
    elif estimated_hours <= 4:
        score += 5
    else:
        score -= 5

    # 4) Dependencies (more deps = slightly lower)
    if dependencies:
        score -= 20

    return score


def build_reason(task_data: dict, score: int) -> str:
    """Human explanation of why this score."""
    parts = []

    due = parse_due_date(task_data.get("due_date"))
    importance = int(task_data.get("importance") or 5)
    estimated_hours = int(task_data.get("estimated_hours") or 1)
    dependencies = task_data.get("dependencies") or []

    if due:
        days = (due - date.today()).days
        if days < 0:
            parts.append(f"Task is overdue by {-days} day(s).")
        elif days == 0:
            parts.append("Task is due today.")
        elif days == 1:
            parts.append("Task is due tomorrow.")
        else:
            parts.append(f"Task is due in {days} day(s).")
    else:
        parts.append("Task has no due date.")

    parts.append(f"Importance is {importance}/10.")

    if estimated_hours <= 2:
        parts.append("This is a quick task.")
    elif estimated_hours <= 4:
        parts.append("This is a medium-length task.")
    else:
        parts.append("This is a long task.")

    if dependencies:
        parts.append(f"Has {len(dependencies)} dependencies, so it might be blocked.")

    parts.append(f"Overall priority score: {score}.")

    return " ".join(parts)
