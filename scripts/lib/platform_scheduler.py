#!/usr/bin/env python3
"""One user-level schedule for a runtime job on Linux, macOS and Windows.

A job runs one command daily at a fixed time in a named zone. The same
operations exist on each operating system: plan, install, status, run once,
disable and remove. Linux uses a systemd user timer, macOS a user
LaunchAgent and Windows a Task Scheduler task. Every operation acts only on
the job's own name and files, so it never touches another user job.

The run itself owns its cursor and idempotency: a missed or repeated firing
analyzes only the slots still due, so firing time need not be exact.
launchd and Task Scheduler take host-local times; the daily time is converted
at install, and a host zone change needs a reinstall. No backend may run two
copies at once: a oneshot service, a single launchd job and `IgnoreNew`.
launchd has no run time limit, so there the run's own timeouts bound it.
"""

from dataclasses import dataclass
from datetime import datetime
from html import escape as _html_escape
import os
from pathlib import Path
import platform as host
import plistlib
import re
import subprocess
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


@dataclass(frozen=True)
class Job:
    name: str
    description: str
    argv: tuple[str, ...]
    working_dir: str
    hour: int
    minute: int
    zone: str
    timeout: int
    path_dirs: tuple[str, ...] = ()


OPERATIONS = ("install", "status", "run-once", "disable", "remove")
SUFFIXES = {
    "systemd": (".service", ".timer"),
    "launchd": (".plist",),
    "schtasks": (".xml",),
}


class SchedulerError(RuntimeError):
    """A scheduler command failed or no scheduler exists on this host."""


def backend(system: str | None = None) -> str | None:
    """The scheduler this host offers, or None."""
    system = system or host.system()
    if system == "Linux":
        return "systemd"  # a missing systemctl fails when a command runs
    if system == "Darwin":
        return "launchd"
    if system == "Windows":
        return "schtasks"
    return None


def local_time(job: Job, zone: str | None = None) -> tuple[int, int]:
    """The job's daily time in the host zone (launchd and Task Scheduler).

    It is today's offset: across a daylight-saving change in either zone the
    firing hour drifts until a reinstall; the run's cursor keeps it correct.
    """
    try:
        today = datetime.now(ZoneInfo(job.zone))
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise SchedulerError(f"time zone data is missing for {job.zone}") from error
    moment = today.replace(hour=job.hour, minute=job.minute, second=0, microsecond=0)
    local = moment.astimezone(ZoneInfo(zone) if zone else None)
    return local.hour, local.minute


def escape(value: str) -> str:
    """Escape XML text content; quotes stay literal, as in element text."""
    return _html_escape(value, quote=False)


def _spec(value: str) -> str:
    """Escape systemd specifiers, which every unit setting expands."""
    return value.replace("%", "%%")


def _quoted(value: str, variables: bool) -> str:
    """Quote a value for a setting that splits words; ExecStart also expands `$`."""
    value = _spec(value).replace("\\", "\\\\").replace('"', '\\"')
    return '"' + (value.replace("$", "$$") if variables else value) + '"'


def systemd_files(job: Job) -> dict[str, str]:
    path = "PATH=" + ":".join(dict.fromkeys(job.path_dirs))
    # Plain words stay bare; anything else is quoted, so no argument splits.
    command = " ".join(
        part if index > 1 and re.fullmatch(r"[\w./=-]+", part) else _quoted(part, True)
        for index, part in enumerate(job.argv)
    )
    service = (
        f"[Unit]\nDescription={_spec(job.description)}\n\n"
        f"[Service]\nType=oneshot\nWorkingDirectory={_spec(job.working_dir)}\n"
        f"Environment={_quoted(path, False)}\n"
        f"ExecStart={command}"
        f"\nTimeoutStartSec={job.timeout}\nNice=10\n"
    )  # fmt: skip
    timer = (
        f"[Unit]\nDescription=Daily {_spec(job.description[0].lower() + job.description[1:])}\n\n"
        f"[Timer]\nOnCalendar=*-*-* {job.hour:02d}:{job.minute:02d}:00 {job.zone}\n"
        "Persistent=true\nAccuracySec=1min\n\n[Install]\nWantedBy=timers.target\n"
    )  # fmt: skip
    return {f"{job.name}.service": service, f"{job.name}.timer": timer}


def launchd_files(job: Job, zone: str | None = None) -> dict[str, str]:
    hour, minute = local_time(job, zone)
    plist = {
        "Label": job.name,
        "ProgramArguments": list(job.argv),
        "WorkingDirectory": job.working_dir,
        "EnvironmentVariables": {"PATH": ":".join(dict.fromkeys(job.path_dirs))},
        "StartCalendarInterval": {"Hour": hour, "Minute": minute},
        "ProcessType": "Background",
        "RunAtLoad": False,
    }
    return {f"{job.name}.plist": plistlib.dumps(plist).decode("utf-8")}


