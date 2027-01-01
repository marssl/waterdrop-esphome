#pragma once

#include <cassert>
#include <cstdint>
#include <cstdio>

namespace esphome {
// Match the ESPHome caller contract and check the production buffer sizes.
inline char *format_hex_pretty_to(char *buffer, size_t size, const uint8_t *data,
                                  size_t length, char separator) {
  assert(size >= (length == 0 ? 1 : 3 * length));
  buffer[0] = '\0';
  for (size_t i = 0; i < length; ++i) {
    std::snprintf(buffer + 3 * i, size - 3 * i, "%02X", static_cast<unsigned>(data[i]));
    if (i + 1 < length) buffer[3 * i + 2] = separator;
  }
  return buffer;
}

template<size_t N>
char *format_hex_pretty_to(char (&buffer)[N], const uint8_t *data, size_t length, char separator) {
  return format_hex_pretty_to(buffer, N, data, length, separator);
}
}  // namespace esphome
