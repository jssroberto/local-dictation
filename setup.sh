#!/bin/bash
set -e

BASE_DIR="/home/jssroberto/Documents/Projects/local-dictation"

command_exists() {
    command -v "$1" &> /dev/null
}

check_dependency() {
    local cmd="$1"
    local pkg="$2"
    
    if ! command_exists "$cmd"; then
        echo "Dependency missing: '$cmd' (provided by $pkg)"
        MISSING_PACKAGES+=("$pkg")
    fi
}

install_fedora_packages() {
    if [ ${#MISSING_PACKAGES[@]} -eq 0 ]; then
        echo "All system-level CLI dependencies are already installed."
        return 0
    fi

    echo "The following required system packages are missing: ${MISSING_PACKAGES[*]}"
    read -p "Would you like to install them now? (requires sudo authorization) [Y/n] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]] || [ -z "$REPLY" ]; then
        sudo dnf install -y "${MISSING_PACKAGES[@]}"
    else
        echo "Skipping package installation. Note that the tool may not work correctly without these."
    fi
}

verify_and_install_dependencies() {
    if [ ! -f /etc/os-release ]; then
        echo "Could not detect Linux distribution. Please ensure arecord, pw-play, wtype, and wl-clipboard are installed."
        return 0
    fi

    . /etc/os-release
    if [ "$ID" != "fedora" ]; then
        echo "Non-Fedora system detected ($NAME). Please ensure arecord, pw-play, wtype, and wl-clipboard are installed."
        return 0
    fi

    echo "Fedora system detected."
    
    MISSING_PACKAGES=()
    check_dependency "arecord" "alsa-utils"
    check_dependency "pw-play" "pipewire-utils"
    check_dependency "wtype" "wtype"
    check_dependency "wl-copy" "wl-clipboard"
    
    install_fedora_packages
}

echo "Starting dictation tool environment setup..."

verify_and_install_dependencies

if ! command_exists "uv" && [ ! -f "$HOME/.local/bin/uv" ]; then
    echo "uv modern Python package manager not found. Installing locally to ~/.local/bin/..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
else
    echo "uv package manager is already available."
    export PATH="$HOME/.local/bin:$PATH"
fi

export PATH="$HOME/.local/bin:$PATH"

if [ ! -f "$BASE_DIR/pyproject.toml" ]; then
    echo "Initializing PEP-621 compliant Python project in $BASE_DIR..."
    uv init --app --no-workspace "$BASE_DIR"
    rm -f "$BASE_DIR/hello.py"
fi

echo "Installing high-performance faster-whisper dependency..."
uv add --project "$BASE_DIR" faster-whisper

echo "Invoking local Whisper model pre-caching..."
uv run --project "$BASE_DIR" python3 "$BASE_DIR/cache_model.py"

echo "Making shell scripts executable..."
chmod +x "$BASE_DIR/toggle_dictation.sh"
chmod +x "$BASE_DIR/setup.sh"

echo "Configuring GNOME Custom Keyboard Shortcut..."
python3 "$BASE_DIR/set_shortcut.py"

echo "Success: Local dictation tool setup is complete!"
