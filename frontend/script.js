function getPriorityClass(score) {
    if (score >= 120) return "priority-high";
    if (score >= 80) return "priority-medium";
    return "priority-low";
}

function displayResults(tasks) {
    const resultsDiv = document.getElementById("results");
    resultsDiv.innerHTML = "";

    if (!tasks || tasks.length === 0) {
        resultsDiv.innerHTML = "<p>No tasks found.</p>";
        return;
    }

    tasks.forEach(task => {
        const card = document.createElement("div");
        card.className = "task-card " + getPriorityClass(task.score);

        const title = document.createElement("div");
        title.className = "task-title";
        title.textContent = `${task.rank ? task.rank + ". " : ""}${task.title}`;

        const meta = document.createElement("div");
        meta.className = "meta";
        meta.innerHTML = `
            Due: ${task.due_date || "N/A"} |
            Importance: ${task.importance} |
            Estimated Hours: ${task.estimated_hours} |
            Score: ${task.score}
        `;

        card.appendChild(title);
        card.appendChild(meta);

        if (task.reason) {
            const reason = document.createElement("div");
            reason.className = "meta";
            reason.textContent = task.reason;
            card.appendChild(reason);
        }

        resultsDiv.appendChild(card);
    });
}

async function analyzeTasks() {
    const taskInput = document.getElementById("taskInput").value;

    let tasks;
    try {
        tasks = JSON.parse(taskInput);
    } catch (e) {
        alert("Invalid JSON! Please fix and try again.");
        return;
    }

    try {
        const response = await fetch("/api/tasks/analyze/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(tasks),
        });

        if (!response.ok) {
            const err = await response.json();
            alert("Error: " + (err.detail || response.statusText));
            return;
        }

        const data = await response.json();
        displayResults(data);
    } catch (error) {
        console.error(error);
        alert("Failed to call backend. Is the Django server running?");
    }
}

async function suggestToday() {
    try {
        const response = await fetch("/api/tasks/suggest/");
        const data = await response.json();

        const resultsDiv = document.getElementById("results");
        resultsDiv.innerHTML = "";

        const msg = document.createElement("p");
        msg.textContent = data.message || "Top suggestions:";
        resultsDiv.appendChild(msg);

        displayResults(data.tasks || []);
    } catch (error) {
        console.error(error);
        alert("Failed to fetch suggestions. Check server.");
    }
}
