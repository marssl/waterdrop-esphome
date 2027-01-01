from dataclasses import dataclass
import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import (
    binary_sensor,
    number,
    sensor,
    switch,
    text_sensor,
    waterdrop_serial,
)
from esphome.const import (
    CONF_MODE,
    CONF_NAME,
    DEVICE_CLASS_DURATION,
    DEVICE_CLASS_PROBLEM,
    DEVICE_CLASS_RUNNING,
    DEVICE_CLASS_TEMPERATURE,
    ENTITY_CATEGORY_CONFIG,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
    UNIT_CELSIUS,
    UNIT_PARTS_PER_MILLION,
    UNIT_PERCENT,
)

AUTO_LOAD = [
    "binary_sensor",
    "number",  # request_unknown_values=true
    "sensor",
    "switch",  # request_unknown_values=false
    "text_sensor",  # report_unknown_values=true
    "waterdrop_serial",
]
CODEOWNERS = ["@twasilczyk"]
DEPENDENCIES = waterdrop_serial.DEPENDENCIES

waterdrop_serial_ro_ns = waterdrop_serial.waterdrop_serial_ns.namespace("ro")
WaterdropSerialRo = waterdrop_serial_ro_ns.class_(
    "WaterdropSerialRo", waterdrop_serial.WaterdropSerial
)
ConfigSwitch = waterdrop_serial_ro_ns.class_(
    "ConfigSwitch", switch.Switch, cg.Component
)
DiagnosticNumber = waterdrop_serial_ro_ns.class_("DiagnosticNumber", number.Number)
waterdrop_serial_ro_filter_ns = waterdrop_serial_ro_ns.namespace("filter")
FilterType = waterdrop_serial_ro_filter_ns.enum("Type", is_class=True)
FilterSensors = waterdrop_serial_ro_filter_ns.struct("Sensors")

CONF_ENTITIES = "entities"
CONF_AIR_TEMPERATURE = "air_temperature"
CONF_FAUCET_OPEN = "faucet_open"
CONF_FLUSHING = "flushing"
CONF_HEALTH = "health"
CONF_REMAINING_LIFE = "remaining_life"
CONF_REMAINING_PERCENT = "remaining_percent"
CONF_TDS = "tds"
CONF_LAST_FILTER_CHANGE = "last_filter_change"
CONF_PUMP_ACTIVE = "pump_active"
CONF_REPORT_UNKNOWN_VALUES = "report_unknown_values"
CONF_REQUEST_UNKNOWN_VALUES = "request_unknown_values"
CONF_TOTAL_LIFE = "total_life"
CONF_UNEXPECTED_FRAME = "unexpected_frame"

ICON_FAUCET = "mdi:faucet"
ICON_UNKNOWN_SENSOR = "mdi:hexadecimal"
ICON_WATER_QUALITY = "mdi:water-opacity"
ICON_WATER_OK = "mdi:water-check"
ICON_WATER_FILTER = "mdi:air-filter"
ICON_WATER_PUMP = "mdi:water-pump"
UNIT_DAY = "d"


@dataclass(frozen=True)
class Filter:
    key: str
    name: str
    enum: object


@dataclass(frozen=True)
class ErrorType:
    key: str
    name: str


@dataclass(frozen=True)
class UnknownSensor:
    key: str
    name: str
    unit_of_measurement: str = cv.UNDEFINED
    device_class: str = cv.UNDEFINED


@dataclass(frozen=True)
class RequestUnknownNumber:
    key: str
    name: str
    icon: str = ICON_UNKNOWN_SENSOR


FILTERS = (
    Filter("cf", "CF 滤芯", FilterType.CF),
    Filter("ro", "RO 滤芯", FilterType.RO),
    Filter("cb", "CB 滤芯", FilterType.CB),
)

ERROR_SENSORS = (
    ErrorType("e01", "故障 E01"),
    ErrorType("e02", "故障 E02"),
    ErrorType("e03", "故障 E03"),
    ErrorType("e04", "故障 E04"),
)

