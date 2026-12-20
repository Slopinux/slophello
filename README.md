# slophello

The first Slopinux program. Prints `Slopinux slophello: boot ok` and exits
successfully (`--fail` exits 1). When used as PID 1 it powers off the guest.
Extracted from `Slopinux/slopinux:slophello` with its original history.

## Build and test on x86_64 Linux

```sh
git clone https://github.com/Slopinux/slopinux.git build/sdk
git -C build/sdk checkout 9a9de1cbe9236c1d91c7ca39d5590c6d886f88aa
install -m644 slophello.c build/sdk/slophello/slophello.c
make -C build/sdk audit-slophello slophello-test
```

## Release

Push a new `vMAJOR.MINOR.PATCH` tag on a reviewed `main` commit. CI checks the
ELF, banner and exit codes. A separate runner signs the tested binary using
the `dev` environment's package key and attaches the `.slpkg` to a GitHub
Release. The SPAM publisher independently imports signed releases into `dev`.
Never reuse a tag or upload repository keys to Actions.

```sh
spam repo add dev https://spam.piwo.ovh/dev --root-sha256 c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1 --ca ~/gts-root-r4.pem
spam install slophello
```

Use a regular file containing the trusted GTS Root R4 certificate. If `dev`
is already configured, run `spam update` instead of adding it again.
