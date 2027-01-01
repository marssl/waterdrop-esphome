# Waterdrop 净水器 ESPHome

通过 Wi-Fi 将 Waterdrop RO 净水器接入 Home Assistant，读取出水 TDS、温度、滤芯寿命、水泵和冲洗状态、设备故障及诊断字段。原项目还提供模拟打开龙头、净水器供电和外接进水阀控制。

原作者为 Tomasz Wasilczyk。保留 [MIT 许可证](LICENSE)、[原项目的逆向过程](docs/story.md)、[协议记录](docs/reverse-engineering.md)和 [KiCad 工程](electronics/waterdrop-esphome/)。DIY 扩展板需要自行检查接线、电压和接头方向。

## 板型与接线

| 配置 `waterdrop_board` | 硬件 | Flash / PSRAM | LED2 |
| --- | --- | --- | --- |
| `esp32-s3-tiny`（默认） | Waveshare ESP32-S3-Tiny 原版 4MB 型 | 4MB / 板载 2MB，本配置沿用上游未启用 PSRAM | GPIO38、RGB |
| `esp32-s3-n16r8` | 紫板 ESP32-S3-WROOM-1，MCN16R8 标识 | 16MB / 8MB，octal、80MHz | GPIO38、GRB |

Waveshare 另有 N8R8 版本。刷机前按板上模块和实际容量选用配置。当前紫板颜色顺序基于 GPIO38 的现场反馈。LED1 管脚及色序待确认。

| 信号 | ESP32-S3 GPIO | 接线说明 |
| --- | --- | --- |
| Filter Power | GPIO1 | 原扩展板供电控制，低电平有效 |
| Serial Enable | GPIO2 | 原扩展板串口使能，低电平有效，跟随供电 |
| RO TX / RX | GPIO3 / GPIO4 | 控制板 TX 接净水器 RX，控制板 RX 接净水器 TX |
| FC TX / RX | GPIO5 / GPIO6 | 控制板 TX 接龙头 RX，控制板 RX 接龙头 TX |
| 阀驱动 IN1 / IN2 | GPIO12 / GPIO13 | 通过原 H 桥驱动 24V 脉冲自保持阀 |
| LED2 | GPIO38 | 单颗 WS2812，色序按上表 |

串口为 9600 8N1。先断电，再按照原理图、[接头照片](docs/connector.jpg)和实板核对供电、地线、信号方向和电平转换。GPIO3 是启动绑带脚，沿用上游作为 TX，避免外部电路上电时驱动该脚。24V 电源和阀线接入对应驱动电路，禁止直接接开发板 GPIO。阀实体是控制侧估计状态，确认实际通断水需要现场检查。

### 冰箱出水支路

上游记录表明，某些 Waterdrop RO 系统在冰箱取水后会每 5 分钟尝试短冲洗。原装龙头出水可恢复约 12 小时的常规冲洗周期。“模拟打开龙头”用于让设备在下一次冲洗尝试时启动正常冲洗。

## 本地配置与刷机

1. 安装固定版本 `python -m pip install 'esphome==2026.11.3'`，使用 Python 3.12 或更新版本。ESP32 板型显式选用原生 ESP-IDF 工具链与 ESP-IDF 框架。
2. 在 `firmware/secrets.yaml` 本地添加以下键。示例只用于说明。实际 API 密钥可用 `openssl rand -base64 32` 生成，秘密文件已被 Git 忽略。

   ```yaml
   common_api_encryption_key: "REPLACE_WITH_LOCAL_API_KEY"
   ota_password: "REPLACE_WITH_LOCAL_OTA_PASSWORD"
   wifi_ssid: "REPLACE_WITH_LOCAL_WIFI_SSID"
   wifi_password: "REPLACE_WITH_LOCAL_WIFI_PASSWORD"
   ```

