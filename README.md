# PQC Application

Deploying post-quantum cryptography in real systems: hybrid TLS configuration, certificate and protocol migration, inventory, and rollout planning.

A pack source for `modular-ai-core`. Source id: `pqc-application`. Pack id:
`pqc_application`. Namespaced by the core as `pqc-application__pqc_application`.

## Layout

```
registry/index.json
packs/pqc_application/pack.json
packs/pqc_application/prompt.md
packs/pqc_application/examples.md
packs/pqc_application/knowledge/*.md
packs/pqc_application/vectors.json
build_vectors.py
```

## Adding this source to the core

In `~/modular-ai-core/sources.json`:

```json
{"id": "pqc-application", "repo": "yatakitumbi2025-del/pqc-application@main",
  "enabled": true, "allow_tools": false}
```

This pack needs no tools. Keep `allow_tools: false` for this source in the core's `sources.json`.

## Rebuilding vectors after editing knowledge

```bash
cd ~/pqc-application
python build_vectors.py
git add . && git commit -m "Update knowledge" && git push
cd ~/modular-ai-core && rm -f routing_cache.json && python core.py --refresh
```

## Editing the router description

`routing.description_for_router` in `pack.json` must stay **task-shaped** — a
list of real questions, not abstract prose. This pack shares vocabulary with the
other two PQC packs, so any edit risks stealing or losing traffic. Score before
you commit:

```bash
cd ~ && python score_pqc.py
```

## Trust

The core decides which sources may use tools. A pack in this repo declares
`"tools": []` and always will. If a future edit adds a tool name to `pack.json`,
the core should ignore it.
