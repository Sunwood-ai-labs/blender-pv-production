# Blender PV Production

[![QA](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml/badge.svg)](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml)

[日本語](README.ja.md) · [Documentation](https://sunwood-ai-labs.github.io/blender-pv-production/) · [Vanguard case study](docs/case.md) · [Codex meta skill](skills/blender-pv-production/SKILL.md)

Produce a 20-second product film from a known source brief, keep the production settings auditable, and improve the result through independent visual review. The Vanguard example stages a floating CAD model with a moving turbine, a wire-to-clay-to-beauty sequence, and a generated soundtrack.

| Start here | What you get |
| --- | --- |
| [Install the Codex skill](skills/blender-pv-production/SKILL.md) | Source instructions, shot planning, QA, and Dream Loop review in one workflow |
| [Render a preview](https://sunwood-ai-labs.github.io/blender-pv-production/guide.html) | The original STL with hash verification and a runnable Blender example |
| [See the Vanguard case](docs/case.md) | Six shots, independent review scores, and the remaining gaps |
| [Check the evidence](QA.md) | Fresh CAD previews and a byte-identical MP4 rebuilt from archived frames |

## 🧭 What the meta skill does

It maps source instructions and approved changes to the six shots and QA evidence. When Dream Loop is requested, it requires a baseline review, a revised render or edit, and a second review. The included Python tools implement the Vanguard case. The skill can guide other films with their own assets and requirements.

## 🎬 Walk through a render

Use Blender 4.5.17 with an NVIDIA CUDA GPU, FFmpeg with libass and libx264 on `PATH`, Python 3.11 or newer, and uv. The fetch command verifies the original Vanguard r00 STL by SHA-256. Change `4090` to a substring of your CUDA device name. Georgia is used for the original title where the font is installed.

```sh
uv sync --locked
uv run --locked python pipeline/preview.py --gpu 4090
```

Inspect `build/run/preview` and fix framing or exposure problems before rendering the full sequence. [Continue to full render, editing, and verification](https://sunwood-ai-labs.github.io/blender-pv-production/guide.html#assemble-and-verify).

## 🧰 Install the skill

Copy `skills/blender-pv-production` into your Codex skills directory. The skill includes an inventory template, the nine-repository preset, and the release checker. See the [QA checklist](skills/blender-pv-production/references/qa-checklist.md) and [Dream Loop workflow](skills/blender-pv-production/references/dream-loop.md).

## 📄 License and assets

Project code is MIT licensed. Obtain CAD from its [source repository](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES). Reference footage, rendered frames, the delivered MP4, and local review captures stay outside the Git payload.
