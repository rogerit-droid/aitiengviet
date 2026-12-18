# Vietnamese SVS checkpoint research (v0.3)

Research checked: 2026-12-19. This is a source/compatibility assessment, not legal advice. Re-check upstream license files and dataset provenance before redistribution or commercial deployment.

## Decision

**No publicly verifiable, production-ready Vietnamese singing-voice checkpoint was identified in this search.** Do not integrate a Chinese/English model and label its output Vietnamese. Keep the model adapter generic and the model status unavailable until a compatible licensed checkpoint is approved and tested.

## Candidate assessment

| Candidate | What is available | Vietnamese SVS? | License / deployment concern | Decision |
|---|---|---|---|---|
| ViSVS (anhuynh219/vietnamese_SVS) | Vietnamese DiffSinger research paper/demo; claims 3.68 h, four native singers, phoneme-aligned lyrics | Designed for Vietnamese | Repository says source and dataset are restricted during double-blind review; no downloadable implementation/checkpoint/license currently | Best research lead; contact authors or wait for public release |
| VietSing corpus | Vietnamese singing corpus with phonetic annotations and score alignment | Dataset for Vietnamese SVS | IEEE abstract says dataset is not publicly available due to licensing restrictions; access requires author approval and licensing agreement | Ask authors for research/commercial access; not a checkpoint |
| VocalRender (pymaster/VocalRender) | Real score-conditioned SVS checkpoints, approx. 9.5 GB each; lyrics + MIDI + note values + BPM; prompt audio required | No; model card says primarily Mandarin Chinese | Current model card lists CC BY-NC-SA 4.0; non-commercial share-alike restriction. Do not assume commercial SaaS use is permitted. | Do not use for Vietnamese or commercial product |
| SoulX-Singer | SVS and SVC checkpoints; Apache-2.0 model card; Mandarin, English, Cantonese support | No documented Vietnamese support | No Vietnamese tokenizer/phoneme support claimed; model language list excludes Vietnamese | Not suitable without a separately trained Vietnamese adaptation |
| OpenVPI DiffSinger community vocoders | Generic NSF-HiFiGAN / PC-NSF-HiFiGAN vocoder weights | Vocoder is not a Vietnamese singing acoustic model | Weights CC BY-NC-SA 4.0; commercial product distribution requires notice/link/attribution. Page says commercial generated works are not constrained by vocoder license. | Potential compatible vocoder only after matching acoustic model config and legal review; does not solve Vietnamese voice |

## Primary references

- ViSVS: https://github.com/anhuynh219/vietnamese_SVS
- VietSing paper: https://doi.org/10.1109/APSIPAASC63619.2025.10849014
- VocalRender model card: https://huggingface.co/pymaster/VocalRender
- SoulX-Singer model card: https://huggingface.co/Soul-AILab/SoulX-Singer
- DiffSinger community vocoders: https://openvpi.github.io/vocoders/

## Recommended path

1. Contact the ViSVS authors and VietSing authors to ask for a checkpoint/dataset license covering hosted inference and commercial user-generated songs, if commercial SaaS is intended.
2. In parallel, prepare an original Vietnamese SVS training route using recordings commissioned from consenting singers, written recording/model-training/release permissions, phoneme + note alignment, and a documented license. Do not scrape commercial songs or clone named singers without authorization.
3. Reuse the DiffSinger architecture and a compatible vocoder only after validating their licenses, exact mel/sample-rate/hop-size/phoneme inventory, and compatibility.
4. Only then implement Vietnamese G2P, tone-aware phoneme mapping, DS score conversion, remote inference, and mixdown. A TTS checkpoint (Piper, ZipVoice, CapSpeech) is not an SVS checkpoint and must not be used as a substitute singing model.

## Product rule

The UI must report “Vietnamese singing model not configured” until an approved model passes a real inference smoke test and native-speaker review. Never synthesize spoken TTS and present it as singing.