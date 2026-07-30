#!/usr/bin/env python3
"""
build_chunks.py -- generate each pack's vectors.json FROM its knowledge/*.md.

Why this exists: build_vectors.py re-embeds chunk text that is already inside
vectors.json. It never reads knowledge/*.md. So adding a knowledge file to the
repo has no effect on retrieval -- the chunks were authored by hand, and the
markdown and the pipeline were two copies that could silently drift. That is
exactly what happened with firmware-signing.md: committed, embedded nothing,
retrieved never.

This script makes knowledge/*.md the single source of truth. Add a markdown
file, run this, done.

Chunking convention (matches the existing hand-authored chunks): split each
file on level-2 headings. Each chunk is the heading text, a blank line, then
that section's body. Any prose before the first ## becomes its own chunk.

Usage:
    cd ~/pqc-application
    python build_chunks.py            # show what would change, write nothing
    python build_chunks.py --write    # embed and write vectors.json
"""

import json
import os
import re
import sys
from pathlib import Path

CORE_DIR = os.path.expanduser("~/pqc-assistant")
sys.path.insert(0, CORE_DIR)

try:
    import embed
except ImportError:
    sys.exit(f"Could not import embed.py from {CORE_DIR}")

PACKS = Path(__file__).parent / "packs"
H2 = re.compile(r"^##\s+(.*)$", re.MULTILINE)


def chunk_markdown(text):
    """Split one markdown file into (heading, body) sections on ## headings."""
    # Drop a leading H1 title line; it is a document label, not a section.
    text = re.sub(r"\A#\s+.*\n", "", text)

    matches = list(H2.finditer(text))
    sections = []

    if not matches:
        body = text.strip()
        if body:
            sections.append(("", body))
        return sections

    preamble = text[: matches[0].start()].strip()
    if preamble:
        sections.append(("", preamble))

    for i, m in enumerate(matches):
        heading = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if body:
            sections.append((heading, body))

    return sections


def build_pack(pack_dir, write):
    pack_id = pack_dir.name
    kdir = pack_dir / "knowledge"
    vpath = pack_dir / "vectors.json"

    if not kdir.is_dir():
        print(f"pack: {pack_id}\n  (no knowledge/ -- skipping)")
        return

    md_files = sorted(kdir.glob("*.md"))
    if not md_files:
        print(f"pack: {pack_id}\n  (knowledge/ is empty -- skipping)")
        return

    sections = []
    for f in md_files:
        found = chunk_markdown(f.read_text())
        for heading, body in found:
            sections.append((f.name, heading, body))
        print(f"pack: {pack_id}\n  {f.name}: {len(found)} section(s)"
              if f is md_files[0] else
              f"  {f.name}: {len(found)} section(s)")

    # Preserve model/dimension metadata from the existing file when present.
    model = getattr(embed, "MODEL", "jina-embeddings-v3")
    dim = getattr(embed, "DIM", 512)
    if vpath.exists():
        try:
            old = json.loads(vpath.read_text())
            model = old.get("embedding_model", model)
            dim = old.get("dimension", dim)
            print(f"  existing vectors.json: {len(old.get('chunks', []))} chunk(s)")
        except (json.JSONDecodeError, OSError):
            print("  existing vectors.json unreadable -- will overwrite")

    print(f"  -> {len(sections)} chunk(s) from {len(md_files)} file(s)")
    for _, heading, _ in sections:
        print(f"       {heading or '(preamble)'}")

    if not write:
        return

    texts = [f"{h}\n\n{b}" if h else b for _, h, b in sections]
    print(f"  embedding {len(texts)} chunk(s) via Jina ...")
    vectors = embed.embed(texts)

    chunks = [
        {"id": f"{pack_id}-{i}", "text": t, "vector": v}
        for i, (t, v) in enumerate(zip(texts, vectors))
    ]

    vpath.write_text(json.dumps(
        {"pack": pack_id, "embedding_model": model,
         "dimension": dim, "chunks": chunks},
        indent=2,
    ))
    print(f"  wrote {vpath.relative_to(Path(__file__).parent)}")


def main():
    write = "--write" in sys.argv

    if not PACKS.is_dir():
        sys.exit(f"No packs/ directory at {PACKS}. Run from the packs repo.")

    for pack_dir in sorted(p for p in PACKS.iterdir() if p.is_dir()):
        build_pack(pack_dir, write)
        print()

    if not write:
        print("Dry run. Nothing written. Re-run with --write to apply.")
    else:
        print("Done. Commit vectors.json, then clear pack_cache and retest.")


if __name__ == "__main__":
    main()
