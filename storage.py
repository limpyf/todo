import json
import logging
from pathlib import Path
from typing import List
from task import Task

logger = logging.getLogger(__name__)

DEFAULT_PATH = Path.home() / ".todo_tasks.json"


class Storage:
    def __init__(self, filepath: Path = DEFAULT_PATH):
        self.filepath = filepath

    def load(self) -> List[Task]:
        if not self.filepath.exists():
            return []

        try:
            with open(self.filepath, encoding="utf-8") as f:
                data = json.load(f)
            return [Task.from_dict(t) for t in data]
        except Exception as e:
            logger.error(f"Load error: {e}")
            return []

    def save(self, tasks: List[Task]) -> None:
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in tasks], f, indent=2)