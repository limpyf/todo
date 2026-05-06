import logging
from datetime import datetime
from task import Task, PRIORITY_ORDER
from storage import Storage

logger = logging.getLogger(__name__)


class TaskManager:
    def __init__(self, storage: Storage):
        self.storage = storage
        self.tasks: list[Task] = storage.load()

    def add(self, title: str, priority: str = "medium", due: str | None = None) -> Task:
        if priority not in PRIORITY_ORDER:
            raise ValueError(f"Priority must be one of {list(PRIORITY_ORDER.keys())}")

        if due:
            try:
                datetime.strptime(due, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Due must be YYYY-MM-DD")

        new_id = max((t.id for t in self.tasks), default=0) + 1
        task = Task(id=new_id, title=title, priority=priority, due=due)

        self.tasks.append(task)
        self._save()

        logger.info(f"Added task #{new_id}")
        return task

    def delete(self, task_id: int) -> Task:
        task = self._get_by_id(task_id)
        self.tasks.remove(task)
        self._save()
        return task

    def mark_done(self, task_id: int) -> Task:
        task = self._get_by_id(task_id)

        if task.done:
            raise ValueError(f"Task #{task_id} already done")

        task.done = True
        self._save()
        return task

    def filter(self, status=None, priority=None, keyword=None):
        result = self.tasks

        if status == "done":
            result = [t for t in result if t.done]
        elif status == "pending":
            result = [t for t in result if not t.done]

        if priority:
            if priority not in PRIORITY_ORDER:
                raise ValueError(f"Priority must be one of {list(PRIORITY_ORDER.keys())}")
            result = [t for t in result if t.priority == priority]

        if keyword:
            kw = keyword.lower()
            result = [t for t in result if kw in t.title.lower()]

        return result

    def sort(self, tasks, by="id"):
        if by == "priority":
            return sorted(tasks, key=lambda t: PRIORITY_ORDER[t.priority])
        if by == "due":
            return sorted(tasks, key=lambda t: (t.due_date is None, t.due_date))
        return sorted(tasks, key=lambda t: t.id)

    def check_deadlines(self):
        return [t for t in self.tasks if t.is_overdue]

    def export_csv(self, output_path: str):
        import csv

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "title", "priority", "due", "done", "created_at"])

            for t in self.tasks:
                writer.writerow([
                    t.id,
                    t.title,
                    t.priority,
                    t.due,
                    t.done,
                    t.created_at,
                ])

        return output_path

    def _get_by_id(self, task_id: int) -> Task:
        for t in self.tasks:
            if t.id == task_id:
                return t
        raise ValueError(f"Task {task_id} not found")

    def _save(self):
        self.storage.save(self.tasks)