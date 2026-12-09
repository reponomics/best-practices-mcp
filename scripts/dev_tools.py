"""Small shell-independent operations used by the canonical Makefile."""

import argparse
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def show_help(makefile: Path) -> None:
    """Generate help from the Makefile's existing target annotations."""
    for line in makefile.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^([a-zA-Z0-9_-]+):.*?## (.+)$", line)
        if match:
            print(f"  {match[1]:<22} {match[2]}")


def check_tooling(root: Path) -> None:
    """Check uv inventory and the checkout's first-party OSV license evidence."""
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    uv = project["tool"]["uv"]
    groups = project["dependency-groups"]
    if uv.get("default-groups", ["dev"]) != ["dev"]:
        raise ValueError("Only the dev group should be installed by default")
    if any(re.match(r"uv(?:[<>=!~;\[]|$)", entry) for entry in groups["dev"]):
        raise ValueError("uv belongs in audit-tools, not the installed dev group")
    lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    check_uv_inventory(uv["required-version"], groups["audit-tools"], lock)
    check_first_party_license(root, project["project"], lock)
    print("uv bootstrap requirement and audit inventory agree")


def check_uv_inventory(requirement: str, audit_tools: list[str], lock: dict[str, Any]) -> None:
    """Keep the CI pin audited while allowing compatible local and updater executables."""
    minimum = re.fullmatch(r">=([0-9]+)\.([0-9]+)\.([0-9]+)", requirement)
    if minimum is None:
        raise ValueError("tool.uv.required-version must declare a minimum uv release (>=X.Y.Z)")
    pin = re.fullmatch(r"uv==([0-9]+\.[0-9]+\.[0-9]+)", " ".join(audit_tools))
    if pin is None:
        raise ValueError("audit-tools must contain one exact uv release")
    version = pin.group(1)
    if tuple(map(int, version.split("."))) < tuple(map(int, minimum.groups())):
        raise ValueError("The audit-tools uv pin must satisfy tool.uv.required-version")
    versions = {package["version"] for package in lock["package"] if package["name"] == "uv"}
    if versions != {version}:
        raise ValueError("uv.lock must match the audit-tools uv pin used by CI and OSV")


def check_first_party_license(root: Path, project: dict[str, Any], lock: dict[str, Any]) -> None:
    """Bind the version-independent correction to this MIT-licensed local project."""
    if project.get("license") != "MIT":
        raise ValueError("Reassess the first-party OSV override when the project license changes")
    packages = [package for package in lock["package"] if package["name"] == project["name"]]
    if len(packages) != 1 or packages[0].get("source") != {"editable": "."}:
        raise ValueError("The first-party OSV override requires a unique local editable root")
    policy = tomllib.loads((root / "osv-scanner.toml").read_text(encoding="utf-8"))
    overrides = [
        {key: value for key, value in entry.items() if key != "reason"}
        for entry in policy.get("PackageOverrides", [])
        if entry.get("name") == project["name"]
    ]
    expected = {
        "name": project["name"],
        "ecosystem": "PyPI",
        "license": {"override": [project["license"]]},
    }
    if overrides != [expected]:
        raise ValueError("Require one first-party MIT license override without filters or ignores")


def check_distributions(dist: Path) -> None:
    """Pass distribution filenames to Twine without relying on shell globbing."""
    artifacts = sorted([*dist.glob("*.whl"), *dist.glob("*.tar.gz")])
    if not artifacts:
        raise ValueError("No wheel or source distribution found")
    subprocess.run(
        [sys.executable, "-m", "twine", "check", "--strict", *map(str, artifacts)],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("help")
    sub.add_parser("tooling-check")
    artifacts = sub.add_parser("check-dist")
    artifacts.add_argument("--dist", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "help":
        show_help(ROOT / "Makefile")
    elif args.command == "tooling-check":
        check_tooling(ROOT)
    else:
        check_distributions(args.dist)


if __name__ == "__main__":
    main()
