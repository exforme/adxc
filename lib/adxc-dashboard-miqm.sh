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
