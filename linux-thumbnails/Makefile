.PHONY: install 3mf gcode stl bgcode bgcode-mime bgcode-bin kill_thunar

# architecture suffix of prebuilt bgcode binaries in dist/ (see Taskfile.yml)
BGCODE_ARCH := $(shell uname -m | sed -e 's/^x86_64$$/amd64/' -e 's/^aarch64$$/arm64/' -e 's/^i[3-6]86$$/386/' -e 's/^armv\([67]\)l$$/armv\1/')

install: 3mf gcode bgcode stl kill_thunar

## kill thunar (and tublerd which is auto spawned with it)
kill_thunar:
	thunar -q

# install mimetype for 3mf files, 3mf thumbnail extration script
# assign 3mf thumbnail with given thumbnail generator
3mf:
	mkdir -p ~/.local/share/mime/packages/
	cp -f 3mf/application-x-3mf.xml ~/.local/share/mime/packages/application-x-3mf.xml
	update-mime-database ~/.local/share/mime

	mkdir -p ~/.local/bin
	cp -f 3mf/3mf-thumbnailer.py ~/.local/bin/3mf-thumbnailer.py
	chmod +x ~/.local/bin/3mf-thumbnailer.py

	mkdir -p ~/.local/share/thumbnailers/
	cp -f 3mf/3mf.thumbnailer ~/.local/share/thumbnailers/3mf.thumbnailer


# install gcode thumbnail extration script
# assign gcode thumbnail with given thumbnail generator
gcode:
	mkdir -p ~/.local/bin
	cp -f gcode/gcode-with-thumbnail-thumbnailer.py ~/.local/bin/gcode-with-thumbnail-thumbnailer.py
	chmod +x ~/.local/bin/gcode-with-thumbnail-thumbnailer.py

	mkdir -p ~/.local/share/thumbnailers/
	cp -f gcode/gcode.thumbnailer ~/.local/share/thumbnailers/gcode.thumbnailer


# install mimetype for bgcode files
bgcode-mime:
	mkdir -p ~/.local/share/mime/packages/
	cp -f bgcode/application-x-bgcode.xml ~/.local/share/mime/packages/application-x-bgcode.xml
	update-mime-database ~/.local/share/mime


# assign bgcode thumbnail to the gcode thumbnail extraction script (python pybgcode)
bgcode: gcode bgcode-mime
	mkdir -p ~/.local/share/thumbnailers/
	cp -f bgcode/bgcode.thumbnailer ~/.local/share/thumbnailers/bgcode.thumbnailer


# alternative to bgcode target: convert bgcode via bgcode binary, then extract thumbnail from gcode
# uses bgcode from PATH, else installs dist/bgcode-linux-<arch> to ~/.local/bin/bgcode
# replaces the thumbnailer installed by bgcode target (and vice versa)
bgcode-bin: gcode bgcode-mime
	mkdir -p ~/.local/bin ~/.local/share/thumbnailers/
	if command -v bgcode >/dev/null; then \
		echo "bgcode: using $$(command -v bgcode)"; \
	elif [ -f dist/bgcode-linux-$(BGCODE_ARCH) ]; then \
		install -m 0755 dist/bgcode-linux-$(BGCODE_ARCH) ~/.local/bin/bgcode; \
	else \
		echo "dist/bgcode-linux-$(BGCODE_ARCH) missing: run 'task bgcode:build' or download it from the GitHub release" >&2; \
		exit 1; \
	fi
	cp -f bgcode/bgcode-bin-thumbnailer.sh ~/.local/bin/bgcode-bin-thumbnailer.sh
	chmod +x ~/.local/bin/bgcode-bin-thumbnailer.sh
	cp -f bgcode/bgcode-bin.thumbnailer ~/.local/share/thumbnailers/bgcode.thumbnailer


# install stl thumbnail extration script
# assign stl thumbnail with given thumbnail generator
stl:
	mkdir -p ~/.local/bin
	cp -f stl/stl-thumbnailer.sh ~/.local/bin/stl-thumbnailer.sh
	chmod +x ~/.local/bin/stl-thumbnailer.sh

	mkdir -p ~/.local/share/thumbnailers/
	cp -f stl/stl.thumbnailer ~/.local/share/thumbnailers/stl.thumbnailer
