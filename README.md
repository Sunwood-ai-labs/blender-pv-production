# Blender PV Production

[![QA](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml/badge.svg)](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml)

[日本語](README.ja.md) · [Documentation](https://sunwood-ai-labs.github.io/blender-pv-production/) · [Vanguard case study](docs/case.md) · [Codex meta skill](skills/blender-pv-production/SKILL.md)

Guide a Blender product film from the source brief and CAD to a rendered MP4, with a record of what was used and how each requirement was verified.

## 🎬 Vanguard r06 sample frames

![Vanguard r06 at 11.50 s. The red-and-white hull floats on dark water with a visible reflection and wake.](examples/vanguard-r06/water-profile.webp)

<a href="examples/vanguard-r06/turbine-macro.webp"><img src="examples/vanguard-r06/turbine-macro.webp" width="48%" alt="4.20 s. A 70 mm close-up of the inlet and turbine."></a>
<a href="examples/vanguard-r06/wire-to-clay.webp"><img src="examples/vanguard-r06/wire-to-clay.webp" width="48%" alt="7.00 s. A wipe reveals the clay render beside the wireframe."></a>

Frames from the finished 20-second r06 MP4. Top at **11.50 s**, the water-level tracking shot. Below at **4.20 s**, the turbine close-up, and at **7.00 s**, the wire-to-clay wipe. Water, wake, and turbine motion are CG. [See all six shots and the review findings](docs/case.md).

| Start here | What you get |
| --- | --- |
| [Install the Codex skill](skills/blender-pv-production/SKILL.md) | Source instructions, shot planning, QA, and Dream Loop review in one workflow |
| [Render a preview](https://sunwood-ai-labs.github.io/blender-pv-production/guide.html) | The original STL with hash verification and a runnable Blender example |
| [See the Vanguard case](docs/case.md) | Six shots, independent review scores, and the remaining gaps |
| [Check the evidence](QA.md) | Fresh CAD previews and a byte-identical MP4 rebuilt from archived frames |

## 🧭 What the meta skill does

Give Codex the product, exact CAD revision, reference posts or footage, required tools, and delivery format. `$blender-pv-production` guides the following work using the available tools.

| Stage | What the skill has Codex do | Result |
| --- | --- | --- |
| Brief and shot plan | Map each source instruction and approved change to a shot and an acceptance check. Preserve the agreed CAD revision and shot requirements on revisions. | Timed shot plan and [QA inventory](skills/blender-pv-production/assets/qa-inventory.template.json) |
| Scene, preview, and production | Assign the requested tools to Blender setup, camera, lighting, animation, rendering, edit, and audio. Review representative cuts first. Record where each tool ran or its method was applied. | Preview frames, edited MP4, and per-tool evidence |
| Dream Loop, when requested | Compare an exported baseline with the references, fix the scene or edit, then inspect the revised export and record the remaining gaps. | [Review and revision record](skills/blender-pv-production/references/dream-loop.md) linked to the final MP4 |
| Final QA | Inspect every cut and adjacent frames for important motion. Verify the MP4's duration, frame count, and decode, then run the inventory checker against the recorded evidence. | [Release checks and unresolved requirements](skills/blender-pv-production/references/qa-checklist.md) |

In the original Vanguard production, [five of the nine repositories were used by running their code and four by applying their methods](docs/vanguard.md#原文との整合). The [nine-tool guide](skills/blender-pv-production/references/blender-repositories.md) gives each tool a role and specifies what evidence to keep. Dream Loop reviews went from **5.7 → 5.8 → 6.2**, with an **8.0** target. The `pipeline/` scripts are the runnable Vanguard example for generating a preview and assembling and checking the film.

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

Project code is MIT licensed. Obtain CAD from its [source repository](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES). The repository includes the three r06 sample frames shown above. The source footage, complete render sequence, finished MP4, and internal review captures stay outside Git.
