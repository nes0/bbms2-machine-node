# Sounder tuning: a device API extension

An extension to BBMS's device API v2 (`docs/device-api-v2.md` in the BBMS repository), for BBMS to implement.
Firmware 0.3.0 does the reader's side (`app/sounder.py`, and `call_sounder()` in `app/reader.py`), and works as
before with a BBMS that doesn't.

## Why

The reader's sounder is a 27 mm piezo disc with a 100 mH inductor in series. The disc is loudest on its own at
about 2880 Hz. The inductor resonates with the disc's capacitance (21 to 25 nF) somewhere between 2.9 and 3.9 kHz,
depending on the parts (the inductor is ±20%). So each reader's loudest note is different, and only listening
finds it. Some machines also want a quieter sounder.

So, like the current threshold, an admin tunes the sounder while commissioning the reader: standing at the
reader, choosing the frequency and volume on BBMS's admin page, hearing each change as it's made.

## The saved settings: `machine.sounder`

A new member of the `machine` object, which BBMS already sends in the check-in, access and session replies:

```json
"sounder": {"frequency_hz": 2880, "volume": 100, "tuning": false}
```

| Field | Type | Meaning |
|---|---|---|
| `frequency_hz` | integer, 1000 to 6000 | The main note. A fob read plays it; switching on plays a note a minor third below (× 5/6) then it; switching off, it then the lower note |
| `volume` | integer, 0 to 100 | Percent of full loudness (of the sound's amplitude): 50 is 6 dB quieter, 10 is 20 dB quieter, 0 silent |
| `tuning` | boolean | An admin is tuning the sounder: the reader calls `POST sounder` (below) until it's over |

`machine.sounder` always holds the **saved** settings, never the ones being tried. If `sounder`, or any field of
it, is missing, the reader uses its own defaults (2880 Hz, 100), so an older BBMS changes nothing.

## Tuning: `POST sounder`

**Starting.** Once the admin has started tuning in BBMS, they tap a fob on the reader, as they do to start the
current threshold's live readings. The access reply's `machine` carries `sounder.tuning` true, and the reader
starts at once. (Otherwise it starts at the next check-in, up to `heartbeat_seconds` later.) If the tap is
allowed, it also starts a session as usual. For tuning, BBMS may prefer to refuse that tap; it reaches the
reader either way.

While `machine.sounder.tuning` is true, the reader calls this every 2 seconds, like `POST current`.

Request: what it last played, and that play's `play_id` (null before it has played anything):

```json
{"frequency_hz": 3100, "volume": 80, "played": 6}
```

Reply, 200:

```json
{"tuning": true, "frequency_hz": 3150, "volume": 80, "pattern": "fob", "play_id": 7}
```

- **Whenever `play_id` differs from the last one it played,** the reader plays `pattern` at those settings, and
  reports it as `played` in its next request.
- **`pattern`** is `"fob"`, `"on"`, `"off"` or `"all"` (the three in turn, with a pause between).
- **`{"tuning": false}`** ends it: the reader goes back to `machine.sounder`. It also stops when a `machine`
  arrives with `sounder.tuning` false, and on a 404 (a BBMS without this endpoint).
- **Any other answer from BBMS** (a 400, say): the reader keeps calling at the same pace, and plays nothing new.
  If BBMS can't be reached, the reader waits for check-in to get through, as it does for everything else.

Meanwhile the reader's screen shows the settings being tried, under a SOUNDER badge ("3150 Hz", "Volume 80%"),
changed at most every 2 seconds because the e-paper is slow. Taps and the Stop button work as usual.

## What BBMS needs

- **Per reader:** the settings being tried (`frequency_hz`, `volume`, `pattern`, `play_id`), starting from the
  saved ones when tuning starts.
- **An admin page,** beside the current threshold's, with:
  - frequency (a number and a slider, in steps of 10 Hz);
  - volume (a slider; it can be labelled in dB, 20 × log₁₀(volume / 100));
  - the pattern;
  - **Play**, which adds 1 to `play_id`. Changing the frequency or volume does too, so each change is heard;
  - **Sweep**, **Save** and **Cancel**.
- **Sweep is done by the page, not the reader.** The page steps the frequency (say 2400 to 4000 Hz in 50 Hz steps)
  and adds 1 to `play_id` each time the reader reports the last one `played`. It shows the frequency playing,
  and the admin stops it at the loudest. Each step takes one call, about 2 seconds.
- **Save** stores `frequency_hz` and `volume` in `machine.sounder` and sets `tuning` false. **Cancel** sets
  `tuning` false and leaves the saved settings as they were.
- **Ending by itself:** after 15 minutes with no change from the admin, BBMS sets `tuning` false, so a forgotten
  page doesn't leave a reader calling every 2 seconds.
- **Showing what's happening:** the page shows when the reader last called and the last `played`, so the admin
  can see that the reader is listening.
- **Checking values:** on Save, BBMS keeps `frequency_hz` within 1000 to 6000 and `volume` within 0 to 100.

## Volume, on the reader

The pin makes a square wave, and the volume is set by how long the pin is high in each cycle (the PWM's duty).
The note's loudness goes with sin(π × duty), which is greatest at 50%. So the reader sets
duty = asin(volume / 100) / π:

| `volume` | Duty | Loudness |
|---|---|---|
| 100 | 50% | full |
| 50 | 16.7% | −6 dB |
| 10 | 3.2% | −20 dB |
| 0 | 0 | silent |

A narrower pulse still sounds like the same note, because the inductor filters out the square wave's harmonics.

## Open questions

- **The lower note of the on and off pairs.** With a sharp resonance, the lower note (× 5/6) can be noticeably
  quieter. If so, a later version could let the admin tune that note too.
- **The reader or the machine?** The tuning belongs to the reader's parts, not to the machine. If BBMS keeps
  readers apart from machines, the settings might belong with the reader, sent in `machine` for simplicity.
