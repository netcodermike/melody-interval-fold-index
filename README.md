# Melody Interval Fold Index

Summarize ascending and descending intervals in synthetic note sequences and group octave-equivalent steps.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

`notes` holds two or more scientific pitch names. Use uppercase note letters A–G, an optional `#` or `b`, and an octave in the MIDI note range from C−1 through G9. Write the negative octave using the ASCII hyphen, as in `C-1`.

Each step reports the signed semitone distance and a folded value from 0 to 11. For example, a 16-semitone rise and a 4-semitone rise have the same folded value. Unisons have their own direction group, so an exact octave rise or fall is distinguishable from a unison. The report also gives the total semitone span and counts steps by direction and folded distance.

## Report field `largest_leap`

Find the largest absolute interval in semitones before octave folding. JSON input supports UTF-8 with or without a byte order mark.
