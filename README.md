# Giga Dictate

Dictate Russian text on the COSMIC desktop with GigaAM 4. Speech recognition runs locally on your CPU. A panel applet gives you access to recording, transcript history, and settings.

Optional translation can send recognized text to the provider you configure. Leave translation disabled to keep transcripts local.

## Development

This is a development snapshot for Linux with Wayland and PipeWire. It assumes a local setup in `~/.local/share/giga-dictate`. The Python environment, model weights, and system utilities are excluded from Git.

- Python handles recording, recognition, and translation. Local recognition uses PyTorch and `gigaam`.
- The Rust applet and settings window live in `applet/` and use libcosmic. Desktop launchers expect `giga-panel` and `giga-settings` on your session's `PATH`.
- Desktop integration uses tools including `pw-record`, `wl-copy`, `wtype`, and `notify-send`.

Run the Python tests from the project root with `python -m unittest discover`. Build the desktop components with `cargo build --manifest-path applet/Cargo.toml --locked`.
