// Board profiles. Keep pin assignments and the default image identity together.
// Select features explicitly: core count alone says nothing about USB or wiring.
#pragma once

// The CC1101 wiring. setup() replaces it when it finds an SX1276 board instead.
static int PIN_SCK = 18;
static int PIN_MISO = 21;  // moved off GPIO19 (suspected dead input)
static int PIN_MOSI = 23;

#if CONFIG_IDF_TARGET_ESP32C6
#if !ARDUINO_USB_CDC_ON_BOOT || !ARDUINO_USB_MODE
#error "This board requires native USB Serial/JTAG CDC on boot"
#endif
#define BRIDGE_ADJUST_XTAL 0
#define BRIDGE_NATIVE_USB 1
#define BRIDGE_CC1101_ONLY 1
#define BRIDGE_DIAGNOSTICS 1
#ifndef BRIDGE_NETWORK
#define BRIDGE_NETWORK 0
#endif
static const int PIN_BUTTON = 9;
static int PIN_CS = 22;
static int PIN_GDO0 = 19;
static int PIN_GDO2 = 20;
#ifndef FIRMWARE_BUILD
#if BRIDGE_NETWORK
#define FIRMWARE_BUILD c6-dev-net
#else
#define FIRMWARE_BUILD c6-dev-usb
#endif
#endif
#else
#define BRIDGE_ADJUST_XTAL CONFIG_IDF_TARGET_ESP32
#define BRIDGE_NATIVE_USB 0
#define BRIDGE_CC1101_ONLY 0
#define BRIDGE_DIAGNOSTICS 0
static const int PIN_BUTTON = 0;
static int PIN_CS = 5;
static int PIN_GDO0 = 25;
static int PIN_GDO2 = 26;

// LILYGO LoRa32 with an SX1276. DIO0 and DIO1 take the place of GDO0 and GDO2. The reset
// line is GPIO23 on V2.1 and GPIO14 on V1.
static const int SX_PIN_SCK = 5;
static const int SX_PIN_MISO = 19;
static const int SX_PIN_MOSI = 27;
static const int SX_PIN_CS = 18;
static const int SX_PIN_DIO0 = 26;
static const int SX_PIN_DIO1 = 33;
static const int SX_PIN_RESET[] = {23, 14};
#endif

#ifndef BRIDGE_NETWORK
#define BRIDGE_NETWORK 1
#endif

// The add-on ships the standard network image for the original ESP32.
#define BRIDGE_MANUAL_SETUP (!CONFIG_IDF_TARGET_ESP32 || !BRIDGE_NETWORK)

#ifndef FIRMWARE_BUILD
#if BRIDGE_NETWORK
#define FIRMWARE_BUILD dev
#else
#define FIRMWARE_BUILD dev-usb
#endif
#endif
