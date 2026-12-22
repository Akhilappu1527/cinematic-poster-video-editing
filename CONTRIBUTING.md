# Contributing

Thanks for helping improve Cinematic Poster Video Editing.

## Ways to contribute

- Add a worked beat map in `examples/` for a new edit style.
- Improve the quality gates with a measurable check.
- Document a transition recipe with exact timing/easing parameters.
- Fix typos, clarify docs, or add translations.
- Propose an SFX palette for a mood we do not cover yet.

## Ground rules

1. **Original work only.** Do not commit copyrighted music, poster art,
   reference videos, or text copied from other creators. Describe patterns
   generically and credit inspiration without reproducing assets.
2. **Measurable claims.** New quality rules should say how to check them.
3. **Clean execution.** Effects must serve the story; no clutter for its own sake.
4. **No personal data.** Do not include private names, handles, emails, or
   account details in examples.

## Workflow

1. Fork the repository and create a branch: `git checkout -b docs/my-change`.
2. Make your change. Keep Markdown lint-clean (the CI checks this).
3. Open a pull request using the template. Link the issue it addresses.
4. A maintainer reviews; please respond to feedback kindly and promptly.

## Development checks

```bash
npx markdownlint-cli2 "**/*.md"
```

CI runs the same check on every pull request.

## Code of Conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
