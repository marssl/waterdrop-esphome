import esphome.config_validation as cv

CODEOWNERS = ["@twasilczyk"]
MULTI_CONF_NO_DEFAULT = True

CONFIG_SCHEMA = cv.ensure_list(cv.COMPONENT_SCHEMA)
