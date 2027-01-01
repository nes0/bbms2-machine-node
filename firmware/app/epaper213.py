# SPDX-License-Identifier: GPL-2.0-or-later

#
# Copyright 2026 Neil Stainton <nes0@eml.cc>
#
# RFID tag machine access
#
# Electronic Paper Display driver
#

import asyncio
import time

import display_base
from machine import SPI, Pin


class EPD(display_base.EPD):
    MAX_LINE_BYTES = 16
    MAX_COLUMN_BYTES = 250

    X_Addr_Start = 0x01
    X_Addr_End = 0x10

    Y_Addr_Start = 249
    Y_Addr_End = 0

    def __init__(self, settings):
        """settings: the reader's settings (config.py), for the display's GPIO numbers."""
        self.spi = SPI(
            1,
            baudrate=2_000_000,
            polarity=0,
            phase=0,
            sck=Pin(settings["pin_display_sck"]),
            mosi=Pin(settings["pin_display_mosi"]),
        )
        self.cs = Pin(settings["pin_display_cs"], Pin.OUT)
        self.dc = Pin(settings["pin_display_dc"], Pin.OUT)
        self.rst = Pin(settings["pin_display_rst"], Pin.OUT)
        self.busy = Pin(settings["pin_display_busy"], Pin.IN)
        super().__init__()  # which calls init(), so the pins must be set by now

    def reset(self):
        self.rst.value(0)
        time.sleep_ms(10)
        self.rst.value(1)
        time.sleep_ms(10)

    def send_cmd(self, cmd):
        self.cs.value(0)
        self.dc.value(0)
        time.sleep_us(5)
        self.spi.write(bytearray([cmd]))
        time.sleep_us(5)
        self.cs.value(1)

    def send_data(self, data):
        self.cs.value(0)
        self.dc.value(1)
        time.sleep_us(5)
        self.spi.write(bytearray([data]))
        time.sleep_us(5)
        self.cs.value(1)

    def wait_busy(self):
        while self.busy.value() == 1:
            time.sleep_ms(1)

    def init(self):
        self.reset()
        self.wait_busy()

        self.send_cmd(0x12)
        self.wait_busy()

        self.configure()
        self.wait_busy()

    def configure(self):
        self.send_cmd(0x01)
        self.send_data(self.Y_Addr_Start & 0xFF)
        self.send_data(self.Y_Addr_Start >> 8)
        self.send_data(0x00)

        self.send_cmd(0x11)
        self.send_data(0x01)

        self.send_cmd(0x44)
        self.send_data(self.X_Addr_Start)
        self.send_data(self.X_Addr_End)

        self.send_cmd(0x45)
        self.send_data(self.Y_Addr_Start & 0xFF)
        self.send_data(self.Y_Addr_Start >> 8)
        self.send_data(self.Y_Addr_End & 0xFF)
        self.send_data(self.Y_Addr_End >> 8)

        self.send_cmd(0x4E)
        self.send_data(self.X_Addr_Start)

        self.send_cmd(0x4F)
        self.send_data(self.Y_Addr_Start & 0xFF)
        self.send_data(self.Y_Addr_Start >> 8)

        self.send_cmd(0x3C)
        # self.send_data(0x05)
        self.send_data(0x80)

        self.send_cmd(0x21)
        self.send_data(0x00)
        self.send_data(0x00)

    def display(self):
        self.send_cmd(0x24)  # WRITE_RAM
        for b in self.buffer:
            self.send_data(b)
        # self.send_cmd(0x26)  # WRITE_RAM
        # for b in self.buffer:
        #     self.send_data(b)

        self.send_cmd(0x22)
        self.send_data(0xF7)  # display update
        self.send_cmd(0x20)
        self.wait_busy()

        self.send_cmd(0x10)
        self.send_data(0x01)
        time.sleep_ms(100)

    async def wait_busy_async(self, timeout_ms=10000):
        """Wait for the panel without holding up other tasks. False if it's still busy after the timeout."""
        deadline = time.ticks_add(time.ticks_ms(), timeout_ms)
        while self.busy.value() == 1:
            if time.ticks_diff(deadline, time.ticks_ms()) < 0:
                return False
            await asyncio.sleep_ms(10)
        return True

    def write_ram(self, command):
        """The whole buffer into one of the panel's two frames (0x24 the new one, 0x26 the old), from the start."""
        self.send_cmd(0x4E)  # the RAM's address counters back to the start
        self.send_data(self.X_Addr_Start)
        self.send_cmd(0x4F)
        self.send_data(self.Y_Addr_Start & 0xFF)
        self.send_data(self.Y_Addr_Start >> 8)
        self.send_cmd(command)
        self.cs.value(0)
        self.dc.value(1)
        self.spi.write(self.buffer)
        self.cs.value(1)

    async def wake(self):
        """display() and display_async() leave the panel in deep sleep, which only a reset ends."""
        self.reset()
        await self.wait_busy_async()
        self.send_cmd(0x12)
        await self.wait_busy_async()
        self.configure()
        await self.wait_busy_async()

    async def keep_previous(self):
        """
        Before a partial update, while the buffer still holds what the panel shows: wake the panel and give it
        that, as the old frame. A partial update changes only the pixels that differ between the old frame and the
        new, in about half a second and without the full update's flashing.
        """
        await self.wake()
        self.write_ram(0x26)
        self.previous_kept = True

    async def display_async(self, partial=False):
        """
        Show the buffer, without holding up other tasks. partial: a partial update, if keep_previous() was called
        before the buffer was drawn; otherwise (and always when partial is False) a full update. False if the
        panel didn't finish.
        """
        partial = partial and getattr(self, "previous_kept", False)
        self.previous_kept = False
        if not partial:
            await self.wake()
        self.write_ram(0x24)

        self.send_cmd(0x22)
        self.send_data(0xFF if partial else 0xF7)  # display update: mode 2 (partial) or mode 1 (full)
        self.send_cmd(0x20)
        finished = await self.wait_busy_async()

        self.send_cmd(0x10)  # deep sleep, keeping the RAM
        self.send_data(0x01)
        return finished
