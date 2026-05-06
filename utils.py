from datetime import datetime

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLOR = True
except ImportError:
    COLOR = False

    class _Dummy:
        def __getattr__(self, _):
            return ""

    Fore = Style = _Dummy()


PRIORITY_COLOR = {
    "high": Fore.RED,
    "medium": Fore.YELLOW,
    "low": Fore.GREEN,
}

PRIORITY_ICON = {"high": "🔴", "medium": "🟡", "low": "🟢"}


def colored(text: str, color: str) -> str:
    return f"{color}{text}{Style.RESET_ALL}" if COLOR else text


def fmt_priority(priority: str) -> str:
    icon = PRIORITY_ICON.get(priority, "⚪")
    label = priority.upper().ljust(6)
    return f"{icon} {colored(label, PRIORITY_COLOR.get(priority, ''))}"


def fmt_status(done: bool) -> str:
    return colored("DONE", Fore.CYAN) if done else colored("PENDING", Fore.WHITE)


def fmt_due(due: str | None, is_overdue: bool) -> str:
    if not due:
        return "-"

    if is_overdue:
        return colored(due, Fore.RED)

    try:
        days_left = (datetime.strptime(due, "%Y-%m-%d").date() - datetime.now().date()).days
        if days_left == 0:
            return colored(f"{due} (today)", Fore.YELLOW)
        if days_left == 1:
            return colored(f"{due} (tomorrow)", Fore.YELLOW)
    except ValueError:
        pass

    return due


def print_tasks(tasks) -> None:
    if not tasks:
        print("No tasks found")
        return

    header = f"{'ID':<4} {'STATUS':<10} {'PRIORITY':<14} {'DEADLINE':<18} TITLE"
    print(header)
    print("-" * 70)

    for t in tasks:
        print(
            f"{str(t.id):<4} "
            f"{fmt_status(t.done):<10} "
            f"{fmt_priority(t.priority):<14} "
            f"{fmt_due(t.due, t.is_overdue):<18} "
            f"{t.title}"
        )

    print("-" * 70)
    print(f"Total: {len(tasks)} tasks")


def print_success(msg: str) -> None:
    print(colored(f"[OK] {msg}", Fore.GREEN))


def print_error(msg: str) -> None:
    print(colored(f"[ERROR] {msg}", Fore.RED))


def print_info(msg: str) -> None:
    print(colored(f"[INFO] {msg}", Fore.CYAN))