# Starting evidence

Each excerpt is the exact Ghidra 12.2 output supplied to both groups for
that target. Every pair combined the excerpt with the same
[target prompt](../../benchmark/prompts/). The manifest records the hashes
of the excerpt, prompt, and stripped executable.

| Target | Main excerpt | Manifest |
| --- | --- | --- |
| Coreutils basename | [Excerpt](coreutils/evidence.txt) | [Manifest](coreutils/manifest.json) |
| Coreutils uniq | [Excerpt](uniq/evidence.txt) | [Manifest](uniq/manifest.json) |
| Coreutils cut | [Excerpt](cut/evidence.txt) | [Manifest](cut/manifest.json) |
| Coreutils comm | [Excerpt](comm/evidence.txt) | [Manifest](comm/manifest.json) |
| Juliet int_64 | [Excerpt](juliet/evidence.txt) | [Manifest](juliet/manifest.json) |
| Juliet int_01 | [Excerpt](juliet-direct/evidence.txt) | [Manifest](juliet-direct/manifest.json) |
| Juliet int_08 | [Excerpt](juliet-branch/evidence.txt) | [Manifest](juliet-branch/manifest.json) |
| Juliet int_malloc_61 | [Excerpt](juliet-return/evidence.txt) | [Manifest](juliet-return/manifest.json) |
| Original checksum | [Excerpt](checksum/evidence.txt) | [Manifest](checksum/manifest.json) |
| Original parser | [Excerpt](parser/evidence.txt) | [Manifest](parser/manifest.json) |
| Original state machine | [Excerpt](state/evidence.txt) | [Manifest](state/manifest.json) |
| Original lookup table | [Excerpt](lookup/evidence.txt) | [Manifest](lookup/manifest.json) |
