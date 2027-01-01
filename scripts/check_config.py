"""Check the relevant ESPHome resolved YAML sections from verify.sh."""

import re
import sys
from pathlib import Path


def require(text, pattern):
    if re.search(pattern, text, re.MULTILINE) is None:
        raise SystemExit(f"Expected resolved configuration matching: {pattern}")


def section(text, name):
    match = re.search(rf"^{name}:\n((?: +[^\n]*\n)*)", text, re.MULTILINE)
    if match is None:
        raise SystemExit(f"Missing resolved configuration section: {name}")
    return match[1]


def entity(text, domain, entity_id):
    for block in re.split(r"^  - ", section(text, domain), flags=re.MULTILINE):
        if re.search(rf"^ *(?:id): {entity_id}$", block, re.MULTILINE):
            return block
    raise SystemExit(f"Missing resolved entity: {domain}.{entity_id}")


path, board, flash, order = sys.argv[1:]
config = Path(path).read_text()
esp32 = section(config, "esp32")
require(esp32, rf"^  board: {re.escape(board)}$")
require(esp32, rf"^  flash_size: {flash}$")
require(esp32, r"^  toolchain: esp-idf$")
require(esp32, r"^    type: esp-idf$")
if flash == "16MB":
    psram = section(config, "psram")
    require(psram, r"^  mode: octal$")
    require(psram, r"^  speed: 80MHZ$")
elif re.search(r"^psram:", config, re.MULTILINE):
    raise SystemExit("The upstream Tiny profile leaves PSRAM disabled")

for domain, entity_id, pin in (
    ("switch", "filter_power", 1),
    ("output", "serial_enabled", 2),
    ("switch", "valve_in1", 12),
    ("switch", "valve_in2", 13),
    ("light", "status_led", 38),
):
    require(entity(config, domain, entity_id), rf"^    pin:\n      number: {pin}$")
for entity_id, tx, rx in (("uart_ro", 3, 4), ("uart_faucet", 5, 6)):
    uart = entity(config, "uart", entity_id)
    require(uart, rf"^    tx_pin:\n      number: {tx}$")
    require(uart, rf"^    rx_pin:\n      number: {rx}$")
    require(uart, r"^    baud_rate: 9600$")

require(entity(config, "light", "status_led"), rf"^    channel_colors: {order}$")
print(f"PASS: {board}, {flash}, native ESP-IDF, original pins, LED2 GPIO38/{order}")
