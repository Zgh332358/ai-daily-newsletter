"""Windows Task Scheduler manager for AI newsletter jobs.

Usage examples:
  python schedule_manager.py install --mode tri_daily --time 09:00 --task-name AI-Newsletter-3Day
  python schedule_manager.py install --mode weekly --time 10:30 --weekday MON --task-name AI-Newsletter-Weekly
  python schedule_manager.py show --task-name AI-Newsletter-3Day
  python schedule_manager.py remove --task-name AI-Newsletter-Weekly
  python schedule_manager.py run-once --mode weekly
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from config.settings import Settings


VALID_WEEKDAYS = {"MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"}


def read_input(prompt: str) -> Optional[str]:
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled.")
        return None


def normalize_mode(mode: str) -> str:
    raw = (mode or "").strip().lower()
    alias = {
        "daily": "daily",
        "day": "daily",
        "tri_daily": "tri_daily",
        "three_day": "tri_daily",
        "3day": "tri_daily",
        "3-day": "tri_daily",
        "weekly": "weekly",
        "week": "weekly",
    }
    return alias.get(raw, "daily")


def validate_time(value: str) -> str:
    if not re.match(r"^\d{2}:\d{2}$", value):
        raise ValueError(f"Invalid time '{value}', expected HH:MM")
    hour, minute = value.split(":")
    h = int(hour)
    m = int(minute)
    if h < 0 or h > 23 or m < 0 or m > 59:
        raise ValueError(f"Invalid time '{value}', expected HH:MM in 24-hour format")
    return f"{h:02d}:{m:02d}"


def default_window_days(mode: str) -> int:
    if mode == "tri_daily":
        return 3
    if mode == "weekly":
        return 7
    return 2


def build_task_action(
    workdir: Path,
    python_path: str,
    mode: str,
    window_days: int,
    log_name: str = "logs/run_schedule.log",
) -> str:
    # Keep action in one cmd command so Task Scheduler can execute directly.
    log_file = workdir / log_name
    log_file.parent.mkdir(parents=True, exist_ok=True)
    return (
        f'cmd /c "cd /d \\"{workdir}\\" && '
        f"set REPORT_MODE={mode} && "
        f"set REPORT_WINDOW_DAYS={window_days} && "
        f'\\"{python_path}\\" main.py >> \\"{log_file}\\" 2>&1"'
    )


def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def create_task(
    task_name: str,
    mode: str,
    time_str: str,
    weekday: str,
    python_path: str,
    window_days: Optional[int] = None,
) -> int:
    if os.name != "nt":
        print("Task Scheduler is only available on Windows.")
        return 2

    mode = normalize_mode(mode)
    time_str = validate_time(time_str)
    weekday = weekday.upper()
    if weekday not in VALID_WEEKDAYS:
        raise ValueError(f"Invalid weekday '{weekday}', expected one of {sorted(VALID_WEEKDAYS)}")
    if window_days is None or window_days <= 0:
        window_days = default_window_days(mode)

    workdir = Path(__file__).resolve().parent
    action = build_task_action(workdir, python_path, mode, window_days)

    cmd = [
        "schtasks",
        "/Create",
        "/F",
        "/TN",
        task_name,
        "/TR",
        action,
        "/ST",
        time_str,
    ]
    if mode == "weekly":
        cmd.extend(["/SC", "WEEKLY", "/D", weekday])
    elif mode == "tri_daily":
        cmd.extend(["/SC", "DAILY", "/MO", "3"])
    else:
        cmd.extend(["/SC", "DAILY", "/MO", "1"])

    code, out, err = run_cmd(cmd)
    if code != 0:
        print("Create task failed.")
        if out:
            print(out)
        if err:
            print(err)
        return code

    print(f"Task installed: {task_name}")
    print(f"Mode: {mode}, Time: {time_str}, Weekday: {weekday}, Window days: {window_days}")
    print(f"Action: {action}")
    return 0


def remove_task(task_name: str) -> int:
    if os.name != "nt":
        print("Task Scheduler is only available on Windows.")
        return 2
    code, out, err = run_cmd(["schtasks", "/Delete", "/TN", task_name, "/F"])
    if code != 0:
        print("Remove task failed.")
        if out:
            print(out)
        if err:
            print(err)
        return code
    print(f"Task removed: {task_name}")
    return 0


def show_task(task_name: str) -> int:
    if os.name != "nt":
        print("Task Scheduler is only available on Windows.")
        return 2
    code, out, err = run_cmd(["schtasks", "/Query", "/TN", task_name, "/V", "/FO", "LIST"])
    if code != 0:
        print("Query task failed.")
        if out:
            print(out)
        if err:
            print(err)
        return code
    print(out)
    return 0


def run_once(mode: str, window_days: Optional[int]) -> int:
    mode = normalize_mode(mode)
    if window_days is None or window_days <= 0:
        window_days = default_window_days(mode)
    os.environ["REPORT_MODE"] = mode
    os.environ["REPORT_WINDOW_DAYS"] = str(window_days)
    workdir = Path(__file__).resolve().parent
    code = subprocess.call([sys.executable, "main.py"], cwd=str(workdir))
    return int(code)


def choose(prompt: str, options: List[Tuple[str, str]], default_key: str) -> str:
    mapping = {key: label for key, label in options}
    index_to_key = {str(i): key for i, (key, _label) in enumerate(options, start=1)}

    while True:
        print()
        print(prompt)
        for i, (key, label) in enumerate(options, start=1):
            suffix = " (default)" if key == default_key else ""
            print(f"  {i}. {label}{suffix}")

        raw_in = read_input("Select: ")
        if raw_in is None:
            return default_key
        raw = raw_in.strip()
        if not raw:
            return default_key
        if raw in index_to_key:
            return index_to_key[raw]
        raw_lower = raw.lower()
        for key in mapping:
            if raw_lower == key.lower():
                return key
        print("Invalid selection, please try again.")


def prompt_time(default_time: str) -> str:
    while True:
        raw_in = read_input(f"Run time HH:MM [{default_time}]: ")
        if raw_in is None:
            return default_time
        raw = raw_in.strip()
        if not raw:
            return default_time
        try:
            return validate_time(raw)
        except ValueError as e:
            print(str(e))


def prompt_weekday(default_weekday: str) -> str:
    default_weekday = default_weekday.upper()
    while True:
        raw_in = read_input(f"Weekday MON..SUN [{default_weekday}]: ")
        if raw_in is None:
            return default_weekday
        raw = raw_in.strip().upper()
        if not raw:
            return default_weekday
        if raw in VALID_WEEKDAYS:
            return raw
        print(f"Invalid weekday '{raw}', expected one of {sorted(VALID_WEEKDAYS)}")


def prompt_int(label: str, default_value: int) -> int:
    while True:
        raw_in = read_input(f"{label} [{default_value}]: ")
        if raw_in is None:
            return default_value
        raw = raw_in.strip()
        if not raw:
            return default_value
        if raw.isdigit() and int(raw) >= 0:
            return int(raw)
        print("Please input a non-negative integer.")


def confirm(message: str, default_yes: bool = True) -> bool:
    hint = "[Y/n]" if default_yes else "[y/N]"
    raw_in = read_input(f"{message} {hint}: ")
    if raw_in is None:
        return False
    raw = raw_in.strip().lower()
    if not raw:
        return default_yes
    return raw in ("y", "yes")


def default_task_name(mode: str) -> str:
    if mode == "tri_daily":
        return "AI-Newsletter-3Day"
    if mode == "weekly":
        return "AI-Newsletter-Weekly"
    return "AI-Newsletter-Daily"


def wizard() -> int:
    if not sys.stdin.isatty():
        print("No interactive terminal detected. Use explicit subcommands, e.g. `run-once` or `install`.")
        return 1

    print("AI Newsletter Wizard")
    mode = choose(
        "Choose report mode:",
        [("daily", "Daily"), ("tri_daily", "Tri-daily (every 3 days)"), ("weekly", "Weekly")],
        default_key=Settings.get_report_mode(),
    )
    action = choose(
        "Choose action:",
        [("run-once", "Run once now"), ("install", "Install/Update scheduled task"), ("show", "Show task"), ("remove", "Remove task")],
        default_key="run-once",
    )

    if action == "run-once":
        window = prompt_int("Report window days (0=auto)", 0)
        print(f"Run once with mode={mode}, window_days={window or 'auto'}")
        if not confirm("Continue?", True):
            print("Cancelled.")
            return 0
        return run_once(mode=mode, window_days=(window if window > 0 else None))

    task_name_default = default_task_name(mode)
    task_name_input = read_input(f"Task name [{task_name_default}]: ")
    if task_name_input is None:
        print("Cancelled.")
        return 0
    task_name = task_name_input.strip() or task_name_default

    if action == "show":
        return show_task(task_name=task_name)
    if action == "remove":
        if not confirm(f"Delete task '{task_name}'?", False):
            print("Cancelled.")
            return 0
        return remove_task(task_name=task_name)

    # install
    time_str = prompt_time(Settings.SCHEDULE_TIME)
    weekday = Settings.SCHEDULE_WEEKDAY
    if mode == "weekly":
        weekday = prompt_weekday(Settings.SCHEDULE_WEEKDAY)
    window = prompt_int("Report window days (0=auto)", 0)
    python_path_input = read_input(f"Python path [{Settings.SCHEDULE_PYTHON_PATH}]: ")
    if python_path_input is None:
        print("Cancelled.")
        return 0
    python_path = python_path_input.strip() or Settings.SCHEDULE_PYTHON_PATH

    print(
        f"Install task: name={task_name}, mode={mode}, time={time_str}, "
        f"weekday={weekday}, window_days={window or 'auto'}, python={python_path}"
    )
    if not confirm("Continue?", True):
        print("Cancelled.")
        return 0

    return create_task(
        task_name=task_name,
        mode=mode,
        time_str=time_str,
        weekday=weekday,
        python_path=python_path,
        window_days=(window if window > 0 else None),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage schedule for AI newsletter generation.")
    sub = parser.add_subparsers(dest="cmd", required=False)

    def add_common_args(p: argparse.ArgumentParser) -> None:
        p.add_argument("--mode", default=Settings.SCHEDULE_MODE, choices=["daily", "tri_daily", "weekly"])
        p.add_argument("--time", default=Settings.SCHEDULE_TIME, help="HH:MM 24-hour format")
        p.add_argument("--weekday", default=Settings.SCHEDULE_WEEKDAY, help="MON..SUN, used for weekly mode")
        p.add_argument("--task-name", default=Settings.SCHEDULE_TASK_NAME)
        p.add_argument("--python-path", default=Settings.SCHEDULE_PYTHON_PATH)
        p.add_argument("--window-days", type=int, default=0, help="Override REPORT_WINDOW_DAYS for scheduled run")

    p_install = sub.add_parser("install", help="Create or update a scheduled task")
    add_common_args(p_install)

    p_remove = sub.add_parser("remove", help="Delete a scheduled task")
    p_remove.add_argument("--task-name", default=Settings.SCHEDULE_TASK_NAME)

    p_show = sub.add_parser("show", help="Show details of a scheduled task")
    p_show.add_argument("--task-name", default=Settings.SCHEDULE_TASK_NAME)

    p_run = sub.add_parser("run-once", help="Run once immediately with a report mode")
    p_run.add_argument(
        "--mode",
        default=None,
        choices=["daily", "tri_daily", "weekly"],
        help="Report mode. If omitted in terminal, you'll be asked interactively.",
    )
    p_run.add_argument("--window-days", type=int, default=0)
    p_run.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation prompt before running main.py",
    )

    sub.add_parser("wizard", help="Interactive wizard")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.cmd in (None, "wizard"):
        return wizard()
    if args.cmd == "install":
        window_days = args.window_days if args.window_days > 0 else None
        return create_task(
            task_name=args.task_name,
            mode=args.mode,
            time_str=args.time,
            weekday=args.weekday,
            python_path=args.python_path,
            window_days=window_days,
        )
    if args.cmd == "remove":
        return remove_task(task_name=args.task_name)
    if args.cmd == "show":
        return show_task(task_name=args.task_name)
    if args.cmd == "run-once":
        cli_args = sys.argv[2:]
        mode_explicit = any(arg == "--mode" or arg.startswith("--mode=") for arg in cli_args)
        mode = args.mode
        if sys.stdin.isatty() and not mode_explicit:
            mode = choose(
                "Choose report mode for this run:",
                [("daily", "Daily"), ("tri_daily", "Tri-daily (every 3 days)"), ("weekly", "Weekly")],
                default_key=Settings.get_report_mode(),
            )
        if not mode:
            mode = Settings.get_report_mode()

        window_days = args.window_days if args.window_days > 0 else None
        if not args.yes and sys.stdin.isatty():
            mode = normalize_mode(mode)
            show_window = window_days if window_days is not None else "auto"
            print(f"About to run newsletter generation: mode={mode}, window_days={show_window}")
            if not confirm("Continue?", True):
                print("Cancelled.")
                return 0
        return run_once(mode=mode, window_days=window_days)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
