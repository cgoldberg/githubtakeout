# githubtakeout

## Backup and archive Git Repos and Gists from GitHub

<table>
  <tr>
    <td>Author</td>
    <td>
      <a href="https://github.com/cgoldberg">
        Corey Goldberg
      </a>
    </td>
  </tr>
  <tr>
    <td>Development</td>
    <td>
      <a href="https://github.com/cgoldberg/githubtakeout">
        GitHub
      </a>
    </td>
  </tr>
  <tr>
    <td>License</td>
    <td>
      <a href="https://raw.githubusercontent.com/cgoldberg/githubtakeout/refs/heads/master/LICENSE">
        MIT
      </a>
    </td>
  </tr>
  <tr>
    <td>Releases</td>
    <td>
      <a href="https://pypi.org/project/githubtakeout">
        <img src="https://img.shields.io/pypi/v/githubtakeout.svg">
      </a>
    </td>
  </tr>
  <tr>
    <td>Supported Python Versions</td>
    <td>
      <a href="https://pypi.org/project/githubtakeout">
        <img src="https://img.shields.io/pypi/pyversions/githubtakeout">
      </a>
    </td>
  </tr>
</table>

----

## About

`githubtakeout` is a data export tool for backing up and archiving Git
repositories hosted on GitHub. It clones a user's repos and creates an archive
of each.

It supports public/private repos and public/secret gists. By default, it
doesn't save commit history or branches (`.git` directory), or Gist
repositories (both can be enabled with command line options).

When you run the program, archives of your repos will be saved in a directory
named `backups` inside your current working directory, unless a different
location is specified using the `--dir` option.

Gist archives include the Gist ID so that two Gists with the same description
have separate backups (for example, `gist - abc123 - Notes.zip`). Gists without
a description use just the ID and extension.

Archives are saved in compressed zip format (`.zip`) by default. You can also
save as tarballs (`.tar.gz`) using the `--format=tar` option, or skip archiving
using the `--format=none` option.

If a repo with history exists from a previous run, it will pull new changes.
Otherwise, it will clone the repo. Use the `--keep` if you don't want repos
deleted after an archive is created.

## Requirements

- Python 3.12+
- Git 1.7+

## Installation

Install `githubtakeout` from [PyPI][pypi-home] using your preferred Python package
manager:

- **[pip][pypa-pip]:** `pip install githubtakeout`
- **[pipx][pypa-pipx]:** `pipx install githubtakeout`
- **[uv][uv-home]:** `uv tool install githubtakeout`

After installation, the `githubtakeout` command is available on your `PATH`.

## Authentication

By default, `githubtakeout` will only retrieve an account's public repos. To
access private repos and secret gists, you need to authenticate.

First, you must create a [personal access token][github-pat] on Github (either
a fine-grained or classic personal access token). Once you have a token, you
can set the `GITHUB_TOKEN` environment variable:

```
$ export GITHUB_TOKEN=<access token>
```

You can also set this in an `.env` file in the current directory. It should
contain:

```
GITHUB_TOKEN=<access token>
```

If you prefer to be prompted for your token each time you run the program, use
the `--token` argument.

## CLI Options

```
$ githubtakeout --help
usage: githubtakeout [OPTIONS] [username]

Backup and archive Git Repos and Gists from GitHub.

positional arguments:
  username                 github username

options:
  -h, --help               show this help message and exit
  --dir DIR                output directory (default: .)
  --pattern PATTERN        regex matching repo names to include
  --skip_pattern PATTERN   regex matching repo names to skip
  --format {tar,zip,none}  archive format (default: zip)
  --gists                  include gists
  --history                include commit history and branches (.git directory)
  --bare                   create bare repositories (no working files)
  --skip_forks             skip repos that are forks
  --keep                   keep repos after archiving
  --list                   list repos only
  --token                  prompt for auth token
```

## Screenshot

![Screenshot](https://raw.githubusercontent.com/cgoldberg/githubtakeout/refs/heads/master/screenshot.png)

[github-pat]: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
[pypi-home]: https://pypi.org/project/githubtakeout
[pypa-pip]: https://pip.pypa.io
[pypa-pipx]: https://pipx.pypa.io
[uv-home]: https://docs.astral.sh/uv
