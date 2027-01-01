#include "esphome/components/cxxflags/cxxflags.h"
#include "frame.h"

#include "esphome/components/uart/uart.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include <algorithm>
#include <cstdio>
#include <numeric>

namespace esphome::waterdrop_serial::frame {

using namespace _details;

static const char *const TAG = "waterdrop_serial.frame";

enum class PayloadChecksum : uint8_t {
  NONE,
  SHORT,
  LONG,
};

Source opposite(Source source) {
  switch (source) {
    case Source::RO:
      return Source::FAUCET;
    case Source::FAUCET:
      return Source::RO;
  }
  assert(false);
  return Source::RO;
}

static bool is_valid(Source source, Command command, size_t &expected_payload_length) {
  switch (source) {
    case Source::RO:
      switch (command) {
        case Command::COMMAND_C2:
          expected_payload_length = 3;
          return true;
        case Command::COMMAND_C5:
          expected_payload_length = 8;
          return true;
        case Command::COMMAND_22:
          expected_payload_length = 9;
          return true;
      }
      return false;
    case Source::FAUCET:
      switch (command) {
        case Command::COMMAND_22:
          expected_payload_length = 8;
          return true;
        case Command::COMMAND_C2:
        case Command::COMMAND_C5:
          return false;
      }
      return false;
  }
  return false;
}

static PayloadChecksum payload_checksum_for(Source source, Command command) {
  switch (command) {
    case Command::COMMAND_C2:
      return PayloadChecksum::LONG;
    case Command::COMMAND_22:
      switch (source) {
        case Source::RO:
          return PayloadChecksum::SHORT;
        case Source::FAUCET:
          return PayloadChecksum::LONG;
      }
      break;
    case Command::COMMAND_C5:
      return PayloadChecksum::NONE;
  }
  assert(false);
  return PayloadChecksum::NONE;
}

static uint8_t frame_overhead_for(Source source, Command command) {
  return payload_checksum_for(source, command) == PayloadChecksum::NONE ?
      FRAME_OVERHEAD_A : FRAME_OVERHEAD_B;
}

void Frame::format(char (&text)[TEXT_SIZE]) const {
  std::snprintf(text, sizeof(text), "%02X: ", static_cast<unsigned>(command));
  format_hex_pretty_to(text + 4, sizeof(text) - 4, payload.data(),
                       std::min<size_t>(payload_length, payload.size()), ' ');
}

uint8_t Frame::get_checksum_base() const {
  return std::accumulate(payload.begin(), payload.begin() + payload_length, uint8_t{0});
}

std::optional<uint8_t> Frame::get_payload_checksum(uint8_t checksum_base) const {
  switch (payload_checksum_for(source, command)) {
    case PayloadChecksum::NONE:
      return std::nullopt;
    case PayloadChecksum::SHORT:
      return checksum_base - payload[0];
    case PayloadChecksum::LONG:
      return checksum_base;
  }
  assert(false);
  return std::nullopt;
}

uint8_t Frame::get_frame_checksum(uint8_t checksum_base) const {
  return 0xAA + 0x55 + frame_overhead_for(source, command) + payload_length
      + static_cast<uint8_t>(command) + checksum_base;
}

void Frame::write(uart::UARTDevice &uart) const {
  size_t expected_payload_length;
  if (!is_valid(source, command, expected_payload_length) ||
      payload_length != expected_payload_length || payload_length > payload.size()) {
    ESP_LOGW(TAG, "Refusing invalid outgoing frame");
    return;
  }

  const uint8_t header[] = {0xAA, 0x55,
      static_cast<uint8_t>(payload_length + frame_overhead_for(source, command)),
      static_cast<uint8_t>(command)};
  uart.write_array(header, sizeof(header));
  uart.write_array(payload.data(), payload_length);

  const auto checksum_base = get_checksum_base();
  const auto payload_checksum = get_payload_checksum(checksum_base);
  if (payload_checksum.has_value()) {
    uart.write_byte(*payload_checksum);
  };
  uart.write_byte(get_frame_checksum(checksum_base));
}

Parser::Parser(Source source) : source_(source) {}

const Counters &Parser::counters() const {
  return counters_;
}

bool Parser::feed(uint8_t byte, uint32_t now_ms, Frame &frame) {
  // At 9600 8N1 a 15-byte frame takes under 16 ms. A stalled partial frame
  // must not consume the next frame's preamble. Unsigned subtraction tolerates wrap.
  static constexpr uint32_t FRAME_GAP_MS = 50;
  if (state_ != State::WAIT_AA && now_ms - last_byte_ms_ >= FRAME_GAP_MS) {
    counters_.truncated_frames++;
    state_ = State::WAIT_AA;
  }
  last_byte_ms_ = now_ms;
  counters_.rx_bytes++;

  switch (state_) {
    case State::WAIT_AA:
      if (byte == 0xAA) {
        state_ = State::WAIT_55;
      } else {
        counters_.rx_junk_bytes++;
      }
      return false;

    case State::WAIT_55:
      if (byte == 0x55) {
        state_ = State::WAIT_LENGTH;
      } else {
        state_ = byte == 0xAA ? State::WAIT_55 : State::WAIT_AA;
        counters_.rx_junk_bytes++;
      }
      return false;

    case State::WAIT_LENGTH:
      if (FRAME_OVERHEAD_A <= byte && byte <= FRAME_MAX_LENGTH) {
        length_expected_ = byte - FRAME_PREAMBLE_LENGTH;
        length_current_ = 0;
        state_ = State::READ_BODY;
      } else {
        counters_.invalid_lengths++;
        ESP_LOGV(TAG, "Invalid frame length: %u", static_cast<unsigned>(byte));
        state_ = byte == 0xAA ? State::WAIT_55 : State::WAIT_AA;
      }
      return false;

    case State::READ_BODY:
      body_[length_current_++] = byte;
      if (length_current_ >= length_expected_) {
        state_ = State::WAIT_AA;
        return finish_(frame);
      }
      return false;
  }
  assert(false);
  return false;
}

void Parser::log_invalid_frame_(const char *error_message) const {
  const uint8_t raw_length = length_expected_ + FRAME_PREAMBLE_LENGTH;
  char hex[3 * (FRAME_MAX_LENGTH - FRAME_PREAMBLE_LENGTH)];
  ESP_LOGV(TAG, "Invalid frame (%s): AA 55 %02X %s", error_message,
           static_cast<unsigned>(raw_length),
           format_hex_pretty_to(hex, body_.data(), length_current_, ' '));
}

bool Parser::finish_(Frame &frame) {
  frame.source = source_;
  assert(length_current_ >= FRAME_OVERHEAD_A - FRAME_PREAMBLE_LENGTH);
  frame.command = static_cast<Command>(body_[0]);
  size_t expected_payload_length;
  if (!is_valid(source_, frame.command, expected_payload_length)) {
    counters_.invalid_command++;
    counters_.last_invalid_command = static_cast<uint8_t>(frame.command);
    log_invalid_frame_("invalid command");
    return false;
  }

  const uint8_t net_overhead = frame_overhead_for(source_, frame.command) - FRAME_PREAMBLE_LENGTH;
  if (expected_payload_length > frame.payload.size() ||
      length_current_ != net_overhead + expected_payload_length) {
    counters_.invalid_lengths++;
    log_invalid_frame_("invalid length");
    return false;
  }

  frame.payload_length = static_cast<uint8_t>(expected_payload_length);
  std::copy_n(body_.begin() + 1, frame.payload_length, frame.payload.begin());

  const auto checksum_base = frame.get_checksum_base();
  if (frame.get_frame_checksum(checksum_base) != body_[length_current_ - 1]) {
    counters_.invalid_checksum_frame++;
    log_invalid_frame_("invalid frame checksum");
    return false;
  }
  const auto payload_checksum = frame.get_payload_checksum(checksum_base);
  if (payload_checksum.has_value() && *payload_checksum != body_[length_current_ - 2]) {
    counters_.invalid_checksum_payload++;
    log_invalid_frame_("invalid payload checksum");
    return false;
  }

  counters_.frames_ok++;
  return true;
}

}  // namespace esphome::waterdrop_serial::frame
