"""
The sounder's settings and tuning, tested on a computer: the notes and loudness (app/sounder.py), and the reader
taking its settings from BBMS and being tuned through POST sounder (app/reader.py, docs/sounder-tuning.md).
Run with `python -m unittest discover tests`.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
sys.path.insert(0, os.path.dirname(__file__))

import reader  # noqa: E402
import sounder  # noqa: E402
from bbms_api import Result  # noqa: E402
from test_offline import SAM, FakeBbms, ReaderCase  # noqa: E402


class Settings(unittest.TestCase):
    def test_missing_settings_are_the_defaults(self):
        self.assertEqual(sounder.settings(None), (2880, 100))
        self.assertEqual(sounder.settings({}), (2880, 100))
        self.assertEqual(sounder.settings({"volume": 40}), (2880, 40))

    def test_bad_values_are_ignored_and_others_kept_in_range(self):
        self.assertEqual(sounder.settings({"frequency_hz": "3100", "volume": True}), (2880, 100))
        self.assertEqual(sounder.settings({"frequency_hz": 9000, "volume": -5}), (6000, 0))
        self.assertEqual(sounder.settings({"frequency_hz": 3149.6, "volume": 80}), (3150, 80))
        self.assertEqual(sounder.settings({"volume": None}, (3000, 50)), (3000, 50))

    def test_the_notes(self):
        self.assertEqual(sounder.notes("fob", 2880), ((2880, 60),))
        self.assertEqual(sounder.notes("on", 2880), ((2400, 70), (2880, 100)))
        self.assertEqual(sounder.notes("off", 2880), ((2880, 70), (2400, 100)))
        self.assertEqual(len(sounder.notes("all", 2880)), 7)  # with a rest between each
        self.assertEqual(sounder.notes("nonsense", 3000), ((3000, 60),))

    def test_volume_is_the_duty(self):
        self.assertEqual(sounder.duty_u16(100), 32768)
        self.assertEqual(sounder.duty_u16(0), 0)
        self.assertAlmostEqual(sounder.duty_u16(50) / 65536, 1 / 6, places=4)
        self.assertEqual(sounder.duty_u16(150), 32768)


class TuningBbms(FakeBbms):
    """FakeBbms with POST sounder: an admin's page, with the settings being tried."""

    def __init__(self, clock):
        super().__init__(clock)
        self.trial = {"tuning": True, "frequency_hz": 3150, "volume": 80, "pattern": "all", "play_id": 1}
        self.sounder_status = 200
        self.reports = []  # the bodies of POST sounder

    async def request(self, method, path, body=None, etag=None, binary=False):
        if path == "sounder" and not self.fault:
            self.requests.append((method, path, body))
            self.reports.append(body)
            if self.sounder_status != 200:
                return Result(self.sounder_status)
            return Result(200, dict(self.trial))
        return await super().request(method, path, body, etag, binary)

    def start_tuning(self):
        self.machine["sounder"] = {"frequency_hz": 3000, "volume": 100, "tuning": True}

    def save(self, frequency, volume):
        self.machine["sounder"] = {"frequency_hz": frequency, "volume": volume, "tuning": False}
        self.trial = {"tuning": False}


class Tuning(ReaderCase):
    def setUp(self):
        super().setUp()
        self.bbms = TuningBbms(self.clock)
        self.start()

    def test_the_saved_settings_reach_the_sounder(self):
        self.assertEqual(self.hw.sound, (2880, 100))  # none from BBMS: the defaults
        self.bbms.machine["sounder"] = {"frequency_hz": 3100, "volume": 60, "tuning": False}
        self.run_for(300)
        self.assertEqual(self.hw.sound, (3100, 60))
        self.bbms.fault = "no answer"
        self.start()  # and they're kept through a restart, before BBMS answers
        self.assertEqual(self.hw.sound, (3100, 60))

    def test_a_tap_starts_tuning_at_once_and_each_play_id_is_played_once(self):
        self.bbms.start_tuning()
        self.tap(SAM)  # refused, but the reply's machine says tuning has started
        self.run_for(1)
        self.assertEqual(self.hw.played, [("all", 3150, 80)])
        self.assertEqual(self.bbms.reports[0], {"frequency_hz": 3000, "volume": 100, "played": None})
        self.run_for(10)
        self.assertEqual(len(self.hw.played), 1)  # the same play_id isn't played again
        self.assertEqual(self.bbms.reports[-1], {"frequency_hz": 3150, "volume": 80, "played": 1})
        self.assertLessEqual(len(self.bbms.reports), 8)  # every 2 seconds
        self.assertEqual(self.screen.view, ("sounder", "Red laser", "3150 Hz", "Volume 80%", "Set it in BBMS"))

        self.bbms.trial.update(frequency_hz=3300, volume=50, pattern="fob", play_id=2)
        self.run_for(3)
        self.assertEqual(self.hw.played[-1], ("fob", 3300, 50))

    def test_saving_ends_tuning_with_the_new_settings(self):
        self.bbms.start_tuning()
        self.tap(SAM)
        self.run_for(5)
        self.bbms.save(3300, 70)
        self.run_for(3)
        self.assertFalse(self.reader.tuning)
        count = len(self.bbms.reports)
        self.run_for(300)  # the check-in brings the saved settings
        self.assertEqual(len(self.bbms.reports), count)
        self.assertEqual(self.hw.sound, (3300, 70))
        self.assertNotEqual(self.screen.view[0], "sounder")

    def test_the_tuning_screen_changes_with_partial_updates(self):
        updates = self.hw.epd.updates
        self.bbms.start_tuning()
        self.tap(SAM)
        self.run_for(12)  # the refusal's message, then the tuning screen
        self.assertEqual(self.screen.view[0], "sounder")
        self.assertEqual(updates[-1], "full")  # coming from another screen
        del updates[:]
        for play_id in range(2, 2 + reader.PARTIAL_UPDATES + 5):
            self.bbms.trial.update(frequency_hz=3000 + play_id * 10, play_id=play_id)
            self.run_for(6)
        self.assertEqual(updates[:2], ["keep", "partial"])  # the old frame given before each partial update
        self.assertEqual(updates[2 * reader.PARTIAL_UPDATES], "full")  # and a full one now and then
        self.assertEqual(updates.count("keep"), updates.count("partial"))
        self.bbms.save(3300, 70)
        self.run_for(3)
        self.assertNotEqual(self.screen.view[0], "sounder")
        self.assertEqual(updates[-1], "full")

    def test_a_bbms_without_tuning_ends_it(self):
        self.bbms.start_tuning()
        self.bbms.sounder_status = 404
        self.tap(SAM)
        self.run_for(5)
        self.assertFalse(self.reader.tuning)
        self.assertEqual(len(self.bbms.reports), 1)
        self.assertEqual(self.hw.played, [])

    def test_other_failures_keep_it_asking(self):
        self.bbms.start_tuning()
        self.bbms.sounder_status = 400  # an answer; a 503 means BBMS is away, and then only check-in is tried
        self.tap(SAM)
        self.run_for(10)
        self.assertTrue(self.reader.tuning)
        self.assertGreater(len(self.bbms.reports), 3)
        self.assertEqual(self.hw.played, [])

    def test_tuning_does_not_outlast_a_restart(self):
        self.bbms.start_tuning()
        self.tap(SAM)
        self.bbms.fault = "no answer"
        self.start()
        self.assertFalse(self.reader.tuning)
        self.assertFalse(self.flash.get("machine")["sounder"]["tuning"])


if __name__ == "__main__":
    unittest.main()
