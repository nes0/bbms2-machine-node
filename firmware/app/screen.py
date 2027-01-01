# SPDX-License-Identifier: GPL-2.0-or-later

#
# RFID tag machine access
#
# What the reader shows: drawing into the e-paper's buffer
#
# The buffer (display_base.py) is 250 columns of 16 bytes, left to right. In each column the first byte
# is the top 8 pixels, its most significant bit the topmost; a 0 bit is black. Only the top 122 pixels
# of each column are on the glass.
#
# The reader (reader.py) describes each screen as a tuple of plain values, a "view"; render() draws it.
#

from font import packed_pixeloperator_bold

W = 250
H = 122
STRIDE = 16  # bytes per column

MARGIN = 4
GAP = 3  # between lines of text

# Characters the fonts don't have, and what to draw instead. Anything else becomes "?".
_STAND_INS = {}
for _group, _letter in (
    ("àáâãäå", "a"), ("ÀÁÂÃÄÅ", "A"), ("èéêë", "e"), ("ÈÉÊË", "E"), ("ìíîï", "i"), ("ÌÍÎÏ", "I"),
    ("òóôõöø", "o"), ("ÒÓÔÕÖØ", "O"), ("ùúûü", "u"), ("ÙÚÛÜ", "U"), ("ýÿ", "y"), ("Ý", "Y"),
    ("ñ", "n"), ("Ñ", "N"), ("ç", "c"), ("Ç", "C"), ("‘’", "'"), ("“”", '"'), ("–—", "-"),
):  # fmt: skip
    for _character in _group:
        _STAND_INS[_character] = _letter


# A byte with each bit doubled, for drawing text twice the size.
_DOUBLE = []
for _byte in range(256):
    _wide = 0
    for _bit in range(8):
        if _byte & (1 << _bit):
            _wide |= 3 << (2 * _bit)
    _DOUBLE.append(_wide)


class Font:
    """
    A packed font from process_fonts.py, ASCII 32 to 126 then the pound sign, drawn `wide` times its width and
    `tall` (1 or 2) times its height.
    """

    def __init__(self, module, wide=1, tall=1):
        self.rows = module.ROWS  # bytes per column of a glyph
        self.index = module.INDEX
        self.data = module.DATA
        self.wide = wide
        self.tall = tall
        self.height = module.HEIGHT * tall  # in pixels, from the top of the tallest glyph to the lowest descender
        self.pitch = self.height + GAP  # from the top of one line to the top of the next

    def span(self, character):
        """The glyph's first column in the data, and the column after its last."""
        code = ord(character)
        if code == 0xA3:  # pound sign
            slot = 95
        elif 32 <= code <= 126:
            slot = code - 32
        else:
            slot = ord(_STAND_INS.get(character, "?")) - 32
        index = self.index
        return index[2 * slot] | index[2 * slot + 1] << 8, index[2 * slot + 2] | index[2 * slot + 3] << 8

    def width(self, text):
        total = 0
        for character in text:
            start, end = self.span(character)
            total += end - start
        return total * self.wide

    def wrap(self, text, max_width, max_lines):
        """Split at spaces into lines that fit. Anything beyond max_lines is dropped."""
        lines = []
        line = ""
        for word in text.split():
            candidate = line + " " + word if line else word
            if line and self.width(candidate) > max_width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        return lines[:max_lines]


