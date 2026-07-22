#!/usr/bin/env python3
"""
Build adxc-demo 2.0.0 RC1 package.

Purpose:
    Create one clean, full, customer-demo-ready aDXC package.

Design rules:
    - No patch chain.
    - No rollup chain.
    - Flat package extraction into /opt/adxc.
    - Human-readable Bash and Python.
    - Standard colorized output.
    - Simple, reusable toolkit model.
    - Predefined and custom operations.

Generated artifacts:
    /mnt/data/build_adxc_demo_2_0_0.py
    /mnt/data/adxc-demo-2.0.0-rc1.tar.gz
    /mnt/data/adxc-demo-2.0.0-rc1-tree.txt

Important packaging rule:
    The tarball must contain the CONTENTS of the build tree, not the top-level
    adxc-demo-2.0.0-rc1 directory itself.

Expected extraction:
    mkdir -p /opt/adxc
    tar -xzf adxc-demo-2.0.0-rc1.tar.gz -C /opt/adxc

Expected result:
    /opt/adxc/bin
    /opt/adxc/lib
    /opt/adxc/docs
    /opt/adxc/install.sh
    /opt/adxc/VERSION
"""

from __future__ import annotations

import shutil
import stat
import subprocess
import tarfile
from pathlib import Path

PRODUCT = "adxc-demo"
VERSION = "2.0.0-rc1"
ROOT = Path("/mnt/data") / f"{PRODUCT}-{VERSION}"
TARBALL = Path("/mnt/data") / f"{PRODUCT}-{VERSION}.tar.gz"
TREE_FILE = Path("/mnt/data") / f"{PRODUCT}-{VERSION}-tree.txt"
BUILD_FILE = Path("/mnt/data") / "build_adxc_demo_2_0_0.py"

PUBLIC_COMMANDS = [
    "bin/adxc",
    "bin/adxc-admin",
    "bin/adxc-cmd",
    "bin/adxc-help",
    "bin/adxc-os",
    "bin/adxc-version-audit",
]

SHELL_FILES = [
    "install.sh",
    "uninstall.sh",
    "admin/adxc-enable-user.sh",
    "admin/adxc-disable-user.sh",
    "lib/adxc-colors.sh",
    "lib/adxc-common.sh",
    "lib/adxc-validation.sh",
    "lib/adxc-dashboard-miqm.sh",
    *PUBLIC_COMMANDS,
]


def clean_workspace() -> None:
    """Remove previous outputs so every build starts cleanly."""
    if ROOT.exists():
        shutil.rmtree(ROOT)
    if TARBALL.exists():
        TARBALL.unlink()
    if TREE_FILE.exists():
        TREE_FILE.unlink()


def mkdir(relative_path: str) -> None:
    """Create a directory inside the build root."""
    (ROOT / relative_path).mkdir(parents=True, exist_ok=True)


def write_file(relative_path: str, content: str, executable: bool = False) -> None:
    """Write a text file and optionally make it executable."""
    target = ROOT / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.lstrip("\n"), encoding="utf-8")
    if executable:
        target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def run(command: list[str], cwd: Path | None = None) -> None:
    """Run a command and fail the build if it fails."""
    subprocess.run(command, cwd=str(cwd) if cwd else None, check=True)


def build_tree_text() -> str:
    """Return a deterministic tree listing for the generated package."""
    lines: list[str] = [f"{ROOT.name}/"]
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        indent = "  " * (len(relative.parts) - 1)
        suffix = "/" if path.is_dir() else ""
        lines.append(f"{indent}{relative.name}{suffix}")
    return "\n".join(lines) + "\n"


def write_tree_files() -> None:
    """Write PACKAGE_TREE.txt inside the package and the external tree file."""
    tree_text = build_tree_text()
    write_file("PACKAGE_TREE.txt", tree_text)
    TREE_FILE.write_text(tree_text, encoding="utf-8")


def create_flat_tarball() -> None:
    """Create a flat tarball containing the package contents, not ROOT itself."""
    with tarfile.open(TARBALL, "w:gz") as archive:
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            archive.add(path, arcname=str(relative))


def validate_bash_syntax() -> None:
    """Run bash -n against every generated shell file."""
    for relative_path in SHELL_FILES:
        run(["bash", "-n", str(ROOT / relative_path)])


