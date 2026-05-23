#!/bin/bash
# -----------------------------------------------------------------------------
# toggle_dictation.sh - System-Wide Voice Dictation Controller (Wayland / local)
# -----------------------------------------------------------------------------
set -e

# Local directories
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
CONFIG_FILE="$DIR/config.json"
PID_FILE="/tmp/dictation.pid"
AUDIO_FILE="/tmp/dictation.wav"

# Centralized config reader helper utilizing Python
get_config() {
    python3 -c "
import json, sys
try:
    with open('$CONFIG_FILE') as f:
        data = json.load(f)
    keys = '$1'.split('.')
    val = data
    for k in keys:
        val = val[k]
    if isinstance(val, bool):
        print('true' if val else 'false')
    else:
        print(val)
except Exception:
    print('')
"
}

# Read config options
FEEDBACK_TYPE=$(get_config "feedback.type")
START_SOUND=$(get_config "feedback.start_sound")
STOP_SOUND=$(get_config "feedback.stop_sound")

# Resolve relative sound paths to script installation directory
if [ -n "$START_SOUND" ] && [[ "$START_SOUND" != /* ]]; then
    START_SOUND="$DIR/$START_SOUND"
fi
if [ -n "$STOP_SOUND" ] && [[ "$STOP_SOUND" != /* ]]; then
    STOP_SOUND="$DIR/$STOP_SOUND"
fi

SAMPLE_RATE=$(get_config "audio.sample_rate")
CHANNELS=$(get_config "audio.channels")
FORMAT=$(get_config "audio.format")
DEVICE_NAME=$(get_config "audio.device_name")

# Fallback defaults if config reading fails
[ -z "$SAMPLE_RATE" ] && SAMPLE_RATE=16000
[ -z "$CHANNELS" ] && CHANNELS=1
[ -z "$FORMAT" ] && FORMAT="S16_LE"
[ -z "$DEVICE_NAME" ] && DEVICE_NAME="default"

if [ ! -f "$PID_FILE" ]; then
    # -------------------------------------------------------------------------
    # ACTION: START RECORDING
    # -------------------------------------------------------------------------
    
    # 1. Play start chime (synchronous so they know when to speak)
    if [ "$FEEDBACK_TYPE" = "sound" ] || [ "$FEEDBACK_TYPE" = "both" ]; then
        if [ -f "$START_SOUND" ] && command -v pw-play &> /dev/null; then
            pw-play "$START_SOUND" || true
        fi
    fi
    
    # 2. Clean up any previous temp/split WAV files to free up RAM/disk space
    rm -f /tmp/dictation*.wav

    # 3. Launch arecord in background capturing native Whisper PCM audio with a safety limit of 10 minutes (600 seconds)
    arecord -d 600 -D "$DEVICE_NAME" -f "$FORMAT" -c "$CHANNELS" -r "$SAMPLE_RATE" "$AUDIO_FILE" &> /dev/null &
    ARECORD_PID=$!
    
    # 4. Store the background recorder PID
    echo "$ARECORD_PID" > "$PID_FILE"
    
else
    # -------------------------------------------------------------------------
    # ACTION: STOP RECORDING & TRANSCRIBE
    # -------------------------------------------------------------------------
    
    # 1. Gracefully terminate arecord to close the WAV header correctly
    ARECORD_PID=$(cat "$PID_FILE")
    rm -f "$PID_FILE"
    
    if kill -0 "$ARECORD_PID" 2>/dev/null; then
        kill -2 "$ARECORD_PID" 2>/dev/null  # SIGINT (closes ALSA WAV cleanly)
        # Bounded wait for arecord to exit
        wait "$ARECORD_PID" 2>/dev/null || true
    fi
    
    # 2. Play stop chime in background to give immediate audio feedback
    if [ "$FEEDBACK_TYPE" = "sound" ] || [ "$FEEDBACK_TYPE" = "both" ]; then
        if [ -f "$STOP_SOUND" ] && command -v pw-play &> /dev/null; then
            pw-play "$STOP_SOUND" &
        fi
    fi
    
    # 3. Invoke high-performance ASR transcriber using uv environment
    # Using export PATH ensures ~/.local/bin/uv is resolvable
    export PATH="$HOME/.local/bin:$PATH"
    
    if [ -f "$AUDIO_FILE" ] && [ -s "$AUDIO_FILE" ]; then
        uv run --project "$DIR" python3 "$DIR/transcribe.py" "$AUDIO_FILE"
    fi
fi
