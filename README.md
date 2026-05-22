# 🎙️ local-dictation: Local System-Wide Wayland Voice Dictation

A highly optimized, offline-first, system-wide speech-to-text dictation helper. Built specifically for **Linux Wayland** environments and fully optimized to leverage the native **AVX-512 matrix execution pipelines** of **AMD Zen 5 CPU architectures** (such as the Ryzen 9 9900X).

By pressing a single desktop keyboard shortcut, you can toggle recording, speak your instructions, and have them transcribed in a fraction of a second directly into your active window (e.g., VS Code, terminal, browser) or copied to your clipboard.

---

## 🌟 Key Features

1. **Wayland & System-Wide Integration**: Uses `wtype` (Wayland's native virtual keyboard) to type text directly at your cursor in any active window, with an auto-adaptive fallback to `wl-copy` for the clipboard.
2. **Offline & High Performance**: Powered by `faster-whisper` (utilizing CTranslate2 & Intel oneDNN AVX-512 optimizations). No network latency, no data sent to the cloud, complete privacy.
3. **中央 Centralized Configuration (`config.json`)**: Highly modular. Easily adjust ASR models, audio parameters, paste preferences, or sound alert chimes without refactoring any code.
4. **Eyes-Free System Feedback**: Play subtle, native system alert chimes using PipeWire (`pw-play`) on start and stop, meaning you can dictate without looking at notifications.
5. **Modern 2026 Python Tooling**: Managed entirely via **`uv`**, the ultra-fast Rust-based package manager. No manual virtualenv activations required.

---

## 📂 File Architecture

*   [`config.json`](file:///home/jssroberto/Documents/Projects/local-dictation/config.json): Decentralized parameters for ASR, audio devices, chimes, and virtual pasting.
*   [`toggle_dictation.sh`](file:///home/jssroberto/Documents/Projects/local-dictation/toggle_dictation.sh): Bash toggle manager (gracefully interrupts ALSA recording and manages chimes/PIDs).
*   [`transcribe.py`](file:///home/jssroberto/Documents/Projects/local-dictation/transcribe.py): Headless Python transcriber running inside your `uv` environment.
*   [`cache_model.py`](file:///home/jssroberto/Documents/Projects/local-dictation/cache_model.py): Model pre-caching utility to download weights locally.
*   [`setup.sh`](file:///home/jssroberto/Documents/Projects/local-dictation/setup.sh): Automated build script.

---

## 🛠️ Step 1: Install Paste Capability (Highly Recommended)

Wayland's strict security model prevents arbitrary background scripts from injecting text into other windows. To enable direct pasting into your text editor, you should install the `wtype` virtual keyboard tool:

```bash
# On Fedora / Red Hat:
sudo dnf install -y wtype
```
*If `wtype` is not installed, the tool seamlessly operates in **Clipboard Mode**, copying your text to the clipboard and sending a notification for manual paste (`Ctrl+V`).*

---

## ⚙️ Step 2: Customizing Your Configuration

Edit the [`config.json`](file:///home/jssroberto/Documents/Projects/local-dictation/config.json) file to customize the behavior:

*   **ASR Accuracy vs Speed**:
    *   `"model_size": "small"` (Default - 244M params, **~0.4s** CPU decode time. Excellent speed/accuracy balance).
    *   `"model_size": "base"` (74M params, **~0.2s** CPU decode time. Blazing fast, great for simple system commands).
    *   `"model_size": "large-v3-turbo"` (809M params, **~1.5s** CPU decode time. Highly precise for long technical paragraphs).
*   **System Alert Sounds**: Customize or disable audio alert paths under the `"feedback"` section.

---

## ⌨️ Step 3: Mapping the Global Keyboard Shortcut

To trigger dictation system-wide using a hotkey in **GNOME Fedora 43**:

1. Open your system **Settings** panel.
2. Select **Keyboard** from the sidebar, then click **View and Customize Shortcuts** (under *Keyboard Shortcuts*).
3. Scroll to the bottom and select **Custom Shortcuts**.
4. Click the **+** (Add) button:
   *   **Name**: `Voice Dictation`
   *   **Command**: `/home/jssroberto/Documents/Projects/local-dictation/toggle_dictation.sh`
   *   **Shortcut**: Press your shortcut key combination (we recommend `Super+D` or `Super+V`).
5. Click **Add**.

---

## 🎙️ How to Use It

1. Position your cursor in any text editor, terminal, or text input box.
2. Press your shortcut (e.g., `Super+D`). You will hear a premium melodic opening chime (`confirmation-002.mp3`).
3. Speak your instructions or text naturally.
4. Press the shortcut (e.g., `Super+D`) again. You will hear a light closing chime (`question-002.mp3`).
5. The audio is transcribed locally and **immediately typed** directly at your cursor!

## 🔊 Troubleshooting: Silent Chimes on Bluetooth / HDMI

If you use a wireless Bluetooth headset or HDMI audio, alert chimes might be silent in normal use due to WirePlumber's aggressive default 5-second power-saving suspension timeout.

### Step 1: Apply the configuration override
```bash
mkdir -p ~/.config/wireplumber/wireplumber.conf.d/
cat << 'EOF' > ~/.config/wireplumber/wireplumber.conf.d/51-disable-suspension.conf
wireplumber.profiles = {
  main = {
    hooks.node.suspend = disabled
  }
}
EOF
```

### Step 2: Restart WirePlumber
```bash
systemctl --user restart wireplumber.service
```


