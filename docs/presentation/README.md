# Presentation

Slides for the 10–15 minute talk (Dec 3 or Dec 8): the problem, the algorithms, the work done, the main
findings.

## Open

`slides.html` is the whole deck in one file (all images embedded). Open it in a browser.
`slides.pdf` is the printed copy to hand in: one slide per page, animations as their last frame, backups at the end,
no speaker notes. Re-print it from `slides.html` (Ctrl+P, Save as PDF, landscape, no headers) after any change.
With a local `submission.local.json` (`name`, `student_id`, `course_code`; not in git), `build_slides.py` also
writes the copy to hand in, `submission/<course>_<name>_<ID>_slides.html` and `.pdf`: the name and course code at the
foot of every slide and the student ID on the title slide. Both are rebuilt on every run and are not committed.

- → / Space: next slide · ←: back · Home / End: first / last main slide
- Slides 2, 9, 10 and 11 (routing animations): → routes the next request; after the 8th, → moves on.
  P = play / pause, R = restart, or use the buttons under the animation. Coming back with ← shows it finished.
- N: speaker notes · F11: full screen
- Ctrl+P: one slide per page (animations print as their last frame)

## Files

| File | What it is |
|---|---|
| `outline.md` | slide plan: message, visual and time per slide |
| `speaker-notes.md` | what to say over each slide; copied into the deck's notes (N) when it is built |
| `slides_src.html` | slide text and layout (edit this) |
| `make_animations.py` | the animations' last frames (`figures/*_final.png`, used when printing) and GIF versions |
| `make_figures.py` | the other figures in `figures/`, sized for slides |
| `build_slides.py` | embeds the figures into `slides_src.html` and writes `slides.html` |

## Rebuild

From the repository root:

```
.venv/Scripts/python docs/presentation/make_animations.py
.venv/Scripts/python docs/presentation/make_figures.py
.venv/Scripts/python docs/presentation/build_slides.py
```

Only the last step is needed when just the slide text or the speaker notes change.
