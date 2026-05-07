# tests/test_lipreading.py
import sys
sys.path.insert(0, ".")

from src.lipreading.lip_reader import LipReader

if __name__ == "__main__":
    reader = LipReader()
    reader.run(camera_index=0)   # change to 1 if default camera not found