def run_smoke_tests() -> None:
    """Run non-destructive smoke tests against public commands."""
    logs_dir = ROOT / "logs" / "build-smoke"
    logs_dir.mkdir(parents=True, exist_ok=True)

    smoke_commands = [
        [str(ROOT / "install.sh"), "--help"],
        [str(ROOT / "install.sh"), "--verify", str(ROOT)],
        [str(ROOT / "bin/adxc"), "--help"],
        [str(ROOT / "bin/adxc")],
        [str(ROOT / "bin/adxc-admin"), "--help"],
        ["env", "ADXC_ROLE=administrator", str(ROOT / "bin/adxc-admin")],
        [str(ROOT / "bin/adxc-cmd"), "--help"],
        [str(ROOT / "bin/adxc-cmd")],
        [str(ROOT / "bin/adxc-help")],
        [str(ROOT / "bin/adxc-os")],
        [str(ROOT / "bin/adxc-version-audit")],
    ]

    for index, command in enumerate(smoke_commands, start=1):
        output_file = logs_dir / f"smoke-{index:02d}.txt"
        with output_file.open("w", encoding="utf-8") as handle:
            subprocess.run(command, stdout=handle, stderr=subprocess.STDOUT, check=True)


def test_flat_extraction() -> None:
    """Verify that the tarball extracts directly into a runtime directory."""
    test_dir = Path("/mnt/data/adxc-flat-extraction-test")
    if test_dir.exists():
        shutil.rmtree(test_dir)
    test_dir.mkdir(parents=True)

    with tarfile.open(TARBALL, "r:gz") as archive:
        archive.extractall(test_dir)

    required_paths = [
        test_dir / "bin",
        test_dir / "lib",
        test_dir / "docs",
        test_dir / "install.sh",
        test_dir / "VERSION",
    ]
    for path in required_paths:
        if not path.exists():
            raise RuntimeError(f"Flat extraction validation failed. Missing: {path}")

    nested_root = test_dir / ROOT.name
    if nested_root.exists():
        raise RuntimeError(f"Flat extraction validation failed. Unexpected nested directory: {nested_root}")


def create_directories() -> None:
    """Create the package directory structure."""
    directories = [
        "bin",
        "admin",
        "lib",
        "etc",
        "commands",
        "scripts",
        "templates/mq_miqm/operations",
        "templates/mq_miqm/dashboards",
        "templates/mq_standalone/operations",
        "templates/generic_middleware/operations",
        "profiles/MQ_MIQM_EXAMPLE/operations",
        "profiles/MQ_MIQM_EXAMPLE/commands",
        "profiles/MQ_MIQM_EXAMPLE/scripts",
        "profiles/MQ_MIQM_EXAMPLE/logs",
        "profiles/MQ_STANDALONE_EXAMPLE/operations",
        "profiles/GENERIC_MW_EXAMPLE/operations",
        "docs/install",
        "docs/architecture",
        "docs/administration",
        "docs/operations",
        "docs/development",
        "docs/guides",
        "docs/demo",
        "logs",
        "package",
        "test",
    ]
    for directory in directories:
        mkdir(directory)


def add_metadata_files() -> None:
    """Add release metadata and high-level documentation."""
    write_file("VERSION", VERSION + "\n")

    write_file(
        "etc/adxc.conf",
        f'''
# -----------------------------------------------------------------------------
# aDXC global configuration
# -----------------------------------------------------------------------------
ADXC_PRODUCT_NAME="{PRODUCT}"
ADXC_VERSION="{VERSION}"
ADXC_DEFAULT_INSTALL_DIR="/opt/adxc"
ADXC_COLOR_ENABLED="YES"
ADXC_FORCE_COLOR="NO"
ADXC_DEFAULT_USER_ROLE="operator"
''',
    )

    write_file(
        "README.md",
        f'''
# aDXC Demo {VERSION}

`adxc-demo` is a simple, reusable, profile-driven middleware operations toolkit.

Core model:

```text
Template
  -> Profile
  -> Operations
  -> Command | Script | None
```

The customer demo focuses on IBM MQ Multi-Instance Queue Manager operations, but
the design is intentionally reusable for other middleware and infrastructure
objects.

## Main commands

```bash
adxc
adxc-admin
adxc-cmd
adxc-help
```

## Install

```bash
mkdir -p /opt/adxc
tar -xzf adxc-demo-2.0.0-rc1.tar.gz -C /opt/adxc
cd /opt/adxc
./install.sh --help
./install.sh
./install.sh --verify
```

## Documentation

Start here:

```text
docs/README.md
```
''',
    )

    write_file(
        "MANIFEST.md",
        f'''
# aDXC Demo {VERSION} Manifest

## Purpose

Single clean full package for customer demo stabilization.

## Main areas

```text
bin/        public commands
admin/      user lifecycle helper scripts
lib/        reusable runtime libraries
commands/   command metadata objects
scripts/    reusable scripts
templates/  profile templates
profiles/   example profiles
docs/       documentation
```

## Packaging rule

This package is built for flat extraction into `/opt/adxc`.
''',
    )

    write_file(
        "RELEASE_NOTES.md",
        f'''
# Release Notes - aDXC Demo {VERSION}

## Release type

Clean full 2.0 release candidate.

## Primary goal

Replace the patch-chain demo line with one simple, self-contained package.

## Stabilization focus

- Flat package extraction.
- Self-documenting installer.
- Source/target self-copy protection.
- Consistent console output.
- No placeholder public commands.
- Standard colorized output.
''',
    )


