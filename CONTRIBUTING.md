# Contributing

## Report a wrong or outdated claim

Open an issue with the file, the sentence, the official page that contradicts it, and that page's date. A blog post alone is not enough, but it is a fine reason to look.

## Change a source

1. Edit `.claude/skills/seo-policy-research/references/sources.json`. Paraphrase, and set `updated` and `researched`.
2. Run `python3 scripts/build_registry.py`. It rebuilds the registry, the library and each skill's `sources.md`. Do not edit those by hand.
3. Correct every skill that relied on the old rule. Search for the source ID.
4. Add a line to [CHANGELOG.md](CHANGELOG.md).

## Change a skill

- Keep `SKILL.md` practical and under 500 lines. Put detail in `references/`.
- Keep all sections. The validator checks them.
- Cite a source ID for each rule. Say so when something is only a suggestion.
- Edit the self-check files in `shared/`, then run `python3 scripts/build_registry.py`. The copies in the skills are generated.
- In the segment playbooks, put a line under Official only if a source ID supports it. Everything else goes under Ideas to test.
- Never add tactics that break the policies in the registry.
- Use placeholders such as example.com. No client data, keys or private URLs.

## Before a pull request

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover tests
```

If you use Claude Code, also run `claude plugin validate .` and try the skill on the prompts in [VALIDATION.md](VALIDATION.md).
