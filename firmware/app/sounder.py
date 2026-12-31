# SPDX-License-Identifier: GPL-2.0-or-later

#
# RFID tag machine access
#
# What the sounder plays, from BBMS's settings for it (machine.sounder): the notes, and how loud. An admin
# tunes them while commissioning the reader (docs/sounder-tuning.md). hardware.py plays them.
#

import math

# The 27 mm disc alone is loudest at 2880 Hz (found with sweep_sounder.py). With its series inductor, each
# reader's loudest is a little different, which is why BBMS can set it.
DEFAULT_HZ = 2880
DEFAULT_VOLUME = 100
LOWEST_HZ = 1000
HIGHEST_HZ = 6000
GAP_MS = 300  # between the fob's, the on and the off chirps when tuning plays them all


def settings(sounder, otherwise=(DEFAULT_HZ, DEFAULT_VOLUME)):
    """(frequency in Hz, volume 0 to 100) from a dict like machine.sounder. Missing or bad fields: otherwise's."""
    frequency, volume = otherwise
    if isinstance(sounder, dict):
        frequency = _whole(sounder.get("frequency_hz"), LOWEST_HZ, HIGHEST_HZ, frequency)
        volume = _whole(sounder.get("volume"), 0, 100, volume)
    return frequency, volume


def _whole(value, lowest, highest, otherwise):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return otherwise
    return int(min(highest, max(lowest, round(value))))


def notes(pattern, frequency):
    """
    (frequency in Hz, milliseconds) for each note; a frequency of 0 is a rest. The reader does nothing else
    while they play, so they are short. The on and off pairs are a minor third apart (5:6): close to the
    loudest note, because the sounder is quieter away from it.
    """
    low = round(frequency * 5 / 6)
    fob = ((frequency, 60),)  # a fob has been read
    on = ((low, 70), (frequency, 100))  # the machine has been switched on: rising
    off = ((frequency, 70), (low, 100))  # and off: falling
    if pattern == "on":
        return on
    if pattern == "off":
        return off
    if pattern == "all":
        return fob + ((0, GAP_MS),) + on + ((0, GAP_MS),) + off
    return fob


def duty_u16(volume):
    """
    The PWM's duty for a volume. A square wave's note is as loud as sin(pi x duty): greatest at half the
    cycle. So 100 is 50%, 50 is 16.7% (6 dB quieter), 10 is 3.2% (20 dB quieter) and 0 is silent. The series
    inductor filters out the harmonics, so a narrower pulse sounds like the same note, quieter.
    """
    return round(65536 * math.asin(max(0, min(100, volume)) / 100) / math.pi)