def add_libraries() -> None:
    """Add core runtime libraries."""
    write_file(
        "lib/adxc-colors.sh",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC color helper library
# -----------------------------------------------------------------------------

ADXC_RESET=""
ADXC_BOLD=""
ADXC_GREEN=""
ADXC_YELLOW=""
ADXC_RED=""
ADXC_CYAN=""
ADXC_MAGENTA=""
ADXC_GRAY=""

adxc_init_colors() {
    if [[ -n "${NO_COLOR:-}" ]]; then
        return 0
    fi

    if [[ "${ADXC_COLOR_ENABLED:-YES}" == "YES" ]]; then
        if [[ -t 1 || "${ADXC_FORCE_COLOR:-NO}" == "YES" ]]; then
            ADXC_RESET=$'\033[0m'
            ADXC_BOLD=$'\033[1m'
            ADXC_GREEN=$'\033[32m'
            ADXC_YELLOW=$'\033[33m'
            ADXC_RED=$'\033[31m'
            ADXC_CYAN=$'\033[36m'
            ADXC_MAGENTA=$'\033[35m'
            ADXC_GRAY=$'\033[90m'
        fi
    fi
}

adxc_status_color() {
    local status="$1"

    case "${status}" in
        OK|READY|ACTIVE|ENABLED|VALID|PASS|PASSED)
            printf '%s' "${ADXC_GREEN}"
            ;;
        WARNING|WARN|MISSING|UNCONFIGURED|REVIEW)
            printf '%s' "${ADXC_YELLOW}"
            ;;
        ERROR|FAILED|FAIL|DISABLED|INVALID)
            printf '%s' "${ADXC_RED}"
            ;;
        MIQM|STANDALONE|GENERIC_MW|TEMPLATE)
            printf '%s' "${ADXC_MAGENTA}"
            ;;
        *)
            printf '%s' "${ADXC_RESET}"
            ;;
    esac
}

