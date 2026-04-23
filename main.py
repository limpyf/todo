import argparse
import logging
import sys
from pathlib import Path
from manager import TaskManager
from storage import Storage
from utils import print_tasks, print_success, print_error, print_info, colored

logging.basicConfig(
    filename=Path.home() / ".todo.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

storage = Storage()
manager = TaskManager(storage)

def cmd_add(args):
    try:
        task = manager.add(
            title=args.title,
            priority=args.priority,
            due=args.due,
        )
        print_success(f"Задача #{task.id} добавлена: «{task.title}»")
        if task.due:
            print_info(f"Дедлайн: {task.due}  |  Приоритет: {task.priority}")
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_list(args):
    try:
        tasks = manager.filter(
            status=args.status,
            priority=args.priority,
            keyword=args.search,
        )
        tasks = manager.sort(tasks, by=args.sort)
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)

    # предупреждения о просроченных
    overdue = [t for t in tasks if t.is_overdue]
    if overdue:
        from colorama import Fore
        print(colored(f"\n  ⚠  Просрочено задач: {len(overdue)}\n", Fore.RED))

    print_tasks(tasks)


def cmd_done(args):
    try:
        task = manager.mark_done(args.id)
        print_success(f"Задача #{task.id} отмечена как выполненная: «{task.title}»")
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_delete(args):
    try:
        task = manager.delete(args.id)
        print_success(f"Задача #{task.id} удалена: «{task.title}»")
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_deadlines(args):
    overdue = manager.check_deadlines()
    if not overdue:
        print_success("Нет просроченных задач 🎉")
    else:
        print_error(f"Просрочено задач: {len(overdue)}")
        print_tasks(overdue)


def cmd_export(args):
    try:
        path = manager.export_csv(args.output)
        print_success(f"Экспорт завершён: {path}")
    except OSError as e:
        print_error(str(e))
        sys.exit(1)


# ─── построение парсера ─────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo",
        description="📝  CLI менеджер задач",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", metavar="<команда>")
    sub.required = True

    # ── add ──────────────────────────────────────────────────────────────────
    p_add = sub.add_parser("add", help="Добавить новую задачу")
    p_add.add_argument("title", help='Название задачи (в кавычках)')
    p_add.add_argument(
        "--priority", "-p",
        choices=["low", "medium", "high"],
        default="medium",
        help="Приоритет задачи (default: medium)",
    )
    p_add.add_argument(
        "--due", "-d",
        metavar="YYYY-MM-DD",
        help="Дедлайн в формате YYYY-MM-DD",
    )
    p_add.set_defaults(func=cmd_add)

    # ── list ─────────────────────────────────────────────────────────────────
    p_list = sub.add_parser("list", help="Показать список задач")
    p_list.add_argument(
        "--status", "-s",
        choices=["done", "pending"],
        help="Фильтр по статусу",
    )
    p_list.add_argument(
        "--priority", "-p",
        choices=["low", "medium", "high"],
        help="Фильтр по приоритету",
    )
    p_list.add_argument(
        "--sort",
        choices=["id", "priority", "due"],
        default="id",
        help="Сортировка (default: id)",
    )
    p_list.add_argument(
        "--search", "-q",
        metavar="KEYWORD",
        help="Поиск по ключевому слову",
    )
    p_list.set_defaults(func=cmd_list)

    # ── done ─────────────────────────────────────────────────────────────────
    p_done = sub.add_parser("done", help="Отметить задачу как выполненную")
    p_done.add_argument("id", type=int, help="ID задачи")
    p_done.set_defaults(func=cmd_done)

    # ── delete ───────────────────────────────────────────────────────────────
    p_del = sub.add_parser("delete", help="Удалить задачу")
    p_del.add_argument("id", type=int, help="ID задачи")
    p_del.set_defaults(func=cmd_delete)

    # ── deadlines ────────────────────────────────────────────────────────────
    p_dead = sub.add_parser("deadlines", help="Показать просроченные задачи")
    p_dead.set_defaults(func=cmd_deadlines)

    # ── export ───────────────────────────────────────────────────────────────
    p_exp = sub.add_parser("export", help="Экспортировать задачи в CSV")
    p_exp.add_argument(
        "--output", "-o",
        default="tasks_export.csv",
        help="Имя выходного файла (default: tasks_export.csv)",
    )
    p_exp.set_defaults(func=cmd_export)

    return parser


# ─── main ───────────────────────────────────────────────────────────────────

def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()