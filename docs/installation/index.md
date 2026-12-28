# Giga Dictate: Installation

[en](https://netsvetoch.github.io/giga-dictate/installation/)

Set up Russian voice typing on COSMIC. Choose the package for your system from GitHub Releases. Run only the matching install command in a folder containing one version.

[GitHub Releases](https://github.com/netsvetoch/giga-dictate/releases/latest)

## Pop!_OS 26.04 (amd64)

Choose the .deb file.

```sh
sudo apt install ./giga-dictate_*_amd64.deb
```

## Arch Linux (x86_64)

Choose the binary package ending in .pkg.tar.zst.

```sh
sudo pacman -U ./giga-dictate-bin-*.pkg.tar.zst
```

## Start the user service

On either system, allow several GB of free space. Stay online while the service downloads about 486 MB of model files on first start. Run these commands without sudo.

```sh
systemctl --user daemon-reload
systemctl --user enable --now giga-dictate.service
```

## Set up COSMIC

Open GigaAM 4 in the launcher for settings. Add the GigaAM 4 panel applet for history and server controls. Create a custom keyboard shortcut for the command below.

```sh
giga-dictate
```

## Sources · e1ef228 · 2026-12-28

[README.md](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/README.md) · [site/src/Page.tsx](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/site/src/Page.tsx) · [local_server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/local_server.py) · [packaging/giga-dictate.service](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate.service)
