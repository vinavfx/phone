#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

readonly VERSION="3.2"
readonly SHA256="df6cf000447428fcde322022848d655ff0211d98688d0f17cbbf21be9c1272be"
readonly RELEASES="https://github.com/Genymobile/scrcpy/releases/download"
readonly URL="$RELEASES/v$VERSION/scrcpy-linux-x86_64-v$VERSION.tar.gz"
readonly SCRCPY_DIR="$HOME/.local/share/scrcpy"
readonly APP_DIR="$HOME/.local/share/phone-mirror"
readonly LAUNCHER="$HOME/.local/bin/phone-mirror"
readonly DESKTOP_FILE="$HOME/.local/share/applications/phone.desktop"

install_scrcpy() {
    local archive

    if [[ -x "$SCRCPY_DIR/scrcpy" ]]; then
        return
    fi

    archive=$(mktemp)
    curl -fsSL "$URL" -o "$archive"
    printf '%s  %s\n' "$SHA256" "$archive" | sha256sum --check --quiet
    mkdir -p "$SCRCPY_DIR"
    tar -xzf "$archive" --strip-components=1 -C "$SCRCPY_DIR"
    rm -- "$archive"
}

install_app() {
    mkdir -p "$APP_DIR" "$(dirname -- "$LAUNCHER")"
    cp mirror.py wifi.py ../sms/linux/client.py "$APP_DIR/"
    printf '%s\n' '#!/usr/bin/env bash' \
        'exec /usr/bin/python3 "$HOME/.local/share/phone-mirror/mirror.py"' \
        >"$LAUNCHER"
    chmod +x "$LAUNCHER"
}

install_menu_entry() {
    mkdir -p "$(dirname -- "$DESKTOP_FILE")"
    printf '%s\n' \
        '[Desktop Entry]' \
        'Type=Application' \
        'Name=Phone' \
        'Comment=View and control the phone screen' \
        "Exec=$LAUNCHER" \
        "Icon=$SCRCPY_DIR/icon.png" \
        'Terminal=false' \
        'Categories=Utility;' \
        'StartupWMClass=scrcpy' >"$DESKTOP_FILE"
}

main() {
    install_scrcpy
    install_app
    install_menu_entry
    printf 'Installed. Open "Phone" from the menu or run: phone-mirror\n'
}

main "$@"
