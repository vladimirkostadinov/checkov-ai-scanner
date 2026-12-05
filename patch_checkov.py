#!/usr/bin/env python3
"""Patch a checkov clone so it registers the ai_skills_scan framework.

Applies five small, idempotent edits:

1. checkov/common/bridgecrew/check_type.py
     -> adds the AI_SKILLS_SCAN = "ai_skills_scan" CheckType constant
        (checkov_runners is derived automatically, which makes
        --framework ai_skills_scan a valid CLI flag)
2. checkov/common/bridgecrew/code_categories.py
     -> adds CheckType.AI_SKILLS_SCAN: CodeCategoryType.IAC to
        CodeCategoryMapping (without this, the licensing integration
        raises KeyError when the runner is checked)
3. checkov/main.py
     -> imports the runner and adds it to DEFAULT_RUNNERS
4. checkov/docs_generator.py
     -> imports the framework registry so checks show up in `checkov --list`
5. checkov/docs_generator.py (get_checks)
     -> adds the ai_skills_scan block for `checkov --list --framework ai_skills_scan`

Usage: python3 patch_checkov.py <path-to-checkov-repo>
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

IMPORT_LINE = "from checkov.ai_skills_scan.runner import Runner as ai_skills_scan_runner"
DOCS_IMPORT_LINE = "from checkov.ai_skills_scan.checks.registry import registry as ai_skills_scan_registry"
CHECK_TYPE_LINE = '    AI_SKILLS_SCAN = "ai_skills_scan"'
RUNNER_ENTRY = "    ai_skills_scan_runner(),"
CODE_CATEGORY_LINE = "    CheckType.AI_SKILLS_SCAN: CodeCategoryType.IAC,"
DOCS_LIST_BLOCK = (
    '    if any(x in framework_list for x in ("all", "ai_skills_scan")):\n'
    '        add_from_repository(ai_skills_scan_registry, "ai_skills_scan", "ai_skills_scan")'
)


class PatchError(Exception):
    pass


def _insert_before(path: Path, anchor_re: str, line: str, marker: str, description: str) -> None:
    text = path.read_text(encoding="utf-8")
    if marker in text:
        print(f"  [skip] {description} (already present)")
        return
    m = re.search(anchor_re, text, re.MULTILINE)
    if not m:
        raise PatchError(f"anchor for '{description}' not found in {path}")
    text = text[: m.start()] + line + "\n" + text[m.start() :]
    path.write_text(text, encoding="utf-8")
    print(f"  [ ok ] {description}")


def _insert_after(path: Path, anchor_re: str, line: str, marker: str, description: str) -> None:
    text = path.read_text(encoding="utf-8")
    if marker in text:
        print(f"  [skip] {description} (already present)")
        return
    m = re.search(anchor_re, text, re.MULTILINE)
    if not m:
        raise PatchError(f"anchor for '{description}' not found in {path}")
    text = text[: m.end()] + "\n" + line + text[m.end() :]
    path.write_text(text, encoding="utf-8")
    print(f"  [ ok ] {description}")


def patch(repo_root: Path) -> None:
    check_type_path = repo_root / "checkov" / "common" / "bridgecrew" / "check_type.py"
    code_categories_path = repo_root / "checkov" / "common" / "bridgecrew" / "code_categories.py"
    main_path = repo_root / "checkov" / "main.py"
    docs_path = repo_root / "checkov" / "docs_generator.py"

    for p in (check_type_path, code_categories_path, main_path, docs_path):
        if not p.is_file():
            raise PatchError(f"expected file not found: {p}")

    print(f"Patching checkov at {repo_root} ...")

    # 1. register the framework constant
    try:
        _insert_after(
            check_type_path,
            r'^    POLICY_3D = "3d_policy"$',
            CHECK_TYPE_LINE,
            "AI_SKILLS_SCAN",
            "CheckType.AI_SKILLS_SCAN in checkov/common/bridgecrew/check_type.py",
        )
    except PatchError:
        _insert_after(
            check_type_path,
            r'^    TERRAFORM = "terraform"$',
            CHECK_TYPE_LINE,
            "AI_SKILLS_SCAN",
            "CheckType.AI_SKILLS_SCAN in checkov/common/bridgecrew/check_type.py",
        )

    # 2. map the framework to a code category (required by the licensing integration)
    _insert_after(
        code_categories_path,
        r"^    CheckType\.ANSIBLE: CodeCategoryType\.IAC,$",
        CODE_CATEGORY_LINE,
        "CheckType.AI_SKILLS_SCAN:",
        "CodeCategoryMapping entry in checkov/common/bridgecrew/code_categories.py",
    )

    # 3a. import the runner in main.py
    _insert_before(
        main_path,
        r"^from checkov\.ansible\.runner import Runner as ansible_runner$",
        IMPORT_LINE,
        "ai_skills_scan_runner",
        "runner import in checkov/main.py",
    )

    # 3b. add the runner to DEFAULT_RUNNERS
    _insert_after(
        main_path,
        r"^DEFAULT_RUNNERS[^=]*= \[$",
        RUNNER_ENTRY,
        "ai_skills_scan_runner(),",
        "ai_skills_scan_runner() in DEFAULT_RUNNERS (checkov/main.py)",
    )

    # 4. register the framework registry for docs / --list
    _insert_before(
        docs_path,
        r"^from checkov\.argo_workflows\.checks\.registry import registry as argo_workflows_registry$",
        DOCS_IMPORT_LINE,
        "ai_skills_scan_registry",
        "registry import in checkov/docs_generator.py",
    )

    # 5. add the ai_skills_scan listing block in docs_generator.get_checks
    #    checkov renamed the final return statement of get_checks: older
    #    releases end with "return printable_checks_list", current main ends
    #    with "return sorted(printable_checks_list, key=get_compare_key)".
    try:
        _insert_before(
            docs_path,
            r"^    return sorted\(printable_checks_list, key=get_compare_key\)",
            DOCS_LIST_BLOCK,
            '"all", "ai_skills_scan")',
            "ai_skills_scan listing block in checkov/docs_generator.py",
        )
    except PatchError:
        _insert_before(
            docs_path,
            r"^    return printable_checks_list$",
            DOCS_LIST_BLOCK,
            '"all", "ai_skills_scan")',
            "ai_skills_scan listing block in checkov/docs_generator.py",
        )

    print("All patches applied successfully.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo_root", help="path to the checkov repository clone")
    args = parser.parse_args()

    repo_root = Path(args.repo_root)
    if not (repo_root / "checkov").is_dir():
        print(f"ERROR: {repo_root} does not look like a checkov clone", file=sys.stderr)
        return 2

    try:
        patch(repo_root)
    except PatchError as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        print(
            "\nThe checkov source layout may have changed. Apply these five edits manually:\n"
            f"  1. checkov/common/bridgecrew/check_type.py: add '{CHECK_TYPE_LINE.strip()}' to the CheckType dataclass\n"
            f"  2. checkov/common/bridgecrew/code_categories.py: add '{CODE_CATEGORY_LINE.strip()}' to CodeCategoryMapping\n"
            f"  3. checkov/main.py: add '{IMPORT_LINE}' and '{RUNNER_ENTRY.strip()}' to DEFAULT_RUNNERS\n"
            f"  4. checkov/docs_generator.py: add '{DOCS_IMPORT_LINE}' at the top\n"
            "  5. checkov/docs_generator.py (function get_checks): add before the final"
            " 'return printable_checks_list' / 'return sorted(printable_checks_list, ...)'"
            " statement:\n"
            f"{DOCS_LIST_BLOCK}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