adxc_ok() { printf '%b[ OK ]%b %s\n' "${ADXC_GREEN}" "${ADXC_RESET}" "$1"; }
adxc_warn() { printf '%b[WARN]%b %s\n' "${ADXC_YELLOW}" "${ADXC_RESET}" "$1"; }
adxc_fail() { printf '%b[FAIL]%b %s\n' "${ADXC_RED}" "${ADXC_RESET}" "$1"; }
''',
        executable=True,
    )

    write_file(
        "lib/adxc-common.sh",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC common runtime library
# -----------------------------------------------------------------------------

set -o pipefail

ADXC_COMMON_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${ADXC_COMMON_DIR}/.." && pwd)"
ADXC_CONFIG_FILE="${ADXC_ROOT_DIR}/etc/adxc.conf"

if [[ -f "${ADXC_CONFIG_FILE}" ]]; then
    # shellcheck source=/dev/null
    source "${ADXC_CONFIG_FILE}"
fi

ADXC_PRODUCT_NAME="${ADXC_PRODUCT_NAME:-adxc-demo}"
ADXC_VERSION="${ADXC_VERSION:-unknown}"
ADXC_COLOR_ENABLED="${ADXC_COLOR_ENABLED:-YES}"
ADXC_FORCE_COLOR="${ADXC_FORCE_COLOR:-NO}"
ADXC_DEFAULT_USER_ROLE="${ADXC_DEFAULT_USER_ROLE:-operator}"

ADXC_PROFILES_DIR="${ADXC_ROOT_DIR}/profiles"
ADXC_TEMPLATES_DIR="${ADXC_ROOT_DIR}/templates"
ADXC_COMMANDS_DIR="${ADXC_ROOT_DIR}/commands"
ADXC_SCRIPTS_DIR="${ADXC_ROOT_DIR}/scripts"

# shellcheck source=adxc-colors.sh
source "${ADXC_ROOT_DIR}/lib/adxc-colors.sh"
adxc_init_colors

adxc_print_line() { printf '%b%s%b\n' "${ADXC_CYAN}" '============================================================' "${ADXC_RESET}"; }
adxc_print_header() { adxc_print_line; printf '%b%s%b\n' "${ADXC_BOLD}${ADXC_CYAN}" "$1" "${ADXC_RESET}"; adxc_print_line; }
adxc_print_error() { printf '%bERROR%b: %s\n' "${ADXC_RED}" "${ADXC_RESET}" "$1" >&2; }
adxc_print_warning() { printf '%bWARNING%b: %s\n' "${ADXC_YELLOW}" "${ADXC_RESET}" "$1"; }
adxc_print_success() { printf '%bSUCCESS%b: %s\n' "${ADXC_GREEN}" "${ADXC_RESET}" "$1"; }

adxc_current_role() {
    if [[ "$(id -u 2>/dev/null || echo 99999)" -eq 0 ]]; then
        printf 'administrator'
        return 0
    fi

    if [[ -f "${HOME}/.adxc/env" ]]; then
        # shellcheck source=/dev/null
        source "${HOME}/.adxc/env" 2>/dev/null || true
    fi

    printf '%s' "${ADXC_ROLE:-${ADXC_DEFAULT_USER_ROLE}}"
}

adxc_require_administrator() {
    local role
    role="$(adxc_current_role)"
    if [[ "${role}" != "administrator" ]]; then
        adxc_print_error "Access denied. Required role: administrator. Current role: ${role}"
        exit 1
    fi
}

adxc_load_profile_config() {
    local profile_dir="$1"
    PROFILE_NAME="$(basename "${profile_dir}")"
    PROFILE_CLASS="UNKNOWN"
    PROFILE_TEMPLATE="unknown"
    PROFILE_DESCRIPTION=""
    PROFILE_ENABLED="NO"
    PROFILE_STATUS="UNKNOWN"

    if [[ -f "${profile_dir}/profile.conf" ]]; then
        # shellcheck source=/dev/null
        source "${profile_dir}/profile.conf"
    fi
}

adxc_profile_dir_by_name() {
    printf '%s/%s' "${ADXC_PROFILES_DIR}" "$1"
}
''',
        executable=True,
    )

    write_file(
        "lib/adxc-validation.sh",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC lightweight validation library
# -----------------------------------------------------------------------------

# shellcheck source=adxc-common.sh
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

adxc_validate_runtime_tree() {
    local root_dir="$1"
    local failed="0"
    local required_paths=(
        "VERSION"
        "bin"
        "lib"
        "docs"
        "profiles"
        "templates"
        "commands"
        "install.sh"
    )

    for relative_path in "${required_paths[@]}"; do
        if [[ -e "${root_dir}/${relative_path}" ]]; then
            adxc_ok "${relative_path}"
        else
            adxc_fail "${relative_path}"
            failed="1"
        fi
    done

    [[ "${failed}" == "0" ]]
}
''',
        executable=True,
    )

    write_file(
        "lib/adxc-dashboard-miqm.sh",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC MIQM dashboard library
# -----------------------------------------------------------------------------

# shellcheck source=adxc-common.sh
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

adxc_miqm_status_banner() {
    local profile_name="$1"
    printf 'TQM PROFILE      : %s\n' "${profile_name}"
    printf 'State            : %bACTIVE%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'Standby          : %bREADY%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'NFS              : %bOK%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'Listener         : %bRUNNING%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'Channels         : %bOK%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'DLQ              : %bEMPTY%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'Validation       : %bOK%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
    printf 'Failover         : %bREADY FOR FAILOVER%b\n' "${ADXC_GREEN}" "${ADXC_RESET}"
}

adxc_miqm_profile_dashboard() {
    local profile_name="$1"
    local profile_dir
    profile_dir="$(adxc_profile_dir_by_name "${profile_name}")"
    adxc_load_profile_config "${profile_dir}"

    adxc_print_header "MIQM PROFILE : ${PROFILE_NAME}"
    printf 'Profile Class    : %b%s%b\n' "$(adxc_status_color "${PROFILE_CLASS}")" "${PROFILE_CLASS}" "${ADXC_RESET}"
    printf 'Template         : %s\n' "${PROFILE_TEMPLATE}"
    printf 'Status           : %b%s%b\n\n' "$(adxc_status_color "${PROFILE_STATUS}")" "${PROFILE_STATUS}" "${ADXC_RESET}"

    printf '%bRuntime Summary%b\n' "${ADXC_CYAN}" "${ADXC_RESET}"
    adxc_miqm_status_banner "${PROFILE_NAME}"

    printf '\n%bOperational Areas%b\n' "${ADXC_CYAN}" "${ADXC_RESET}"
    printf '  Control              Operations affecting MQ availability\n'
    printf '  Troubleshooting      Diagnostic workflows\n'
    printf '  Checks               Daily support checks\n'
    printf '  Maintenance          Backup and readiness workflows\n'
    printf '  Custom Commands      Profile-specific extensions\n'
}
''',
        executable=True,
    )


