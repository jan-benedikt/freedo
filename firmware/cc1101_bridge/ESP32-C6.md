# ESP32-C6 with CC1101 (experimental)

This profile uses native USB Serial/JTAG on a single core.
Use this wiring on this board (3.3 V CC1101 only):

| CC1101 | ESP32-C6 GPIO |
| --- | ---: |
| SCK | 18 |
| MOSI | 23 |
| MISO | 21 |
| CSN | 22 |
| GDO0 | 19 |
| GDO2 | 20 |
| VCC | 3.3 V |
| GND | GND |

For a 16 MB flash board, build the USB-only variant (the default) or the
experimental network variant:

```sh
arduino-cli compile --fqbn esp32:esp32:esp32c6:CDCOnBoot=cdc,FlashSize=16M --output-dir out-c6-usb firmware/cc1101_bridge
arduino-cli compile --fqbn esp32:esp32:esp32c6:CDCOnBoot=cdc,FlashSize=16M --build-property 'compiler.cpp.extra_flags=-DBRIDGE_NETWORK=1' --output-dir out-c6-net firmware/cc1101_bridge
```

The native USB controller requires CDC on boot. The BOOT button is on GPIO9.
The release names end in `-c6-usb` and `-c6-net` before the optional
`-merged` suffix. The matching build identifiers start with `c6-`.

Use `esptool --chip esp32c6` for this board. See [manual setup](README.md#manual-setup)
for the image and Wi-Fi settings. The standard ESP32 image in the add-on
targets a different chip.
