# BBMS machine node

[![CI](https://github.com/nes0/bbms2-machine-node/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/nes0/bbms2-machine-node/actions/workflows/ci.yml)
[![Release](https://github.com/nes0/bbms2-machine-node/actions/workflows/release.yml/badge.svg)](https://github.com/nes0/bbms2-machine-node/actions/workflows/release.yml)
[![Latest firmware](https://img.shields.io/github/v/release/nes0/bbms2-machine-node?label=firmware)](https://github.com/nes0/bbms2-machine-node/releases/latest)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![MicroPython 1.27](https://img.shields.io/badge/MicroPython-1.27-blue)](https://micropython.org/download/ESP32_GENERIC/)
[![Licence: GPL-2.0-or-later](https://img.shields.io/badge/licence-GPL--2.0--or--later-blue)](https://spdx.org/licenses/GPL-2.0-or-later.html)

A fob reader for one machine: a fob tap starts a session in BBMS and switches the machine on; a tap or the
Stop button ends it. An ESP32 running MicroPython, with an e-paper display, an RDM6300 fob reader, a relay, two
push buttons and a current transformer on the machine's supply.

| | |
|---|---|
| [`firmware/`](firmware/README.md) | the MicroPython firmware: setting a reader up, updates over the network, working without BBMS, tests |
| [`hardware/`](hardware/README.md) | the circuit board (KiCad), the frame for its junction box (OpenSCAD), and the current sensor's design |
| `.github/workflows/` | CI (lint, the firmware's tests and a build) and the firmware Release job |
| `ruff.toml` | lint and format settings, for the whole repository |

The firmware's commands (`uv run deploy_app.py`, `python -m unittest discover tests`, `python app`, ...) are
run from `firmware/`.
