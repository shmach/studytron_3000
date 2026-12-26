#!/usr/bin/env python3
"""Validate the ldd skill, a generated course, or a single lesson.

Usage:
  validate.py skill  <skill-dir>
  validate.py course <course-dir>
  validate.py lesson <lesson-file>

Exit code 1 when any error is found. PyYAML is optional: without it the YAML
checks are skipped with a note.
"""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # optional dependency
    yaml = None

LABEL_RE = re.compile(r"^\*\*(File|Run in|Expected output|Read only)\b")
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
STATUSES = {"pending", "in_progress", "completed", "review"}
LEVELS = {"guided", "scaffolded", "independent"}
PROJECT_REQUIRED = ["## In your project", "## Build checkpoint",
                    "## Key takeaways", "## What's next"]
COMMON_REQUIRED = ["## Where we are", "## Key takeaways", "## What's next"]


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, msg):
        self.errors.append(f"ERROR   {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"warning {where}: {msg}")

    def finish(self):
        for line in self.errors + self.warnings:
            print(line)
        print(f"\n{len(self.errors)} error(s), {len(self.warnings)} warning(s)")
        return 1 if self.errors else 0


def split_front_matter(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    return text[4:end], text[end + 4:]


def load_yaml(src, where, rep):
    if yaml is None:
        return None
    try:
        return yaml.safe_load(src)
    except yaml.YAMLError as exc:
        rep.error(where, f"invalid YAML: {str(exc).splitlines()[0]}")
        return None


def fences(lines):
    """Yield (start_index, info, end_index) for each fenced block."""
    i = 0
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if m:
            marker, info = m.group(2), m.group(3).strip()
            j = i + 1
            while j < len(lines):
                c = FENCE_RE.match(lines[j])
                if c and c.group(2)[0] == marker[0] and len(c.group(2)) >= len(marker) \
                        and not c.group(3).strip():
                    break
                j += 1
            yield i, info, j
            i = j + 1
        else:
            i += 1


# --------------------------------------------------------------------- skill
def check_skill(root, rep):
    skill = root / "SKILL.md"
    if not skill.is_file():
        rep.error(str(root), "SKILL.md not found")
        return
    raw = skill.read_bytes()
    text = raw.decode("utf-8")
    fm, _ = split_front_matter(text.replace("\r\n", "\n"))
    if fm is None:
        rep.error("SKILL.md", "missing YAML front matter")
    else:
        data = load_yaml(fm, "SKILL.md front matter", rep)
        if isinstance(data, dict):
            desc = " ".join(str(data.get("description", "")).split())
            if not data.get("name"):
                rep.error("SKILL.md", "front matter has no name")
            if not desc:
                rep.error("SKILL.md", "front matter has no description")
            if len(desc) > 1024:
                rep.error("SKILL.md", f"description is {len(desc)} chars (max 1024)")
            if "<" in desc or ">" in desc:
                rep.error("SKILL.md", "description contains angle brackets")
    for path in sorted(root.rglob("*")):
        if path.suffix in {".md", ".yaml", ".py"} or path.name == "LICENSE":
            data = path.read_bytes()
            if b"\r" in data:
                rep.error(str(path.relative_to(root)),
                          "contains carriage returns (use LF line endings)")
    lines = text.replace("\r", "").count("\n")
    if lines > 500:
        rep.error("SKILL.md", f"{lines} lines (keep under 500)")
    elif lines > 400:
        rep.warn("SKILL.md", f"{lines} lines (getting close to 500)")
    names = {p.name for p in root.rglob("*") if p.is_file()}
    rels = {str(p.relative_to(root)).replace("\\", "/") for p in root.rglob("*") if p.is_file()}
    generated = {"00-curriculum.md", "concept-index.md", "config.yaml", "AGENTS.md"}
    for md in root.rglob("*.md"):
        body = md.read_text(encoding="utf-8")
        if len(re.findall(r"^(`{3,}|~{3,})", body, re.M)) % 2:
            rep.error(str(md.relative_to(root)), "unbalanced code fences")
        for ref in set(re.findall(r"`((?:references|workflows|assets|scripts)/[\w\-./]+)`", body)):
            if ref not in rels:
                rep.error(str(md.relative_to(root)), f"references missing file {ref}")
        for ref in set(re.findall(r"`([\w\-]+\.(?:md|yaml|py))`", body)):
            if ref not in names and ref not in generated:
                rep.warn(str(md.relative_to(root)), f"mentions file {ref} not in the skill")
        fm_src, _ = split_front_matter(body)
        if fm_src and md.name != "SKILL.md":
            load_yaml(fm_src, str(md.relative_to(root)), rep)
        if yaml is not None:
            for blk in re.findall(r"```(?:topic-meta|yaml)\n(.*?)\n```", body, re.S):
                if "<" in blk and ">" in blk:
                    continue  # template with placeholders
                load_yaml(blk, str(md.relative_to(root)) + " (yaml block)", rep)
    print(f"SKILL.md: {lines} lines; total files: {len(rels)}")


# -------------------------------------------------------------------- lesson
def course_kind(lesson_path):
    cur = lesson_path.parent.parent / "00-curriculum.md"
    if cur.is_file():
        fm, _ = split_front_matter(cur.read_text(encoding="utf-8").replace("\r\n", "\n"))
        if fm:
            m = re.search(r"^type:\s*(\w+)", fm, re.M)
            if m:
                return m.group(1)
    return "course"


def check_lesson(path, rep, kind=None):
    where = path.name
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    kind = kind or course_kind(path)
    strict = kind in {"project", "mini"}
    emit = rep.error if strict else rep.warn
    fm_src, body = split_front_matter(text)
    guidance = None
    if fm_src is None:
        rep.error(where, "missing front matter")
    else:
        data = load_yaml(fm_src, where, rep)
        if isinstance(data, dict):
            for key in ("course", "topic", "title", "generated", "covers"):
                if key not in data:
                    rep.error(where, f"front matter lacks `{key}`")
            guidance = data.get("guidance")
            if strict and guidance not in LEVELS:
                rep.error(where, "front matter `guidance` must be guided, scaffolded or independent")
        else:
            m = re.search(r"^guidance:\s*(\w+)", fm_src, re.M)
            guidance = m.group(1) if m else None
    headings = [ln.strip() for ln in body.splitlines() if ln.startswith("## ")]
    for h in (PROJECT_REQUIRED if strict else COMMON_REQUIRED):
        if h not in headings:
            emit(where, f"missing section `{h}`")
    if strict and guidance in {"guided", "scaffolded"} and "## Project steps" not in headings:
        rep.error(where, f"`guidance: {guidance}` lessons need a `## Project steps` section")

    lines = body.splitlines()
    # label check on every code block
    for start, info, end in fences(lines):
        k = start - 1
        while k >= 0 and not lines[k].strip():
            k -= 1
        label = lines[k].strip() if k >= 0 else ""
        if not LABEL_RE.match(label):
            emit(where, f"code block at body line {start + 1} has no label "
                        "(File+Action / Run in / Expected output / Read only)")
        elif label.startswith("**File") and "**Action" not in label:
            emit(where, f"code block at body line {start + 1}: `File` label lacks `Action`")
        elif info == "" and label.startswith("**File"):
            rep.warn(where, f"code block at body line {start + 1} has no language")

    # project steps need a Verify line each
    if "## Project steps" in headings:
        section = body.split("## Project steps", 1)[1]
        section = re.split(r"\n## ", section, maxsplit=1)[0]
        steps = re.split(r"\n### ", "\n" + section)[1:]
        if not steps:
            emit(where, "`## Project steps` has no `### Step` subsections")
        for s in steps:
            title = s.splitlines()[0] if s.splitlines() else "?"
            if "**Verify:**" not in s:
                emit(where, f"step `{title}` has no `**Verify:**` line")

    # vague wording that leaves decisions open
    for pat in (r"fica a seu crit[ée]rio", r"up to you", r"at your discretion",
                r"confira (na|a) documenta[cç][aã]o antes", r"check the docs before"):
        if re.search(pat, body, re.I):
            rep.warn(where, f"possible open decision (matches /{pat}/): give a default instead")

    # files-touched table vs step file labels
    if strict and "## In your project" in headings:
        sect = body.split("## In your project", 1)[1]
        sect = re.split(r"\n## ", sect, maxsplit=1)[0]
        table_files = set(re.findall(r"^\|\s*\d+\s*\|\s*`([^`]+)`", sect, re.M))
        step_files = set(re.findall(r"^\*\*File:\*\*\s*`([^`]+)`", body, re.M))
        if "## Project steps" in headings:
            for f in sorted(step_files - table_files):
                rep.warn(where, f"file `{f}` is changed in a step but missing from the Files touched table")
            for f in sorted(table_files - step_files):
                rep.warn(where, f"file `{f}` is in the Files touched table but no step changes it")


# -------------------------------------------------------------------- course
def check_course(root, rep):
    cur = root / "00-curriculum.md"
    if not cur.is_file():
        rep.error(str(root), "00-curriculum.md not found")
        return
    text = cur.read_text(encoding="utf-8").replace("\r\n", "\n")
    fm, _ = split_front_matter(text)
    kind = "course"
    if fm:
        load_yaml(fm, "00-curriculum.md front matter", rep)
        m = re.search(r"^type:\s*(\w+)", fm, re.M)
        kind = m.group(1) if m else "course"
    lessons = {p.name: p for p in (root / "lessons").glob("*.md")} if (root / "lessons").is_dir() else {}
    for blk in re.findall(r"```topic-meta\n(.*?)\n```", text, re.S):
        meta = load_yaml(blk, "00-curriculum.md topic-meta", rep)
        if not isinstance(meta, dict):
            continue
        tid = str(meta.get("id", "?"))
        status = meta.get("status")
        if status not in STATUSES:
            rep.error("00-curriculum.md", f"topic {tid}: invalid status {status!r}")
        prefix = tid.replace(".", "-") + "-"
        has_lesson = any(n.startswith(prefix) for n in lessons)
        if status in {"in_progress", "completed", "review"} and not has_lesson:
            rep.error("00-curriculum.md", f"topic {tid} is {status} but has no lesson file")
        if status == "pending" and has_lesson:
            rep.warn("00-curriculum.md", f"topic {tid} is pending but a lesson file exists")
        g = meta.get("guidance")
        if g is not None and g not in LEVELS:
            rep.error("00-curriculum.md", f"topic {tid}: invalid guidance {g!r}")
    for p in sorted(lessons.values()):
        check_lesson(p, rep, kind)
    exdir = root / "exercises"
    if exdir.is_dir():
        for p in sorted(exdir.glob("*.md")):
            if "-attempt-" in p.name:
                continue
            ex = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            if re.search(r"^\*\*(Reference answer|Answer)\b", ex, re.M | re.I):
                rep.error(p.name, "exercise file seems to contain answers")


def main(argv):
    if len(argv) != 3 or argv[1] not in {"skill", "course", "lesson"}:
        print(__doc__)
        return 2
    target = Path(argv[2])
    rep = Report()
    if argv[1] == "skill":
        check_skill(target, rep)
    elif argv[1] == "course":
        check_course(target, rep)
    else:
        check_lesson(target, rep)
    if yaml is None:
        print("note: PyYAML not installed, YAML checks skipped")
    return rep.finish()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
