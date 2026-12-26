# Linux thumbnails generator for 3D files

Linux thumbnail generation scripts for various files when using file managers.

![linux-thumbnails](./linux-thumbnails.png)

## Features

- stl - render via OpenScad
- 3mf - extract thumbnail file
- gcode - extract thumbnail
- bgcode - extract thumbnail (Python pybgcode, or bgcode binary)

## Known limitations

- Ubuntu 22.04 tested only
- Works with XFCE4 Thunar and sends requests to generate thumbnails to thumbler.
- Probably does not work over network shares (file manager restrictions)
- Tested in user install only (I was lazy)

- 3mf files must have Metadata/thumbnail.png inside to have a preview
- the 3mf scripts have no `#!` line, so tumbler runs them with `/bin/sh`; its
  `import sys` / `import zipfile` then call ImageMagick's `import` and leave empty
  `sys` and `zipfile` files in browsed directories (safe to delete)
- gcode/bgcode must have thumbnail embedded to be extracted (PrusaSlicer does that)

## Requirements

- git
- imagemagick to convert images
- make (`apt install -y  build-essential` package)
- openscad to convert certain files to images (`apt install -y openscad`)
- python3
- [uv](https://docs.astral.sh/uv/) to install python packages

## Installation

Install system packages, Ubuntu example:

```shell
sudo apt-get update
sudo apt-get install -y build-essential openscad curl git imagemagick python3-zipp
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install python packages, can be as user ( no need for sudo, but then it will be
working only for given user that installed it). They must be installed for the
`python3` that tumbler runs. tumblerd is started via D-Bus, so it does not see
pyenv/Homebrew/venv `PATH` changes from your shell profile and the scripts'
`#!/usr/bin/env python3` resolves to the system `/usr/bin/python3`.
`--prefix ~/.local` puts the packages into that Python's user site-packages
(`~/.local/lib/python3.X/site-packages`), like `pip install --user` would.

```shell
uv pip install --python /usr/bin/python3 --prefix ~/.local -r requirements.txt
/usr/bin/python3 -c 'import pybgcode, gcode_thumbnail_tool; print("ok")'
```

Install thumbnail generators (stl, 3mf, gcode and bgcode)

```shell
mkdir ~/src
cd ~/src
git clone https://github.com/nvtkaszpir/3d-print.git
cd 3d-print/linux-thumbnails
make install
```

`make install` generates bgcode thumbnails with the Python `pybgcode` package.
Alternatively, `make bgcode-bin` converts bgcode files with the `bgcode` binary
from [libbgcode](https://github.com/prusa3d/libbgcode) and extracts the thumbnail
from the resulting gcode. It uses `bgcode` from `PATH`, else installs
`dist/bgcode-linux-<arch>` to `~/.local/bin/bgcode`. Get that binary from
`task bgcode:build`, `task bgcode:build:all` or a `linux-thumbnails-bgcode-*`
GitHub release (save it into `dist/` and run `chmod +x`).
Both routes install `~/.local/share/thumbnailers/bgcode.thumbnailer`, so the
last one installed wins.

This is also the route for armv6 Raspberry Pi (Zero/1), which has no `pybgcode` wheel.

## Registering with Thunar (XFCE)

Thunar has no thumbnailer settings of its own: it asks tumbler, whose
desktop-thumbnailer plugin (shipped in the `tumbler` package, enabled in
`/etc/xdg/tumbler/tumbler.rc`) reads every `~/.local/share/thumbnailers/*.thumbnailer`.
`make install` (or `make bgcode` for bgcode alone) puts everything in place:

- `~/.local/share/mime/packages/application-x-bgcode.xml` - MIME type
  `application/x-bgcode` for `*.bgcode`, `*.bgc` and files starting with `GCDE`,
  activated by `update-mime-database`
- `~/.local/bin/gcode-with-thumbnail-thumbnailer.py` - the thumbnail script
- `~/.local/share/thumbnailers/bgcode.thumbnailer` - maps the MIME type to the script

Then restart Thunar and tumbler so they re-read the thumbnailers, and drop
cached failures from earlier attempts:

```shell
thunar -q
pkill tumblerd
rm -rf ~/.cache/thumbnails/fail
```

Open Thunar again; it spawns a new tumblerd.

If thumbnails still do not show up:

<!-- markdownlint-disable MD013 -->

| Check | Command / fix |
|---|---|
| Install came from an up-to-date checkout | `~/.local/share/mime/packages/application-x-bgcode.xml` exists and `cmp gcode/gcode-with-thumbnail-thumbnailer.py ~/.local/bin/gcode-with-thumbnail-thumbnailer.py` prints nothing. Otherwise `make install` ran in an older clone without bgcode support (for example a second copy of this repo); `git pull` there or run `make install` again from this `linux-thumbnails/` directory |
| File is recognised as bgcode | `xdg-mime query filetype file.bgcode` prints `application/x-bgcode` |
| Script works with tumbler's Python | `/usr/bin/python3 ~/.local/bin/gcode-with-thumbnail-thumbnailer.py file.bgcode /tmp/t.png 256` prints `Thumbnail saved` |
| tumbler finds the script | `~/.local/bin` must be in the session `PATH`; Ubuntu's `~/.profile` adds it at login if the directory exists, so log out and in once after the first install |
| tumbler runs this script, not an older copy | tumbler runs the first match in its own `PATH`: `tr '\0' '\n' < /proc/$(pgrep -u "$USER" tumblerd)/environ \| grep '^PATH='`. A directory listed before `~/.local/bin` (for example `~/bin`) with an old `gcode-with-thumbnail-thumbnailer.py`, `3mf-thumbnailer.py` or `stl-thumbnailer.sh` wins. The old gcode script fails on bgcode with `UnicodeDecodeError` in `lines = f.read()`. Move the old copies away, restart tumbler and clear `~/.cache/thumbnails/fail` |
| Thunar shows thumbnails at all | Edit → Preferences → Display → Show thumbnails: *Always* or *Local files only* |
| Earlier failures are cached | `rm -rf ~/.cache/thumbnails/fail`, then restart tumbler |
| See errors | `journalctl --user -b \| grep Thumbnailer1` shows the output of the tumbler started by Thunar, including the full path of the script that ran; or run tumbler in foreground (see [Testing if it works](#testing-if-it-works)). Lines starting with `gcode:` come from the script |

<!-- markdownlint-enable MD013 -->

## Building bgcode

Static `bgcode` binaries are built with [Task](https://taskfile.dev) from the
libbgcode commit pinned in `Taskfile.yml`; results land in `dist/`.

- `task bgcode:build` - host platform via Docker buildx,
  `task bgcode:build PLATFORM=linux/arm/v7` for another one
- `task bgcode:build:all` - linux amd64, 386, arm/v6, arm/v7 and arm64
- `task qemu:setup` - register QEMU binfmt, needed for ARM builds on x86 hosts
- `task bgcode:build:macos` - native macOS build (`MACOS_ARCH=arm64|x86_64`),
  needs cmake and git
- `task bgcode:test BIN=dist/bgcode-linux-amd64` - convert a test file with a binary
- `task py:test` - test the Python thumbnailer (needs [uv](https://docs.astral.sh/uv/))
- `task bgcode:bin:test` - test the bgcode binary route end to end

Linux builds need Docker with buildx. Test files are downloaded from libbgcode
into `testdata/`.

## Licenses

`gcode-thumbnail-tool`, `pybgcode-jneilliii` and libbgcode are AGPL-3.0. They are
installed from PyPI or downloaded and built from source, not vendored in this repository.

## Testing if it works

```shell
thunar -q
pkill tumblerd
/usr/lib/x86_64-linux-gnu/tumbler-1/tumblerd
```

and then open Thunar and go to directory to see if it gets thumbnails
or other messages in the console:

<!-- markdownlint-disable MD013 -->

```text
gcode: Thumbnail saved: /tmp/tumbler-XJR2SF2.png
3mf: Processing "/home/kaszpir/.local/bin/3mf-thumbnailer.py", "/home/kaszpir/prusa/gridfinity/Gridfinity Pressure Fit Jig - Tight Tolerance.3mf", "/tmp/tumbler-XPH32F2.png"
3mf: File 'Metadata/thumbnail.png' doesn't exist inside the archive

```
<!-- markdownlint-enable MD013 -->

You can also run scripts directly.

```shell
3mf-thumbnailer.py empty.3mf empty.png
```

```text
3mf: Processing "/home/kaszpir/.local/bin/3mf-thumbnailer.py", "empty.3mf", "empty.png"
3mf: File extracted successfully
```

## Todo

- 3mf extract models and generate preview from it, PrusaSlicer can extract it
  but have to deal with multiple models somehow
- pass extracted gcode via gcode2png if thumbnail is missing
