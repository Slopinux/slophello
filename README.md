# slophello

The first Slopinux program. Prints `Slopinux slophello: boot ok` and exits
successfully (`--fail` exits 1). When used as PID 1 it powers off the guest.
Extracted from `Slopinux/slopinux:slophello` with its original history.

## Build and test on x86_64 Linux

```sh
make check
make run-tests
make release
```

This needs GCC, binutils, make, Python 3.11, curl and, for `make run-tests`, QEMU and a Linux
kernel image (`KERNEL=...`). make downloads the Slopinux SDK that `sdk.lock` pins by its
SHA-256: the C library, the build rules, the ELF audit and `spam`. The recipe in `recipe/`
builds the same source with the `slopcc` package on Slopinux.

CI is `component.yml` of `Slopinux/slopinux`, pinned to a commit. It runs the three commands
in the container that built the SDK. Another compiler can give a working program with
different bytes.

To use another SDK, change the SHA-256 and the URL in `sdk.lock` and run `make clean`.

The Makefile is the one that all component repositories share. It comes from
`scripts/component-repository/` in `Slopinux/slopinux`; what only slophello needs is in
`settings.mk`. There is no version in the files: `make VERSION=1.0.2 release` writes that
version, and CI takes it from the tag.

## Release

Push a new `vMAJOR.MINOR.PATCH` tag on a reviewed `main` commit. CI builds and tests that
version, tries the release with throwaway keys and keeps the unsigned files as
`release.tar` in the artifact `release`. It holds no signing key. An owner checks and signs
them on their own computer and publishes them, as
[LIVE-REPO.md](https://github.com/Slopinux/slopinux/blob/main/docs/spam/LIVE-REPO.md#publishing)
describes. Clients need the `slopcc` package on the same channel to build from the recipe.
Never use a tag twice.

```sh
spam repo add dev https://spam.piwo.ovh/dev --root-sha256 c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1 --ca ~/gts-root-r4.pem
spam install slophello
```

Use a regular file containing the trusted GTS Root R4 certificate. If `dev`
is already configured, run `spam update` instead of adding it again.
