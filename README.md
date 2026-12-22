<div align="center">

# Afterbell ShotCheck

**Validate the timeline before the first frame renders.**

`Python 3.10+` · `Offline` · `JSON` · `No dependencies`

A standalone prototype from the **Afterbell Studio / Pacifier AI** workflow.

</div>

## What it does

A storyboard can contain a missing shot, overlapping shots or incorrect frame numbers. ShotCheck checks these issues before a render starts and produces machine-readable findings.

| Detects | Why it matters |
| --- | --- |
| Timeline gaps | Prevent missing picture intervals |
| Shot overlaps | Identify accidental duplicate coverage |
| Invalid ranges | Detect shots outside the final timeline |
| Duplicate IDs | Prevent ambiguous references |

Shots use half-open ranges: `start_frame` is included and `end_frame` is excluded. Overlaps are flagged even if intentional; designers can decide whether to use transitions. The tool does not inspect pixels, audio, or rendering quality.

## Quick start

```sh
python3 shotcheck.py example.json
python3 -m unittest -v
```

Example plan:

```json
{"fps": 24, "total_frames": 48, "shots": [
  {"id":"opening","start_frame":0,"end_frame":24},
  {"id":"ending","start_frame":24,"end_frame":48}
]}
```

Output includes duration, number of valid shots, and issues with frame and second boundaries where applicable. Exit status: 0 for a valid plan, 2 for flagged issues, 1 for invalid input or file errors.

## Roadmap

- Optional overlap allowances for transitions.
- Validate source media and audio references with user consent.
- Document a supported Pacifier interchange format before integration.

## Release status

Private review candidate. No proprietary Pacifier internals, third-party assets, private scripts or media are included. See LICENSE.proposed.txt for licensing review; the MIT license has not yet been granted.
