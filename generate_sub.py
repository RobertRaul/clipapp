import openai
audio_file = open("clip.mp4", "rb")

transcript = openai.Audio.transcribe("whisper-1", audio_file)
