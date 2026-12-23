# slophello

The first Slopinux program. Prints `Slopinux slophello: boot ok` and exits
successfully (`--fail` exits 1). When used as PID 1 it powers off the guest.
Extracted from `Slopinux/slopinux:slophello` with its original history.

## Build and test on x86_64 Linux

```sh
git clone https://github.com/Slopinux/slopinux.git build/sdk
git -C build/sdk checkout 450b1d0a8bbcf24770a6407e2d82a9b0023a8509
install -m644 slophello.c build/sdk/slophello/slophello.c
make -C build/sdk audit-slophello slophello-test
make -C build/sdk "$PWD/build/sdk/build/.audit-spam"
python3 -B test_release.py build/sdk 1.0.1
```

CI builds in the container and with the Arch Linux package snapshot of the pinned
Slopinux commit's own CI (GCC 16.2.1). `check_toolchain.py` fails if the two workflows name
different ones, so change them together with the pin. Another compiler can give a working
program with different bytes.

## Release

Push a new `vMAJOR.MINOR.PATCH` tag on a reviewed `main` commit. CI checks the
ELF, banner and exit codes. It packages the binary and recipe twice with
disposable keys, publishes them locally, fetches the recipe and verifies a
binary installation. A separate runner signs both inputs with the `dev`
environment's package key. GitHub Release includes the `.slpkg`, the
digest-named `.slrecipe` and the same source tarball embedded in the recipe.
Before tagging, ensure the independent `dev` publisher supports paired
imports and clients can resolve `slopcc` (including its headers and libraries).
Never reuse a tag or upload repository keys to Actions.

```sh
spam repo add dev https://spam.piwo.ovh/dev --root-sha256 c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1 --ca ~/gts-root-r4.pem
spam install slophello
```

Use a regular file containing the trusted GTS Root R4 certificate. If `dev`
is already configured, run `spam update` instead of adding it again.
