# Blender PV Production

[日本語](README.ja.md) · [Documentation](https://sunwood-ai-labs.github.io/blender-pv-production/) · [Vanguard case study](docs/case.md) · [Codex meta skill](skills/blender-pv-production/SKILL.md)

Produce a 20-second product film from a known source brief, keep the production settings auditable, and improve the result through independent visual review. The Vanguard example stages a floating CAD model with a moving turbine, a wire-to-clay-to-beauty sequence, and a generated soundtrack.

## 🧭 What the meta skill does

It maps source instructions and approved changes to the six shots and QA evidence. When Dream Loop is requested, it requires a baseline review, a revised render or edit, and a second review. The included Python tools implement the Vanguard case. The skill can guide other films with their own assets and requirements.

## 🎬 Walk through a render

Use Blender 4.5.17 with an NVIDIA CUDA GPU, FFmpeg with libass and libx264 on `PATH`, Python 3.11 or newer, and uv. Rendering needs the exact Vanguard r00 STL from [NEKONEKO INDUSTRIES](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES/blob/af5e2a2e5218802a871ff64665b84c5b1ca2a1cd/designs/nni-s02-vanguard/r00/exports/bath_boat_mk2.stl). Change `4090` to a substring of your CUDA device name. Georgia is used for the original title where the font is installed.

```sh
uv sync --locked
blender -b --factory-startup --python-exit-code 1 -P pipeline/render.py -- --cad /path/to/bath_boat_mk2.stl --out build/run --gpu 4090 --preview
```

Inspect `build/run/preview` and fix framing or exposure problems before rendering the full sequence. An optional `--start` and `--end` specify a non-overlapping, zero-based half-open interval. Existing full-resolution frames are skipped when resuming. Use a fresh output directory for material, lighting, camera, or other source changes.

```sh
blender -b --factory-startup --python-exit-code 1 -P pipeline/render.py -- --cad /path/to/bath_boat_mk2.stl --out build/run --gpu 4090
uv run --locked python pipeline/audio.py --out build/run/audio
uv run --locked python pipeline/finish.py --frames build/run/frames --audio build/run/audio/mix.wav --out build/run/vanguard.mp4
uv run --locked python pipeline/media.py build/run/vanguard.mp4 --out build/run/review
```

The last command decodes the MP4 and writes a verification report and contact sheets. Pass `--url` with the exact authorized Tailnet HTTPS MP4 address to verify Range support and a byte-identical readback. Browser playback and visual QA are separate checks.

## 🧰 Install the skill

Copy `skills/blender-pv-production` into your Codex skills directory. The skill includes an inventory template, the nine-repository preset, and the release checker. See the [QA checklist](skills/blender-pv-production/references/qa-checklist.md) and [Dream Loop workflow](skills/blender-pv-production/references/dream-loop.md).

## 📄 License and assets

Project code is MIT licensed. Obtain CAD from its [source repository](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES). Reference footage, rendered frames, the delivered MP4, and local review captures stay outside the Git payload.
