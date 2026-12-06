# Make and verify a product film

## Install the skill

Clone the [public repository](https://github.com/Sunwood-ai-labs/blender-pv-production) and copy `skills/blender-pv-production` to your Codex skills directory. Record the brief, approved changes, and tools in a new revision inventory. When Dream Loop is requested, record the baseline and post-change reviews against the final MP4.

## Render the Vanguard preview

Install Blender 4.5.17, use a CUDA GPU, and have FFmpeg with libass and libx264, Python 3.11 or newer, and uv. The fetch command checks the [pinned Vanguard r00 STL](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES/blob/af5e2a2e5218802a871ff64665b84c5b1ca2a1cd/designs/nni-s02-vanguard/r00/exports/bath_boat_mk2.stl). Replace `4090` with a substring matching your GPU.

```sh
uv sync --locked
uv run --locked python pipeline/preview.py --gpu 4090
```

Review every shot in `build/run/preview`. If Blender is outside `PATH`, pass `--blender` with its full path. Once the preview checks pass, run the full render below. The preview command has already saved the verified CAD in `build/run/assets`. Use a new output directory after production settings change.

## Assemble and verify

```sh
blender -b --factory-startup --python-exit-code 1 -P pipeline/render.py -- --cad build/run/assets/bath_boat_mk2.stl --out build/run --gpu 4090
uv run --locked python pipeline/audio.py --out build/run/audio
uv run --locked python pipeline/finish.py --frames build/run/frames --audio build/run/audio/mix.wav --out build/run/vanguard.mp4
uv run --locked python pipeline/media.py build/run/vanguard.mp4 --out build/run/review
```

Review the generated contact sheets and check the actual playback. The decoder checks the MP4 format and cadence. If using an authorized Tailnet share, append `--url` with the exact HTTPS MP4 URL to check Range support and a byte-identical readback.
