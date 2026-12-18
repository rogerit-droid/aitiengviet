# ViCa dictionary attribution and usage notes

This directory contains an unmodified copy of `dsdict-vi.yaml` from:

- Project: ViCa — a Vietnamese corpus for DiffSinger
- Author / voice provider: aple
- Source: https://github.com/apleGitHub/ViCa
- Upstream revision inspected: `1a7ee26d3e6cfbc639401fac43e7d25e34a50639`
- File SHA (Git blob): `7d5224f32c901ebfdbc6f0db7f3a06830dac962b`
- License stated in the upstream README: Creative Commons Attribution 4.0 International (CC BY 4.0).

The upstream README additionally states that the dataset may be used for research and SVS training, including multi-speaker SVS training subject to consent from the other vocalists; raw dataset files may not be redistributed; a single-voice SVS model trained on this voice may not be released; and SVC use/training is prohibited. These project-specific terms must be followed alongside the stated license.

**Important availability distinction:** the public Git repository inspected contains the dictionary and documentation, not the 477 WAV recordings described in its README. This repository therefore vendors only the dictionary, not the audio dataset. Obtain any audio directly from its rights holder under the stated terms before training. Do not scrape, mirror, or redistribute the recordings.

The dictionary is retained verbatim for reproducibility and attribution. It is not marked production-ready: the v0.3 validator detects a conflicting duplicate grapheme `ao` with two different phoneme sequences. The runtime loader deliberately refuses to load it until the upstream owner clarifies the intended pronunciation. Do not silently choose one mapping.
