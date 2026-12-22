"""Writes reports/dashboard.html after every run (pytest plugin).

One self-contained page: totals, results per user type and module, every
scenario, and each failure with its step, screenshot and traceback. Phone
numbers and OTPs of the configured personas are masked.

Step progress is recorded in the test process and travels to the reporting
process through ``report.user_properties``, so it works with and without xdist.
"""

from __future__ import annotations

import base64
import json
import os
import platform
import re
import subprocess
import time
from collections import Counter
from datetime import datetime
from html import escape
from importlib.metadata import version
from pathlib import Path

import pytest
from playwright.sync_api import Page

from config.settings import ROOT_DIR, SETTINGS
from utils.helpers import show_running_step

TEMPLATE = Path(__file__).with_name("dashboard_template.html")
ROLES = {
    "fpo_user": "FPO user",
    "institute_user": "Institute user",
    "self_serve_user": "Self-serve user",
    "common": "Common (login, guests)",
}
# status -> (label, colour)
STATUSES = {
    "passed": ("Passed", "#16A34A"),
    "failed": ("Failed", "#DC2626"),
    "broken": ("Error", "#F59E0B"),
    "known": ("Known issue", "#6A4FB3"),
    "skipped": ("Skipped", "#94A3B8"),
}
HISTORY_LENGTH = 30


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--dashboard",
        default=str(ROOT_DIR / "reports" / "dashboard.html"),
        help="where to write the HTML dashboard",
    )


def pytest_configure(config: pytest.Config) -> None:
    # xdist workers only record steps; the main process writes the page.
    if not hasattr(config, "workerinput"):
        config.pluginmanager.register(Dashboard(config), "nep-dashboard")


# ----- recorded in the test process ------------------------------------------
def _scenario_pages(request: pytest.FixtureRequest) -> list[Page]:
    funcargs = getattr(request.node, "funcargs", {})
    candidates = list(funcargs.values())
    state = funcargs.get("scenario_state")
    if isinstance(state, dict):
        candidates.extend(state.values())

    pages: dict[int, Page] = {}
    for value in candidates:
        if isinstance(value, Page) and not value.is_closed():
            pages[id(value)] = value
    return list(pages.values())


def _highlight_step(request, feature, scenario, step) -> None:
    if not SETTINGS.highlight:
        return
    label = f"{step.keyword.strip()} {step.name}"
    for page in _scenario_pages(request):
        show_running_step(page, feature.name, scenario.name, label)


def pytest_bdd_before_scenario(request, feature, scenario) -> None:
    request.node.stash[_STEPS] = {
        "done": 0,
        "current": "",
        "feature": feature.name,
        "scenario": scenario.name,
    }


def pytest_bdd_before_step(request, feature, scenario, step, step_func) -> None:
    request.node.stash[_STEPS]["current"] = f"{step.keyword} {step.name}"
    _highlight_step(request, feature, scenario, step)


def pytest_bdd_after_step(request, feature, scenario, step, step_func, step_func_args) -> None:
    request.node.stash[_STEPS]["done"] += 1
    _highlight_step(request, feature, scenario, step)


_STEPS = pytest.StashKey[dict]()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call):
    outcome = yield
    report = outcome.get_result()
    template = getattr(getattr(item, "obj", None), "__scenario__", None)
    steps = item.stash.get(_STEPS, {"done": 0, "current": ""})
    info = {
        "name": template.name if template else item.name,
        "module": template.feature.name if template else item.path.stem,
        "steps": len(template.steps) if template else 0,
        "done": steps["done"],
        "step": steps["current"],
        # An assertion that did not hold is a failure; anything else an error.
        "assertion": bool(call.excinfo and call.excinfo.errisinstance(AssertionError)),
    }
    params = re.search(r"\[(.+)\]$", item.name)
    if params:
        info["name"] += f" [{params[1]}]"
    report.user_properties.append(("dashboard", info))


# ----- main process ----------------------------------------------------------
def _mask(text: str) -> str:
    for persona in SETTINGS.personas.values():
        for secret in (persona.phone, persona.otp):
            if secret:
                text = re.sub(rf"(?<!\d){re.escape(secret)}(?!\d)", "****", text)
    return text


