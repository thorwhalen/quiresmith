# About this build

This documentation was built on **2026-12-24 05:02 UTC** from commit 57c363c on branch main, for **quiresmith 0.0.6** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 57c363cdc78331f9277c167273e0c8ef51dc4340 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/quiresmith |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/quiresmith                                                         |
| Run          | 51513872579                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 57c363cdc78331f9277c167273e0c8ef51dc4340 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #414f9f                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.6, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/quiresmith && cd quiresmith
git checkout 57c363cdc78331f9277c167273e0c8ef51dc4340
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
