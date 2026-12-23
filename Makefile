# Builds, tests and prepares releases of slophello with the Slopinux SDK that sdk.lock pins.
#
#   make             build and audit build/bin/slophello
#   make check       and run it on this host
#   make run-tests   boot it as PID 1 in QEMU (KERNEL=... for another kernel)
#   make release     write the unsigned release VERSION=X.Y.Z to build/release and try it with
#                    throwaway keys, also as an update from version 0.0.0
#   make clean       remove build/ and sdk/; needed before another release or SDK

VERSION ?= 0.0.1

.PHONY: all check run-tests release clean
all:

# sdk.lock is one line: the SHA-256 and the URL of the archive. make fetches it if there is
# no sdk/ and then starts again. tar -m: the times in the archive are 0.
sdk/sdk.mk: sdk.lock
	@set -eu; \
	if [ -e sdk ]; then echo "sdk/ is older than sdk.lock: run make clean" >&2; exit 1; fi; \
	read -r sum url <sdk.lock; file="build/$${url##*/}"; mkdir -p build; \
	if [ ! -e "$$file" ]; then \
	    curl --fail --silent --show-error --location --proto '=https' --output "$$file" "$$url"; \
	fi; \
	echo "$$sum  $$file" | sha256sum --check --strict --quiet; \
	tar -xzmf "$$file"

ifneq ($(MAKECMDGOALS),clean)
include sdk/sdk.mk
endif

# make reads this part when sdk/ is there.
ifneq ($(BUILD),)
include slophello/vars.mk
include slophello/rules.mk
$(eval $(call BOOT_INIT,slophello,Slopinux slophello: boot ok))

all: $(SLOPHELLO_AUDIT)

check: $(SLOPHELLO_AUDIT)
	@BUILD="$(BUILD)" scripts/tests/slophello-test.sh

run-tests: boot-test-slophello

FILES := --sources LICENSE slophello/slophello.c --programs bin/slophello=build/bin/slophello
release: $(SLOPHELLO_AUDIT)
	@$(PYTHON) sdk/release.py prepare recipe 0.0.0 build/previous $(FILES)
	@$(PYTHON) sdk/release.py prepare recipe $(VERSION) build/release $(FILES)
	@$(PYTHON) sdk/release.py try build/release sdk/bin/spam --previous build/previous
endif

clean:
	rm -rf build sdk
