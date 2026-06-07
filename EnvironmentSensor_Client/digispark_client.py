import time
from dataclasses import dataclass
from typing import cast

import usb
from usb.core import Device


# Represents a measurement from the Digispark, including:
# temperature, humidity, and an optional error code.
@dataclass
class Measurement:
    datetime: str | None = None
    timestamp: int | None = None
    temperature: float | None = None
    humidity: float | None = None
    status: int | None = None


# This code is based on the Digispark HID example from
class DigisparkClient:
    # USB control transfer request type for receiving data from the Digispark.
    _REQUEST_TYPE_RECEIVE = usb.util.build_request_type(
        usb.util.CTRL_IN, usb.util.CTRL_TYPE_CLASS, usb.util.CTRL_RECIPIENT_DEVICE
    )
    # USB request code for getting a report from the Digispark.
    _USBRQ_HID_GET_REPORT = 0x01
    # USB report type for feature reports, which is used to read data from the Digispark.
    _USB_HID_REPORT_TYPE_FEATURE = 0x03

    # Initializes the Digispark client by finding the device with the
    # specified vendor and product IDs. If the device is not found, it raises a RuntimeError.
    def __init__(
        self,
        vendor_id: int = 0x16C0,
        product_id: int = 0x05DF,
        poll_interval=2.5,
        debug: bool = False,
    ) -> None:
        self._vendor_id = vendor_id
        self._product_id = product_id
        self._debug = debug

        # Polling interval in seconds to avoid busy-waiting when no data is available.
        self._poll_interval = poll_interval

        # Variables for debugging the call rate to read_byte. If debug is enabled,
        # it will print the number of calls per second every second.
        self._count = 0
        self._start_time = time.monotonic()

        # Find the Digispark device using the specified vendor and product IDs.
        device = usb.core.find(idVendor=self._vendor_id, idProduct=self._product_id)
        if device is None:
            raise RuntimeError("Digispark not found")
        self._device = cast(Device, device)

    # Reads a single byte from the Digispark. Returns None if no byte is available.
    def read_byte(self) -> int | None:
        # Increment the call count and print the calls per second every second for debugging purposes.
        if self._debug:
            self._count += 1
            elapsed = time.monotonic() - self._start_time
            if elapsed >= 1:
                print(f"{self._count / elapsed:.0f} calls/s")
                self._count = 0
                self._start_time = time.monotonic()

        # Send a control transfer to the Digispark to request a byte of data. The request is a HID GET_REPORT request
        response = self._device.ctrl_transfer(
            self._REQUEST_TYPE_RECEIVE,
            self._USBRQ_HID_GET_REPORT,
            (self._USB_HID_REPORT_TYPE_FEATURE << 8) | 0,
            0,
            1,
        )

        # If no data is available, the response will be empty. In that case, we wait for the polling interval before trying again.
        if not response:
            time.sleep(self._poll_interval)
            return None
        return response[0]

    # Reads a single character from the Digispark. Returns None if no character is available.
    def read_char(self) -> str | None:
        byte = self.read_byte()
        if byte is None:
            return None
        return chr(byte)

    # Reads a line of text from the Digispark, terminated by a newline character. Returns None if no line is available.
    def read_line(self) -> str | None:
        line = ""

        while True:
            char = self.read_char()

            if char is None:
                if line:
                    continue
                return None

            if char == "\n":
                return line

            line += char

    # Reads a measurement from the Digispark and returns it as a Measurement instance.
    def read_measurement(self) -> Measurement | None:
        line = self.read_line()

        if line is None:
            return None

        try:
            timestamp, temp, hum, code = line.split(";")

            return Measurement(
                datetime=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                timestamp=int(timestamp),
                temperature=int(temp) / 100.0,
                humidity=int(hum) / 100.0,
                status=int(code),
            )

        except (ValueError, IndexError):
            return None


# Look for the Digispark device and read the measurements in a loop
client = DigisparkClient()

while True:
    measurement = client.read_measurement()

    if measurement is not None:
        print(measurement)
