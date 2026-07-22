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
