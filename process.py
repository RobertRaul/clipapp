import subprocess

def process_clip(input_path, output_path):
    cmd = [
        "ffmpeg",
        "-i", input_path,
        "-vf", "scale=-1:1080,crop=608:1080,subtitles=subs.srt",
        "-c:a", "copy", output_path
    ]
    subprocess.run(cmd)