def _reason(report) -> str:
    if getattr(report, "wasxfail", None):
        return report.wasxfail
    if isinstance(report.longrepr, tuple):
        return report.longrepr[2].removeprefix("Skipped: ")
    crash = getattr(report.longrepr, "reprcrash", None)
    text = crash.message if crash else str(report.longrepr or "")
    return text.strip().splitlines()[0] if text.strip() else ""


def _category(reason: str, trace: str) -> str:
    if "net::ERR" in reason:
        return "Network"
    if "Timeout" in reason or "element(s) not found" in trace:
        return "Timeout / Element not found"
    if "AssertionError" in reason or reason.startswith("assert"):
        return "Assertion"
    return "Other error"


class Dashboard:
    def __init__(self, config: pytest.Config):
        self.path = Path(config.getoption("--dashboard"))
        self.started = time.time()
        self.results: dict[str, dict] = {}
        self.written = False

    def pytest_runtest_logreport(self, report) -> None:
        info = dict(report.user_properties).get("dashboard")
        if info is None:
            return
        if report.when == "setup":  # a rerun starts over
            self.results[report.nodeid] = {"status": "passed", "time": 0.0, "actual": "Passed"}
        row = self.results.setdefault(
            report.nodeid, {"status": "passed", "time": 0.0, "actual": "Passed"}
        )
        row["time"] += report.duration
        if report.when != "teardown":
            row.update(info)
        if report.outcome == "passed" or (row["status"] != "passed" and report.when == "teardown"):
            return
        row["actual"] = _mask(_reason(report))
        if getattr(report, "wasxfail", None) is not None:
            row["status"] = "known"
        elif report.outcome == "skipped":
            row["status"] = "skipped"
        else:
            row["status"] = "failed" if info["assertion"] and report.when == "call" else "broken"
            row["trace"] = _mask(str(report.longrepr))[-6000:]
            row["category"] = _category(row["actual"], row["trace"])
            row["shots"] = [v for k, v in report.user_properties if k == "screenshot"]

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self) -> None:
        if not self.results:
            return
        rows = []
        for nodeid, row in self.results.items():
            folder = re.search(r"step_defs/(\w+)/", nodeid)
            row["role"] = ROLES.get(folder[1] if folder else "", "Other")
            rows.append(row)
        rows.sort(key=lambda r: (list(ROLES.values()) + ["Other"]).index(r["role"]))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(self._render(rows), encoding="utf-8")
        self.written = True

    def pytest_terminal_summary(self, terminalreporter) -> None:
        if self.written:
            terminalreporter.write_line(f"Dashboard: {self.path}")

    def _history(self, pass_pct: float | None) -> list[float]:
        file = self.path.with_name("dashboard-history.json")
        try:
            history = json.loads(file.read_text())
        except (OSError, ValueError):
            history = []
        if pass_pct is not None:
            history = (history + [round(pass_pct, 1)])[-HISTORY_LENGTH:]
            file.write_text(json.dumps(history))
        return history

    def _render(self, rows: list[dict]) -> str:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        total = Counter(r["status"] for r in rows)
        pct = _pass_pct(total)
        minutes, seconds = divmod(int(time.time() - self.started), 60)
        done, steps = sum(r["done"] for r in rows), sum(r["steps"] for r in rows)
        roles = Counter(r["role"] for r in rows)
        failures = [r for r in rows if r["status"] in ("failed", "broken")]
        categories = Counter(r["category"] for r in failures)

        kpis = _kpi("Total Tests ▸", len(rows), "#0F172A", "all")
        kpis += "".join(_kpi(f"{l} ▸", total[s], c, s) for s, (l, c) in STATUSES.items())
        kpis += _kpi("Steps passed", f"{done}/{steps}", "#0F172A")
        kpis += _kpi("Pass %", _pct(pct), "#0F172A", sub="of executed tests")
        kpis += _kpi("Duration", f"{minutes}m {seconds:02d}s", "#0F172A")

        tabs = '<button class="persona-tab" data-action="role" data-value="all">All users</button>'
        tabs += "".join(
            f'<button class="persona-tab" data-action="role" data-value="{escape(r)}">{escape(r)} ({n})</button>'
            for r, n in roles.items()
        )
        info = {
            "Application URL": SETTINGS.base_url,
            "Environment": SETTINGS.env,
            "Browser": SETTINGS.browser_channel or "chromium (Playwright)",
            "Operating system": platform.platform(),
            "Framework": f"pytest-bdd {version('pytest-bdd')} + Playwright {version('playwright')}",
            "Python": platform.python_version(),
            "Execution type": "CI" if os.getenv("CI") else "Local",
            "Build version": _commit(),
            "Data-changing scenarios": "Enabled" if SETTINGS.allow_destructive else "Skipped",
            "Generated": now,
        }
        personas = "".join(
            f"<tr><td>{escape(p.key)}</td><td>{escape(p.description)}</td>"
            f"<td>{'Configured' if p.configured else 'Not configured'}</td></tr>"
            for p in SETTINGS.personas.values()
        )
        values = {
            "env": escape(SETTINGS.env),
            "now": now,
            "kpis": kpis,
            "tabs": tabs,
            "donut": _donut(total, pct),
            "role_bars": _bars(rows, "role"),
            "legend": "".join(
                f'<span class="lg"><i style="background:{c}"></i>{l} ({total[s]})</span>'
                for s, (l, c) in STATUSES.items()
            ),
            "info": "".join(
                f'<div class="info-cell"><span class="info-k">{k}</span><span class="info-v">{escape(v)}</span></div>'
                for k, v in info.items()
            ),
            "personas": personas,
            "modules": _summary(rows, "module", link=True),
            "users": _summary(rows, "role"),
            "trend": _trend(self._history(pct)),
            "categories": "".join(
                f"<tr><td>{escape(c)}</td><td>{n}</td></tr>" for c, n in categories.most_common()
            ) or '<tr><td colspan="2" class="muted">No failures</td></tr>',
            "filters": "".join(
                f'<button class="filter-btn" data-action="status" data-value="{s}">{l}</button>'
                for s, (l, _) in STATUSES.items()
            ),
            "rows": "".join(_row(i, r) for i, r in enumerate(rows, 1)),
            "failures": "".join(_failure(r) for r in failures) or '<p class="muted">No failures.</p>',
        }
        # One pass, so text inside a result can never be taken for a placeholder.
        return re.sub(
            r"\{\{(\w+)\}\}", lambda m: values[m[1]], TEMPLATE.read_text(encoding="utf-8")
        )


