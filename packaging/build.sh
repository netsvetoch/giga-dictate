#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=${1#v}
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
[[ $(dpkg --print-architecture) == amd64 ]]
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
root=$work/pkg
app=$root/usr/lib/giga-dictate
mkdir -p "$app" "$root/DEBIAN" dist

GIGA_VERSION="$version" GIGA_RUNTIME=/usr/lib/giga-dictate cargo build --locked --manifest-path applet/Cargo.toml
for exe in giga-panel giga-settings; do
    install -Ds "applet/target/debug/$exe" "$root/usr/bin/$exe"
done
install -Dm755 packaging/giga-dictate "$root/usr/bin/giga-dictate"
install -Dm644 applet/*.desktop -t "$root/usr/share/applications"
install -Dm644 packaging/*.metainfo.xml -t "$root/usr/share/metainfo"
install -Dm644 applet/*.svg -t "$root/usr/share/icons/hicolor/scalable/apps"
install -Dm644 packaging/giga-dictate.service -t "$root/usr/lib/systemd/user"
units=$root/usr/lib/systemd/user
install -m644 packaging/giga-dictate-update.{service,timer} "$units/"
mkdir -p "$units/graphical-session.target.wants"
ln -s ../giga-dictate-update.timer "$units/graphical-session.target.wants/"
install -Dm644 provider-assets/LICENSE-* -t "$root/usr/share/doc/giga-dictate"
install -Dm644 LICENSE "$root/usr/share/doc/giga-dictate/copyright"
install -m644 backend.py server.py local_server.py transcripts.py translation.py \
    settings_bridge.py model_list.py poe_account.py dictate.py updates.py "$app/"

uv python install 3.12 --install-dir "$work/python" --no-bin
mv "$(realpath "$work/python/cpython-3.12-linux-x86_64-gnu")" "$app/venv"
py=$app/venv/bin/python
uv pip install --python "$py" --target "$app/venv/lib/python3.12/site-packages" \
    --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match \
    -r packaging/requirements.txt
"$py" -EsB -m unittest discover
(cd "$app" && XDG_RUNTIME_DIR="$work" "$py" -EsB -c 'import backend, gigaam, torchaudio, torch; assert not torch.version.cuda')
chmod -R a+rX "$root/usr"
cat > "$root/DEBIAN/control" <<EOF
Package: giga-dictate
Version: $version
Architecture: amd64
Maintainer: netsvetoch <55246906+netsvetoch@users.noreply.github.com>
Installed-Size: $(du -sk "$root/usr" | cut -f1)
Depends: libc6 (>= 2.39), libgcc-s1, libstdc++6, libxkbcommon0, libwayland-client0, libfontconfig1, libegl1, libgomp1, ffmpeg, wl-clipboard, pipewire-bin, libnotify-bin, wtype, ca-certificates, systemd, xdg-utils, python3, pkexec, apt
Homepage: https://github.com/netsvetoch/giga-dictate
Description: Local Russian speech recognition for the COSMIC desktop
 Includes GigaAM settings, a panel applet and a CPU transcription server.
EOF
cd dist
deb=giga-dictate_${version}_amd64.deb
dpkg-deb --root-owner-group -Zzstd -z5 --build "$root" "$deb"
dpkg-deb --info "$deb"
sha256sum "$deb" > "$deb.sha256"
