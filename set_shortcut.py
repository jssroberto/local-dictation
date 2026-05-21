import subprocess
import ast
import sys

def main():
    try:
        # 1. Get current custom keybindings list from gsettings
        bindings_str = subprocess.check_output([
            "gsettings", "get", "org.gnome.settings-daemon.plugins.media-keys", "custom-keybindings"
        ]).decode().strip()
        
        # Parse it safely into a python list
        if bindings_str and bindings_str != "@as []":
            bindings_list = ast.literal_eval(bindings_str)
        else:
            bindings_list = []
            
        new_path = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom_dictation/"
        
        # 2. Append new path if not already registered
        if new_path not in bindings_list:
            bindings_list.append(new_path)
            # Reformat list to GSettings string representation
            gsettings_val = "[" + ", ".join(f"'{p}'" for p in bindings_list) + "]"
            subprocess.run([
                "gsettings", "set", "org.gnome.settings-daemon.plugins.media-keys", "custom-keybindings", gsettings_val
            ], check=True)
            
        # 3. Configure the custom keybinding attributes
        schema = "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding"
        path_str = f"{schema}:{new_path}"
        
        subprocess.run(["gsettings", "set", path_str, "name", "Voice Dictation"], check=True)
        subprocess.run(["gsettings", "set", path_str, "command", "/home/jssroberto/Documents/Projects/local-dictation/toggle_dictation.sh"], check=True)
        subprocess.run(["gsettings", "set", path_str, "binding", "<Super>d"], check=True)
        
        print("✅ GNOME custom shortcut configured successfully: <Super>d (Super + D)")
    except Exception as e:
        print(f"❌ Failed to set GNOME keyboard shortcut: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
