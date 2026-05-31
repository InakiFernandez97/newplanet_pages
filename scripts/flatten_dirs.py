import os
import shutil
import sys
from datetime import datetime

root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
root = os.path.abspath(root)
backup_dir = os.path.join(root, "backup_flatten_" + datetime.now().strftime("%Y%m%d%H%M%S"))
os.makedirs(backup_dir, exist_ok=True)

print(f"Root: {root}")
for name in os.listdir(root):
    parent = os.path.join(root, name)
    if os.path.isdir(parent):
        inner = os.path.join(parent, name)
        if os.path.isdir(inner):
            print(f"Found duplicated folder: {parent} -> {inner}")
            # create backup of inner
            backup_target = os.path.join(backup_dir, f"{name}")
            shutil.copytree(inner, backup_target)
            print(f"Backed up {inner} to {backup_target}")
            # move contents of inner to parent
            for item in os.listdir(inner):
                src = os.path.join(inner, item)
                dest = os.path.join(parent, item)
                if os.path.exists(dest):
                    # if dest exists, rename with suffix
                    base, ext = os.path.splitext(item)
                    newname = f"{base}.from_inner{ext}"
                    dest = os.path.join(parent, newname)
                    print(f"Conflict for {item}, moving as {newname}")
                shutil.move(src, dest)
                print(f"Moved {src} -> {dest}")
            # remove inner directory if empty
            try:
                os.rmdir(inner)
                print(f"Removed empty dir {inner}")
            except OSError:
                print(f"Could not remove {inner}, not empty")

print("Done.")
