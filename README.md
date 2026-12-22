# Freenove GC0308 Water Meter

**GC0308 camera support by DEEPBUZZER** · Experimental firmware r1 for AI-on-the-Edge Device

[Project website](https://deepbuzzer.github.io/freenove-gc0308-watermeter/) · [Build r1](#build-from-source) · [SHA-256](firmware/SHA256SUMS) · [Source patch](GC0308.patch)

A Freenove ESP32-S3 board can ship with a GC0308 sensor. Stock SLFork v17.4.1 reported `0x106` on our board. We identified the sensor by reading ID `0x9B` twice at SCCB address `0x21`. A probe error alone does not identify a camera.

This unofficial modification enables the GC0308 driver and captures VGA RGB565. The OCR path expands pixels into its RGB buffer, while the firmware compresses photos and MJPEG frames in software. It keeps auto exposure and the mirror and flip controls. Digital zoom and OV-specific controls are unavailable. Use 1× zoom and zero offsets even if the stock UI warns about zoom limits.

## What was tested

| Check | Result |
| --- | --- |
| Freenove ESP32-S3 WROOM N8R8 | 8 MiB flash, 8 MiB Octal PSRAM |
| GC0308 at 10 MHz | Detected after flashing |
| Still photos | 3/3 decodable JPEGs at 640 × 480 |
| MJPEG | 3/3 decodable frames at 640 × 480 |
| Reading digits on a mounted meter, long runs and MQTT | Pending |

Only this board and sensor combination was tested. Use a separate checkout for other cameras. The patch selects RGB565 for this board at build time. Do not use this experiment for billing, leak protection or any safety-critical task.

## Install on a matching device

Build the application from the [source patch](#build-from-source) and place your build at `firmware/Freenove-N8R8-GC0308-r1.bin`. Only source code is distributed here. **The build output is an application only.** Writing it at address zero would overwrite the bootloader. It is not a full flash backup or an OTA ZIP.

1. For a new board, first follow the [upstream installation guide](https://github.com/Slider0007/AI-on-the-edge-device/blob/v17.4.1-SLFork/docs/Installation/DeviceProvisioning/Manual.md) with the [v17.4.1-SLFork N8R8 package](https://github.com/Slider0007/AI-on-the-edge-device/releases/tag/v17.4.1-SLFork). Keep its bootloader, partitions, SD files and web UI.
2. Use the UART connector. Back up the entire flash and microSD privately. Confirm your device uses the original [8 MiB layout](https://github.com/Slider0007/AI-on-the-edge-device/blob/v17.4.1-SLFork/code/partitions_8MB.csv) **and boots ota_0 at 0x10000**. If the slot, layout, flash encryption or secure boot settings differ or are unknown, stop. Do not erase the chip.
3. From the project root, check your own file and record its hash. The original test build is documented in [SHA256SUMS](firmware/SHA256SUMS). Use `Get-FileHash firmware/Freenove-N8R8-GC0308-r1.bin` in PowerShell or `(cd firmware && sha256sum Freenove-N8R8-GC0308-r1.bin)` on Linux.
4. With esptool 5.x, replace PORT with your UART port. The first command is for the private backup in step 2. Run the write command only once all checks pass.

```sh
esptool --chip esp32s3 --port PORT read-flash 0 0x800000 private-backup.bin
esptool --chip esp32s3 --port PORT write-flash 0x10000 firmware/Freenove-N8R8-GC0308-r1.bin
```

Look for `GC0308-r1` and `GC0308` on the device's `/info` page. Restore the original matching application to the same slot if necessary. A normal upstream update may remove the patch. Never publish your backup, SD configuration or camera images.

## Check the camera

Point the lens at a high-contrast test pattern. The optional helper uses local HTTP, without authentication or redirects. Run it on a trusted LAN with Python 3.11 and Pillow. Replace DEVICE_IP with your meter's private IPv4 address.

```sh
python -m pip install Pillow
python tools/camera_test.py DEVICE_IP
```

The check decodes three stills and three stream frames in memory. It prints brightness and contrast statistics and saves no images. Once the housing is fixed, align a reference image, configure digit regions and compare readings with the actual dial over several known volumes.

## Build from source

The [patch](GC0308.patch) contains the complete changes to upstream commit `3cf0ac7f5880384efd286ede15bfa3218d22112b`. Use a clean checkout. The following commands start in the root of this repository and use a POSIX-compatible shell, such as Git Bash.

```sh
python -m pip install platformio==6.2.0 markdown
git clone --branch v17.4.1-SLFork --depth 1 https://github.com/Slider0007/AI-on-the-edge-device.git
cd AI-on-the-edge-device
git rev-parse HEAD
git apply --check ../GC0308.patch
git apply ../GC0308.patch
cp ../dependencies.lock code/dependencies.lock
cd code
pio run -e freenove-esp32s3-n8r8
```

The test build used Python 3.11, PlatformIO 6.2.0, Espressif32 6.11.0, ESP-IDF 5.4.1. Output is `.pio/build/freenove-esp32s3-n8r8/firmware.bin`. The build skips web packaging. Build timestamps can change the checksum of a rebuild.

## Credits and license

This independent modification by **DEEPBUZZER** is based on [AI-on-the-Edge Device by Josef Müller (jomjol) and contributors](https://github.com/jomjol/AI-on-the-edge-device) and [SLFork by Slider0007 and contributors](https://github.com/Slider0007/AI-on-the-edge-device). Neither upstream project publishes or endorses this build.

The [original dual-use license](LICENSE.md) is included unchanged. Private, non-commercial use only. Commercial uses require a separate license from the rights holder. See [third-party notices](NOTICE.md).