UNKNOWN_SENSORS = (
    UnknownSensor("c2_state", "C2 状态原值 State"),
    UnknownSensor("c2_unknown", "C2 未知字段 Unknown"),
    UnknownSensor("c2_error", "C2 未知故障位 Error"),
    UnknownSensor("magic_counter1c", "未知诊断 MagicCounter1C"),
    UnknownSensor("magic_sensor1", "未知诊断 MagicSensor1"),
    UnknownSensor("c5_02_unknown7", "C5 02 未知字段 7"),
    UnknownSensor("magic_counter1d", "未知诊断 MagicCounter1D"),
    UnknownSensor("c5_04_unknown1", "C5 04 未知字段 1"),
    UnknownSensor("c5_04_unknown2", "C5 04 未知字段 2"),
    UnknownSensor("c5_04_unknown6", "C5 04 未知字段 6"),
    UnknownSensor("c5_04_unknown7", "C5 04 未知字段 7"),
    UnknownSensor("magic_counter1b_cf", "未知诊断 MagicCounter1B CF"),
    UnknownSensor("magic_counter1b_ro", "未知诊断 MagicCounter1B RO"),
    UnknownSensor("magic_counter1b_cb", "未知诊断 MagicCounter1B CB"),
    UnknownSensor("22_05_unknown4", "22 05 未知字段 4"),
    UnknownSensor("magic_counter1a_cf", "未知诊断 MagicCounter1A CF"),
    UnknownSensor("magic_counter1a_ro", "未知诊断 MagicCounter1A RO"),
    UnknownSensor("magic_counter1a_cb", "未知诊断 MagicCounter1A CB"),
    UnknownSensor("22_0e_unknown1", "22 0E 未知字段 1"),
    UnknownSensor("22_0e_unknown2", "22 0E 未知字段 2"),
    UnknownSensor("22_0e_unknown3", "22 0E 未知字段 3"),
    UnknownSensor("22_0e_unknown4", "22 0E 未知字段 4"),
    UnknownSensor("22_0e_unknown5", "22 0E 未知字段 5"),
    UnknownSensor("22_0e_unknown6", "22 0E 未知字段 6"),
    UnknownSensor("22_0e_unknown7", "22 0E 未知字段 7"),
    UnknownSensor("22_0f_unknown1", "22 0F 未知字段 1"),
    UnknownSensor("temperature2", "温度 2 Temperature 2", UNIT_CELSIUS, DEVICE_CLASS_TEMPERATURE),
    UnknownSensor("temperature3", "温度 3 Temperature 3", UNIT_CELSIUS, DEVICE_CLASS_TEMPERATURE),
    UnknownSensor("temperature4", "温度 4 Temperature 4", UNIT_CELSIUS, DEVICE_CLASS_TEMPERATURE),
)

REQUEST_UNKNOWN_NUMBERS = (
    RequestUnknownNumber("slot_pick", "请求槽位 Slot pick"),
    RequestUnknownNumber("request_unknown1", "Request 未知字段 1"),
    RequestUnknownNumber("request_unknown2", "Request 未知字段 2"),
    RequestUnknownNumber("faucet_state", "龙头状态 Faucet state", ICON_FAUCET),
    RequestUnknownNumber("request_unknown3", "Request 未知字段 3"),
    RequestUnknownNumber("request_unknown4", "Request 未知字段 4"),
    RequestUnknownNumber("request_unknown5", "Request 未知字段 5"),
    RequestUnknownNumber("request_unknown6", "Request 未知字段 6"),
)


