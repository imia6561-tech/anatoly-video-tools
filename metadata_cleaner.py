import os
import sys
import subprocess

def clean_video_metadata(input_path, output_path):
    cmd = [
        "ffmpeg", "-i", input_path,
        "-map_metadata", "-1",
        "-c", "copy",
        output_path
    ]
    try:
        subprocess.run(cmd, check=True)
        return True
    except:
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        file = sys.argv[1]
        out = file.replace(".mp4", "_clean.mp4")
        if clean_video_metadata(file, out):
            print(f"DONE: {out}")
