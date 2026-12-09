# quiresmith.install

`quiresmith install-skills`: put the bootstrap skill where Claude Code finds it before any project exists.

Only the skills in `data/skills/` are installed at user level (today
`quiresmith-setup`, ADR 0002); every other skill is a template in
`data/project_skills/`, rendered into each project by `quiresmith team render` so it
travels with the repository. Installed skills are **copies** with the installing
version written into their front matter: a copy has a version, and a link into a
virtual environment breaks when the environment goes. A copy left by an earlier
quiresmith is replaced; anything else at the same name is a `conflict` and is left
alone unless `force`.

The placing is the `install=` seam, default the vendored
`quiresmith._bundled.install_bundled()`; a Claude Code plugin, or the `skill`
package’s install into other hosts, are its named replacements.

### Module Attributes

| [`STAMP_KEY`](#quiresmith.install.STAMP_KEY)   | The front-matter metadata key that marks a copy as installed by quiresmith.   |
|--------------------------------------------------------------|-------------------------------------------------------------------------------|

### Functions

| [`install_skills`](#quiresmith.install.install_skills)(\*[, home, force, dry_run, ...])   | Copy the user-level skills into `home` (default: every Claude home on this machine).   |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| [`user_skills`](#quiresmith.install.user_skills)()                                     | Names of the skills installed at user level: the folders of `data/skills/`.            |

### quiresmith.install.STAMP_KEY *= 'quiresmith-version'*

The front-matter metadata key that marks a copy as installed by quiresmith.

### quiresmith.install.install_skills(\*, home=None, force=False, dry_run=False, install=<function install_bundled>)

Copy the user-level skills into `home` (default: every Claude home on this machine).

Idempotent: `ok` when already current. Returns one row per (home, skill).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### quiresmith.install.user_skills()

Names of the skills installed at user level: the folders of `data/skills/`.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]
