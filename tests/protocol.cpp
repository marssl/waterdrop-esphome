#include "waterdrop_serial/frame.h"
#include "waterdrop_serial/message.h"
#include "waterdrop_serial_ro/status_led.h"

#include "esphome/components/uart/uart.h"

#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <string_view>
#include <vector>

using namespace esphome::waterdrop_serial;
using frame::Command;
using frame::Frame;
using frame::Parser;
using frame::Source;

static int feed(Parser &parser, const std::vector<uint8_t> &bytes, Frame &frame, uint32_t now) {
  int accepted = 0;
  for (const auto byte : bytes) {
    accepted += parser.feed(byte, now++, frame);
  }
  return accepted;
}

int main() {
  const std::vector<uint8_t> c2{0xAA, 0x55, 0x09, 0xC2, 0xFF, 0x03, 0x81, 0x83, 0x4D};
  // C5 (no payload checksum), RO 22 (short checksum), faucet 22 (long checksum).
  const std::vector<uint8_t> c5{0xAA, 0x55, 0x0D, 0xC5, 0x03, 0, 20, 0, 48, 0, 0, 0, 0x18};
  const std::vector<uint8_t> response{0xAA, 0x55, 0x0F, 0x22, 0x03, 0, 0, 0, 0, 0x12, 0x34, 0, 20, 0x5A, 0x8D};
  const std::vector<uint8_t> request{0xAA, 0x55, 0x0E, 0x22, 0x03, 0, 0x09, 0x03, 0, 0, 0, 0, 0x0F, 0x3E};
  Parser ro(Source::RO);
  Parser faucet(Source::FAUCET);
  Frame frame{};
  esphome::uart::UARTDevice uart;

  assert(feed(ro, c2, frame, 0) == 1);
  const auto state = frame.as<message::MessageC2>();
  assert(state.state == 0xFF && state.error == 0x81);
  assert(feed(ro, c5, frame, 10) == 1);
  const auto diagnostics = frame.as<message::MessageC5>();
  assert(diagnostics.get<message::MessageC5Slot03>().hours_since_service == 48);
  assert(feed(ro, response, frame, 30) == 1);
  auto reading = frame.as<message::Message22Response>();
  auto slot03 = reading.get<message::Message22Slot03>();
  assert(slot03.tds == 0x1234);
  frame.write(uart);
  assert(uart.tx == response);
  slot03.tds++;
  reading = slot03;
  assert(reading.get<message::Message22Slot03>().tds == 0x1235);

  uart.tx.clear();
  assert(feed(faucet, request, frame, 0) == 1);
  assert(frame.as<message::Message22Request>().slot == message::Message22Slot::SLOT_03);
  frame.write(uart);
  assert(uart.tx == request);
  uart.tx.clear();
  frame.payload_length = 255;
  frame.write(uart);
  assert(uart.tx.empty());
  char text[Frame::TEXT_SIZE];
  frame.format(text);
  assert(std::string_view(text).starts_with("22: 03 00 09 03"));

  // Exhaust every on-wire length value and test back-to-back recovery.
  for (unsigned length = 0; length <= 255; ++length) {
    Parser lengths(Source::RO);
    std::vector<uint8_t> bytes{0xAA, 0x55, static_cast<uint8_t>(length)};
    if (length >= 5 && length <= 15) bytes.resize(length, 0xFF);
    assert(feed(lengths, bytes, frame, 10) == 0);
    assert(feed(lengths, c2, frame, 30) == 1);
  }
  assert(feed(ro, {0xAA, 0x55, 0x05, 0xC2, 0}, frame, 46) == 0);
  assert(ro.counters().invalid_lengths == 1);
  auto corrupt = c2;
  corrupt.back() ^= 1;
  assert(feed(ro, corrupt, frame, 51) == 0);
  assert(ro.counters().invalid_checksum_frame == 1);
  corrupt = c2;
  corrupt[corrupt.size() - 2] ^= 1;
  assert(feed(ro, corrupt, frame, 61) == 0);
  assert(ro.counters().invalid_checksum_payload == 1);
  assert(feed(ro, {0xAA, 0x55, 0x09, 0xC2}, frame, 71) == 0);
  assert(feed(ro, c2, frame, 130) == 1);
  assert(ro.counters().truncated_frames == 1);
  Parser wrap(Source::RO);
  assert(feed(wrap, {0xAA}, frame, std::numeric_limits<uint32_t>::max() - 10) == 0);
  assert(feed(wrap, c2, frame, 100) == 1);
  assert(wrap.counters().truncated_frames == 1);

  using ro::status_led_color;
  static_assert(status_led_color(true, false, true, true, false) == 0xFF0000);
  static_assert(status_led_color(false, true, true, true, false) == 0xFF0000);
  static_assert(status_led_color(false, false, true, true, false) == 0xFFFF00);
  static_assert(status_led_color(false, false, false, true, false) == 0x0000FF);
  static_assert(status_led_color(false, false, false, false, false) == 0x800080);
  static_assert(status_led_color(false, false, false, false, true) == 0x00FF00);
  std::cout << "PASS: RO and faucet frame handling, frame lengths 0…255, both checksums, "
               "truncation and clock wrap, typed payload updates, LED2 priority\n";
}
