import sys
import os
import json
import subprocess
import shutil
import time

def get_wtype_path():
    return shutil.which("wtype")

def show_notification(text, transient=True):
    if shutil.which("notify-send"):
        preview = text[:60] + "..." if len(text) > 60 else text
        cmd = ["notify-send", "-a", "Dictation", "🎙️ Dictation", preview]
        if transient:
            cmd += ["-h", "int:transient:1"]
        subprocess.run(cmd, check=False)

def main():
    if len(sys.argv) < 2:
        print("Usage: transcribe.py <audio_path>", file=sys.stderr)
        sys.exit(1)
        
    audio_path = sys.argv[1]
    if not os.path.exists(audio_path):
        print(f"Error: Audio file not found at {audio_path}", file=sys.stderr)
        sys.exit(1)
        
    # Locate configuration file
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, "config.json")
    
    config = {}
    if os.path.exists(config_path):
        try:
            with open(config_path, "r") as f:
                config = json.load(f)
        except Exception as e:
            print(f"Warning: Failed to load config.json: {e}", file=sys.stderr)
            
    # Extract config values
    model_size = config.get("model_size", "small")
    device = config.get("device", "cpu")
    compute_type = config.get("compute_type", "int8")
    
    feedback = config.get("feedback", {})
    feedback_type = feedback.get("type", "sound")
    feedback_transient = feedback.get("transient", True)
    
    typing = config.get("typing", {})
    typing_backend = typing.get("backend", "auto")
    fallback_to_clipboard = typing.get("fallback_to_clipboard", True)
    
    # 1. Perform Transcription using faster-whisper
    try:
        from faster_whisper import WhisperModel
        
        # Load pre-cached Whisper model on Zen 5 CPU
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
        
        # Decode WAV
        segments, info = model.transcribe(audio_path, beam_size=5)
        
        transcription_parts = [segment.text for segment in segments]
        text = "".join(transcription_parts).strip()
        
        if not text:
            print("Warning: Transcription was empty.", file=sys.stderr)
            sys.exit(0)
            
    except Exception as e:
        print(f"❌ Error during Whisper ASR: {e}", file=sys.stderr)
        sys.exit(1)
        
    # 2. Copy output to clipboard using Wayland native 'wl-copy'
    copied = False
    if shutil.which("wl-copy"):
        try:
            subprocess.run(["wl-copy"], input=text, text=True, check=True)
            copied = True
        except Exception as e:
            print(f"Warning: wl-copy clipboard sync failed: {e}", file=sys.stderr)
            
    # 3. Inject text via wtype virtual keyboard simulation (Wayland standard)
    typed = False
    wtype_path = get_wtype_path()
    
    if typing_backend == "wtype" or (typing_backend == "auto" and wtype_path):
        if wtype_path:
            try:
                # Pro Tip: Small delay allows OS to return window focus to the editor
                time.sleep(0.18)
                # Type text directly into the focused window
                subprocess.run([wtype_path, "-"], input=text, text=True, check=True)
                typed = True
            except Exception as e:
                print(f"Warning: wtype keyboard typing simulation failed: {e}", file=sys.stderr)
        else:
            print("Warning: wtype not found in system PATH.", file=sys.stderr)
            
    # 4. Emit desktop notifications if requested
    if feedback_type == "notify" or feedback_type == "both":
        if typed:
            show_notification(text, transient=feedback_transient)
        elif fallback_to_clipboard:
            if shutil.which("notify-send"):
                preview = text[:60] + "..." if len(text) > 60 else text
                msg = f"Copied: \"{preview}\""
                cmd = ["notify-send", "-a", "Dictation", "📋 Clipboard", msg]
                if feedback_transient:
                    cmd += ["-h", "int:transient:1"]
                subprocess.run(cmd, check=False)
            
    # Log transcription output to stdout
    print(f"Transcribed Text: {text}")

if __name__ == "__main__":
    main()
