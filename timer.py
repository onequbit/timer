#!/usr/bin/env python3
"""Segmented (seven-segment style) digital clock in a small desktop window.
"""
import time
import tkinter as tk
from datetime import datetime

# from icecream import ic

# ---- Appearance -----------------------------------------------------------
BG_COLOR = "#0b0f14"
ON_COLOR = "#ff3b30"      # lit segment colour
OFF_COLOR = "#2a1214"     # unlit "ghost" segment colour
TEXT_COLOR = "#8a94a3"

DIGIT_W, DIGIT_H, THICK, GAP = 50, 128, 10, 2
DIGIT_SPACING = 15   # between the two digits of a pair
COLON_SPACING = 36   # between pairs (holds the colon)
MARGIN_X, MARGIN_Y = 28, 30

# Which segments are lit for each digit
#   aaa
#  f   b
#   ggg
#  e   c
#   ddd
PATTERNS = {
    "0": "abcdef", "1": "bc",     "2": "abdeg",  "3": "abcdg",
    "4": "bcfg",   "5": "acdfg",  "6": "acdefg", "7": "abc",
    "8": "abcdefg", "9": "abcdfg", " ": "",
}


def hex_horizontal(x, y, length, t):
    """Hexagon for a horizontal segment starting at (x, y), centred on y."""
    h = t / 2
    return [x, y, x + h, y - h, x + length - h, y - h,
            x + length, y, x + length - h, y + h, x + h, y + h]


def hex_vertical(x, y, length, t):
    """Hexagon for a vertical segment starting at (x, y), centred on x."""
    h = t / 2
    return [x, y, x + h, y + h, x + h, y + length - h,
            x, y + length, x - h, y + length - h, x - h, y + h]


class Digit:
    """One seven-segment digit drawn on a canvas."""

    def __init__(self, canvas, x0, y0):
        t, g, w, h = THICK, GAP, DIGIT_W, DIGIT_H
        x1, ym, y1 = x0 + w, y0 + h / 2, y0 + h
        hl = w - t - 2 * g        # horizontal segment length
        vl = h / 2 - t - 2 * g    # vertical segment length
        hx = x0 + t / 2 + g
        vy_top = y0 + t / 2 + g
        vy_bot = ym + t / 2 + g

        shapes = {
            "a": hex_horizontal(hx, y0, hl, t),
            "g": hex_horizontal(hx, ym, hl, t),
            "d": hex_horizontal(hx, y1, hl, t),
            "f": hex_vertical(x0, vy_top, vl, t),
            "b": hex_vertical(x1, vy_top, vl, t),
            "e": hex_vertical(x0, vy_bot, vl, t),
            "c": hex_vertical(x1, vy_bot, vl, t),
        }
        self.canvas = canvas
        self.items = {
            name: canvas.create_polygon(pts, fill=OFF_COLOR, outline="")
            for name, pts in shapes.items()
        }
        self.current = None

    def set(self, char):
        if char == self.current:
            return
        self.current = char
        lit = PATTERNS.get(char, "")
        for name, item in self.items.items():
            self.canvas.itemconfig(item, fill=ON_COLOR if name in lit else OFF_COLOR)


class ClockApp:
    def __init__(self, root):
        self.root = root
        self.running = False
        self.elapsed = 0

        root.title("Clock")
        root.configure(bg=BG_COLOR)
        root.resizable(False, False)

        pair_w = 2 * DIGIT_W + DIGIT_SPACING
        width = 2 * MARGIN_X + 3 * pair_w + 2 * COLON_SPACING
        height = MARGIN_Y + DIGIT_H + 60
        self.canvas = tk.Canvas(root, width=width, height=height,
                                bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack()

        # Build six digits and two colons
        self.digits = []
        self.colons = []
        x = MARGIN_X
        y = MARGIN_Y
        for pair in range(3):
            for i in range(2):
                self.digits.append(Digit(self.canvas, x, y))
                x += DIGIT_W + (DIGIT_SPACING if i == 0 else 0)
            if pair < 2:
                cx = x + COLON_SPACING / 2
                dots = []
                for cy in (y + DIGIT_H * 0.32, y + DIGIT_H * 0.68):
                    r = 5
                    dots.append(self.canvas.create_oval(
                        cx - r, cy - r, cx + r, cy + r, fill=ON_COLOR, outline=""))
                self.colons.append(dots)
                x += COLON_SPACING

        self.time_text = self.canvas.create_text(
            width / 2, y + DIGIT_H + 32, fill=TEXT_COLOR,
            font=("Helvetica", 12))

        root.bind("<Button-1>", self.toggle_running)
        root.bind("<space>", self.toggle_running)
        root.bind("<Escape>", lambda e: root.destroy())
        self.set_display(0,0,0)
        self.tick()


    def toggle_running(self, _event=None):
        self.running = not self.running
        if self.running:
            self.start_time = time.time()
            self.tick()

    def set_display(self, hour:int=0, minute:int=0, seconds:int=0):
        hour = 0
        suffix = ""

        hh = f"{hour:02d}"
        text = hh + f"{minute:02d}{seconds:02d}"

        for digit, ch in zip(self.digits, text):
            digit.set(ch)

        # Blink colons once per second
        colon_color = ON_COLOR #  if now.second % 2 == 0 else OFF_COLOR
        for dots in self.colons:
            for dot in dots:
                self.canvas.itemconfig(dot, fill=colon_color)

        self.canvas.itemconfig(self.time_text, text=text)

    def update_display(self):
        # ic(self.elapsed)
        mins = self.elapsed // 60
        seconds = int(self.elapsed % 60)
        hours = int(mins // 60)
        mins = int(mins % 60)
        now = datetime.now()
        hour = now.hour
        suffix = ""
        # ic(hours, mins, seconds)
        self.set_display(hours, mins, seconds)


    def tick(self):
        if self.running:
            current = time.time()
            # ic(current)
            # ic(self.start_time)
            self.elapsed = time.time() - self.start_time
            # ic(self.elapsed)

        self.update_display()
        # Re-sync to the next whole second
        delay = 1000 - datetime.now().microsecond // 1000
        self.root.after(max(delay, 50), self.tick)


def main():
    root = tk.Tk()
    ClockApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
