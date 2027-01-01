#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

namespace esphome::uart {
class UARTDevice {
 public:
  std::vector<uint8_t> tx;

  void write_array(const uint8_t *bytes, size_t length) {
    tx.insert(tx.end(), bytes, bytes + length);
  }
  void write_byte(uint8_t byte) { tx.push_back(byte); }
};
}  // namespace esphome::uart