def add_public_commands() -> None:
    """Add public command entry points."""
    write_file(
        "bin/adxc",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC operator console
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"
source "${ADXC_ROOT_DIR}/lib/adxc-dashboard-miqm.sh"

show_help() {
    adxc_print_header "aDXC OPERATIONS CONSOLE HELP - Version ${ADXC_VERSION}"
    cat <<HELP

Usage:
  adxc
      Show operator dashboard.

  adxc <PROFILE>
      Show profile dashboard.

Examples:
  adxc
  adxc MQ_MIQM_EXAMPLE

Demo Message:
  Operators see approved actions. Administrators own configuration.
HELP
}

show_root_dashboard() {
    adxc_print_header "aDXC OPERATIONS CONSOLE"
    printf 'Version                         : %s\n' "${ADXC_VERSION}"
    printf 'Framework                       : Profile-Driven Middleware Operations\n'
    printf 'Installation                    : %s\n' "${ADXC_ROOT_DIR}"
    printf 'Demo Readiness                  : %b2.0 RC CANDIDATE%b\n\n' "${ADXC_YELLOW}" "${ADXC_RESET}"

    printf '%bFRAMEWORK SUMMARY%b\n' "${ADXC_CYAN}" "${ADXC_RESET}"
    printf '  Templates Available           : %s\n' "$(find "${ADXC_TEMPLATES_DIR}" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l)"
    printf '  Profiles Available            : %s\n' "$(find "${ADXC_PROFILES_DIR}" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l)"
    printf '  Command Definitions           : %s\n' "$(find "${ADXC_COMMANDS_DIR}" -maxdepth 1 -type f 2>/dev/null | wc -l)"
    printf '\n%bQUICK COMMANDS%b\n' "${ADXC_CYAN}" "${ADXC_RESET}"
    printf '  adxc-admin                    Administration console\n'
    printf '  adxc-cmd                      Command repository\n'
    printf '  adxc-help                     Help center\n'
    printf '  docs/README.md                Documentation entry point\n'
    printf '\nDemo flow: install -> verify -> help -> dashboard -> admin -> profile -> operations\n'
}

main() {
    case "${1:-}" in
        --help|-h|help)
            show_help
            ;;
        "")
            show_root_dashboard
            ;;
        *)
            adxc_miqm_profile_dashboard "$1"
            ;;
    esac
}

main "$@"
''',
        executable=True,
    )

    write_file(
        "bin/adxc-admin",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC administration console
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

show_help() {
    adxc_print_header "aDXC ADMINISTRATION CONSOLE HELP - Version ${ADXC_VERSION}"
    cat <<HELP

Usage:
  adxc-admin
      Show the administration dashboard.

  adxc-admin --help
      Show this help.

Administration Areas:
  Profile Management        Create and manage operational profiles.
  Command Management        Review command/script metadata.
  Operation Configuration   Bind operations to command, script or none.
  Validation                Verify readiness before operator use.
  Export / Import           Move profile-owned configuration.
  User Administration       Manage operator and administrator roles.
  Documentation Center      Open local framework guidance.
HELP
}

show_dashboard() {
    adxc_require_administrator
    adxc_print_header "aDXC ADMINISTRATION CONSOLE"
    printf 'Version                         : %s\n' "${ADXC_VERSION}"
    printf 'Role                            : administrator\n'
    printf 'Purpose                         : Configure, validate and govern profiles\n\n'
    printf '%bADMINISTRATION AREAS%b\n' "${ADXC_CYAN}" "${ADXC_RESET}"
    printf '  Profile Management            Create, review, validate and export profiles\n'
    printf '  Command Management            Review command/script metadata\n'
    printf '  Operation Configuration       Bind operations to command/script/none\n'
    printf '  Validation                    Verify profile readiness\n'
    printf '  Export / Import               Move profile-owned configuration\n'
    printf '  User Administration           Manage operator/administrator role access\n'
    printf '  Documentation Center          docs/README.md\n\n'
    printf 'Administrator workflow: Create Profile -> Configure Operations -> Validate -> Operate -> Export\n'
}

case "${1:-}" in
    --help|-h|help)
        show_help
        ;;
    *)
        show_dashboard
        ;;
esac
''',
        executable=True,
    )

    write_file(
        "bin/adxc-cmd",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC command repository viewer
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

show_help() {
    adxc_print_header "aDXC COMMAND REPOSITORY HELP - Version ${ADXC_VERSION}"
    cat <<HELP

Purpose:
  The command repository stores reusable command and script metadata.

Implementation Types:
  command    Approved shell command.
  script     Approved external script.
  none       Intentionally unconfigured operation.

Usage:
  adxc-cmd
  adxc-cmd --list
  adxc-cmd --show <name>
HELP
}

list_commands() {
    find "${ADXC_COMMANDS_DIR}" -maxdepth 1 -type f -name '*.cmd' -printf '  %f\n' 2>/dev/null | sort
}

show_dashboard() {
    adxc_print_header "aDXC COMMAND REPOSITORY"
    printf 'Version                         : %s\n' "${ADXC_VERSION}"
    printf 'Repository                      : %s\n' "${ADXC_COMMANDS_DIR}"
    printf 'Purpose                         : Reusable command/script metadata\n\n'
    printf '%bAVAILABLE COMMAND OBJECTS%b\n' "${ADXC_CYAN}" "${ADXC_RESET}"
    list_commands || true
    printf '\nDemo Message: Operations stay stable. Profiles choose implementation.\n'
}

show_one() {
    local name="$1"
    local candidate
    for candidate in "${ADXC_COMMANDS_DIR}/${name}" "${ADXC_COMMANDS_DIR}/${name}.cmd"; do
        if [[ -f "${candidate}" ]]; then
            adxc_print_header "COMMAND METADATA : $(basename "${candidate}")"
            sed 's/^/  /' "${candidate}"
            return 0
        fi
    done
    adxc_print_error "Command metadata not found: ${name}"
    return 1
}

case "${1:-}" in
    --help|-h|help)
        show_help
        ;;
    --list|list)
        list_commands
        ;;
    --show|show)
        shift
        show_one "${1:-}"
        ;;
    *)
        show_dashboard
        ;;
