# Contributing

Thanks for helping improve this skill.

## Ground rules

- Keep mappings deterministic. The same image must produce the same
  specification on every run.
- Document every mapping change in `references/mapping.md` together with
  the reason, and update `scripts/analyze_image.py` in the same change.
- Keep `SKILL.md` agent-neutral. No tool names, absolute paths or
  platform-specific instructions that only one agent understands.
- Keep the frontmatter valid: `name` must match the folder name and use
  lowercase letters, numbers and hyphens only, and `description` must stay
  within 1024 characters.

## Testing

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

## Reporting mapping disagreements

If a generated result feels wrong for an image, open an issue with the
image type, the script report, the prompt used, the music model and what
felt off. That makes it possible to tell whether the semantic layer, the
signal mapping or the music model caused the deviation.
