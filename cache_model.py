import json
import os
import sys

def main():
    # Load configuration
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, "config.json")
    
    if not os.path.exists(config_path):
        print(f"Error: config.json not found at {config_path}", file=sys.stderr)
        sys.exit(1)
        
    with open(config_path, "r") as f:
        config = json.load(f)
        
    model_size = config.get("model_size", "small")
    device = config.get("device", "cpu")
    compute_type = config.get("compute_type", "int8")
    
    print(f"🎙️ Pre-caching Whisper model '{model_size}' (Device: {device}, Precision: {compute_type})...")
    print("This will download the model weights to ~/.cache/huggingface/ and may take a moment on first run.")
    
    try:
        from faster_whisper import WhisperModel
        # Instantiating WhisperModel downloads and caches the model weights automatically if not present
        _ = WhisperModel(model_size, device=device, compute_type=compute_type)
        print("✅ Success: Model weights successfully cached locally!")
    except Exception as e:
        print(f"❌ Error during model pre-caching: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