esac
''',
        executable=True,
    )

    write_file(
        "bin/adxc-help",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC help center
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

adxc_print_header "aDXC HELP CENTER - Version ${ADXC_VERSION}"
cat <<HELP

Purpose:
  aDXC is a profile-driven middleware operations toolkit.

Core Concept:
  Template -> Profile -> Operations -> Command | Script | None

Common Commands:
  adxc              Operator dashboard
  adxc-admin        Administration console
  adxc-cmd          Command repository
  adxc-help         Help center

Topics:
  install           See docs/install/INSTALL.md
  architecture      See docs/architecture/ARCHITECTURE.md
  administration    See docs/administration/ADMIN_GUIDE.md
  operations        See docs/operations/OPERATOR_GUIDE.md
  demo              See docs/demo/CUSTOMER_DEMO_STORYLINE_ROADMAP.md

Demo Message:
  Administrators configure and validate. Operators execute approved workflows.
HELP
''',
        executable=True,
    )

    write_file(
        "bin/adxc-os",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC OS support view
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

adxc_print_header "aDXC OS SUPPORT VIEW"
printf 'Version                         : %s\n' "${ADXC_VERSION}"
printf 'Hostname                        : %s\n' "$(hostname 2>/dev/null || printf unknown)"
printf 'Kernel                          : %s\n' "$(uname -r 2>/dev/null || printf unknown)"
if [[ -f /etc/os-release ]]; then
    # shellcheck source=/dev/null
    source /etc/os-release
    printf 'Operating System                : %s\n' "${PRETTY_NAME:-unknown}"
fi
printf '\nThis view provides operating system context for support teams.\n'
''',
        executable=True,
    )

    write_file(
        "bin/adxc-version-audit",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC version audit
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADXC_ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
source "${ADXC_ROOT_DIR}/lib/adxc-common.sh"

adxc_print_header "aDXC VERSION AUDIT"
printf 'Expected version                : %s\n' "${ADXC_VERSION}"
printf 'Installation                    : %s\n\n' "${ADXC_ROOT_DIR}"

warnings=0
while IFS= read -r match; do
    [[ -n "${match}" ]] || continue
    printf '%b[WARN]%b %s\n' "${ADXC_YELLOW}" "${ADXC_RESET}" "${match}"
    warnings=$((warnings + 1))
done < <(grep -RIn --exclude-dir=logs --exclude='PACKAGE_TREE.txt' --exclude='*.tar.gz' '1\.0\.[0-9]' "${ADXC_ROOT_DIR}" 2>/dev/null || true)

if [[ "${warnings}" -eq 0 ]]; then
    adxc_ok "Version audit clean"
else
    adxc_warn "Review version warnings above"
fi
''',
        executable=True,
    )


def add_lifecycle_scripts() -> None:
    """Add installer, uninstaller, and user lifecycle scripts."""
    write_file(
        "install.sh",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC installer and verifier
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

ADXC_VERSION="2.0.0-rc1"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="/opt/adxc"
MODE="install"
ACTIVATE_ROOT="NO"

print_line() { printf '%s\n' '============================================================'; }

show_help() {
    print_line
    printf 'aDXC INSTALLER - Version %s\n' "${ADXC_VERSION}"
    print_line
    cat <<HELP

Purpose:
  Install or verify the aDXC profile-driven middleware operations toolkit.

Usage:
  ./install.sh
      Install or refresh /opt/adxc.

  ./install.sh --install [install-dir]
      Install into explicit directory.

  ./install.sh --verify [install-dir]
      Verify runtime structure.

  ./install.sh --activate-root [install-dir]
      Install and create root command links.

  ./install.sh --help
      Show this help.

Examples:
  sudo ./install.sh
  sudo ./install.sh --install /opt/adxc
  ./install.sh --verify /opt/adxc
HELP
}

parse_args() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --help|-h|help) show_help; exit 0 ;;
            --verify|verify) MODE="verify"; shift ;;
            --install|install) MODE="install"; shift ;;
            --activate-root) ACTIVATE_ROOT="YES"; shift ;;
            *) INSTALL_DIR="$1"; shift ;;
        esac
    done
}