class Screen:
    def __init__(self, epd):
        self.epd = epd
        # Three sizes of the one bold font: large and medium have capitals 18 px high, medium half as wide; small
        # has capitals 9 px high, for labels and text too long for the others.
        self.large = Font(packed_pixeloperator_bold, 2, 2)
        self.medium = Font(packed_pixeloperator_bold, 1, 2)
        self.small = Font(packed_pixeloperator_bold)
        # Where text must stop short of the QR code: text reaching below corner_y stops at column corner_x.
        self.corner_x = W
        self.corner_y = H

    # ---- Drawing --------------------------------------------------------------------------------

    def clear(self):
        buffer = self.epd.buffer
        for i in range(len(buffer)):
            buffer[i] = 0xFF

    def fill(self, x, y, width, height, black=True):
        """A filled rectangle; the parts off the screen are left out."""
        x1 = min(x + width, W)
        y1 = min(y + height, H)
        x = max(x, 0)
        y = max(y, 0)
        if x >= x1 or y >= y1:
            return
        buffer = self.epd.buffer
        for row in range(y >> 3, ((y1 - 1) >> 3) + 1):
            top = row * 8
            mask = 0xFF
            if y > top:
                mask &= 0xFF >> (y - top)
            if y1 < top + 8:
                mask &= 0xFF << (top + 8 - y1)
            for i in range(x * STRIDE + row, x1 * STRIDE + row, STRIDE):
                if black:
                    buffer[i] &= mask ^ 0xFF
                else:
                    buffer[i] |= mask

    def text(self, font, x, y, text, white=False, right=W):
        """Draw text with its top-left corner at (x, y), stopping at column `right`. Returns where it ended."""
        buffer = self.epd.buffer
        data = font.data
        rows = font.rows
        wide = font.wide
        tall = font.tall
        span = 8 * tall  # pixels down the screen from one of the glyph's bytes
        for character in text:
            start, end = font.span(character)
            for column in range(start * rows, end * rows, rows):
                for _ in range(wide):
                    if x >= right:
                        return x
                    if x >= 0:
                        for j in range(rows):
                            ink = data[column + j] ^ 0xFF
                            if not ink:
                                continue
                            if tall == 2:
                                ink = _DOUBLE[ink]
                            # The ink, moved down to its place among the column's bytes, which it may straddle.
                            top = y + j * span
                            first = top >> 3
                            ink <<= 8 - (top & 7)
                            for k in range(tall + 1):
                                row = first + k
                                bits = (ink >> (8 * (tall - k))) & 0xFF
                                if bits and 0 <= row < STRIDE:
                                    if white:
                                        buffer[x * STRIDE + row] |= bits
                                    else:
                                        buffer[x * STRIDE + row] &= bits ^ 0xFF
                    x += 1
        return x

    def centred(self, font, centre, y, text, white=False):
        self.text(font, centre - font.width(text) // 2, y, text, white)

    def fit(self, text, width, fonts=None):
        """The largest of the fonts (large, medium, small unless given) that fits the text on one line."""
        fonts = fonts or (self.large, self.medium, self.small)
        for font in fonts:
            if font.width(text) <= width:
                return font
        return fonts[-1]

    def right_at(self, y, height):
        """Where a line of text from y, `height` high, must stop: short of the QR code if it reaches down beside it."""
        return self.corner_x if y + height > self.corner_y else W - MARGIN

    def flow(self, font, y, text, max_lines, bottom=H, draw=True, x=MARGIN):
        """
        Text from the left margin, in lines that wrap at spaces and stop short of the QR code. Returns where the
        next line would go, and the words that didn't fit.
        """
        words = text.split()
        lines = 0
        while words and lines < max_lines and y + font.height <= bottom:
            right = self.right_at(y, font.height)
            line = words.pop(0)
            while words and font.width(line + " " + words[0]) <= right - x:
                line += " " + words.pop(0)
            if draw:
                self.text(font, x, y, line, right=right)
            y += font.pitch
            lines += 1
        return y, words

    def paragraph(self, y, text, bottom=H, fonts=None, x=MARGIN):
        """Text in the largest of the fonts (medium then small unless given) that it all fits in. Returns the next y."""
        fonts = fonts or (self.medium, self.small)
        for font in fonts:
            if not self.flow(font, y, text, 99, bottom, False, x)[1]:
                break
        return self.flow(font, y, text, 99, bottom, True, x)[0]

    def qr(self, code, x, y, scale):
        """A QR code in BBMS's raw format: the size, then rows of bits, most significant bit leftmost."""
        size = code[0]
        row_bytes = (size + 7) // 8
        for row in range(size):
            start = 1 + row * row_bytes
            for column in range(size):
                if code[start + (column >> 3)] & (0x80 >> (column & 7)):
                    self.fill(x + column * scale, y + row * scale, scale, scale)

    def offline(self, centre, bottom):
        """ "offline", white on black, centred on `centre` with its bottom edge at `bottom`. Returns its top."""
        small = self.small
        width = small.width("offline") + 6
        top = bottom - small.height - 4
        self.fill(centre - width // 2, top, width, small.height + 4)
        self.text(small, centre - width // 2 + 3, top + 2, "offline", white=True)
        return top

    def header(self, title, badge):
        """
        The title across the top, with the badge, if any, white on black at the right, and a line beneath.
        Returns where the line is.
        """
        medium, small = self.medium, self.small
        bottom = medium.height + 4  # the line
        # The title in medium, cut short if need be: it is read from a distance. The badge is medium too if the
        # title still fits beside it.
        for badge_font in (medium, small):
            right = W - MARGIN
            if badge:
                right = W - 6 - badge_font.width(badge) - 8
            if medium.width(title) <= right - MARGIN:
                break
        if badge:
            width = badge_font.width(badge) + 8
            self.fill(W - 2 - width, 1, width, bottom - 2)
            self.text(badge_font, W + 2 - width, (bottom - badge_font.height) // 2, badge, white=True)
        self.text(medium, MARGIN, 2, title, right=right)
        self.fill(0, bottom, W, 1)
        return bottom

    # ---- The screens ----------------------------------------------------------------------------

    def render(self, view, qr=None):
        """Draw a view into the buffer (the caller then sends the buffer to the display)."""
        self.clear()
        self.corner_x = W
        self.corner_y = H
        kind = view[0]
        if kind == "message":
            self._message(view[1])
        elif kind == "session":
            self._session(*view[1:])
        elif kind == "current":
            self._live("LIVE CURRENT", *view[1:])
        elif kind == "sounder":
            self._live("SOUNDER", *view[1:])
        else:
            self._idle(kind, view[1:], qr)

    def _message(self, lines):
        """The first line in the largest font that fits, the rest a size down; all centred."""
        fonts = [self.fit(lines[0], W - 2 * MARGIN)]
        for line in lines[1:]:
            fonts.append(self.fit(line, W - 2 * MARGIN, (self.medium, self.small)))
        height = sum(font.pitch for font in fonts) - GAP
        y = (H - height) // 2
        for i, line in enumerate(lines):
            self.centred(fonts[i], W // 2, y, line)
            y += fonts[i].pitch

    def _session(self, badge, member, time, charge, balance, note, offline):
        """
        A session: the member across the top, then the time on the left and the money on the right, the figures
        large: this is read from where the member stands at the machine.
        """
        large, medium, small = self.large, self.medium, self.small
        top = self.header(member, badge)
        middle = 114  # the line between the columns
        self.fill(middle, top + 4, 1, H - top - 6)

        figure = (large, medium, small)
        left = middle - 3
        self.text(small, MARGIN, top + 3, "Time", right=left)
        self.text(self.fit(time, left - MARGIN, figure), MARGIN, top + 18, time, right=left)
        hint_top = H - 2 * small.pitch + GAP - 1
        if offline:
            self.text(small, MARGIN, hint_top - small.pitch, "BBMS offline", right=left)
        for i, line in enumerate(("Tap fob or", "Stop to end")):
            self.text(small, MARGIN, hint_top + i * small.pitch, line, right=left)

        x = middle + 6
        width = W - MARGIN - x
        self.text(small, x, top + 3, "Charge")
        self.text(self.fit(charge, width, figure), x, top + 18, charge)
        y = top + 18 + large.height + 4
        if balance is None:  # an offline session: BBMS works the charge out afterwards
            self.paragraph(y, note or "", H - 1, (small,), x)
        else:
            self.text(small, x, y, "Balance")
            font = self.fit(balance, width, figure)
            y = H - 3 - font.height
            if balance.startswith("-"):  # overdrawn: white on black
                self.fill(x - 3, y - 2, font.width(balance) + 6, font.height + 4)
                self.text(font, x, y, balance, white=True)
            else:
                self.text(font, x, y, balance)

    def _live(self, badge, machine, big, line, hint):
        """
        While an admin sets something up from BBMS: live current, as they choose the threshold (the reading,
        big, against the threshold); or the sounder, as they tune it (the note being tried, and its volume).
        """
        large, medium, small = self.large, self.medium, self.small
        top = self.header(machine, badge)
        width = W - 2 * MARGIN
        self.centred(self.fit(big, width), W // 2, top + 4, big)
        font = self.fit(hint, width, (medium, small))
        bottom = H - 2 - font.height
        self.centred(font, W // 2, bottom, hint)
        font = self.fit(line, width, (medium, small))
        self.centred(font, W // 2, (top + 4 + large.height + bottom - font.height) // 2, line)

    def _idle(self, kind, details, qr):
        """
        The machine's name across the top, as large as it fits, and what to do below it. The QR code, if there is
        one, sits in the bottom-right corner with "offline" above it, and the text below the name stops short of it.
        """
        large, medium, small = self.large, self.medium, self.small
        offline = details[-1]
        if qr:
            scale = 3 if qr[0] * 3 <= 63 else 2
            size = qr[0] * scale
            x = W - MARGIN - size
            y = H - MARGIN - size
            self.qr(qr, x, y, scale)
            if offline:
                y = self.offline(x + size // 2, y - 3)
            self.corner_x = x - 2 * MARGIN
            self.corner_y = y - MARGIN
        elif offline:
            width = small.width("offline") + 6
            self.corner_x = W - 2 * MARGIN - width
            self.corner_y = self.offline(W - 2 - width // 2, H - 1) - MARGIN

        if kind == "notice":  # (title, detail, QR version, offline)
            y = self.flow(self.fit(details[0], W - 2 * MARGIN, (large, medium)), 2, details[0], 2)[0]
            self.paragraph(y + 2, details[1])
            return

        # Every other idle screen starts with the machine's name: large on one line if it fits, then medium on
        # one, then large on two, then medium on two. A line beneath it stops short of the QR code.
        name = details[0]
        for font, lines in ((large, 1), (medium, 1), (large, 2), (medium, 2)):
            if not self.flow(font, 2, name, lines, draw=False)[1]:
                break
        y = self.flow(font, 2, name, lines)[0] - 1
        self.fill(0, y, self.right_at(y, 1) if y >= self.corner_y else W, 1)
        y += 4

        if kind == "ready":  # (name, rate, minimum, QR version, offline)
            lines = [line for line in details[1:3] if line]
            hint = "Tap fob to start"
            font = medium if y + (len(lines) + 1) * medium.pitch - GAP <= H - 2 else small
            for line in lines:
                right = self.right_at(y, font.height)
                self.text(self.fit(line, right - MARGIN, (font, small)), MARGIN, y, line, right=right)
                y += font.pitch
            y = max(y, H - 2 - font.height)
            right = self.right_at(y, font.height)
            self.text(self.fit(hint, right - MARGIN, (font, small)), MARGIN, y, hint, right=right)
        elif kind == "broken":  # (name, note, QR version, offline)
            right = self.right_at(y, medium.height + 4)
            self.fill(MARGIN, y, right - MARGIN, medium.height + 4)
            self.centred(medium, (MARGIN + right) // 2, y + 2, "OUT OF ORDER", white=True)
            self.paragraph(y + medium.height + 4 + GAP, details[1])
        elif kind == "orphan":  # (name, member, QR version, offline)
            self.text(small, MARGIN, y, "Session open:", right=self.right_at(y, small.height))
            y += small.pitch
            right = self.right_at(y, medium.height)
            self.text(self.fit(details[1], right - MARGIN, (medium, small)), MARGIN, y, details[1], right=right)
            self.paragraph(y + medium.pitch, "Tap to resume, or press Stop", H - 2)
