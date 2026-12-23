# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Squatch.cc LLC
"""Assert the manifests say what the README promises.

Usage: python3 -I tools/check-manifests.py [ROOT]   (ROOT defaults to the current directory)
Exit 0 when every assertion holds, 1 otherwise.
"""
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
SIDE = "plugins/sidelight"
SERVERS = {"sidelight": {"type": "http", "url": "https://mcp.sidelight.org"}}
DIRECTORY_URLS = {
    "documentationUrl": "https://sidelight.org/help",
    "supportUrl": "https://sidelight.org/support",
    "privacyPolicyUrl": "https://sidelight.org/privacy",
    "termsOfServiceUrl": "https://sidelight.org/terms",
}
PIN_RE = re.compile(r"[0-9a-f]{40}")
# Plugin text must read as plain words: the Claude directory refuses commands, variables, settings file names,
# character codes and page scripting in it.
FLAGGED = re.compile(
    r"\b(npm|npx|pip|brew|curl|wget|SessionStart)\b|\$[A-Z_][A-Z0-9_]*|\$\{|\.mcp\.json|CLAUDE\.md|--allowedTools"
    r"|&#\d+;|window\.top|^\s*```|(^|\s)/plugin\b",
    re.M,
)
errors = []


def load(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        errors.append(f"cannot read {path}: {e}")
        return {}


def check(cond, msg):
    if not cond:
        errors.append(msg)


def files_under(top):
    out = set()
    for d, _, names in os.walk(os.path.join(ROOT, top)):
        for n in names:
            out.add(os.path.relpath(os.path.join(d, n), ROOT).replace(os.sep, "/"))
    return out


# 1. Exact file allowlist: the plugin ships no code, hooks, commands, agents or settings files.
want_files = {f"{SIDE}/{p}" for p in (".claude-plugin/plugin.json", ".claude-plugin/icon.png", "README.md")}
got_files = files_under("plugins")
check(got_files == want_files,
      f"files under plugins/ differ: extra={sorted(got_files - want_files)} missing={sorted(want_files - got_files)}")

# 1b. The directory listing icon: a real square PNG, 512-2048 px.
icon = os.path.join(ROOT, SIDE, ".claude-plugin/icon.png")
if os.path.exists(icon):
    head = open(icon, "rb").read(24)
    w, h = int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    check(head[:8] == b"\x89PNG\r\n\x1a\n" and w == h and 512 <= w <= 2048,
          f"{SIDE} icon.png must be a square PNG of 512-2048 px, got {w}x{h}")

# 1c. Plain words in every text file of the plugin.
for rel in sorted(got_files - {f"{SIDE}/.claude-plugin/icon.png"}):
    text = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
    for m in FLAGGED.finditer(text):
        errors.append(f"{rel}:{text.count(chr(10), 0, m.start()) + 1} has {m.group(0).strip()!r}")

# 2. Claude marketplace.
mkt = load(".claude-plugin/marketplace.json")
check(mkt.get("name") == "squatch-stack", f"marketplace name is {mkt.get('name')!r}, want 'squatch-stack'")
plugins = {p["name"]: p for p in mkt.get("plugins", [])}
# Petnecto is optional; when listed it must be pinned exactly as below.
check(set(plugins) - {"petnecto"} == {"sidelight"}, f"claude plugins are {sorted(plugins)}")
pet = plugins.get("petnecto", {}).get("source")
check(
    "petnecto" not in plugins
    or isinstance(pet, dict)
    and set(pet) == {"source", "repo", "sha"}
    and pet.get("source") == "github"
    and pet.get("repo") == "squatch-stack/petnecto-claude-plugin"
    and PIN_RE.fullmatch(str(pet.get("sha", ""))) is not None,
    f"claude petnecto source must be exactly the github repo pinned to a 40-hex sha, got {pet!r}",
)
check(plugins.get("sidelight", {}).get("source") == f"./{SIDE}",
      f"claude sidelight source is {plugins.get('sidelight', {}).get('source')!r}")

# 3. Codex marketplace agrees with the Claude one. Codex reads the same Claude manifest, so there is no Codex copy.
cdx = load(".agents/plugins/marketplace.json")
check(cdx.get("name") == "squatch-stack", f"codex marketplace name is {cdx.get('name')!r}")
cplugins = {p["name"]: p for p in cdx.get("plugins", [])}
check(set(cplugins) == set(plugins), f"codex plugins {sorted(cplugins)} differ from claude {sorted(plugins)}")
cpet = cplugins.get("petnecto", {}).get("source")
check(
    "petnecto" not in cplugins
    or isinstance(cpet, dict)
    and set(cpet) == {"source", "url", "sha"}
    and cpet.get("source") == "url"
    and cpet.get("url") == "https://github.com/squatch-stack/petnecto-claude-plugin.git"
    and isinstance(pet, dict) and cpet.get("sha") == pet.get("sha"),
    f"codex petnecto source must be exactly {{source,url,sha}} with the fixed url and the claude pin, got {cpet!r}",
)
check(cplugins.get("sidelight", {}).get("source") == {"source": "local", "path": f"./{SIDE}"},
      f"codex sidelight source is {cplugins.get('sidelight', {}).get('source')!r}")

# 4. The Sidelight manifest: key allowlist, the listing links, one server at the exact address, nothing that runs.
base_keys = {"name", "version", "description", "author", "homepage", "repository", "license", "keywords"}
dir_keys = {"displayName", "icon", "mcpServers"} | set(DIRECTORY_URLS)
side = load(f"{SIDE}/.claude-plugin/plugin.json")
check(side.get("name") == "sidelight", f"sidelight name is {side.get('name')!r}")
check(set(side) <= base_keys | dir_keys,
      f"sidelight plugin.json has extra keys: {sorted(set(side) - base_keys - dir_keys)}")
check(side.get("icon") == "./.claude-plugin/icon.png", f"sidelight icon is {side.get('icon')!r}")
for k, url in DIRECTORY_URLS.items():
    check(side.get(k) == url, f"sidelight {k} is {side.get(k)!r}, want {url!r}")
check(side.get("mcpServers") == SERVERS,
      f"sidelight mcpServers must be exactly the http server at https://mcp.sidelight.org, got {side.get('mcpServers')!r}")

if errors:
    print("\n".join(f"FAIL: {e}" for e in errors))
    sys.exit(1)
print("manifests ok")
