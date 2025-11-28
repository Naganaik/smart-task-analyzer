# Create your views here.
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Task
from .scoring import build_reason, calculate_task_score, parse_due_date


def _normalize_task_input(raw: dict, fallback_title: str):
    """Prepare safe task dict from raw JSON."""
    return {
        "title": raw.get("title") or fallback_title,
        "due_date": raw.get("due_date"),
        "importance": raw.get("importance", 5),
        "estimated_hours": raw.get("estimated_hours", 1),
        "dependencies": raw.get("dependencies", []),
    }


@csrf_exempt
@require_http_methods(["POST"])
def analyze_tasks(request):
    """
    POST /api/tasks/analyze/
    Body: JSON array of tasks.
    Returns: sorted list with score + rank.
    """
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"detail": "Invalid JSON body."}, status=400)

    if not isinstance(payload, list):
        return JsonResponse({"detail": "Expected a list of tasks."}, status=400)

    results = []

    for idx, raw in enumerate(payload, start=1):
        if not isinstance(raw, dict):
            continue

        task = _normalize_task_input(raw, fallback_title=f"Task {idx}")
        score = calculate_task_score(task)

        due = parse_due_date(task["due_date"])
        due_str = due.isoformat() if due else None

        results.append({
            "title": task["title"],
            "due_date": due_str,
            "importance": task["importance"],
            "estimated_hours": task["estimated_hours"],
            "dependencies": task["dependencies"],
            "score": score,
        })

    results.sort(key=lambda t: t["score"], reverse=True)

    for i, t in enumerate(results, start=1):
        t["rank"] = i

    return JsonResponse(results, safe=False)


@require_http_methods(["GET"])
def suggest_tasks(request):
    """
    GET /api/tasks/suggest/
    Uses tasks stored in DB and returns top 3 with explanations.
    """
    all_tasks = Task.objects.all()

    scored = []
    for obj in all_tasks:
        raw = {
            "title": obj.title,
            "due_date": obj.due_date,
            "importance": obj.importance,
            "estimated_hours": obj.estimated_hours,
            "dependencies": obj.dependencies,
        }
        score = calculate_task_score(raw)
        reason = build_reason(raw, score)

        scored.append({
            "id": obj.id,
            "title": obj.title,
            "due_date": obj.due_date.isoformat() if obj.due_date else None,
            "importance": obj.importance,
            "estimated_hours": obj.estimated_hours,
            "dependencies": obj.dependencies,
            "score": score,
            "reason": reason,
        })

    scored.sort(key=lambda t: t["score"], reverse=True)
    top3 = scored[:3]

    return JsonResponse({
        "message": "Top 3 tasks for today based on urgency, importance, and effort.",
        "tasks": top3,
    })
