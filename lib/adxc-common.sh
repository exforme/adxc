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
