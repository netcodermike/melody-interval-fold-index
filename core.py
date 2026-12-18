"""Normalize note spellings and count directional intervals."""
from collections import Counter
import re

NATURAL = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SPELLING = re.compile(r"([A-Ga-g])([#b]?)(-1|[0-9])")


def pitch(note):
    match = SPELLING.fullmatch(note) if isinstance(note, str) else None
    if not match:
        raise ValueError("use a note letter, optional # or b, and octave -1 through 9")
    letter, accidental, octave = match.groups()
    value = 12 * (int(octave) + 1) + NATURAL[letter.upper()] + {"": 0, "#": 1, "b": -1}[accidental]
    if not 0 <= value <= 127:
        raise ValueError(f"{note} is outside the MIDI pitch range")
    return value


def analyze(data):
    notes = data.get("notes")
    if not isinstance(notes, list) or len(notes) < 2:
        raise ValueError("notes must be an array with at least two entries")
    values = [pitch(note) for note in notes]
    steps = [right - left for left, right in zip(values, values[1:])]
    groups = Counter()
    details = []
    for before, after, step in zip(notes, notes[1:], steps):
        direction = "up" if step > 0 else "down" if step < 0 else "unison"
        folded = abs(step) % 12
        groups[(direction, folded)] += 1
        details.append(dict(start=before, end=after, semitones=step, direction=direction, folded=folded))
    return {
        "notes": len(notes),
        "largest_leap": max(map(abs, steps)),
        "span": max(values) - min(values),
        "steps": details,
        "groups": [
            dict(direction=direction, folded=folded, count=count)
            for (direction, folded), count in sorted(groups.items())
        ],
    }


def render(report):
    lines = [
        f'{report["notes"]} notes | pitch span {report["span"]} semitones',
        "",
        "Step              Semitones    Folded",
    ]
    lines.extend(
        f'{step["start"]:>4} -> {step["end"]:<4}    {step["semitones"]:+5d}         {step["folded"]}'
        for step in report["steps"][:7]
    )
    lines += ["", "Directional fold groups"]
    lines.extend(
        f'{group["direction"]:<7} {group["folded"]:>2} semitones  x {group["count"]}'
        for group in report["groups"][:5]
    )
    if len(report["steps"]) > 7 or len(report["groups"]) > 5:
        lines.append("Use --json to see the full index.")
    lines.append(f'Largest leap: {report["largest_leap"]}')
    return "\n".join(lines)