# ----- HTML pieces -----------------------------------------------------------
def _pass_pct(counts: Counter) -> float | None:
    executed = counts["passed"] + counts["failed"] + counts["broken"]
    return 100 * counts["passed"] / executed if executed else None


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.1f}%"


def _commit() -> str:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=ROOT_DIR, capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        return git("rev-parse", "--short", "HEAD") + (
            " + uncommitted changes" if git("status", "--porcelain") else ""
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _kpi(label: str, value, colour: str, status: str = "", sub: str = "") -> str:
    body = f'<div class="kpi-val" style="color:{colour}">{value}</div><div class="kpi-lbl">{label}</div>'
    if sub:
        body += f'<div class="kpi-sub">{sub}</div>'
    if not status:
        return f'<div class="kpi">{body}</div>'
    return f'<a class="kpi kpi-link" href="#detailed" data-action="status" data-value="{status}">{body}</a>'


def _donut(total: Counter, pct: float | None) -> str:
    length, offset, arcs = 2 * 3.14159265 * 72, 0.0, ""
    for status, (_, colour) in STATUSES.items():
        part = length * total[status] / sum(total.values())
        if part:
            arcs += (
                f'<circle cx="90" cy="90" r="72" fill="none" stroke="{colour}" stroke-width="22" '
                f'stroke-dasharray="{part:.2f} {length - part:.2f}" stroke-dashoffset="{-offset:.2f}" '
                'transform="rotate(-90 90 90)"/>'
            )
        offset += part
    text = "n/a" if pct is None else f"{pct:.0f}%"
    return (
        '<svg viewBox="0 0 180 180" width="180" height="180" role="img" aria-label="Result distribution">'
        f'{arcs}<text x="90" y="94" text-anchor="middle" font-size="34" font-weight="800" fill="#0F172A">{text}</text>'
        '<text x="90" y="114" text-anchor="middle" font-size="12" fill="#64748B">PASS</text></svg>'
    )


def _groups(rows: list[dict], key: str) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for row in rows:
        groups.setdefault(row[key], []).append(row)
    return groups


def _bars(rows: list[dict], key: str) -> str:
    html = ""
    for name, group in _groups(rows, key).items():
        counts = Counter(r["status"] for r in group)
        spans = "".join(
            f'<span style="width:{100 * counts[s] / len(group):.1f}%;background:{c}" title="{l}: {counts[s]}"></span>'
            for s, (l, c) in STATUSES.items()
            if counts[s]
        )
        html += (
            f'<div class="barrow"><div class="barlabel" title="{escape(name)}">{escape(name)}</div>'
            f'<div class="bartrack">{spans}</div><div class="barpct">{_pct(_pass_pct(counts))}</div></div>'
        )
    return html


def _summary(rows: list[dict], key: str, link: bool = False) -> str:
    html = ""
    for name, group in _groups(rows, key).items():
        counts, label = Counter(r["status"] for r in group), escape(name)
        if link:
            label = f'<a class="mod-link" href="#detailed" data-action="module" data-value="{label}">{label}</a>'
        cells = "".join(f"<td>{counts[s]}</td>" for s in STATUSES)
        html += (
            f"<tr><td>{label}</td><td>{len(group)}</td><td>{sum(r['steps'] for r in group)}</td>"
            f"{cells}<td><b>{_pct(_pass_pct(counts))}</b></td></tr>"
        )
    return html


def _trend(history: list[float]) -> str:
    if not history:
        return '<p class="muted">No executed tests yet.</p>'
    gap = 584 / max(len(history) - 1, 1)
    points = [(28 + i * gap, 152 - 1.24 * p, p) for i, p in enumerate(history)]
    grid = "".join(
        f'<line x1="28" y1="{152 - 1.24 * p}" x2="612" y2="{152 - 1.24 * p}" stroke="#E2E8F0"/>'
        f'<text x="0" y="{156 - 1.24 * p}" font-size="9" fill="#64748B">{p}%</text>'
        for p in (0, 50, 100)
    )
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in points)
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#C8102E"><title>{p}%</title></circle>'
        for x, y, p in points
    )
    return (
        '<svg viewBox="0 0 640 180" width="100%" height="180" role="img" aria-label="Pass % per run">'
        f'{grid}<polyline points="{line}" fill="none" stroke="#F47920" stroke-width="2.5"/>{dots}</svg>'
    )


