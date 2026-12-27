#!/usr/bin/env python3
"""Детерминированные проверки структуры лаборатории.

Только читает файлы и ничего не изменяет. Запуск из корня репозитория:
    python3 .claude/skills/repository-audit/scripts/audit.py

Вывод — Markdown-отчёт, сгруппированный по приоритетам. Код возврата всегда 0:
решение о том, что исправлять, принимает человек.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path.cwd()

# Области, где проекты лежат как <area>/<topic>/<slug>/, и где как <area>/<slug>/.
NESTED_AREAS = ("python", "csharp", "cross-language")
FLAT_AREAS = ("architecture", "infrastructure")
TOPICS = {
    "async", "messaging", "databases", "distributed-systems", "observability",
    "performance", "internals", "web", "testing", "security",
}
STATUSES = {"planned", "in-progress", "done", "paused", "abandoned"}
TYPES = {"experiment", "benchmark", "pet-project"}

META_TYPE = re.compile(r"\*\*Тип:\*\*\s*([\w-]+)")
META_STATUS = re.compile(r"\*\*Статус:\*\*\s*([\w-]+)")
MD_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^(```|~~~)")

JUNK_NAMES = {".DS_Store", "Thumbs.db"}
JUNK_SUFFIXES = (".tmp", ".swp", ".swo", ".pyc", ".log", ".bak", "~")
JUNK_DIRS = {"__pycache__", "bin", "obj", ".venv", "node_modules", "BenchmarkDotNet.Artifacts", ".pytest_cache"}
LARGE_FILE_BYTES = 1_000_000

# Шаблоны собраны конкатенацией, чтобы скрипт не находил сам себя.
SECRET_PATTERNS = [
    ("private key", re.compile("-----BEGIN " + r"[A-Z ]*" + "PRIVATE KEY-----")),
    ("AWS access key", re.compile("AKIA" + r"[0-9A-Z]{16}")),
    ("GitHub token", re.compile("gh" + r"[pousr]_[A-Za-z0-9]{36,}")),
    ("Anthropic/OpenAI key", re.compile(r"\bsk-" + r"[A-Za-z0-9_-]{20,}")),
    (
        "hardcoded credential",
        re.compile(
            r"(?i)\b(password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*['\"]([^'\"\s]{12,})['\"]"
        ),
    ),
]
REQUIRED_GITIGNORE = [".env", ".venv/", "__pycache__/", "bin/", "obj/", ".claude/settings.local.json", "CLAUDE.local.md"]


@dataclass
class Report:
    critical: list[str] = field(default_factory=list)
    warning: list[str] = field(default_factory=list)
    suggestion: list[str] = field(default_factory=list)
    info: list[str] = field(default_factory=list)


def protected(path: Path) -> bool:
    parts = path.relative_to(ROOT).parts
    return (
        "secrets" in parts
        or path.name == ".env"
        or (path.name.startswith(".env.") and path.name != ".env.example")
        or path.name.endswith((".pem", ".key"))
    )


def safe_file(path: Path) -> bool:
    # Не следуем по ссылкам, включая ссылки в родительских каталогах.
    if protected(path):
        return False
    current = ROOT
    for part in path.relative_to(ROOT).parts:
        current /= part
        if current.is_symlink():
            return False
    return path.is_file()


def repo_files(r: Report) -> list[Path]:
    """Отслеживаемые и неотслеживаемые, но не игнорируемые файлы."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    files = []
    for name in sorted(filter(None, out.split("\0"))):
        path = ROOT / name
        if protected(path):
            r.critical.append(f"Защищённый путь в списке Git: `{name}` (содержимое не проверялось)")
        elif safe_file(path):
            files.append(path)
    return files


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def project_dirs(files: list[Path], r: Report) -> list[Path]:
    projects: set[Path] = set()
    for f in files:
        parts = f.relative_to(ROOT).parts
        if not parts:
            continue
        area = parts[0]
        if area in NESTED_AREAS and len(parts) >= 4:
            topic = parts[1]
            if topic not in TOPICS:
                r.warning.append(f"Topic `{area}/{topic}` отсутствует в списке из `.claude/rules/repository.md`")
            projects.add(ROOT / area / topic / parts[2])
        elif area in NESTED_AREAS and len(parts) == 3 and parts[2] != "README.md":
            r.warning.append(f"Файл вне структуры `<area>/<topic>/<slug>/`: `{rel(f)}`")
        elif area in FLAT_AREAS and len(parts) >= 3:
            projects.add(ROOT / area / parts[1])
    return sorted(projects)


def section(text: str, names: tuple[str, ...]) -> str:
    """Текст разделов уровня ##, заголовок которых содержит одно из имён."""
    chunks, current, keep = [], [], False
    for line in text.splitlines():
        if line.startswith("## "):
            if keep:
                chunks.append("\n".join(current))
            current, keep = [], any(n.lower() in line.lower() for n in names)
        elif keep:
            current.append(line)
    if keep:
        chunks.append("\n".join(current))
    return "\n".join(chunks)


