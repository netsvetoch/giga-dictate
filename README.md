# Giga Dictate

[Website](https://netsvetoch.github.io/giga-dictate/) · [Сайт на русском](https://netsvetoch.github.io/giga-dictate/ru/)

[Documentation](https://netsvetoch.github.io/giga-dictate/installation/) · [FAQ](https://netsvetoch.github.io/giga-dictate/faq/) · [Local API](https://netsvetoch.github.io/giga-dictate/api/) · [OpenAPI](https://netsvetoch.github.io/giga-dictate/openapi.json) · [llms.txt](https://netsvetoch.github.io/giga-dictate/llms.txt)

[Инструкции](https://netsvetoch.github.io/giga-dictate/ru/installation/) · [Вопросы и ответы](https://netsvetoch.github.io/giga-dictate/ru/faq/) · [Локальный API](https://netsvetoch.github.io/giga-dictate/ru/api/)

The original Giga Dictate code is available under the [MIT License](LICENSE).
Third-party libraries, assets and model files retain their own terms.

Dictate Russian text on the COSMIC desktop with GigaAM 4. Speech recognition runs locally on your CPU. A panel applet gives you access to recording, transcript history, and settings.

Optional translation can send recognized text to the provider you configure. Leave translation disabled to keep transcripts local.

## Install on Pop!_OS 26.04 (amd64)

Download the `.deb` from [GitHub Releases](https://github.com/netsvetoch/giga-dictate/releases/latest). Open it in your package installer, or run this from the download folder with just the desired version present:

```sh
sudo apt install ./giga-dictate_*_amd64.deb
systemctl --user daemon-reload
systemctl --user enable --now giga-dictate.service
```

The first start downloads about 486 MB of model files to `~/.cache/gigaam`. The package includes Python and CPU inference libraries. Allow several gigabytes of free space.

- Open **GigaAM 4** in the application launcher for settings. Add **GigaAM 4** to your COSMIC panel for history and server controls.
- For direct dictation, assign `giga-dictate` to a custom keyboard shortcut. Press once to record and again to stop. The command uses the microphone for up to 28 seconds and replaces your clipboard to paste the result. It loads its own model and runs independently of the server.
- For a transcription client, use `http://127.0.0.1:8765/v1` and model `gigaam-v4`. The API accepts requests from local programs without authentication.

## Application updates

Starting with your next desktop login, the `.deb` checks GitHub Releases five minutes after login and daily while signed in. Checks send no audio or transcripts. To disable background checks, run `systemctl --user mask --now giga-dictate-update.timer`.

Open **GigaAM 4 → Preferences → Application updates** to check manually or install a newer version. Approve the system prompt to download the package and verify it against GitHub's SHA-256 digest before installation. Sign out and back in to reload the panel and server. Source builds do not update themselves.

## Development

Source builds use `~/.local/share/giga-dictate` and a Python environment in `venv/`. The packaged application uses `/usr/lib/giga-dictate` instead.

- Python handles recording, recognition, and translation. Local recognition uses PyTorch and `gigaam`.
- The Rust applet and settings window live in `applet/` and use libcosmic. Desktop launchers expect `giga-panel` and `giga-settings` on your session's `PATH`.
- Desktop integration uses tools including `pw-record`, `wl-copy`, `wtype`, and `notify-send`.

Run the Python tests from the project root with `python -m unittest discover`. Build the desktop components with `cargo build --manifest-path applet/Cargo.toml --locked`.

## Releases

Update [CHANGELOG.md](CHANGELOG.md) before tagging a release. The About page renders this Markdown offline and displays the version passed to `packaging/build.sh`. Use absolute HTTPS links for release notes.

Push a version tag in `vMAJOR.MINOR.PATCH` format, for example `v1.0.1`. GitHub Actions builds and tests the amd64 package before creating a release with the `.deb` and its SHA-256 checksum. Publishing a release manually with the same tag format also triggers packaging. Use the tag-first approach so downloads are ready when the release becomes visible.
