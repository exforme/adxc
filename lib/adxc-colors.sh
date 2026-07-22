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