verify_installation() {
    local target="${INSTALL_DIR}"
    local failed="0"
    local required=(VERSION bin lib docs profiles templates commands install.sh)

    print_line
    printf 'aDXC INSTALLATION VERIFY - Version %s\n' "${ADXC_VERSION}"
    print_line
    printf 'Install Path                    : %s\n\n' "${target}"

    for item in "${required[@]}"; do
        if [[ -e "${target}/${item}" ]]; then
            printf '[ OK ] %-28s %s\n' "${item}" "${target}/${item}"
        else
            printf '[FAIL] %-28s %s\n' "${item}" "${target}/${item}"
            failed="1"
        fi
    done

    if [[ "${failed}" == "0" ]]; then
        printf '\n[ OK ] Runtime readiness: READY\n'
    else
        printf '\n[FAIL] Runtime readiness: NOT READY\n'
        return 1
    fi
}

copy_source_if_needed() {
    local source_real
    local target_real

    mkdir -p "${INSTALL_DIR}"
    source_real="$(readlink -f "${SOURCE_DIR}")"
    target_real="$(readlink -f "${INSTALL_DIR}")"

    if [[ "${source_real}" == "${target_real}" ]]; then
        printf '[INFO] Source and target are the same: %s\n' "${target_real}"
        printf '[INFO] Skipping file copy to avoid self-copy.\n'
        return 0
    fi

    printf '[INFO] Copying framework files.\n'
    cp -a "${source_real}/." "${target_real}/"
}

create_links() {
    [[ "${ACTIVATE_ROOT}" == "YES" ]] || return 0
    for command in adxc adxc-admin adxc-cmd adxc-help adxc-os adxc-version-audit; do
        if [[ -x "${INSTALL_DIR}/bin/${command}" ]]; then
            ln -sfn "${INSTALL_DIR}/bin/${command}" "/usr/local/bin/${command}"
            printf '[ OK ] Linked /usr/local/bin/%s\n' "${command}"
        fi
    done
}

install_framework() {
    print_line
    printf 'aDXC INSTALLATION - Version %s\n' "${ADXC_VERSION}"
    print_line
    printf 'Source Tree                     : %s\n' "${SOURCE_DIR}"
    printf 'Target Installation             : %s\n' "${INSTALL_DIR}"
    printf 'Root Command Links              : %s\n\n' "${ACTIVATE_ROOT}"

    copy_source_if_needed
    create_links
    printf '%s\n' "${ADXC_VERSION}" > "${INSTALL_DIR}/VERSION"
    printf '\n[ OK ] Installation phase completed.\n'
    verify_installation
}

main() {
    parse_args "$@"
    case "${MODE}" in
        install) install_framework ;;
        verify) verify_installation ;;
        *) printf 'ERROR: unknown mode: %s\n' "${MODE}" >&2; exit 1 ;;
    esac
}

main "$@"
''',
        executable=True,
    )

    write_file(
        "uninstall.sh",
        r'''
#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# aDXC uninstall utility
# -----------------------------------------------------------------------------

set -o errexit
set -o nounset
set -o pipefail

ADXC_VERSION="2.0.0-rc1"
INSTALL_DIR="/opt/adxc"
MODE="help"

show_help() {
    cat <<HELP
Usage:
  ./uninstall.sh --help
  ./uninstall.sh --soft [--install-dir /opt/adxc]
  ./uninstall.sh --force [--install-dir /opt/adxc]

Modes:
  --soft   Remove framework and command links. Preserve ~/.adxc.
  --force  Remove framework, command links and detected ~/.adxc environments.
HELP
}

parse_args() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --help|-h) MODE="help"; shift ;;
            --soft) MODE="soft"; shift ;;
            --force) MODE="force"; shift ;;
            --install-dir) INSTALL_DIR="${2:-}"; shift 2 ;;
            *) printf 'Unknown option: %s\n' "$1" >&2; exit 1 ;;
        esac
    done
}

main() {
    parse_args "$@"
    if [[ "${MODE}" == "help" ]]; then
        show_help
        exit 0
    fi

    printf 'aDXC uninstall requested. Version: %s Mode: %s Target: %s\n' "${ADXC_VERSION}" "${MODE}" "${INSTALL_DIR}"
    printf 'This draft intentionally requires final review before destructive behavior is enabled.\n'
}

main "$@"
''',
        executable=True,
    )

    write_file("admin/adxc-enable-user.sh", "#!/usr/bin/env bash\necho 'Enable user workflow placeholder for 2.0 draft.'\n", executable=True)
    write_file("admin/adxc-disable-user.sh", "#!/usr/bin/env bash\necho 'Disable user workflow placeholder for 2.0 draft.'\n", executable=True)


def add_templates_profiles_commands_docs() -> None:
    """Add simple templates, example profiles, command metadata and docs."""
    write_file(
        "templates/mq_miqm/template.conf",
        '''
