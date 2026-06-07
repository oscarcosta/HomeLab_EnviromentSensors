# HomeLab Environment Sensors

A homelab environment monitoring system that uses a Digispark microcontroller and DHT22 sensor to measure temperature and humidity, with data streaming over USB to a Python client.

## Overview

This project provides a complete solution for monitoring environmental conditions in a homelab setup. The system consists of two main components:

1. **Digispark Firmware** - An Arduino sketch that reads sensor data and transmits it over USB
2. **Python Client** - A client application that receives and processes sensor measurements

## Features

- Real-time temperature and humidity monitoring
- USB-based communication between microcontroller and host
- LED status indicators (1 flash = success, 2 flashes = error)
- Structured data format for easy parsing and logging
- Configurable polling intervals
- Debug mode for troubleshooting

## Hardware Requirements

### Digispark Side
- **Digispark Microcontroller** (ATtiny85-based)
- **DHT22 Sensor** (connected to pin 0 for data)
- **LED** (connected to pin 1 for status indication)
- **USB Cable** (for power and communication)

### Host Computer
- Any computer with USB port
- Python 3.7+

## Project Structure

```
HomeLab_EnviromentSensors/
├── EnvironmentSensor_Digispark/
│   └── EnvironmentSensor_Digispark.ino    # Firmware for Digispark
├── EnvironmentSensor_Client/
│   └── digispark_client.py                # Python USB client
└── README.md
```

## Installation

### Digispark Firmware Setup

1. **Install Arduino IDE** - Download from [arduino.cc](https://www.arduino.cc/en/software)

2. **Install Digispark Board Support**:
   - Go to `File` → `Preferences`
   - Add this URL to Additional Boards Manager URLs:
     ```
     http://digistump.com/package_digistump_index.json
     ```
   - Go to `Tools` → `Board` → `Boards Manager`
   - Search for "Digispark" and install the appropriate manager for your board

3. **Install DHT Library**:
   - Go to `Sketch` → `Include Library` → `Manage Libraries`
   - Search for "DHT sensor library" and install the appropriate library for your setup

4. **Upload Sketch**:
   - Open `EnvironmentSensor_Digispark/EnvironmentSensor_Digispark.ino`
   - Select `Tools` → `Board` → `Digispark (Default - 16.5MHz)`
   - Click `Upload`
   - When prompted, plug in your Digispark device

### Python Client Setup

1. **Install Python Dependencies**:
   ```bash
   pip install pyusb
   ```

2. **Grant USB Access** (on Linux, if needed):
   ```bash
   sudo usermod -a -G plugdev $USER
   ```
   Then log out and log back in.


## Usage

### Running the Client

```bash
python EnvironmentSensor_Client/digispark_client.py
```

The client will:
1. Detect the Digispark device via USB
2. Begin reading sensor measurements
3. Print each measurement to the console

### Output Format

Each measurement is output as:
```
Measurement(
    datetime='2024-01-15 14:30:45',
    timestamp=3600,
    temperature=22.34,
    humidity=45.67,
    status=0
)
```

Where:
- `datetime` - Human-readable timestamp
- `timestamp` - Device uptime in seconds
- `temperature` - Temperature in °C
- `humidity` - Relative humidity in %
- `status` - Error code (0 = success, non-zero = DHT error code)

### Advanced Usage

The `DigisparkClient` class can be imported and customized:

```python
from digispark_client import DigisparkClient

# Create client with custom polling interval
client = DigisparkClient(poll_interval=1.0, debug=True)

# Read individual measurements
measurement = client.read_measurement()
if measurement:
    print(f"Temperature: {measurement.temperature}°C")
    print(f"Humidity: {measurement.humidity}%")
```

## Firmware Details

### Sensor Communication
- DHT22 sensor reads every 5 seconds
- Data is sent via DigiUSB protocol using HID feature reports
- LED indicates success (1 blink) or sensor error (2 blinks)

### Data Format
Data is sent as a semicolon-separated string:
```
<timestamp>;<temperature>;<humidity>;<status_code>\n
```

All numeric values are integers (temperature and humidity × 100 for precision).

## Protocol Specification

### USB Communication
- **Vendor ID**: `0x16C0`
- **Product ID**: `0x05DF`
- **Communication**: USB HID Feature Reports
- **Data Flow**: Device → Host only

### Measurement Data
- Temperature/Humidity values are multiplied by 100 before transmission
- All values are semicolon-delimited
- Each measurement ends with a newline character

## Troubleshooting

### Device Not Found
- Ensure Digispark is plugged in via USB
- Check Vendor/Product IDs with `lsusb` (Linux):
  ```bash
  lsusb | grep -i digispark
  ```
- Verify device permissions (Linux users may need udev rules)

### No Data Received
- Check LED blinks on Digispark for error patterns
- Verify DHT22 sensor is properly connected to pin 0
- Ensure firmware is successfully uploaded

### Permission Errors (Linux)
- Add udev rule:
  ```bash
  echo 'SUBSYSTEMS=="usb", ATTRS{idVendor}=="16c0", ATTRS{idProduct}=="05df", MODE="0666"' | sudo tee /etc/udev/rules.d/99-digispark.rules
  ```
- Reload rules:
  ```bash
  sudo udevadm control --reload-rules
  ```

## Dependencies

### Firmware
- `dht.h` - DHT sensor library
- `DigiUSB.h` - Digispark USB communication

### Client
- `pyusb` - Python USB bindings
- Python 3.7+ standard library modules: `time`, `dataclasses`, `typing`, `usb`
