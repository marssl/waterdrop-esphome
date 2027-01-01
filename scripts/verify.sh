#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."

esphome_bin=${ESPHOME_BIN:-esphome}
mkdir -p .verify/tmp .verify/pip-cache
work_dir=$(mktemp -d .verify/run.XXXXXX)
printf 'Evidence directory: %s\n' "$work_dir"

# Native ESP-IDF keeps a separate, machine-wide cache by default.
export ESPHOME_ESP_IDF_PREFIX="$PWD/.verify/idf"
export TMPDIR="$PWD/.verify/tmp"
export PIP_CACHE_DIR="$PWD/.verify/pip-cache"
unset IDF_PATH

failed=0
run() {
  local label=$1
  shift
  local -a statuses
  # Preserve tool output, masking workstation home paths and formatting CR progress as lines.
  set +e
  "$@" 2>&1 | tr '\r' '\n' | sed -E 's@/(Users|home)/[^/[:space:]"'\'']+@<local-home>@g; s@/var/folders/[^/]+/[^/]+@<local-temp>@g' \
    > "$work_dir/$label.log"
  statuses=("${PIPESTATUS[@]}")
  set -e
  printf '%s exit=%s\n' "$label" "${statuses[0]}" | tee -a "$work_dir/exit-codes.txt"
  if (("${statuses[0]}" || "${statuses[1]}" || "${statuses[2]}")); then
    tail -25 "$work_dir/$label.log"
    failed=1
    return 1
  fi
}

run version "$esphome_bin" version
if ! grep -qx 'Version: 2026\.11\.3' "$work_dir/version.log"; then
  printf 'ESPHome 2026.11.3 is required.\n' >&2
  exit 1
fi
cat "$work_dir/version.log"

# Copy only the sources consumed by ESPHome. Never read or copy firmware/secrets.yaml.
mkdir -p "$work_dir/config"
cp firmware/{base,builder-package,powerctrl,serial,status,valve,waterdrop-esphome}.yaml "$work_dir/config/"
cp -R firmware/{boards,components} "$work_dir/config/"
printf '%s\n' \
  'wifi_ssid: "Waterdrop-Test"' \
  'wifi_password: "synthetic-wifi-password"' \
  'ota_password: "synthetic-ota-password"' \
  'common_api_encryption_key: "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8="' \
  > "$work_dir/config/secrets.yaml"
printf '%s\n' 'packages: {waterdrop: !include builder-package.yaml}' > "$work_dir/config/dashboard.yaml"

mkdir -p "$work_dir/include/esphome"
ln -s "$PWD/firmware/components" "$work_dir/include/esphome/components"
run host-compile "${CXX:-c++}" -std=c++20 -Wall -Wextra -fsanitize=address,undefined \
  -fno-sanitize-recover=all -Itests/stubs -I"$work_dir/include" -Ifirmware/components \
  tests/protocol.cpp firmware/components/waterdrop_serial/frame.cpp \
  -o "$work_dir/protocol"
run host-tests "$work_dir/protocol"
cat "$work_dir/host-tests.log"

check_board() {
  local profile=$1 board=$2 flash=$3 order=$4 config=$5
  local config_log="$work_dir/$profile-config.log"
  export ESPHOME_DATA_DIR="$PWD/$work_dir/$profile-data"
  if run "$profile-config" "$esphome_bin" -s waterdrop_board "$profile" config "$config"; then
    if run "$profile-pins" python3 scripts/check_config.py "$config_log" "$board" "$flash" "$order"; then
      cat "$work_dir/$profile-pins.log"
      if run "$profile-compile" "$esphome_bin" -s waterdrop_board "$profile" compile "$config"; then
        grep -E 'Successfully compiled program|Successfully created .*image|ESPHome 2026\.11\.3' \
          "$work_dir/$profile-compile.log" || true
      fi
    fi
  fi
  return 0
}

check_board esp32-s3-tiny esp32-s3-devkitc1-n4r2 4MB RGB "$work_dir/config/waterdrop-esphome.yaml"
check_board esp32-s3-n16r8 esp32-s3-devkitc-1 16MB GRB "$work_dir/config/waterdrop-esphome.yaml"
export ESPHOME_DATA_DIR="$PWD/$work_dir/dashboard-data"
run dashboard-config "$esphome_bin" -s waterdrop_request_unknown_values true config "$work_dir/config/dashboard.yaml" || true
git diff --check
git diff --cached --check
exit "$failed"
