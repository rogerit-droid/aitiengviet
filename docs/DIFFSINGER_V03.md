# Phòng Thu DiffSinger v0.3 — integration contract

## Non-negotiable model requirements

A real singing result requires a Vietnamese-trained acoustic checkpoint, its exact
phoneme dictionary and configuration, a compatible vocoder, and a matching
inference runtime. The application must not substitute browser oscillators, TTS,
or generated tones and label them as AI singing.

The repository does not currently contain those weights. A model manifest is
only configuration; it is not evidence that a checkpoint exists, is licensed,
or supports Vietnamese. Do not mark model readiness true until all referenced
files, runtime dependencies, and a real inference smoke test pass.

## ViCa research asset integration

The upstream ViCa repository is pinned for reproducibility at
`apleGitHub/ViCa`, revision
`1a7ee26d3e6cfbc639401fac43e7d25e34a50639`. Its `dsdict-vi.yaml` is vendored
verbatim under `data/phonemizers/vica/`, with attribution and usage notes in
`NOTICE.md`. The upstream README states CC BY 4.0 and additional conditions:
research and SVS training are permitted; raw recordings may not be redistributed;
a single-voice SVS model trained on this voice may not be released; SVC use and
training are prohibited. Multi-speaker training requires permission from the
other vocalists. This project is currently internal/research-only and must
continue to observe those conditions.

**The public ViCa Git repository inspected contains the dictionary and docs,
not the 477 WAV files described by its README.** No audio is copied into this
repository. Obtain recordings directly from the rights holder under the stated
terms before training.

### Important validation finding — runtime is blocked

The vendored dictionary contains 4,843 entries and 48 declared phoneme symbols.
All referenced phoneme symbols are declared, but the normalized grapheme
`ao` occurs twice with conflicting phoneme sequences:

- `[Q, vi/a, vi/W]`
- `[Q, vi/ao]`

The two entries cannot safely be collapsed into one lookup key. The adapter
`vica_phonemizer.py` therefore audits the YAML and refuses to load it while
this conflict remains. It does not choose a pronunciation or guess from
context. The upstream owner must clarify/correct the source dictionary, after
which the pinned source revision, dictionary hash, tests, and PR must be
updated together.

This is a deliberate safety gate, not a successful phonemizer integration.
The existing tab-separated loader in `phoneme_dictionary.py` is a separate
format and must not be used to parse this YAML file.

## Phoneme dictionary rules

- Normalize lookup keys to Unicode NFC and case-fold consistently.
- Reject conflicting duplicate graphemes, undeclared phoneme tokens,
  malformed entries, and unknown syllables.
- Do not infer syllable segmentation or tone behavior from spelling alone.
- The exact dictionary and phoneme inventory must match the selected checkpoint.

## Inference pipeline

1. Preserve the existing composer note list (lyric, MIDI pitch, start, duration).
2. Normalize lyrics to Unicode NFC and resolve each syllable through the
   checkpoint dictionary.
3. Convert aligned phoneme durations and MIDI/F0 curves into the DS schema
   supported by the selected OpenVPI DiffSinger version.
4. Run its acoustic model to produce a mel-spectrogram.
5. Run the matching vocoder to produce a mono WAV.
6. Mix vocal WAV with the existing accompaniment using sample-rate-aware
   alignment, headroom, and clipping protection; export WAV and MP3.
7. Keep inference in a separate worker/service. The web frontend must not
   download model weights or require a customer's local GPU.

## Runtime / hosting boundary

The current server.py is a loopback development server bound to 127.0.0.1.
It is not a production inference service and must not be deployed as-is to a
serverless frontend host. Production requires a separately hosted worker with
authenticated job submission, bounded input sizes, job timeouts, per-user
isolation, temporary-file cleanup, and a private model store.

## Model acceptance checklist

- [ ] Checkpoint source, author, license, and permitted use verified.
- [ ] ViCa dictionary conflict is resolved by its owner and the corrected
      dictionary is pinned and passes strict validation.
- [ ] Vietnamese language and tone coverage documented by model owner.
- [ ] Acoustic config, checkpoint, dictionary, speaker IDs, and vocoder versions match.
- [ ] Every supported Vietnamese syllable maps to a valid phoneme sequence.
- [ ] Inference smoke test produces non-silent, valid WAV.
- [ ] Native-speaker review covers all six tones, consonant onsets, codas,
      diphthongs, and connected lyric phrases.
- [ ] Voice and accompaniment mix is time-aligned and unclipped.
- [ ] Preview deployment calls the remote worker; no local GPU is required.

## Other research lead

ViSVS (anhuynh219/vietnamese_SVS) describes a Vietnamese DiffSinger research
system and a 3.68-hour, four-singer dataset. Its repository currently states
that implementation and dataset are restricted while the paper is under review.
It is therefore a research lead, not an available checkpoint or a dependency.
Do not download, redistribute, or claim to integrate its data or weights unless
the authors publish them with an explicit license or grant permission.
