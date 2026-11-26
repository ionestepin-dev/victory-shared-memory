#!/usr/bin/env python3
"""Validate the Victory Shared Knowledge repository.

Zero dependencies on purpose: this must run on a bare Python install, in CI,
and on a contributor's machine without a virtualenv.

Checks:
  * YAML frontmatter parses (a well-defined subset of YAML)
  * required fields, types, closed vocabularies
  * `id` matches the filename prefix and is unique inside its folder
  * `verified` implies `verified_on`, `refuted` implies `refuted_by`, ...
  * dates are real and not in the future
  * `see_also` entries resolve to files in this repository
  * no binaries, no files over 100 KiB, no suspicious download links
  * required headings in notes / experiments / errata

Exit codes: 0 clean, 1 errors, 2 configuration problem.

Usage:
    python scripts/check.py                 # whole repository
    python scripts/check.py notes/0001-*.md # specific files
    python scripts/check.py --list          # dump every entry as a table
    python scripts/check.py --strict        # treat warnings as errors

Do not point this at data you downloaded from somewhere else. It reads the
files you give it and is meant for this repository only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys

MAX_FILE_BYTES = 100 * 1024
BINARY_PROBE = 8192

CONTENT_DIRS = ("notes", "areas", "experiments", "errata", "env-vars")
SKIP_DIRS = {".git", ".github", "scripts", "templates", "node_modules", "__pycache__"}

# ---------------------------------------------------------------- vocabularies

FORKS = {
    "generic",
    "avatarmanz/VIctory",
    "fxceless/victory-fork",
    "Belobug/VIctory-Belobug-AMD",
    "Marvisak/VIctory",
    "codec-d",
    "cool_fox",
}

GPUS = {
    "generic",
    "intel-arc-b570",
    "intel-arc-a770",
    "amd-rdna2",
    "amd-rdna3",
    "nvidia-rtx30",
    "nvidia-rtx40",
}

AREAS = {
    "shaders", "memory", "pipelines", "loader", "hle", "gpu-commands",
    "performance", "gpu", "build", "logging", "input", "audio", "misc",
}

CONFIDENCE = {"verified", "reported", "hypothesis", "refuted", "disputed"}
STATUSES = {"active", "superseded", "stale"}

REQUIRED = ("title", "area", "fork", "gpu", "date", "confidence", "sources")
REQUIRED_ID = ("id",)

AREA_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)?$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NOTE_FILE_RE = re.compile(r"^(\d{4})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
TAG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

FORBIDDEN_EXT = {
    ".exe", ".dll", ".sys", ".so", ".dylib", ".bin", ".rpf", ".pdb", ".lib",
    ".obj", ".zip", ".7z", ".rar", ".iso", ".img", ".cab", ".msi", ".msix",
    ".gguf", ".safetensors", ".dds", ".astc", ".ktx", ".pak", ".vpk",
}

SUSPICIOUS_URL = re.compile(
    r"(magnet:\?|"
    r"(?:https?://)?(?:www\.)?(?:"
    r"thepiratebay\.|1337x\.|rarbg\.|yts\.|torrentz\.|limetorrents\.|"
    r"mega\.nz|1fichier\.com|anonfiles\.|gofile\.io|pixeldrain\.com|"
    r"rapidgator\.|nitroflare\.|katfile\.|uploadhaven\.)"
    r")",
    re.IGNORECASE,
)

SECRET_HINT = re.compile(
    r"(-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\bgh[pousr]_[A-Za-z0-9]{20,}|"
    r"\bsk-[A-Za-z0-9]{20,}|"
    r"\bAKIA[0-9A-Z]{16}\b|"
    r"\bxox[baprs]-[A-Za-z0-9-]{10,})"
)

NOTE_HEADINGS = ("## What we observe", "## How to verify")
EXP_HEADINGS = ("## Hypothesis", "## Environment", "## Command", "## Result", "## Conclusion")
ERRATA_HEADINGS = ("## Hypothesis", "## Why it is wrong", "## How it was checked")


# ------------------------------------------------------------------- reporting

class Report:
    def __init__(self, strict: bool = False) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.strict = strict

    def error(self, path: str, msg: str) -> None:
        self.errors.append(f"{path}: {msg}")

    def warn(self, path: str, msg: str) -> None:
        self.warnings.append(f"{path}: {msg}")

    def ok(self) -> bool:
        return not self.errors and not (self.strict and self.warnings)


# ------------------------------------------------- frontmatter (YAML subset)
#
# Supported: `key: scalar`, `key: "quoted"`, `key: [a, b]`, block sequences
# `- item`, and block sequences of flat mappings (`- k: v` + indented `k: v`).
# That is exactly what the schema needs. Anything richer is an error rather
# than a silent misparse, which is the point.

class FrontmatterError(ValueError):
    pass


def _unquote(raw: str) -> tuple[str, bool]:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1], True
    return raw, False


def _parse_inline_list(raw: str) -> list[str]:
    inner = raw[1:-1].strip()
    if not inner:
        return []
    out, cur, quote = [], [], None
    for ch in inner:
        if quote:
            if ch == quote:
                quote = None
            else:
                cur.append(ch)
        elif ch in "\"'":
            quote = ch
        elif ch == ",":
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur).strip())
    return [x for x in (v.strip() for v in out) if x]


def _strip_comment(raw: str) -> str:
    """Drop a trailing ' # comment' that is not inside a quoted string."""
    out, quote = [], None
    prev = ""
    for ch in raw:
        if quote:
            if ch == quote:
                quote = None
            out.append(ch)
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch == "#" and (prev == "" or prev.isspace()):
            break
        else:
            out.append(ch)
        prev = ch
    return "".join(out).strip()


def _scalar(raw: str, path: str, lineno: int, errors: list[str] | None = None) -> object:
    raw = _strip_comment(raw)
    if raw.startswith("[") and raw.endswith("]"):
        return _parse_inline_list(raw)
    value, quoted = _unquote(raw)
    if not quoted and re.fullmatch(r"-?\d+", value):
        # An unquoted 0042 is an int 42 in real YAML: ids silently lose zeros.
        # Report it and keep the raw text so later checks still run.
        msg = f"{path}:{lineno}: unquoted number {value!r}; quote it (\"{value}\")"
        if errors is not None:
            errors.append(msg)
        else:
            raise FrontmatterError(msg)
        return value
    return value


def parse_frontmatter(path: str, text: str, errors: list[str] | None = None) -> dict:
    """Parse the frontmatter block. Structural errors raise; scalar problems
    are appended to `errors` so one run reports everything wrong in a file."""
    return _parse_frontmatter_inner(path, text, errors if errors is not None else [])


def _parse_frontmatter_inner(path: str, text: str, errors: list[str]) -> dict:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError(f"{path}:1: file does not start with '---'")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise FrontmatterError(f"{path}: unterminated frontmatter (no closing '---')")

    data: dict = {}
    i = 1
    while i < end:
        line = lines[i]
        lineno = i + 1
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[:1] in (" ", "\t"):
            raise FrontmatterError(f"{path}:{lineno}: unexpected indentation")
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):(.*)$", line)
        if not m:
            raise FrontmatterError(f"{path}:{lineno}: not a 'key: value' line")
        key, rest = m.group(1), _strip_comment(m.group(2))
        if rest:
            data[key] = _scalar(rest, path, lineno, errors)
            i += 1
            continue

        # Block value: gather subsequent indented / list lines.
        block: list[tuple[int, str]] = []
        j = i + 1
        while j < end and (not lines[j].strip() or lines[j][:1] in (" ", "\t")):
            if lines[j].strip() and not lines[j].lstrip().startswith("#"):
                block.append((j + 1, lines[j]))
            j += 1
        if not block:
            data[key] = None
            i = j
            continue

        first_indent = len(block[0][1]) - len(block[0][1].lstrip())
        if block[0][1].lstrip().startswith("- "):
            items: list = []
            current: dict | None = None
            for lineno_b, raw_line in block:
                stripped = raw_line.strip()
                indent = len(raw_line) - len(raw_line.lstrip())
                if stripped.startswith("- "):
                    payload = stripped[2:].strip()
                    current = None
                    if re.match(r"^[A-Za-z_][A-Za-z0-9_-]*:", payload):
                        current = {}
                        items.append(current)
                        k, _, v = payload.partition(":")
                        current[k.strip()] = (
                            _scalar(v, path, lineno_b, errors) if v.strip() else None
                        )
                    else:
                        items.append(_scalar(payload, path, lineno_b, errors))
                elif ":" in stripped and current is not None and indent > first_indent:
                    k, _, v = stripped.partition(":")
                    current[k.strip()] = (
                        _scalar(v, path, lineno_b, errors) if v.strip() else None
                    )
                else:
                    raise FrontmatterError(
                        f"{path}:{lineno_b}: unsupported list item {stripped!r}"
                    )
            data[key] = items
        else:
            raise FrontmatterError(
                f"{path}:{block[0][0]}: nested mappings are not supported; use a list"
            )
        i = j

    # strip `---` closing line from body offset handling; body handled by caller
    return data


def split_document(path: str, text: str, errors: list[str]) -> tuple[dict, str]:
    fm = parse_frontmatter(path, text, errors)
    lines = text.splitlines()
    end = 1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    return fm, "\n".join(lines[end + 1:])


# -------------------------------------------------------------------- checking

def as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def check_managed_file(root: str, rel: str, rep: Report, *, strict_ids: bool) -> dict | None:
    full = os.path.join(root, rel)
    try:
        with open(full, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        rep.error(rel, f"cannot read: {exc}")
        return None

    if len(raw) > MAX_FILE_BYTES:
        rep.error(rel, f"{len(raw)} bytes exceeds {MAX_FILE_BYTES} limit")
    head = raw[:BINARY_PROBE]
    if b"\x00" in head:
        rep.error(rel, "looks binary (NUL byte in first 8 KiB)")
        return None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        rep.error(rel, f"not valid UTF-8: {exc}")
        return None
    if text.startswith("﻿"):
        # Windows editors love a BOM; it must not break the '---' check, but we
        # still tell the contributor to drop it.
        text = text[1:]
        rep.warn(rel, "file starts with a UTF-8 BOM; save without BOM")

    fm_errors: list[str] = []
    try:
        fm, body = split_document(rel, text, fm_errors)
    except FrontmatterError as exc:
        rep.error(str(exc), "")
        return None
    for msg in fm_errors:
        rep.errors.append(msg.strip().rstrip(":"))

    folder = rel.replace("\\", "/").split("/")[0]
    name = os.path.basename(rel)

    for field in REQUIRED:
        if field not in fm or fm[field] in (None, "", []):
            rep.error(rel, f"missing required field '{field}'")

    if strict_ids and "id" not in fm:
        rep.error(rel, "missing required field 'id'")

    # --- filename <-> id
    if folder in ("notes", "experiments", "errata"):
        m = NOTE_FILE_RE.match(name)
        if not m:
            rep.error(rel, "filename must be NNNN-slug.md (lowercase latin slug)")
        elif str(fm.get("id", "")) != m.group(1):
            rep.error(rel, f"id {fm.get('id')!r} does not match filename prefix {m.group(1)!r}")
    elif folder == "areas":
        stem = name[:-3]
        if stem.startswith("_"):
            pass
        elif not SLUG_RE.match(stem):
            rep.error(rel, "area filename must be lowercase slug.md")

    # --- scalar vocabularies
    title = str(fm.get("title", ""))
    if title and not (10 <= len(title) <= 120):
        rep.error(rel, f"title must be 10..120 chars, got {len(title)}")
    if "\n" in title:
        rep.error(rel, "title must be a single line")

    area = str(fm.get("area", ""))
    if area:
        if not AREA_RE.match(area):
            rep.error(rel, f"area {area!r} must look like 'subsystem' or 'subsystem/sub'")
        elif area.split("/")[0] not in AREAS:
            rep.error(rel, f"area {area!r}: unknown top-level '{area.split('/')[0]}'")

    conf = str(fm.get("confidence", ""))
    if conf and conf not in CONFIDENCE:
        rep.error(rel, f"confidence {conf!r} not in {sorted(CONFIDENCE)}")
    if conf == "refuted" and folder != "errata":
        rep.error(rel, "confidence refuted is only allowed in errata/")

    status = str(fm.get("status", "active") or "active")
    if status not in STATUSES:
        rep.error(rel, f"status {status!r} not in {sorted(STATUSES)}")

    for key in ("fork", "gpu"):
        values = as_list(fm.get(key))
        if not values:
            continue
        allowed = FORKS if key == "fork" else GPUS
        for v in values:
            if str(v) not in allowed:
                rep.error(rel, f"{key} value {v!r} not in the allowed vocabulary")

    tags = as_list(fm.get("tags"))
    if len(tags) > 8:
        rep.error(rel, f"too many tags ({len(tags)}), max 8")
    for t in tags:
        if not TAG_RE.match(str(t)):
            rep.error(rel, f"tag {t!r} must be lowercase latin with dashes")

    # --- dates
    date = str(fm.get("date", ""))
    if date:
        if not DATE_RE.match(date):
            rep.error(rel, f"date {date!r} must be YYYY-MM-DD")
        else:
            try:
                parsed = dt.date.fromisoformat(date)
                if parsed > dt.date.today():
                    rep.error(rel, f"date {date} is in the future")
            except ValueError:
                rep.error(rel, f"date {date!r} is not a real calendar date")

    # --- conditional requirements
    if conf == "verified":
        von = as_list(fm.get("verified_on"))
        if not von:
            rep.error(rel, "confidence verified requires a non-empty verified_on")
        for idx, entry in enumerate(von):
            if not isinstance(entry, dict):
                rep.error(rel, f"verified_on[{idx}] must be a mapping with fork/gpu")
                continue
            for need in ("fork", "gpu"):
                if need not in entry or not entry[need]:
                    rep.error(rel, f"verified_on[{idx}] missing '{need}'")
            if "fork" in entry and str(entry["fork"]) not in FORKS:
                rep.error(rel, f"verified_on[{idx}].fork {entry['fork']!r} unknown")
            if "gpu" in entry and str(entry["gpu"]) not in GPUS:
                rep.error(rel, f"verified_on[{idx}].gpu {entry['gpu']!r} unknown")
    if conf == "refuted" and not fm.get("refuted_by"):
        rep.error(rel, "confidence refuted requires 'refuted_by'")
    if status == "superseded" and not fm.get("superseded_by"):
        rep.error(rel, "status superseded requires 'superseded_by'")

    sources = as_list(fm.get("sources"))
    if not sources:
        rep.error(rel, "sources must list at least one item")

    # --- see_also resolution
    for target in as_list(fm.get("see_also")):
        target = str(target).strip()
        if not target or target.startswith(("http://", "https://")):
            continue
        resolved = os.path.normpath(os.path.join(root, target))
        if not os.path.exists(resolved):
            rep.error(rel, f"see_also target does not exist: {target}")

    # --- headings
    if folder == "notes":
        for h in NOTE_HEADINGS:
            if h not in body:
                rep.warn(rel, f"missing section '{h}'")
    elif folder == "experiments":
        for h in EXP_HEADINGS:
            if h not in body:
                rep.warn(rel, f"missing section '{h}'")
    elif folder == "errata":
        for h in ERRATA_HEADINGS:
            if h not in body:
                rep.warn(rel, f"missing section '{h}'")

    # --- content hazards
    if SUSPICIOUS_URL.search(text):
        rep.error(rel, "suspicious download link (torrent / file host)")
    if SECRET_HINT.search(text):
        rep.error(rel, "possible secret or private key in file")

    fm["__body__"] = body
    return fm


def iter_candidate_files(root: str) -> list[str]:
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if rel.startswith("."):
                continue
            found.append(rel)
    return sorted(found)


def check_repo(root: str, rep: Report) -> dict:
    entries: dict[str, dict] = {}
    ids: dict[tuple[str, str], str] = {}

    for rel in iter_candidate_files(root):
        full = os.path.join(root, rel)
        ext = os.path.splitext(rel)[1].lower()

        if ext in FORBIDDEN_EXT:
            rep.error(rel, f"forbidden file type {ext}")
            continue

        try:
            size = os.path.getsize(full)
        except OSError:
            continue
        if size > MAX_FILE_BYTES:
            rep.error(rel, f"{size} bytes exceeds {MAX_FILE_BYTES} limit")

        if ext not in (".md", ".mdx", ".txt", ".yml", ".yaml", ".json"):
            if ext:
                rep.warn(rel, f"unexpected extension {ext!r}")
            continue

        parts = rel.split("/")
        top = parts[0]
        if top not in CONTENT_DIRS:
            continue
        name = os.path.basename(rel)
        if name.startswith("_"):
            continue

        fm = check_managed_file(
            root, rel, rep, strict_ids=top in ("notes", "experiments", "errata")
        )
        if fm is None:
            continue
        entries[rel] = fm

        if "id" in fm:
            key = (top, str(fm["id"]))
            if key in ids:
                rep.error(rel, f"duplicate id {fm['id']} (also used by {ids[key]})")
            else:
                ids[key] = rel

    # every managed dir should exist and carry a _index.md
    for d in CONTENT_DIRS:
        p = os.path.join(root, d)
        if not os.path.isdir(p):
            rep.warn(d, "content directory missing")
        elif not os.path.exists(os.path.join(p, "_index.md")):
            rep.warn(d, "missing _index.md")

    return entries


def print_table(entries: dict) -> None:
    rows = [("id", "area", "confidence", "status", "path")]
    for rel, fm in sorted(entries.items()):
        rows.append(
            (
                str(fm.get("id", "-")),
                str(fm.get("area", "-")),
                str(fm.get("confidence", "-")),
                str(fm.get("status", "active") or "active"),
                rel,
            )
        )
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    for r in rows:
        print("  ".join(c.ljust(widths[i]) for i, c in enumerate(r)))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Validate the knowledge repository.")
    ap.add_argument("paths", nargs="*", help="files or dirs; default: repo root")
    ap.add_argument("--list", action="store_true", help="print every entry as a table")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true", help="warnings are errors")
    args = ap.parse_args(argv)

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.isdir(os.path.join(root, "notes")):
        print(f"configuration error: no notes/ next to {os.path.dirname(__file__)}",
              file=sys.stderr)
        return 2

    rep = Report(strict=args.strict)
    entries = check_repo(root, rep)

    if args.list:
        print_table(entries)
        print()

    if args.json:
        payload = {
            "errors": rep.errors,
            "warnings": rep.warnings,
            "entries": len(entries),
            "ok": rep.ok(),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for w in rep.warnings:
            print(f"WARN  {w}")
        for e in rep.errors:
            print(f"ERROR {e}")
        if rep.ok():
            print(f"OK: {len(entries)} entries, {len(rep.warnings)} warning(s).")
        else:
            print(
                f"FAILED: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s).",
                file=sys.stderr,
            )

    return 0 if rep.ok() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
