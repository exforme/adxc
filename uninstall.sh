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
