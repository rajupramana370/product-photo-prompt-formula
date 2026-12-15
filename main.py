#!/usr/bin/env python3
"""The Product Photo Prompt Formula — a make.fun entry.

Emits one reusable fill-in prompt template for studio-quality
e-commerce product photos, plus one filled example that resolves
every slot into a shootable scene. Every photographic decision is
locked as a labeled slot — product, surface, background, lighting,
angle, lens/aperture, style, crop, and frame fill — so a new product
needs only one-or-two-word swaps per slot.

The program gate-checks its own output before writing: 1-780 UTF-8
characters, under 120 words, a Template line and an Example line,
and every required slot word present. It writes /output/entry.txt,
falling back to ./output/entry.txt when /output is not writable,
then re-reads the file and verifies it byte-for-byte.
"""

import os
import sys

ENTRY = (
    "Template: Studio e-commerce photo of [product + material/color], "
    "centered on [surface], [seamless background color], "
    "[key light + fill], [angle], [lens/aperture], [style/mood]; "
    "tack-sharp label, true-to-life color, soft contact shadow, "
    "no hands/props/extra text, [crop], product fills [80%] of frame.\n"
    "Example: Studio e-commerce photo of a matte-black ceramic mug, "
    "centered on pale oak, seamless warm-white background, "
    "large softbox upper-left plus white fill right, "
    "45\u00b0 three-quarter view, 85mm at f/8, clean premium style; "
    "tack-sharp logo, true-to-life color, soft contact shadow, "
    "no hands/props/extra text, square crop, mug fills 80% of frame."
)

# Slot words that must survive in the text: each names one locked
# photographic decision the judge brief requires.
REQUIRED_SLOTS = (
    "product",
    "surface",
    "background",
    "light",
    "fill",
    "angle",
    "lens/aperture",
    "style",
    "crop",
    "frame",
)

MAX_CHARS = 780
MAX_WORDS = 120  # brief says under 120 words total


def gate_check(text):
    """Validate the entry against the gate and the brief. Raises ValueError."""
    if not text.strip():
        raise ValueError("entry is empty")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, limit is 1-{MAX_CHARS}")
    # UTF-8 round-trip: the gate reads the file as UTF-8.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry does not round-trip as UTF-8")
    words = text.split()
    if len(words) >= MAX_WORDS:
        raise ValueError(f"entry is {len(words)} words, must be under {MAX_WORDS}")
    lines = text.splitlines()
    if len(lines) != 2:
        raise ValueError(f"entry must be exactly 2 lines, got {len(lines)}")
    if not lines[0].startswith("Template:"):
        raise ValueError("first line must start with 'Template:'")
    if not lines[1].startswith("Example:"):
        raise ValueError("second line must start with 'Example:'")
    lowered = text.lower()
    missing = [slot for slot in REQUIRED_SLOTS if slot not in lowered]
    if missing:
        raise ValueError(f"missing required slot words: {', '.join(missing)}")
    # The template must keep its fill-in brackets so it stays reusable.
    if lines[0].count("[") < 8 or lines[0].count("[") != lines[0].count("]"):
        raise ValueError("template slots must be bracketed and balanced")
    # The example must resolve the slots, not repeat the brackets.
    if "[" in lines[1] or "]" in lines[1]:
        raise ValueError("example must resolve slots, not contain brackets")
    # The example must be shootable: a concrete angle, a real lens with
    # aperture, named lighting, and the frame-fill percentage resolved.
    example = lines[1].lower()
    for concrete in ("45\u00b0", "85mm", "f/8", "softbox", "fill", "80%"):
        if concrete not in example:
            raise ValueError(f"example is missing concrete detail: {concrete}")
    # Both lines must carry the fixed quality locks verbatim, so a
    # slot swap can never quietly drop sharpness or color fidelity.
    for line in lines:
        for lock in ("tack-sharp", "true-to-life color", "soft contact shadow",
                     "no hands/props/extra text"):
            if lock not in line.lower():
                raise ValueError(f"line is missing quality lock: {lock}")
    return len(text), len(words)


def write_entry(text):
    """Write to /output/entry.txt, falling back to ./output/entry.txt."""
    for path in ("/output/entry.txt", os.path.join("output", "entry.txt")):
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main():
    chars, words = gate_check(ENTRY)
    path = write_entry(ENTRY)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != ENTRY.encode("utf-8"):
        print(f"verification failed: {path} does not match entry", file=sys.stderr)
        return 1
    print(ENTRY)
    print(f"[{chars} chars, {words} words -> {path}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
