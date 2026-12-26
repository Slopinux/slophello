# What sdk/component.mk has to know about slophello.

# The tag of a release is its version: CI runs `make VERSION=X.Y.Z release` for vX.Y.Z. slophello
# does not print one, so there is no other place. Without VERSION this is only a trial.
RELEASE_VERSION  := $(or $(VERSION),0.0.1)
RELEASE_PROGRAMS := slophello
RELEASE_SOURCES  := LICENSE $(wildcard slophello/*.[ch])

$(eval $(call BOOT_INIT,slophello,Slopinux slophello: boot ok))

# What the shared Makefile must do with another BUILD, a changed sdk.lock and a broken download.
CHECK_TARGETS += makefile-test
.PHONY: makefile-test
makefile-test: $(SLOPHELLO_AUDIT)
	@$(PYTHON) scripts/tests/makefile-test.py $(BUILD)
