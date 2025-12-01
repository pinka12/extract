import subprocess
import aiofiles
from fastapi import UploadFile
from app.utils.image_encoder import image_encoder
import os


async def file_writer(file: UploadFile):
    voice_file_path = f"/tmp/{file.filename}"
    async with aiofiles.open(voice_file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    return voice_file_path



async def convert_to_wav_format(voice: UploadFile, filename: str):
    file_path = await file_writer(file=voice)
    file_name = filename.split(".")[0]
    convert_audio_path = f"/tmp/{file_name}.wav"

    cmd = ["ffmpeg", "-y", "-i", f"{file_path}", "-q:a", "0", f"{convert_audio_path}"]
    subprocess.run(args=cmd)
    
    encoded_audio_data = await image_encoder(convert_audio_path)

    if os.path.exists(convert_audio_path):
        os.remove(convert_audio_path)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    return encoded_audio_data
