#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

readonly APP_DIR="$HOME/.local/share/ph"
readonly LAUNCHER="$HOME/.local/bin/ph"

if [[ ! -f "$HOME/.config/sms/config.json" ]]; then
    printf 'Pair the phone first with ../sms/install.sh\n' >&2
    exit 1
fi

mkdir -p "$APP_DIR" "$(dirname -- "$LAUNCHER")"
cp ph.py codes.py pay.py device.py screen.py transfer.py ../sms/linux/client.py "$APP_DIR/"
printf '%s\n' '#!/usr/bin/env bash' \
    'exec /usr/bin/python3 "$HOME/.local/share/ph/ph.py" "$@"' >"$LAUNCHER"
chmod +x "$LAUNCHER"
printf 'Installed. Run: ph code\n'
