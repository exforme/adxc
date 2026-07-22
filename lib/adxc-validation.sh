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
