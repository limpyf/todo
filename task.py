from datetime import datetime

from sympy.simplify.hyperexpand import try_lerchphi

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


class Task:
    def __init__(self, id: int, title: str, priority: str = "medium",
        due: str | None = None, done: bool = False, created_at: str | None = None,
    ):
        self.id = id
        self.title = title
        self.priority = priority.lower() if priority else "medium"
        self.due = due
        self.done = done
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority,
            "due": self.due,
            "done": self.done,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Task:
        return cls(
            id=data["id"],
            title=data["title"],
            priority=data.get("priority", "medium"),
            due=data.get("due"),
            done=data.get("done"),
            created_at=data.get("created_at"),
        )

    @property
    def due_date(self) -> datetime | None:
        if self.due:
            try:
                return datetime.strptime(self.due, "%Y-%m-%d")
            except ValueError:
                return None
        return None

    @property
    def is_overdue(self) -> bool:
        if self.due and not self.done:
            return self.due_date.date() < datetime.now().date()
        return False

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self.title}, priority={self.priority}, done={self.done})"