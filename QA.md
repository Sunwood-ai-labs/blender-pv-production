# Repository QA

| Requested outcome | Verification |
| --- | --- |
| Reusable meta skill | Validate the packaged skill and its local references. Check that requested Dream Loop work requires observed review, revision, and review again. |
| Reproducible production | Render a real CAD preview in a fresh directory, synthesize the soundtrack, and exercise the portable assembly and verifier. |
| Traceable r06 quality | Check the original evaluation record against the delivered MP4 and retain the limitations and original audit verdict. |
| Repository ready for use | Verify the bilingual quickstart, CI commands, license, ignored private media, Git commit, and remote readback. |

## Local verification

- Blender 4.5.17/CUDA imported the original 109,566-triangle STL. It produced the moving-turbine macro and the two-input wire-to-clay wipe as 960×540 16-bit PNG previews in a new output directory.
- The packaged audio generator produced the same WAV hash as the original mix. The packaged r06 assembly replayed the 600 archived native frames with the original AAC and wrote an MP4 with the exact same SHA-256 as the delivered r06.
- The packaged media checker decoded the replayed MP4 and reported 1920×1080, 30 fps, 600 frames, 20 seconds, and no duplicate timestamps. Re-rendering all 600 native frames with the portable STL import was outside this local smoke run.
- The skill validator passed. The QA tests checked documentation links, soundtrack generation, acceptance of a two-round Dream Loop record and rejection of a baseline-only or mismatched final artifact.

## README sample frames

The stills come from the replayed r06 MP4 whose SHA-256 matches [the delivered video record](examples/vanguard-r06.json). Each was decoded at the listed timestamp and downscaled to 960×540 without cropping before WebP encoding.

The [README banner](.github/assets/readme-banner.webp) uses the same 11.50 s frame with the repository title on a dark background. Its canvas is 1440×520.

| Time | Image | What to inspect |
| --- | --- | --- |
| 4.20 s | [Turbine macro](examples/vanguard-r06/turbine-macro.webp) | Inlet and turbine in the 70 mm shot |
| 7.00 s | [Wire-to-clay wipe](examples/vanguard-r06/wire-to-clay.webp) | Independently rendered clay and wireframe on either side of the wipe |
| 11.50 s | [Water-level profile](examples/vanguard-r06/water-profile.webp) | Hull at the waterline, reflection, and wake |

See the [case study](docs/case.md) for timing and review results. The stills show individual moments. Motion is checked using the adjacent frames extracted by [the media verifier](pipeline/media.py).
