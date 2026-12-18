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

## Phoneme dictionary

phoneme_dictionary.py reads the tab-separated syllable-to-phoneme format used
by DiffSinger. Keys are Unicode NFC and case-normalized. Unknown syllables and
duplicate entries fail closed. No rule-based spelling segmentation is promoted
to a phoneme sequence. The exact dictionary must ship with or be explicitly
approved for the selected checkpoint.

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

- [ ] Checkpoint source, author, license, and permitted commercial use verified.
- [ ] Vietnamese language and tone coverage documented by model owner.
- [ ] Acoustic config, checkpoint, dictionary, speaker IDs, and vocoder versions match.
- [ ] Every supported Vietnamese syllable maps to a valid phoneme sequence.
- [ ] Inference smoke test produces non-silent, valid WAV.
- [ ] Native-speaker review covers all six tones, consonant onsets, codas,
      diphthongs, and connected lyric phrases.
- [ ] Voice and accompaniment mix is time-aligned and unclipped.
- [ ] Preview deployment calls the remote worker; no local GPU is required.

## Known model research lead

ViSVS (anhuynh219/vietnamese_SVS) describes a Vietnamese DiffSinger research
system and a 3.68-hour, four-singer dataset. Its repository currently states
that implementation and dataset are restricted while the paper is under review.
It is therefore a research lead, not an available checkpoint or a dependency.
Do not download, redistribute, or claim to integrate its data or weights unless
the authors publish them with an explicit license or grant permission.
