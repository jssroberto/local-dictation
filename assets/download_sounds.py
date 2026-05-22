import os
import json
import base64
import urllib.request
import re

def download_and_decode(sound_name, registry_url, output_path):
    print(f"📥 Fetching registry for '{sound_name}' from {registry_url}...")
    try:
        req = urllib.request.Request(
            registry_url, 
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
        
        # Locate the TypeScript file content containing the base64 audio
        base64_str = None
        for file_info in data.get("files", []):
            content = file_info.get("content", "")
            match = re.search(r'dataUri:\s*["\']data:audio/mpeg;base64,([^"\']+)["\']', content)
            if match:
                base64_str = match.group(1)
                break
                
        if not base64_str:
            print(f"❌ Error: Could not extract base64 audio data for '{sound_name}'.")
            return False
            
        print(f"🔓 Decoding and saving sound asset to {output_path}...")
        audio_bytes = base64.b64decode(base64_str)
        
        # Ensure parent directories exist
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        
        with open(output_path, "wb") as f:
            f.write(audio_bytes)
            
        print(f"✅ Success: '{sound_name}' saved to {output_path}!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to download sound '{sound_name}': {e}")
        return False

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define sound items to fetch
    sounds = [
        {
            "name": "question-002",
            "url": "https://soundcn.xyz/r/question-002.json",
            "output": os.path.join(base_dir, "question-002.mp3")
        },
        {
            "name": "confirmation-002",
            "url": "https://soundcn.xyz/r/confirmation-002.json",
            "output": os.path.join(base_dir, "confirmation-002.mp3")
        }
    ]
    
    success = True
    for s in sounds:
        if not download_and_decode(s["name"], s["url"], s["output"]):
            success = False
            
    if success:
        print("\n🎉 All modern sound assets downloaded successfully!")
    else:
        print("\n⚠️ Some sound downloads failed. Check details above.")

if __name__ == "__main__":
    main()
