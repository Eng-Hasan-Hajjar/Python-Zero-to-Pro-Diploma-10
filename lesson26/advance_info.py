from pathlib import Path

file_path = Path(__file__).parent / "magd.txt"

with open(file_path, "rt", encoding="utf-8") as f:
    print(f.read())
    
    
import os

print(os.path.abspath("zahraa.txt"))    