# Claude Skills

Skills for Claude Code.

| Skill | What it does |
|---|---|
| `vault-setup` | Asks a few questions (name, note language, topics, location), builds an Obsidian vault and points Claude at it |
| `capture` | Files notes into the vault as you talk. Say "save this", or share a link or a PDF |
| `quick-and-dirty` | Builds the thing fast: at most 3 questions, no narration. Say "quick" or "just make it" |
| `show-me` | Proves finished work with screenshots and picture boards instead of long text. Say "show me" |

## Install

With Node.js installed:

```bash
npx skills add kpkrisnop/claude-skills -g -a claude-code
```

Pick the skills you want, then restart Claude Code. `capture` needs `vault-setup`.

Or as plugins, inside a Claude Code session:

```
/plugin marketplace add kpkrisnop/claude-skills
/plugin install obsidian-vault@obsidian-vault-kit
/plugin install work-style@obsidian-vault-kit
```

For the vault, install [Obsidian](https://obsidian.md) and say **"set up my vault"**.

The `show-me` scripts need a Mac, Google Chrome and [uv](https://docs.astral.sh/uv/).

## Where the vault settings live

- `~/.claude/obsidian-vault.json` holds the vault path, the user's name and the note language.
- A marked block in `~/.claude/CLAUDE.md` tells every session where the vault is.
- `<vault>/CLAUDE.md` holds the filing rules, personalised by `vault-setup`.

To change any answer later, run `vault-setup` again.

These are generalised copies of KP's own skills. A fix to one belongs in both copies.
