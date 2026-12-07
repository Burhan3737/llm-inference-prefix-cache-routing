# Presentation

Slides for the 10–15 minute talk (Dec 3 or Dec 8): the problem, the algorithms, the work done, the main
findings.

## Open

`slides.html` is the whole deck in one file (all images embedded). Open it in a browser.

- → / Space: next slide · ←: back · Home / End: first / last main slide
- N: speaker notes · F11: full screen
- Ctrl+P: one slide per page (animations print as their last frame)

## Files

| File | What it is |
|---|---|
| `outline.md` | slide plan: message, visual and time per slide |
| `slides_src.html` | slide text and layout (edit this) |
| `make_animations.py` | `figures/routing.gif`, `figures/conflict.gif` and their last frames |
| `make_figures.py` | the other figures in `figures/`, sized for slides |
| `build_slides.py` | embeds the figures into `slides_src.html` and writes `slides.html` |

## Rebuild

From the repository root:

```
.venv/Scripts/python docs/presentation/make_animations.py
.venv/Scripts/python docs/presentation/make_figures.py
.venv/Scripts/python docs/presentation/build_slides.py
```

Only the last step is needed when just the slide text changes.
