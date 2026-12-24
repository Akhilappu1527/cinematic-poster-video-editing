# Contributor quickstart

New here? This page gets you from clone to a merged pull request.

## 1. Pick a small issue

Start with an issue labelled `good first issue`. Comment on it so
others know you are working on it, then fork the repository.

## 2. Make one focused change

- Docs and examples live in `docs/` and `examples/`.
- The `poster-check` CLI lives in `src/cinematic_poster_checker/`.
- Keep each pull request to one topic so review stays fast.

## 3. Check before you push

```bash
pip install cinematic-poster-checker
poster-check your-export.mp4 --loudness --motion
```

Markdown must pass markdownlint (CI checks every `.md` file).
Keep lines short, use one blank line around headings and lists,
and do not paste bare URLs.

## 4. Open the pull request

Link the issue it closes (for example `Closes #11`), describe what
changed in one or two lines, and note how you checked it.

## Companion projects

The same flow works in poster-design-templates,
sfx-event-sheet-templates and cinematic-color-palettes.
Each has its own good-first issues.
