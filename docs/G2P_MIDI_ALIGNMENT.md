# Vietnamese G2P and MIDI alignment — research front end

## Scope and status

This branch adds a deterministic Vietnamese syllable parser and a first-pass
phoneme-segment timing proposal. It is intended for data inspection and test
fixtures. It is **not** a trained phonemizer, a DiffSinger checkpoint dictionary,
or a validated singing duration model.

The composer offers three selectable pronunciation profiles:
- `north`: Hà Nội reference profile
- `central_hue`: Huế reference profile (not a claim to cover every Central dialect)
- `south`: Sài Gòn reference profile

The IPA field is broad and approximate. Regional pronunciation varies by speaker,
age, and locality. A Vietnamese linguist/native-speaker review is required before
these IPA strings or tone contours are used as training labels.

## G2P representation

For each written syllable, the parser:
1. Normalizes Unicode to NFC and removes outer punctuation.
2. Separates one of six lexical tone marks from vowel quality marks.
3. Finds the longest recognized onset and coda spelling.
4. Preserves the complete vowel nucleus spelling, including diphthongs/triphthongs.
5. Emits symbolic orthographic units `O:<onset>`, `V:<nucleus>`, `C:<coda>`.
6. Emits a dialect-tagged approximate IPA string and a tone-contour hint.

The special spellings `gi` and `qu` are retained as explicit onset units;
they are not silently rewritten as ordinary `g+i` or `q+u`. The current profile
uses approximate onset targets for `gi`, `d`, and `r`; they require native review.

All six tones remain distinct in the data model. The Southern profile's tone
contour hint reflects a common hỏi/ngã merger tendency, but the lexical labels
are not merged. The contour hints are metadata only: they do not modify MIDI
pitch or synthesize an F0 curve.

## MIDI alignment

`midi_alignment.align_notes` accepts one Vietnamese syllable per monophonic MIDI
note with `lyric`, `midi`, `start`, and `duration`. It returns an ordered
timeline of onset, nucleus, and coda segments. Initial timing weights are 18%,
68%, and 14% respectively, normalized over the segments present. Tone is attached
to the nucleus segment.

This is a transparent heuristic for testability, not learned phoneme duration.
It rejects multi-syllable text on one note, unknown/ambiguous syllables, invalid
MIDI values, and overlapping notes. Melisma grouping and consonant/vowel duration
prediction remain future work and must be designed against the selected model's
actual inference schema.

## API and UI

- The composer exposes the dialect selector and persists it with saved songs.
- `POST /api/phonemes` accepts `dialect` and `notes`, returning syllable analysis
  and absolute phoneme segment timings.
- `POST /api/sing` forwards the selected dialect to the configured runner, but
  remains unavailable until a real licensed Vietnamese SVS model is installed.
- ViZipVoice TTS code and weights are not changed by this branch.

## Test

From the project source directory, run:

```powershell
$PY = "D:\DiffSinger-CPU\.venv\Scripts\python.exe"
& $PY -m unittest discover -s tests -v
```

The tests cover all six tone labels, NFC/NFD equivalence, `gi` dialect profiles,
`qu`, diphthong/coda preservation, MIDI segment ordering and duration sums,
and invalid/overlapping input rejection.

To preview the updated UI/API without stopping an existing ViZipVoice service on
port 8765, start a second development server on port 8766:

```powershell
$env:PHONGTHU_PORT = "8766"
& $PY server.py
```

Then open `http://127.0.0.1:8766`. This starts a separate web process; it does not
replace or modify the ViZipVoice checkpoint. Avoid invoking TTS on the second
process during this G2P-only validation.

## Known blockers

- The vendored ViCa YAML still has the unresolved conflicting `ao` entry. Do not
  pick one mapping without clarification from its owner.
- These symbolic tokens are not guaranteed to match ViCa or any future acoustic
  checkpoint's phoneme inventory.
- The dialect IPA and tone hints need native-speaker validation and a more
  complete pronunciation lexicon.
- No Vietnamese acoustic checkpoint or matching SVS vocoder is bundled here.
