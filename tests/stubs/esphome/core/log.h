#pragma once
#include <cstdio>

// Evaluate formatting arguments under sanitizers without emitting protocol noise.
#define ESP_LOGV(tag, ...) do { (void)(tag); std::snprintf(nullptr, 0, __VA_ARGS__); } while (false)
#define ESP_LOGW(tag, ...) ESP_LOGV(tag, __VA_ARGS__)
