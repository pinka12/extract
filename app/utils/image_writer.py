import aiofiles
from fastapi import UploadFile
import asyncio
import cv2
import pytesseract
import imutils
from pytesseract import Output
import numpy as np
from fastapi import UploadFile

def process_image(img: UploadFile) -> str:
    try:
        output_path = f"/tmp/{img.filename}"

        file_bytes = img.file.read()

        # Decode image from bytes (BGR format)
        image_array = np.frombuffer(file_bytes, np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Failed to decode image: {img.filename}")

        # Convert BGR to RGB for pytesseract
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Detect image orientation
        results = pytesseract.image_to_osd(
            rgb_image,
            config='--psm 0 -c min_characters_to_try=5',
            output_type=Output.DICT
        )
        rotation_angle = results.get("rotate", 0)

        # Rotate only if req
        if rotation_angle != 0:
            image = imutils.rotate_bound(image, angle=rotation_angle)

        # Settinhn file extension
        file_extension = img.filename.split('.')[-1].lower()
        if file_extension not in ['jpg', 'jpeg', 'png']:
            file_extension = 'jpg'

        # Encoding the image in the required format based on ext
        success, buffer = cv2.imencode(f'.{file_extension}', image)
        if not success:
            raise ValueError(f"Failed to encode image: {img.filename}")

        # Write the rotated image into tmp path
        with open(output_path, 'wb') as f:
            f.write(buffer.tobytes())

        return output_path

    except Exception as e:
        raise RuntimeError(f"Error processing image {img.filename}: {str(e)}")


async def image_writer(img: UploadFile) -> str:
    try:
        # s=time.perf_counter()
        path = await asyncio.to_thread(
            process_image,
            img
        )
        # print("Time taken: ", time.perf_counter()- s)
        return path
    except Exception as e:
        # print(f"Failed to rotate image {img.filename}: {e}")
        
        output_path = f"/tmp/{img.filename}"
        
        await img.seek(0)
        async with aiofiles.open(output_path, 'wb') as out_file:
            content = await img.read()
            await out_file.write(content)

        return output_path


async def image_writer_normal(image : UploadFile):
    file_path = f"/tmp/{image.filename}"
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await image.read() 
        await out_file.write(content)

    return file_path