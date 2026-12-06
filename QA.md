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
