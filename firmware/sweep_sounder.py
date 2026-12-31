# /// script
# requires-python = ">=3.13"
# dependencies = ["pyserial"]
# ///
"""
Find the sounder's loudest frequency, over USB: `uv run sweep_sounder.py`.

The reader's app is stopped, and the sounder plays a note at each frequency in turn while the frequency is
printed here, so you can hear where it's loudest (a phone's sound-meter app helps). Then play a few
frequencies again to compare them:

    uv run sweep_sounder.py                          # 1500 to 6000 Hz, every 100 Hz
    uv run sweep_sounder.py --start 3000 --stop 4500 --step 50
    uv run sweep_sounder.py --play 2700 3600 4100    # each in turn, three times

Sweep with the disc in the frame as it will be: how it's held moves its loudest frequency.

The app's watchdog keeps running once the app is stopped, so this feeds it between notes, and resets the
reader when it finishes (or on Ctrl-C), which starts the app again.
"""

import argparse
import time

from pyboard import Pyboard, PyboardError

SETUP = """
import time
from machine import PWM, WDT, Pin
w = WDT(timeout=60000)
p = PWM(Pin({pin}), freq=2000, duty_u16=0)
"""


def note(board, frequency, ms):
    """Play one note, then feed the watchdog. The reader waits out the note, so this returns after it."""
    board.exec_(
        f"p.freq({frequency}); p.duty_u16(32768); time.sleep_ms({ms}); p.duty_u16(0); w.feed()",
        timeout=ms / 1000 + 5,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", default="/dev/ttyUSB0")
    parser.add_argument("--pin", type=int, default=13, help="the sounder's GPIO (default 13)")
    parser.add_argument("--start", type=int, default=1500, help="Hz (default 1500)")
    parser.add_argument("--stop", type=int, default=6000, help="Hz (default 6000)")
    parser.add_argument("--step", type=int, default=100, help="Hz (default 100)")
    parser.add_argument("--ms", type=int, default=400, help="each note's length (default 400)")
    parser.add_argument("--gap", type=int, default=150, help="silence between notes, ms (default 150)")
    parser.add_argument("--play", type=int, nargs="+", metavar="HZ", help="play these instead of sweeping")
    parser.add_argument("--repeat", type=int, default=3, help="times through --play's list (default 3)")
    args = parser.parse_args()

    if args.play:
        frequencies = args.play * args.repeat
    else:
        frequencies = list(range(args.start, args.stop + 1, args.step))

    board = Pyboard(args.port)
    try:
        board.enter_raw_repl()  # stops the app; a soft reset in the raw REPL doesn't start it again
        board.exec_(SETUP.format(pin=args.pin))
        for frequency in frequencies:
            print(f"{frequency:5d} Hz", flush=True)
            note(board, frequency, args.ms)
            time.sleep(args.gap / 1000)
    except KeyboardInterrupt:
        print("stopped")
    except PyboardError as error:
        print("the reader said:", error)
    finally:
        try:
            board.enter_raw_repl(soft_reset=False)  # Ctrl-C: interrupts a note cut short, and a fresh prompt
            board.exec_raw_no_follow("import machine; machine.reset()")  # silences it, and restarts the app
            print("reader reset: its app starts again")
        except PyboardError as error:
            print("couldn't reset the reader; press its EN button:", error)
        finally:
            board.close()


if __name__ == "__main__":
    main()
