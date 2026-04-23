import json
import logging
from pathlib import Path
from task import Task

logger = logging.getLogger(__name__)

DEFAULT_PATH = Path.home() / ".todo_tasks.json"


class Storage:
    def __init__(self, filepath: Path = DEFAULT_PATH):
        self.filepath = filepath

    def load(self) -> List[Task]:
        if not self.filepath.exists():
            logger.debug(f"File {self.filepath} does not exist")
            return []
        try:
            with open(self.filepath, encoding="utf-8") as f:
                data = json.load(f)
            tasks = [Task.from_json(task) for task in data]
            logger.info(f"Loaded {len(tasks)} tasks from {self.filepath}")
            return tasks
        except (json.JSONDecodeError, KeyError) as ecx:
            logger.error(f"Error parsing {self.filepath}: {ecx}")
            return []

    def save(self, tasks: List[Task]) -> None:
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in tasks], f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(tasks)} tasks to {self.filepath}")
        except OSError as exc:
            logger.error(f"Error saving tasks to {self.filepath}: {exc}")
            raise