def schtasks_files(job: Job, zone: str | None = None) -> dict[str, str]:
    hour, minute = local_time(job, zone)
    arguments = subprocess.list2cmdline(job.argv[1:])
    task = (
        '<?xml version="1.0" encoding="UTF-16"?>\n'
        '<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">\n'
        f"  <RegistrationInfo><Description>{escape(job.description)}</Description></RegistrationInfo>\n"
        "  <Triggers><CalendarTrigger>"
        f"<StartBoundary>2026-01-01T{hour:02d}:{minute:02d}:00</StartBoundary>"
        "<ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>"
        "</CalendarTrigger></Triggers>\n"
        "  <Principals><Principal><LogonType>InteractiveToken</LogonType>"
        "<RunLevel>LeastPrivilege</RunLevel></Principal></Principals>\n"
        "  <Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>"
        f"<ExecutionTimeLimit>PT{job.timeout}S</ExecutionTimeLimit>"
        "<StartWhenAvailable>true</StartWhenAvailable></Settings>\n"
        f"  <Actions><Exec><Command>{escape(job.argv[0])}</Command>"
        f"<Arguments>{escape(arguments)}</Arguments>"
        f"<WorkingDirectory>{escape(job.working_dir)}</WorkingDirectory></Exec></Actions>\n"
        "</Task>\n"
    )  # fmt: skip
    return {f"{job.name}.xml": task}


def directory(kind: str) -> Path:
    if kind == "systemd":
        base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
        return Path(base) / "systemd/user"
    if kind == "launchd":
        return Path.home() / "Library/LaunchAgents"
    return Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "workspace-tasks"


def commands(job: Job, kind: str, operation: str) -> list[list[str]]:
    """The scheduler commands one operation runs, in order."""
    if kind == "systemd":
        unit = f"{job.name}.timer"
        ctl = ["systemctl", "--user"]
        return {
            "install": [[*ctl, "daemon-reload"], [*ctl, "enable", "--now", unit]],
            "status": [[*ctl, "show", unit, "--property=ActiveState,UnitFileState"]],
            "run-once": [[*ctl, "start", f"{job.name}.service"]],
            "disable": [[*ctl, "disable", "--now", unit]],
            "remove": [[*ctl, "disable", "--now", unit]],
            "reload": [[*ctl, "daemon-reload"]],
        }[operation]
    if kind == "launchd":
        domain = f"gui/{os.getuid()}" if hasattr(os, "getuid") else "gui/0"
        plist = str(directory(kind) / f"{job.name}.plist")
        target = f"{domain}/{job.name}"
        # A reinstall boots the old copy out first; disabling also keeps it
        # from loading again at the next login.
        return {
            "install": [
                ["launchctl", "enable", target],
                ["launchctl", "bootout", target],
                ["launchctl", "bootstrap", domain, plist],
            ],
            "status": [["launchctl", "print", target]],
            "run-once": [["launchctl", "kickstart", target]],
            "disable": [
                ["launchctl", "disable", target],
                ["launchctl", "bootout", target],
            ],
            "remove": [["launchctl", "bootout", target]],
            "reload": [],
        }[operation]
    xml = str(directory(kind) / f"{job.name}.xml")
    return {
        "install": [["schtasks", "/Create", "/TN", job.name, "/XML", xml, "/F"]],
        "status": [["schtasks", "/Query", "/TN", job.name, "/FO", "LIST"]],
        "run-once": [["schtasks", "/Run", "/TN", job.name]],
        "disable": [["schtasks", "/Change", "/TN", job.name, "/DISABLE"]],
        "remove": [["schtasks", "/Delete", "/TN", job.name, "/F"]],
        "reload": [],
    }[operation]


def files(job: Job, kind: str) -> dict[str, str]:
    return {
        "systemd": systemd_files,
        "launchd": launchd_files,
        "schtasks": schtasks_files,
    }[kind](job)


def _run(argv: list[str], runner) -> subprocess.CompletedProcess:
    try:
        result = runner(argv, capture_output=True, text=True, check=False, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise SchedulerError(f"{argv[0]} could not run: {error}") from error
    if result.returncode:
        raise SchedulerError(f"{argv[0]} failed: {(result.stderr or '').strip()}")
    return result


def operate(job: Job, operation: str, kind: str | None = None, runner=None) -> dict:
    """Run one operation for `job`; touch only its own files and name."""
    runner = runner or subprocess.run
    kind = kind or backend()
    if kind is None:
        raise SchedulerError("no supported user scheduler on this host")
    base = directory(kind)
    if operation == "install":
        written = files(job, kind)
        base.mkdir(parents=True, exist_ok=True)
        for name, text in written.items():
            encoding = "utf-16" if kind == "schtasks" else "utf-8"
            (base / name).write_text(text, encoding=encoding)
    # Removal is best effort: an unloaded job still loses its files.
    # A reinstall's boot-out of an unloaded job is expected to fail.
    tolerated = operation == "remove" or (operation == "install" and kind == "launchd")
    output = []
    for argv in commands(job, kind, operation):
        try:
            output.append(_run(argv, runner).stdout)
        except SchedulerError:
            if not tolerated or argv[1:2] == ["bootstrap"]:
                raise
    if operation == "remove":
        for name in (f"{job.name}{suffix}" for suffix in SUFFIXES[kind]):
            (base / name).unlink(missing_ok=True)
        for argv in commands(job, kind, "reload"):
            try:
                _run(argv, runner)
            except SchedulerError:
                pass
    return {"job": job.name, "backend": kind, "operation": operation, "output": output}