def filter_schema(filter_name: str):
    return cv.Schema(
        {
            cv.Optional(
                CONF_TOTAL_LIFE, default={CONF_NAME: f"{filter_name} 总寿命 Total life"}
            ): sensor.sensor_schema(
                icon=ICON_WATER_FILTER,
                accuracy_decimals=0,
                filters=[{"delta": 0}],
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(
                CONF_REMAINING_LIFE,
                default={CONF_NAME: f"{filter_name} 剩余寿命 Remaining life"},
            ): sensor.sensor_schema(
                icon=ICON_WATER_FILTER,
                accuracy_decimals=0,
                filters=[{"delta": 0}],
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(
                CONF_REMAINING_PERCENT,
                default={CONF_NAME: f"{filter_name} 剩余比例 Remaining percent"},
            ): sensor.sensor_schema(
                unit_of_measurement=UNIT_PERCENT,
                icon=ICON_WATER_FILTER,
                accuracy_decimals=2,
                filters=[{"delta": 0}],
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(
                CONF_HEALTH, default={CONF_NAME: f"{filter_name} 更换提醒 Health"}
            ): binary_sensor.binary_sensor_schema(
                icon=ICON_WATER_OK,
                device_class=DEVICE_CLASS_PROBLEM,
            ),
        }
    )


FILTER_CONFIG_SCHEMA = {
    cv.Optional(filter_.key, default={}): filter_schema(filter_.name)
    for filter_ in FILTERS
}

ERROR_CONFIG_SCHEMA = {
    cv.Optional(
        error.key, default={CONF_NAME: error.name}
    ): binary_sensor.binary_sensor_schema(
        device_class=DEVICE_CLASS_PROBLEM,
    )
    for error in ERROR_SENSORS
}

UNKNOWN_SENSOR_CONFIG_SCHEMA = {
    cv.Optional(
        unknown_sensor.key, default={CONF_NAME: unknown_sensor.name}
    ): sensor.sensor_schema(
        icon=ICON_UNKNOWN_SENSOR,
        accuracy_decimals=0,
        filters=[{"delta": 0}],
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
        unit_of_measurement=unknown_sensor.unit_of_measurement,
        device_class=unknown_sensor.device_class,
    )
    for unknown_sensor in UNKNOWN_SENSORS
}

REQUEST_UNKNOWN_NUMBER_CONFIG_SCHEMA = {
    cv.Optional(
        request_unknown.key, default={CONF_NAME: request_unknown.name}
    ): number.number_schema(
        DiagnosticNumber,
        icon=request_unknown.icon,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ).extend(
        {
            cv.Optional(CONF_MODE, default="BOX"): cv.enum(
                number.NUMBER_MODES, upper=True
            ),
        }
    )
    for request_unknown in REQUEST_UNKNOWN_NUMBERS
}

ENTITIES_SCHEMA = cv.Schema(
    {
        cv.Optional(CONF_TDS, default={CONF_NAME: "出水 TDS"}): sensor.sensor_schema(
            unit_of_measurement=UNIT_PARTS_PER_MILLION,
            icon=ICON_WATER_QUALITY,
            accuracy_decimals=0,
            filters=[{"delta": 0}],
            state_class=STATE_CLASS_MEASUREMENT,
        ),
        cv.Optional(
            CONF_AIR_TEMPERATURE,
            default={CONF_NAME: "环境温度 Air temperature"},
        ): sensor.sensor_schema(
            unit_of_measurement=UNIT_CELSIUS,
            accuracy_decimals=0,
            filters=[{"delta": 0}],
            device_class=DEVICE_CLASS_TEMPERATURE,
            state_class=STATE_CLASS_MEASUREMENT,
        ),
        cv.Optional(
            CONF_LAST_FILTER_CHANGE,
            default={CONF_NAME: "距上次换芯 Last filter change"},
        ): sensor.sensor_schema(
            unit_of_measurement=UNIT_DAY,
            accuracy_decimals=0,
            filters=[{"delta": 0}],
            device_class=DEVICE_CLASS_DURATION,
            state_class=STATE_CLASS_MEASUREMENT,
        ),
        cv.Optional(
            CONF_PUMP_ACTIVE, default={CONF_NAME: "水泵运行 Pump active"}
        ): binary_sensor.binary_sensor_schema(
            icon=ICON_WATER_PUMP,
            device_class=DEVICE_CLASS_RUNNING,
        ),
        cv.Optional(
            CONF_FLUSHING, default={CONF_NAME: "冲洗 Flushing"}
        ): binary_sensor.binary_sensor_schema(
            icon=ICON_WATER_PUMP,
            device_class=DEVICE_CLASS_RUNNING,
        ),
        **UNKNOWN_SENSOR_CONFIG_SCHEMA,
        **REQUEST_UNKNOWN_NUMBER_CONFIG_SCHEMA,
        **ERROR_CONFIG_SCHEMA,
        **FILTER_CONFIG_SCHEMA,
        cv.Optional(
            CONF_UNEXPECTED_FRAME, default={CONF_NAME: "未识别帧 Unexpected frame"}
        ): text_sensor.text_sensor_schema(
            icon=ICON_UNKNOWN_SENSOR,
            entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
        ),
        cv.Optional(
            CONF_FAUCET_OPEN, default={CONF_NAME: "模拟打开龙头 Simulate open faucet"}
        ): switch.switch_schema(
            ConfigSwitch,
            default_restore_mode="RESTORE_DEFAULT_OFF",
            icon=ICON_FAUCET,
            entity_category=ENTITY_CATEGORY_CONFIG,
            block_inverted=True,
        ),
    }
)


CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(WaterdropSerialRo),
        cv.Optional(CONF_REPORT_UNKNOWN_VALUES, default=False): cv.boolean,
        cv.Optional(CONF_REQUEST_UNKNOWN_VALUES, default=False): cv.boolean,
        cv.Optional(CONF_ENTITIES, default={}): ENTITIES_SCHEMA,
    }
).extend(waterdrop_serial.WATERDROP_SERIAL_SCHEMA)

FINAL_VALIDATE_SCHEMA = waterdrop_serial.uart_final_validate_schema("waterdrop_serial_ro")


async def to_code(config):
    var = await waterdrop_serial.register_uart_component(config)
    entities_config = config[CONF_ENTITIES]

    for filter_ in FILTERS:
        filter_config = entities_config[filter_.key]
        total_life = await sensor.new_sensor(filter_config[CONF_TOTAL_LIFE])
        remaining_life = await sensor.new_sensor(filter_config[CONF_REMAINING_LIFE])
        remaining_percent = await sensor.new_sensor(filter_config[CONF_REMAINING_PERCENT])
        health = await binary_sensor.new_binary_sensor(filter_config[CONF_HEALTH])
        cg.add(
            var.set_filter_sensors(
                filter_.enum,
                FilterSensors(total_life, remaining_life, remaining_percent, health),
            )
        )

    cg.add(var.set_tds_sensor(await sensor.new_sensor(entities_config[CONF_TDS])))
    cg.add(
        var.set_air_temperature_sensor(
            await sensor.new_sensor(entities_config[CONF_AIR_TEMPERATURE])
        )
    )
    cg.add(
        var.set_last_filter_change_sensor(
            await sensor.new_sensor(entities_config[CONF_LAST_FILTER_CHANGE])
        )
    )
    pump_active = await binary_sensor.new_binary_sensor(entities_config[CONF_PUMP_ACTIVE])
    cg.add(var.set_pump_active_sensor(pump_active))
    flushing = await binary_sensor.new_binary_sensor(entities_config[CONF_FLUSHING])
    cg.add(var.set_flushing_sensor(flushing))

    error_sensors = [
        await binary_sensor.new_binary_sensor(entities_config[error.key])
        for error in ERROR_SENSORS
    ]
    cg.add(var.set_error_sensors(cg.ArrayInitializer(*error_sensors)))

    if config[CONF_REPORT_UNKNOWN_VALUES]:
        cg.add_define("USE_WATERDROP_SERIAL_RO_REPORT_UNKNOWN_VALUES")
        unknown_sensors = [
            await sensor.new_sensor(entities_config[unknown_sensor.key])
            for unknown_sensor in UNKNOWN_SENSORS
        ]
        cg.add(var.set_unknown_sensors(cg.ArrayInitializer(*unknown_sensors)))
        unexpected_frame = await text_sensor.new_text_sensor(
            entities_config[CONF_UNEXPECTED_FRAME]
        )
        cg.add(var.set_unexpected_frame_sensor(unexpected_frame))

    if config[CONF_REQUEST_UNKNOWN_VALUES]:
        cg.add_define("USE_WATERDROP_SERIAL_RO_REQUEST_UNKNOWN_VALUES")
        request_unknown_numbers = [
            await number.new_number(
                entities_config[request_unknown.key],
                min_value=0,
                max_value=255,
                step=1,
            )
            for request_unknown in REQUEST_UNKNOWN_NUMBERS
        ]
        cg.add(
            var.set_request_unknown_numbers(cg.ArrayInitializer(*request_unknown_numbers))
        )

    if not config[CONF_REQUEST_UNKNOWN_VALUES]:
        faucet_state_switch = await switch.new_switch(entities_config[CONF_FAUCET_OPEN])
        await cg.register_component(faucet_state_switch, entities_config[CONF_FAUCET_OPEN])
        cg.add(var.set_faucet_state_switch(faucet_state_switch))