def check_projects(projects: list[Path], r: Report) -> None:
    root_readme = (ROOT / "README.md").read_text(encoding="utf-8") if safe_file(ROOT / "README.md") else ""
    for p in projects:
        readme = p / "README.md"
        if not safe_file(readme):
            r.warning.append(f"Проект без README: `{rel(p)}/`")
            continue
        text = readme.read_text(encoding="utf-8")
        t, s = META_TYPE.search(text), META_STATUS.search(text)
        if not t or not s:
            r.warning.append(f"Нет блока метаданных (Тип/Статус): `{rel(readme)}`")
        else:
            if t.group(1) not in TYPES:
                r.warning.append(f"Неизвестный тип `{t.group(1)}`: `{rel(readme)}`")
            if s.group(1) not in STATUSES:
                r.warning.append(f"Неизвестный статус `{s.group(1)}`: `{rel(readme)}`")
            if s.group(1) == "done":
                body = section(text, ("Results", "Результаты", "Conclusions", "Выводы"))
                if not body.strip() or "TODO" in body or "Не измерено" in body:
                    r.warning.append(f"Статус `done`, но Results/Conclusions не заполнены: `{rel(readme)}`")
        if rel(p) not in root_readme:
            r.warning.append(f"Проект отсутствует в каталоге корневого README: `{rel(p)}/`")
        r.info.append(f"Проект `{rel(p)}/` — статус `{s.group(1) if s else '?'}`")


def check_links(files: list[Path], r: Report) -> None:
    for f in files:
        if f.suffix != ".md":
            continue
        in_fence = False
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if FENCE.match(line.strip()):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for target in MD_LINK.findall(re.sub(r"`[^`]*`", "", line)):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path = target.split("#", 1)[0]
                if not path:
                    continue
                dest = (ROOT / path.lstrip("/")) if path.startswith("/") else (f.parent / path)
                if not dest.exists():
                    r.warning.append(f"Битая ссылка `{target}` в `{rel(f)}:{n}`")


def check_files(files: list[Path], r: Report) -> None:
    for f in files:
        name, parts = f.name, set(f.relative_to(ROOT).parts[:-1])
        if name in JUNK_NAMES or name.endswith(JUNK_SUFFIXES) or parts & JUNK_DIRS:
            r.warning.append(f"Временный файл или артефакт сборки не игнорируется: `{rel(f)}`")
        size = f.stat().st_size
        if size > LARGE_FILE_BYTES:
            r.suggestion.append(f"Большой файл ({size // 1024} KiB), стоит проверить необходимость: `{rel(f)}`")
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for label, rx in SECRET_PATTERNS:
            m = rx.search(text)
            if m:
                line = text.count("\n", 0, m.start()) + 1
                r.critical.append(f"Подозрение на секрет ({label}): `{rel(f)}:{line}` — проверь вручную")


def check_gitignore(r: Report) -> None:
    gi = ROOT / ".gitignore"
    if not safe_file(gi):
        r.critical.append("Нет `.gitignore`")
        return
    lines = {l.strip() for l in gi.read_text(encoding="utf-8").splitlines()}
    for entry in REQUIRED_GITIGNORE:
        if entry not in lines:
            r.warning.append(f"В `.gitignore` нет обязательной записи `{entry}`")


def check_nav_docs(r: Report) -> None:
    for doc in ("README.md", "CLAUDE.md", "AGENTS.md", "docs/codex.md", "docs/experiment-workflow.md", "docs/roadmap.md", "docs/learning-log.md", "docs/technology-map.md",
                "research/ideas.md", "research/questions.md", "research/knowledge-base.md"):
        if not (ROOT / doc).exists():
            r.warning.append(f"Отсутствует навигационный документ `{doc}`")


def check_codex(r: Report) -> None:
    skills = ("create-experiment", "create-benchmark", "create-pet-project", "analyze-experiment",
              "prepare-article", "suggest-research-ideas", "repository-audit")
    required = [".codex/config.toml", ".codex/rules/safety.rules",
                ".codex/agents/researcher.toml", ".codex/agents/repository-auditor.toml"]
    required.extend(f".agents/skills/{skill}/SKILL.md" for skill in skills)
    for name in required:
        if not safe_file(ROOT / name):
            r.warning.append(f"Недоступен компонент Codex `{name}`")


def main() -> int:
    if not (ROOT / ".git").exists():
        print("Запускай из корня репозитория.", file=sys.stderr)
        return 0
    r = Report()
    files = repo_files(r)
    projects = project_dirs(files, r)
    check_projects(projects, r)
    check_links(files, r)
    check_files(files, r)
    check_gitignore(r)
    check_nav_docs(r)
    check_codex(r)

    print("# Автоматические проверки\n")
    print(f"Файлов проверено: {len(files)}, проектов найдено: {len(projects)}\n")
    for title, items in (("Critical", r.critical), ("Warning", r.warning), ("Suggestion", r.suggestion)):
        print(f"## {title} ({len(items)})\n")
        print("\n".join(f"- {i}" for i in dict.fromkeys(items)) or "- нет")
        print()
    if r.info:
        print("## Проекты\n")
        print("\n".join(f"- {i}" for i in r.info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