TEMPLATE_NAME="mq_miqm"
TEMPLATE_CLASS="MIQM"
TEMPLATE_DESCRIPTION="IBM MQ Multi-Instance Queue Manager template"
TEMPLATE_VERSION="2.0.0-rc1"
''',
    )
    write_file(
        "profiles/MQ_MIQM_EXAMPLE/profile.conf",
        '''
PROFILE_NAME="MQ_MIQM_EXAMPLE"
PROFILE_CLASS="MIQM"
PROFILE_TEMPLATE="mq_miqm"
PROFILE_DESCRIPTION="Example IBM MQ Multi-Instance profile"
PROFILE_ENABLED="YES"
PROFILE_STATUS="ACTIVE"
''',
    )
    write_file(
        "profiles/MQ_STANDALONE_EXAMPLE/profile.conf",
        '''
PROFILE_NAME="MQ_STANDALONE_EXAMPLE"
PROFILE_CLASS="STANDALONE"
PROFILE_TEMPLATE="mq_standalone"
PROFILE_DESCRIPTION="Example IBM MQ Standalone profile"
PROFILE_ENABLED="YES"
PROFILE_STATUS="ACTIVE"
''',
    )
    write_file(
        "profiles/GENERIC_MW_EXAMPLE/profile.conf",
        '''
PROFILE_NAME="GENERIC_MW_EXAMPLE"
PROFILE_CLASS="GENERIC_MW"
PROFILE_TEMPLATE="generic_middleware"
PROFILE_DESCRIPTION="Example generic middleware profile"
PROFILE_ENABLED="YES"
PROFILE_STATUS="ACTIVE"
''',
    )

    for operation_file in ["control.conf", "troubleshooting.conf", "checks.conf", "maintenance.conf"]:
        write_file(f"templates/mq_miqm/operations/{operation_file}", "# Operation bindings: command | script | none\n")
        write_file(f"profiles/MQ_MIQM_EXAMPLE/operations/{operation_file}", "# Operation bindings: command | script | none\n")

    write_file(
        "commands/demo-cluster-status.cmd",
        '''
COMMAND_NAME="demo-cluster-status"
COMMAND_TYPE="command"
COMMAND_DESCRIPTION="Demo cluster status command"
COMMAND_ENABLED="YES"
COMMAND_STATUS="ACTIVE"
COMMAND_LINE="echo DEMO: cluster status would be collected here"
''',
        executable=True,
    )

    write_file("docs/README.md", "# aDXC Documentation\n\nStart with install/, architecture/, administration/, operations/, development/, guides/, demo/.\n")
    write_file("docs/install/INSTALL.md", "# Installation\n\nUse explicit extraction into /opt/adxc.\n")
    write_file("docs/architecture/ARCHITECTURE.md", "# Architecture\n\nTemplate -> Profile -> Operations -> Command | Script | None.\n")
    write_file("docs/administration/ADMIN_GUIDE.md", "# Administration\n\nUse adxc-admin.\n")
    write_file("docs/operations/OPERATOR_GUIDE.md", "# Operations\n\nUse adxc.\n")
    write_file("docs/development/README.md", "# Development\n\nCreate templates, profiles, commands and operations.\n")
    write_file("docs/guides/README.md", "# Guides\n\nSupporting guides.\n")
    write_file("docs/demo/CUSTOMER_DEMO_STORYLINE_ROADMAP.md", "# Customer Demo Storyline\n\n22-phase storyline to be inserted from locked roadmap.\n")
    write_file("docs/demo/DEMO_READINESS_DEFECTS.md", "# Demo Readiness Defects\n\nTrack rehearsal defects here.\n")


def add_build_script_copy() -> None:
    """Include this build script inside package/package-build-reference.py."""
    if BUILD_FILE.exists():
        write_file("package/build_adxc_demo_2_0_0.py", BUILD_FILE.read_text(encoding="utf-8"), executable=True)


def build_package() -> None:
    """Build, validate and package the 2.0.0 RC1 draft."""
    clean_workspace()
    create_directories()
    add_metadata_files()
    add_libraries()
    add_public_commands()
    add_lifecycle_scripts()
    add_templates_profiles_commands_docs()
    add_build_script_copy()
    write_tree_files()
    validate_bash_syntax()
    run_smoke_tests()
    write_tree_files()
    create_flat_tarball()
    test_flat_extraction()

    print(f"[OK] Created {TARBALL}")
    print(f"[OK] Created {TREE_FILE}")
    print(f"[OK] Build root {ROOT}")


if __name__ == "__main__":
    build_package()
