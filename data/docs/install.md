# Foo CLI

Foo CLI is a command line tool for managing widget pipelines.

## Installation

### Windows

Foo CLI requires Python 3.11 or newer on Windows.
Install it with `pip install foo-cli` from an activated virtual environment.
After installation, run `foo --version` to confirm that the CLI is on your PATH.

### Linux

On Linux, install the package with `pipx install foo-cli`.
The default configuration file lives at `~/.config/foo/config.toml`.

## Configuration

The `--workers` flag sets the number of parallel workers; the default is 4.
Set `FOO_HOME` to change the data directory.
Logs are rotated every 7 days and kept for 30 days.

## Troubleshooting

If `foo sync` fails with error E102, delete the cache folder and retry.
Proxy settings are read from the `HTTPS_PROXY` environment variable.
