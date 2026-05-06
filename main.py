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
        print_success(f"Task #{task.id} added: \"{task.title}\"")
        if task.due:
            print_info(f"Deadline: {task.due}  |  Priority: {task.priority}")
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

    overdue = [t for t in tasks if t.is_overdue]
    if overdue:
        from colorama import Fore
        print(colored(f"\n  ⚠  Overdue tasks: {len(overdue)}\n", Fore.RED))

    print_tasks(tasks)


def cmd_done(args):
    try:
        task = manager.mark_done(args.id)
        print_success(f"Task #{task.id} marked as done: \"{task.title}\"")
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_delete(args):
    try:
        task = manager.delete(args.id)
        print_success(f"Task #{task.id} deleted: \"{task.title}\"")
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_deadlines(args):
    overdue = manager.check_deadlines()
    if not overdue:
        print_success("No overdue tasks 🎉")
    else:
        print_error(f"Overdue tasks: {len(overdue)}")
        print_tasks(overdue)


def cmd_export(args):
    try:
        path = manager.export_csv(args.output)
        print_success(f"Export complete: {path}")
    except OSError as e:
        print_error(str(e))
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo",
        description="📝  CLI task manager",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", help='Task title (use quotes)')
    p_add.add_argument(
        "--priority", "-p",
        choices=["low", "medium", "high"],
        default="medium",
        help="Task priority (default: medium)",
    )
    p_add.add_argument(
        "--due", "-d",
        metavar="YYYY-MM-DD",
        help="Deadline in YYYY-MM-DD format",
    )
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="Show tasks")
    p_list.add_argument(
        "--status", "-s",
        choices=["done", "pending"],
        help="Filter by status",
    )
    p_list.add_argument(
        "--priority", "-p",
        choices=["low", "medium", "high"],
        help="Filter by priority",
    )
    p_list.add_argument(
        "--sort",
        choices=["id", "priority", "due"],
        default="id",
        help="Sort order (default: id)",
    )
    p_list.add_argument(
        "--search", "-q",
        metavar="KEYWORD",
        help="Search by keyword",
    )
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="Mark task as done")
    p_done.add_argument("id", type=int, help="Task ID")
    p_done.set_defaults(func=cmd_done)

    p_del = sub.add_parser("delete", help="Delete task")
    p_del.add_argument("id", type=int, help="Task ID")
    p_del.set_defaults(func=cmd_delete)

    p_dead = sub.add_parser("deadlines", help="Show overdue tasks")
    p_dead.set_defaults(func=cmd_deadlines)

    p_exp = sub.add_parser("export", help="Export tasks to CSV")
    p_exp.add_argument(
        "--output", "-o",
        default="tasks_export.csv",
        help="Output file name (default: tasks_export.csv)",
    )
    p_exp.set_defaults(func=cmd_export)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
