---
name: quiresmith-setup
description: Set up a research-to-publication project (a book, a long report, a series of articles) as a GitHub repository run by agents. Use when someone says "I want to write X", "start a book project", "set up a writing project", "new research project", "make this folder a quiresmith project", or wants an existing manuscript folder adopted with labels, a map for agents and a team of role agents. Interviews briefly, then runs quiresmith check, init, labels and team render.
metadata:
  audience: users
---

# Set up a publication project

The `quiresmith` command does the work; this skill decides what to ask and in which order. If `quiresmith` is missing: `pip install quiresmith`.

## 1. Check the machine

```bash
quiresmith check
```

Fix anything marked `required` before going on; each failing row carries its install command.

## 2. Ask only what you cannot infer

1. What is it about, in one sentence? This becomes the README's opening and the title.
2. A new folder, or an existing folder with content to adopt? `init` never moves or overwrites a file that exists, so adopting is safe.
3. Should a GitHub repository be created now? Default: yes, **private**. A project whose sources contain private passages must stay private; only the public cut leaves it.

Do not ask about labels, layout or agents: those are defaults the project can change later as data.

## 3. Create

```bash
quiresmith init PATH --title "TITLE"                    # layout, map, agents, skills
quiresmith init PATH --title "TITLE" --create-repo      # also git init + gh repo create --private
quiresmith labels PATH --dry-run                        # show the gh commands
quiresmith labels PATH                                  # apply them
```

`init` writes the layout (`chapters/ notes/ sources/ claims/ figures/ research/ team/`), `map.yaml`, `editions.yaml`, `AGENTS.md` with a generated map region, `CLAUDE.md`, issue forms, and renders the role agents and project skills into `.claude/`. Running it again changes nothing.

## 4. Hand over

Tell the person, in a few lines: where the repository is, that ideas go in through the `quiresmith-capture` skill, that issues are worked through `quiresmith-work`, and that nothing is published without their yes (`quiresmith-publish`). Make the first commit.
