# Vietnamese SVS checkpoint and dataset research (v0.3)

Research checked: 2026-12-19. This is a source/compatibility assessment, not legal advice. Re-check upstream license files and dataset provenance before use or redistribution.

## Decision

**No publicly verifiable, ready-to-run Vietnamese singing checkpoint was identified.** Do not integrate a Chinese/English model and label its output Vietnamese. Keep model readiness unavailable until a compatible checkpoint, exact dictionary, vocoder, license and real inference test are verified.

## Candidate assessment

| Candidate | What is available | Vietnamese SVS? | License / deployment concern | Decision |
|---|---|---|---|---|
| ViCa (apleGitHub/ViCa) | DiffSinger YAML dictionary, documentation describing 477 WAV files / 28m07s | Vietnamese phoneme coverage reference; not a checkpoint | README states CC BY 4.0 and permits research/SVS training with conditions. Raw WAVs may not be redistributed; a single-voice SVS model trained on this voice may not be released; SVC is prohibited. Public Git tree inspected contains no WAV recordings. | Vendored dictionary only with attribution. Runtime loader is blocked by a conflicting duplicate `ao` grapheme; ask author to clarify. Audio must be obtained from rights holder. |
| ViSVS (anhuynh219/vietnamese_SVS) | Vietnamese DiffSinger research paper/demo; claims 3.68 h, four native singers, phoneme-aligned lyrics | Designed for Vietnamese | Repository says source and dataset are restricted during double-blind review; no downloadable implementation/checkpoint/license currently | Best research lead; contact authors or wait for public release |
| VietSing corpus | Vietnamese singing corpus with phonetic annotations and score alignment | Dataset for Vietnamese SVS | IEEE abstract says dataset is not publicly available due to licensing restrictions; access requires author approval and licensing agreement | Ask authors for research access; not a checkpoint |
| VocalRender (pymaster/VocalRender) | Real score-conditioned SVS checkpoints, approx. 9.5 GB each; lyrics + MIDI + note values + BPM; prompt audio required | No; model card says primarily Mandarin Chinese | Current model card lists CC BY-NC-SA 4.0; non-commercial share-alike restriction | Do not use as Vietnamese singing model |
| SoulX-Singer | SVS and SVC checkpoints; Apache-2.0 model card; Mandarin, English, Cantonese support | No documented Vietnamese support | No Vietnamese tokenizer/phoneme support claimed | Not suitable without a separately trained Vietnamese adaptation |
| OpenVPI DiffSinger community vocoders | Generic NSF-HiFiGAN / PC-NSF-HiFiGAN vocoder weights | Vocoder is not a Vietnamese singing acoustic model | Weights carry CC BY-NC-SA 4.0 conditions; exact acoustic/vocoder compatibility must be verified | Potential vocoder only after matching model config and legal review |

## Primary references

- ViCa: https://github.com/apleGitHub/ViCa
- ViSVS: https://github.com/anhuynh219/vietnamese_SVS
- VietSing paper: https://doi.org/10.1109/APSIPAASC63619.2025.10849014
- VocalRender model card: https://huggingface.co/pymaster/VocalRender
- SoulX-Singer model card: https://huggingface.co/Soul-AILab/SoulX-Singer
- DiffSinger community vocoders: https://openvpi.github.io/vocoders/

## Recommended path

1. Ask the ViCa author to clarify the duplicate `ao` entry and provide access to the WAV corpus under the README terms.
2. Ask ViSVS and VietSing authors for research checkpoint/dataset access.
3. In parallel, prepare an original Vietnamese SVS training route using recordings commissioned from consenting singers, written recording/model-training/release permissions, phoneme + note alignment, and a documented license.
4. Reuse the DiffSinger architecture and a compatible vocoder only after validating their licenses, exact mel/sample-rate/hop-size/phoneme inventory, and compatibility.
5. Only then implement tone-aware phoneme mapping, DS score conversion, remote inference, and mixdown. A TTS checkpoint (Piper, ZipVoice, CapSpeech) is not an SVS checkpoint and must not be used as a substitute singing model.

## Product rule

The UI must report “Vietnamese singing model not configured” until an approved model passes a real inference smoke test and native-speaker review. Never synthesize spoken TTS and present it as singing.
