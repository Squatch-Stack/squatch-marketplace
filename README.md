# Squatch Stack marketplace

Plugins for Claude Code and Codex from [Squatch Stack](https://squatch.cc/). Each one connects your assistant to a
server that we run, and none installs any code that runs on your machine.

| Plugin | What it is | Server |
|---|---|---|
| `petnecto` | Find adoptable shelter pets with [Petnecto](https://petnecto.com/) and get the shelter's contact details. | `https://petnecto.com/mcp` |
| `sidelight` | [Sidelight](https://sidelight.org/), a calm light to follow, side to side, at the pace you choose. | `https://mcp.sidelight.org` |

`petnecto` is listed from its own public repository,
[squatch-stack/petnecto-claude-plugin](https://github.com/squatch-stack/petnecto-claude-plugin), pinned to one reviewed
commit.

## Install in Claude Code

```
/plugin marketplace add squatch-stack/squatch-marketplace
/plugin install petnecto@squatch-stack
/plugin install sidelight@squatch-stack
```

Then ask, for example: "Find adoptable dogs near me with Petnecto" or "Set up a slow wind-down with Sidelight".

## Install in Codex

```
codex plugin marketplace add squatch-stack/squatch-marketplace
codex plugin add petnecto@squatch-stack
codex plugin add sidelight@squatch-stack
```

## What the plugins can and cannot do

- Each plugin is a link to a server we run. Petnecto adds a short written skill that tells the assistant how to use it
  well.
- `petnecto` is read-only and cannot reserve or adopt a pet. Adoption always goes through the shelter.
- `sidelight` needs no account; signing in is optional. It can send the makers an idea for a new room or feature only
  after you have seen the exact words and said yes. Claude Code and Codex show text only, so the light itself opens on
  sidelight.org.

## Privacy

- Petnecto: https://petnecto.com/privacy
- Sidelight: https://sidelight.org/privacy

To report a security problem, see [SECURITY.md](SECURITY.md).

## License

MIT. Copyright (c) 2026 Squatch.cc LLC.