3. 默认入口为 `firmware/waterdrop-esphome.yaml`。紫板命令示例如下，Tiny 省去 `-s waterdrop_board esp32-s3-n16r8`。设备名、板型和亮度也可由自己的 YAML 的 `substitutions` 管理。

   ```sh
   esphome -s waterdrop_board esp32-s3-n16r8 config firmware/waterdrop-esphome.yaml
   esphome -s waterdrop_board esp32-s3-n16r8 compile firmware/waterdrop-esphome.yaml
   ```

4. 首次安装用 USB。断开净水器/阀驱动侧供电，确认 USB 端口和板型后，用 ESPHome 本地安装选择该 USB 串口，必要时按实板说明进入下载模式。手工刷写时选用编译输出的 `firmware.factory.bin`，按 ESPHome 生成的刷机信息使用正确偏移。确认启动、Wi-Fi 和 API 后可改用 OTA，OTA 选用对应的 `firmware.ota.bin`。首次接入原扩展板，检查接线及阀状态后再从 HA 打开“净水器供电”，原设计同时使能两路串口。
5. Device Builder 可在专用配置目录放置本分支的 `firmware/` 文件及 `components/`，用 `builder-package.yaml` 作为同目录本地包，在设备 YAML 中写 `packages: {waterdrop: !include builder-package.yaml}`。依从本地 `secrets.yaml`，确保本地组件路径 `components` 相对设备 YAML 可解析。固定版本日志和用法可参阅 [ESPHome 2026.11 发布说明](https://esphome.io/blog/2026/11/18/esphome-2026-11/)、[ESP32 工具链说明](https://esphome.io/components/esp32/) 与 [PSRAM 说明](https://esphome.io/components/psram/)。

## HA 实体与故障码

实体以中文为主，常见实体附 ASCII 名称，确保 ESPHome 对中文名称生成标识时可区分。ESPHome YAML 的控制 ID、配置键、协议码和硬件行为沿用上游。HA 首次配对会依当前名称、设备名和版本生成 `entity_id`。原 HA 注册表可能保留已配对实体的显示名/ID，部分改名实体也可能因 ESPHome 对象标识变化被识别为新实体。升级前记录注册表和自动化引用，升级后核对，再从实体设置统一调整引用。[HA ESPHome 集成文档](https://www.home-assistant.io/integrations/esphome/)

本地 Flash 的供电开关、进水阀和模拟龙头恢复键也可能受改名影响。已有设备迁移可先把 `waterdrop_filter_power_name`、`waterdrop_valve_name`、`waterdrop_faucet_name` 分别设置成现行固件的精确名称。上游英文默认值依次为 `Filter power`、`Inlet water valve`、`Simulate open faucet`。保留名称有助于沿用原 ESPHome 偏好键，实际迁移仍需确认该设备的 HA 注册表及阀、供电恢复状态。

| HA 故障实体 | C2 原始位 |
| --- | --- |
| 故障 E01 | `0x80` |
| 故障 E02 | `0x04` |
| 故障 E03 | `0x01` |
| 故障 E04 | `0x02` |

原龙头显示优先级为 E02 > E03 > E04 > E01。上游记录在水流问题测试中观察到 E03。其它具体原因未确认。启用 `waterdrop_report_unknown_values` 后，“C2 未知故障位”显示原报文字节中的未知位掩码，其他未知字段保留原数值，未识别有效帧的命令与载荷保留十六进制。诊断写入功能沿用上游开关，常规运行使用默认的 `waterdrop_request_unknown_values: false`。

### LED2

默认亮度 5%，可用 `status_led_brightness` 调整。每 250 ms 读取状态，仅在颜色变化时刷新。按高到低排序：

1. 红色：最后一次 C2 故障位非零，或控制侧阀状态为关闭或正在关闭。
2. 黄色：任一滤芯达到原版更换阈值。
3. 蓝色：供电开启且最近 2 秒内收到 C2，水泵运行或正在冲洗。
4. 紫色：Wi-Fi 尚未连接。
5. 绿色：Wi-Fi 已连接且无更高优先级状态。

故障及滤芯提示保留最近一次有效数据，联网状态以设备 Wi-Fi 为准。LED2 仅读取运行信息。

## 开发验证

在装有 ESPHome 2026.11.3 和支持 C++20、ASan、UBSan 的主机上运行 `scripts/verify.sh`。可用 `ESPHOME_BIN` 指定虚拟环境里的 ESPHome。脚本生成合成凭据，使用固定 ESPHome 版本，运行本地回归并校验和编译两种板型。构建产物及日志位于被忽略的 `.verify/`。验证过程只使用本地配置、公开构建依赖和合成输入。

### 原版扩展板物料清单

| Ref | Qty | Value     | Product          | Total cost [$] | Optional |
| --- | --- | --------- | ---------------- | -------------- | -------- |
| C1  | 1   | 100µF/50V | 50YXJ100M8X11.5  | 0.43 | |
| C2  | 1   | 220µF/16V | 25YXJ220M6.3X11  | 0.31 | |
| C3  | 1   | 22nF      | CL21B223KBANFNC  | 0.10 | |
| C4  | 1   | 100nF     | CL21B104KBCNNNC  | 0.10 | |
| D1  | 1   | SMAJ30A   | SMAJ30A          | 0.22 | |
| D2  | 1   | B360A     | B360A-13-F       | 0.51 | |
| D3  | 1   | 1N4148    | 1N4148W-7-F      | 0.17 | Yes (relay) |
| F1  | 1   | 500mA     | 0PTF0078P + 0217.500MXP | 1.35 <!-- 0.78 + 0.57 --> | |
| J1  | 1   | DC5525 m  | PJ-002B          | 0.66 | |
| J2  | 1   | DC5525 f  | 10-02950         | 3.17 | Yes (relay) |
| J3  | 1   |           | Waterdrop        | 0.00 | |
| J4  | 1   | 5pin 2.54 | PH1RB-05-UA      | 0.15 | |
| J5  | 1   | 2pin 2.54 | PH1RB-02-UA      | 0.10 | Yes (valve) |
| K1  | 1   | SPDT 24V  | G5LE-1-E DC24    | 2.74 | Yes (relay) |
| L1  | 1   | 33µH      | 12RS333C         | 1.35 | |
| L2  | 1   | 1µH       | MLZ2012A1R0WT000 | 0.10 | |
| Q1  | 1   | BC817     | BC817-40-7-F     | 0.23 | Yes (relay) |
| R1  | 1   | 3.6k      | 0805             | 0.10 | |
| R2  | 1   | 1.2k      | 0805             | 0.10 | |
| R3,R11 | 2 | 10k      | 0805             | 0.20 | R3 (relay) |
| R4  | 1   | 47k       | 0805             | 0.10 | Yes (relay) |
| R5,R6,R9,R13 | 4 | 100k | 0805           | 0.40 | R13 (valve) |
| R7,R10,R12 | 3 | 51k  | 0805             | 0.30 | R12 (valve) |
| R14 | 1   | 1Ω        | 0805             | 0.10 | Yes (valve) |
| U1  | 1   | LM2596DS-ADJ | LM2596DSADJG  | 2.34 | |
| U2  | 1   | ESP32-S3-Tiny | [ESP32-S3-Tiny-Kit](https://docs.waveshare.com/ESP32-S3-Tiny?variant=ESP32-S3-Tiny-Kit) | 11.99 | |
| U3  | 1   | 74AHCT125 | SN74AHCT125QDRQ1 | 0.70 | |
| U4  | 1   | TB67H450A | TB67H450AFNG     | 0.85 | Yes (valve) |
|     | 34  |           |                  | 28.87 | 21.11 w/o |

### 进水阀

用于在家中漏水场景下提供紧急关水。原版驱动支持 24V 双稳态脉冲自保持阀，上游选型记录以 SDF-S209B-24V 和 G1/2 转 3/8 英寸快接头为例。购买前核对实物电压、管路尺寸及安装方向。
