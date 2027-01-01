#pragma once

#include "esphome/components/waterdrop_serial/frame.h"
#include "esphome/components/waterdrop_serial/message.h"
#include "esphome/components/waterdrop_serial/waterdrop_serial.h"

#include <chrono>
#include <cstdint>
#include <array>

namespace esphome::waterdrop_serial::faucet {

class WaterdropSerialFaucet : public WaterdropSerial {
 public:
  WaterdropSerialFaucet();
  void dump_config() override;
  void loop() override;

 protected:
  void handle_frame(const frame::Frame &frame) override;

 private:
  void ensure_frame_separation_();

  void send_c2_();
  void send_c5_();

  frame::Command next_command_ = frame::Command::COMMAND_C2;
  std::chrono::steady_clock::time_point next_command_at_ = {};
  bool was_busy_ = false;

  uint8_t cc5_counter_ = 0;
  const std::array<message::MessageC5, 5> cc5_data_{
    message::MessageC5Slot01{},
    message::MessageC5Slot02{},
    message::MessageC5Slot03{},
    message::MessageC5Slot04{},
    message::MessageC5Slot05{},
  };

  std::array<message::Message22Response, 6> c22_data_{
    message::Message22Slot0E{},
    message::Message22Slot0F{},
    message::Message22Slot03{},
    message::Message22Slot02{},
    message::Message22Slot0D{},
    message::Message22Slot01{},
  };
};

}  // namespace esphome::waterdrop_serial::faucet