def _pill(status: str) -> str:
    return f'<span class="pill pill-{status}">{STATUSES[status][0]}</span>'


def _row(number: int, r: dict) -> str:
    return (
        f'<tr class="r-{r["status"]}" data-status="{r["status"]}" data-role="{escape(r["role"])}" '
        f'data-module="{escape(r["module"])}"><td>{number}</td><td>{escape(r["name"])}</td>'
        f'<td>{escape(r["role"])}</td><td>{escape(r["module"])}</td><td>{_pill(r["status"])}</td>'
        f'<td>{r["done"]}/{r["steps"]}</td><td>{r["time"]:.1f}s</td><td>{escape(r["actual"])}</td></tr>'
    )


def _failure(r: dict) -> str:
    shots = ""
    for shot in r["shots"]:
        try:
            data = base64.b64encode(Path(shot).read_bytes()).decode()
        except OSError:
            continue
        shots += f'<img class="shot-img" alt="Screenshot at failure" src="data:image/png;base64,{data}">'
    meta = {
        "User": r["role"],
        "Failed step": r["step"] or "Test setup",
        "Reason": r["actual"],
        "Steps completed": f'{r["done"]}/{r["steps"]}',
    }
    cells = "".join(
        f'<div><div class="info-k">{k}</div><div class="info-v">{escape(v)}</div></div>'
        for k, v in meta.items()
    )
    return (
        f'<details class="failcard"><summary>{_pill(r["status"])}<b>{escape(r["name"])}</b>'
        f'<span class="tag">{escape(r["module"])}</span><span class="tag tag-cat">{escape(r["category"])}</span>'
        f'</summary><div class="fail-body"><div class="fail-meta">{cells}</div>'
        f'<div class="shot-wrap"><span class="info-k">Screenshot at failure</span>'
        f'{shots or "<span class=muted>No screenshot captured</span>"}</div>'
        f'<pre class="trace">{escape(r["trace"])}</pre></div></details>'
    )
