#!/usr/bin/env bash
# Optional gaming-user service. No sudo, listener, or debug port enablement.
set -eu
[[ $(id -u) != 0 ]] || { echo "Run as the gaming user, not root"; exit 1; }
command -v node >/dev/null
node -e 'if(typeof WebSocket!=="function")process.exit(1)'
src=$(cd -- "$(dirname -- "$0")" && pwd)
dest="$HOME/.local/share/aurora-home-control"
unit="$HOME/.config/systemd/user/aurora-home-control.service"
if [[ -L "$dest" || -L "$unit" ]]; then echo "Unsafe symlink"; exit 1; fi
mkdir -p -- "$dest" "$(dirname -- "$unit")"
chmod 700 "$dest"
for f in home-center.js user_controls.py main.py user-bridge.mjs gaming-sleep.mjs; do install -m 600 -- "$src/$f" "$dest/$f"; done
nodepath=$(command -v node)
cat > "$unit" <<EOF
[Unit]
Description=Aurora Home Control Center user bridge
[Service]
Type=simple
ExecStart=$nodepath %h/.local/share/aurora-home-control/user-bridge.mjs
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now aurora-home-control.service
systemctl --user restart aurora-home-control.service
