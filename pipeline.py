import os
import time
import requests
import config
import base64
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
from prompt_builder import build_veo3_prompt, build_imagen_prompt

async def run(image_file_path: str, category: str, style: str, product_name: str = "") -> str:
    os.makedirs("outputs", exist_ok=True)

    raw_image_path = "outputs/raw_product.jpg"
    if image_file_path.startswith("http://") or image_file_path.startswith("https://"):
        print("Downloading image from URL...")
        img_response = requests.get(image_file_path)
        with open(raw_image_path, "wb") as f:
            f.write(img_response.content)
        print("Image downloaded.")
    else:
        print("Using local image file...")
        import shutil
        shutil.copy(image_file_path, raw_image_path)
        print("Image copied.")

    print("Styling product image via Gemini...")
    imagen_client = genai.Client(api_key=config.NANO_BANANA_API_KEY)
    imagen_prompt = build_imagen_prompt(category, style, product_name)
    print(f"Imagen prompt: {imagen_prompt[:120]}...")

    with open(raw_image_path, "rb") as f:
        raw_bytes = f.read()

    response = imagen_client.models.generate_content(
        model="gemini-3.1-flash-image-preview",
        contents=[
            {
                "parts": [
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": base64.b64encode(raw_bytes).decode("utf-8")
                        }
                    },
                    {
                        "text": imagen_prompt
                    }
                ]
            }
        ],
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE", "TEXT"]
        )
    )

    styled_image_path = "outputs/styled_image.jpg"
    image_saved = False

    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            image = Image.open(BytesIO(part.inline_data.data))
            image.save(styled_image_path)
            print("Styled image saved.")
            image_saved = True
            break

    if not image_saved:
        print("Gemini did not return image, using raw image instead.")
        styled_image_path = raw_image_path

    print("Sending styled image to Veo 3.1...")
    veo_client = genai.Client(api_key=config.VEO3_API_KEY)
    veo_prompt = build_veo3_prompt(category, style, product_name)
    print(f"Veo prompt: {veo_prompt[:100]}...")

    with open(styled_image_path, "rb") as f:
        styled_bytes = f.read()

    image = types.Image(
        image_bytes=styled_bytes,
        mime_type="image/jpeg"
    )

    operation = veo_client.models.generate_videos(
        model="veo-3.1-generate-preview",
        prompt=veo_prompt,
        image=image,
        config=types.GenerateVideosConfig(
            aspect_ratio="9:16",
            duration_seconds=8,
            number_of_videos=1,
        )
    )

    print("Waiting for video to generate (3-5 mins)...")
    while not operation.done:
        time.sleep(15)
        operation = veo_client.operations.get(operation)
        print("Still generating...")

    print("Video ready! Downloading...")
    final_path = "outputs/final_reel.mp4"
    response = operation.result
    videos = response.generated_videos

    if not videos:
        raise Exception(f"Video generation blocked: {operation.response}")

    video_bytes = veo_client.files.download(file=videos[0].video)
    with open(final_path, "wb") as f:
        f.write(video_bytes)
    print("AI reel downloaded.")

    print("Stitching CTA video...")
    cta_path = "/Users/mac/Desktop/Zoop Assets/CTAs/Sequence 02.mp4"
    normalized_reel = "outputs/norm1.mp4"
    normalized_cta = "outputs/norm2.mp4"
    filelist = "outputs/filelist.txt"
    stitched_path = "outputs/final_with_cta.mp4"

    print("Normalizing video 1...")
    os.system(f'ffmpeg -i "{final_path}" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 30 -c:v libx264 -preset fast -crf 23 -c:a aac -ar 44100 -ac 2 "{normalized_reel}" -y')

    print("Normalizing video 2...")
    os.system(f'ffmpeg -i "{cta_path}" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 30 -c:v libx264 -preset fast -crf 23 -c:a aac -ar 44100 -ac 2 "{normalized_cta}" -y')

    print("Stitching...")
    with open(filelist, "w") as f:
        f.write(f"file '{os.path.abspath(normalized_reel)}'\n")
        f.write(f"file '{os.path.abspath(normalized_cta)}'\n")

    os.system(f'ffmpeg -f concat -safe 0 -i "{filelist}" -c copy "{stitched_path}" -y')
    print("CTA stitched successfully!")

    return stitched_path