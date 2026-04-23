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
    "high":   Fore.RED,
    "medium": Fore.YELLOW,
    "low":    Fore.GREEN,
}

PRIORITY_ICON = {"high": "🔴", "medium": "🟡", "low": "🟢"}


def colored(text: str, color: str) -> str:
    return f"{color}{text}{Style.RESET_ALL}" if COLOR else text

def fmt_priority(priority: str) -> str:
    icon = PRIORITY_ICON.get(priority, "⚪")
    label = priority.upper().ljust(6)
    return f"{icon} {colored(label, PRIORITY_COLOR.get(priority, ''))}"

def fmt_status(done: bool) -> str:
    return colored("✅ DONE   ", Fore.CYAN) if done else colored("⏳ PENDING", Fore.WHITE)

def fmt_due(due: str | None, is_overdue: bool) -> str:
    if not due:
        return colored("—", Fore.WHITE)
    label = due
    if is_overdue:
        return colored(f"{label}", Fore.RED)
    try:
        days_left = (datetime.strptime(due, "%Y-%m-%d").date() - datetime.now().date()).days
        if days_left == 0:
            return colored(f"🔔 {label} (today!)", Fore.YELLOW)
        if days_left == 1:
            return colored(f"🔔 {label} (tomorrow)", Fore.YELLOW)
    except ValueError:
        pass
    return colored(label, Fore.WHITE)


def print_tasks(tasks) -> None:
    if not tasks:
        print(colored("err", Fore.YELLOW))
        return

    # Header
    header = (
        f"{'ID':<4} {'STATUS':<12} {'PRIORITY':<16} {'DEADLINE':<22} NAME"
    )
    sep = "─" * 80
    print(colored(sep, Fore.WHITE))
    print(colored(header, Fore.WHITE + (Style.BRIGHT if COLOR else "")))
    print(colored(sep, Fore.WHITE))

    for t in tasks:
        row = (
            f"{colored(str(t.id).ljust(4), Fore.MAGENTA)}"
            f" {fmt_status(t.done):<12}"
            f" {fmt_priority(t.priority):<16}"
            f" {fmt_due(t.due, t.is_overdue):<22}"
            f" {t.title}"
        )
        print(row)

    print(colored(sep, Fore.WHITE))
    print(colored(f"  Result: {len(tasks)} tasks", Fore.WHITE))


def print_success(msg: str) -> None:
    print(colored(f"✅  {msg}", Fore.GREEN))


def print_error(msg: str) -> None:
    print(colored(f"❌  {msg}", Fore.RED))


def print_info(msg: str) -> None:
    print(colored(f"ℹ️   {msg}", Fore.CYAN))