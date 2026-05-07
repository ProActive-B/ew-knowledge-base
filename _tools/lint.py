#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0", "jsonschema>=4.20"]
# ///
"""Pre-commit lint for the EW Knowledge Base.

Enforces:

  1. Public-only boundary — no leak strings (customer aliases, observation-CSV
     BSSID/MAC/IP values, engagement filenames). Defense-in-depth: failing here
     means the offending change MUST be excised before commit.
  2. Schema validity — every attacks.yaml validates against attacks.schema.json,
     every identifiers.yaml against identifiers.schema.json.
  3. Citation resolution — every [ref:tag] in .md and .yaml files must resolve
     to a BibTeX entry in the same protocol's references.bib.
  4. Per-protocol completeness — every protocol folder (anything not starting
     with `_`) contains the canonical 9 numbered .md files + the YAML mirrors
     + references.bib.
  5. Template placeholders — non-template files must not contain the literal
     placeholder strings used in _template/ (`<protocol-id>`, `<atk-id>`, etc.).

Exit codes:
  0  clean
  1  one or more violations — output names them with file:line context

Run from anywhere; the tool locates the EW root via $EW_ROOT or by walking up
from this file.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable

import yaml
from jsonschema import Draft202012Validator

# ---------- Locate the EW tree -------------------------------------------------

EW_ROOT_ENV = os.environ.get("EW_ROOT")
EW_ROOT = (
    Path(EW_ROOT_ENV).resolve()
    if EW_ROOT_ENV
    else Path(__file__).resolve().parent.parent
)
WORKSPACE_ROOT = EW_ROOT.parent.parent  # /home/smet/smet (parent of References)

SCHEMA_DIR = EW_ROOT / "_schema"
TEMPLATE_DIR = EW_ROOT / "_template"

# ---------- Forbidden-token policy --------------------------------------------

# Customer aliases and engagement codenames. Extend when new engagements arrive.
HARD_FORBIDDEN_LITERALS = [
    "OBJ ABQ",
    "OBJ_ABQ",
    "obj-abq",
    "obj_abq",
    "NM_survey",
    "NM survey",
    "nm_survey",
    "Albuquerque survey",
]

# Template placeholders that MUST NOT survive into a real protocol's files.
TEMPLATE_PLACEHOLDERS = [
    "<protocol-id>",
    "<atk-id>",
    "<id-tag>",
    "<defense-id>",
    "<control-id>",
    "<frame-name>",
    "<frame-name-1>",
    "<ref-tag>",
    "<ref-tag-1>",
    "<ref-tag-2>",
    "<spec-id §X.Y>",
    "<your-protocol-name>",
    "DELETE BEFORE COMMIT",
]

# Required files per protocol folder.
REQUIRED_PER_PROTOCOL = [
    "README.md",
    "01_overview.md",
    "02_frames.md",
    "03_identifiers.md",
    "04_emission_controls.md",
    "05_attacks.md",
    "06_defenses.md",
    "07_vulnerabilities.md",
    "08_mitigations.md",
    "09_open_questions.md",
    "attacks.yaml",
    "identifiers.yaml",
    "references.bib",
]

# ---------- Operational-data forbidden-token set ------------------------------

# Pull every BSSID / bt_address / MAC value from the workspace's observation
# CSVs. Lint rejects if any of these strings appear in the EW tree.
def operational_forbidden_tokens() -> set[str]:
    tokens: set[str] = set()
    if not WORKSPACE_ROOT.exists():
        return tokens
    candidates = list(
        (WORKSPACE_ROOT / "rf_survey").rglob("*_observations.csv")
    )
    mac_cols = {"bssid", "bt_address", "mac", "src_mac", "dst_mac"}
    mac_re = re.compile(r"\b[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5}\b")
    for csv in candidates:
        try:
            with csv.open("r", encoding="utf-8", errors="ignore") as fh:
                header = fh.readline().strip().lower().split(",")
                idx = [i for i, c in enumerate(header) if c in mac_cols]
                if not idx:
                    continue
                for line in fh:
                    parts = line.rstrip("\n").split(",")
                    for i in idx:
                        if i < len(parts):
                            v = parts[i].strip()
                            if mac_re.fullmatch(v) and v.lower() != "00:00:00:00:00:00":
                                tokens.add(v.lower())
        except OSError:
            continue
    return tokens


# ---------- Walk targets ------------------------------------------------------

def is_protocol_dir(p: Path) -> bool:
    return (
        p.is_dir()
        and p.parent == EW_ROOT
        and not p.name.startswith("_")
        and not p.name.startswith(".")
    )


def protocol_dirs() -> list[Path]:
    return sorted(p for p in EW_ROOT.iterdir() if is_protocol_dir(p))


def files_to_scan_for_leaks() -> Iterable[Path]:
    skip_dirs = {EW_ROOT / "_tools", EW_ROOT / "_schema", EW_ROOT / ".git"}
    for path in EW_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(str(path).startswith(str(s)) for s in skip_dirs):
            continue
        if path.suffix.lower() in {".md", ".yaml", ".yml", ".bib", ".cff", ".json"}:
            yield path


def files_to_scan_for_placeholders() -> Iterable[Path]:
    """Same as files_to_scan_for_leaks but also excludes _template/."""
    for path in files_to_scan_for_leaks():
        if str(path).startswith(str(TEMPLATE_DIR)):
            continue
        # Also skip the top-level CONTRIBUTING.md / README.md which legitimately
        # describes the placeholder format.
        if path.parent == EW_ROOT and path.name in {"CONTRIBUTING.md", "README.md"}:
            continue
        yield path


# ---------- Checks ------------------------------------------------------------

class Violations:
    def __init__(self) -> None:
        self.items: list[str] = []

    def add(self, where: str, what: str) -> None:
        self.items.append(f"{where}: {what}")

    def __bool__(self) -> bool:
        return bool(self.items)

    def report(self) -> None:
        for v in self.items:
            print(f"FAIL {v}", file=sys.stderr)


def check_leak_strings(v: Violations, op_tokens: set[str]) -> None:
    forbidden_lower = [s.lower() for s in HARD_FORBIDDEN_LITERALS]
    for f in files_to_scan_for_leaks():
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lower = text.lower()
        for token in forbidden_lower:
            if token in lower:
                v.add(str(f.relative_to(EW_ROOT)), f"forbidden literal '{token}'")
        for op in op_tokens:
            if op in lower:
                v.add(
                    str(f.relative_to(EW_ROOT)),
                    f"operational MAC/BSSID '{op}' from rf_survey/**/output/*_observations.csv",
                )


def check_template_placeholders(v: Violations) -> None:
    for f in files_to_scan_for_placeholders():
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for ph in TEMPLATE_PLACEHOLDERS:
            if ph in text:
                v.add(
                    str(f.relative_to(EW_ROOT)),
                    f"template placeholder '{ph}' must be replaced or deleted",
                )


def load_schema(name: str) -> Draft202012Validator:
    p = SCHEMA_DIR / name
    return Draft202012Validator(json.loads(p.read_text(encoding="utf-8")))


def check_yaml_schemas(v: Violations) -> None:
    attacks_v = load_schema("attacks.schema.json")
    ids_v = load_schema("identifiers.schema.json")
    for proto in protocol_dirs():
        for fname, validator in (("attacks.yaml", attacks_v), ("identifiers.yaml", ids_v)):
            p = proto / fname
            if not p.exists():
                continue  # completeness check below catches it
            try:
                data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError as e:
                v.add(str(p.relative_to(EW_ROOT)), f"YAML parse error: {e}")
                continue
            errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
            for err in errors:
                path = "/".join(str(x) for x in err.absolute_path) or "<root>"
                v.add(
                    str(p.relative_to(EW_ROOT)),
                    f"schema violation at {path}: {err.message}",
                )


BIB_KEY_RE = re.compile(r"@\w+\s*\{\s*([A-Za-z0-9_:.+\-/]+)\s*,")
REF_TAG_RE = re.compile(r"\[ref:([A-Za-z0-9_:.+\-/]+)\]")


def parse_bib_keys(bib_path: Path) -> set[str]:
    if not bib_path.exists():
        return set()
    text = bib_path.read_text(encoding="utf-8", errors="ignore")
    return {m.group(1) for m in BIB_KEY_RE.finditer(text)}


def check_citations(v: Violations) -> None:
    for proto in protocol_dirs():
        bib = parse_bib_keys(proto / "references.bib")
        # Scan .md and .yaml files inside this protocol folder for [ref:tag]
        for f in proto.rglob("*"):
            if not f.is_file():
                continue
            if f.suffix.lower() not in {".md", ".yaml", ".yml"}:
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for m in REF_TAG_RE.finditer(text):
                tag = m.group(1)
                if tag not in bib:
                    line_no = text[: m.start()].count("\n") + 1
                    v.add(
                        f"{f.relative_to(EW_ROOT)}:{line_no}",
                        f"unresolved [ref:{tag}] (not present in {proto.name}/references.bib)",
                    )


def check_completeness(v: Violations) -> None:
    for proto in protocol_dirs():
        for required in REQUIRED_PER_PROTOCOL:
            if not (proto / required).exists():
                v.add(
                    str(proto.relative_to(EW_ROOT)),
                    f"missing required file '{required}'",
                )


# ---------- Entry -------------------------------------------------------------

def main() -> int:
    if not EW_ROOT.exists():
        print(f"EW_ROOT does not exist: {EW_ROOT}", file=sys.stderr)
        return 2
    if not SCHEMA_DIR.exists():
        print(f"missing schema dir: {SCHEMA_DIR}", file=sys.stderr)
        return 2

    v = Violations()
    op_tokens = operational_forbidden_tokens()
    if op_tokens:
        print(
            f"# loaded {len(op_tokens)} operational MAC/BSSID tokens from "
            "rf_survey/**/output/*_observations.csv",
            file=sys.stderr,
        )

    check_leak_strings(v, op_tokens)
    check_template_placeholders(v)
    check_yaml_schemas(v)
    check_citations(v)
    check_completeness(v)

    if v:
        v.report()
        print(f"\n{len(v.items)} violation(s)", file=sys.stderr)
        return 1
    print("# EW lint clean", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
