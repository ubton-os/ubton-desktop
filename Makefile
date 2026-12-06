PACKAGE := ubton-desktop
VERSION ?= 1.0.0

.PHONY: all build assets lint check clean install

all: build

build:
	dpkg-buildpackage -b -us -uc

assets:
	python3 tools/generate-assets.py

lint:
	shellcheck files/usr/bin/* files/usr/lib/ubton/* debian/postinst
	python3 -m py_compile tools/generate-assets.py

check: lint
	@test -x files/usr/bin/ubton-session
	@test -s files/usr/share/xsessions/ubton.desktop
	@test -s files/usr/share/plymouth/themes/ubton/ubton.plymouth
	@test -s files/boot/grub/themes/ubton/theme.txt
	@test -s files/usr/share/ubton/startpage/index.html
	@echo "layout ok"

install: build
	sudo apt-get install -y ../$(PACKAGE)_$(VERSION)-1_all.deb

clean:
	dh_clean || true
	rm -rf debian/.debhelper debian/$(PACKAGE) debian/files \
	       debian/debhelper-build-stamp debian/*.substvars debian/*.debhelper.log
