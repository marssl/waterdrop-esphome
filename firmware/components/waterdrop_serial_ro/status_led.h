#pragma once

namespace esphome::waterdrop_serial::ro {

constexpr int status_led_color(bool fault, bool valve_closed, bool filter_warning,
                               bool running, bool connected) {
  if (fault || valve_closed) return 0xFF0000;
  if (filter_warning) return 0xFFFF00;
  if (running) return 0x0000FF;
  return connected ? 0x00FF00 : 0x800080;
}

}  // namespace esphome::waterdrop_serial::ro
