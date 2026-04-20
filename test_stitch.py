import os

# Change these to any two videos you have on your Mac
video1 = "/Users/mac/outputs/Final.mp4"  # your existing AI reel
video2 = "/Users/mac/Desktop/Zoop Assets/CTAs/Sequence 02.mp4"    # your CTA video
output  = "/Users/mac/Desktop/test_stitched.mp4"                   # result will appear on Desktop

normalized_v1 = "/Users/mac/outputs/norm1.mp4"
normalized_v2 = "/Users/mac/outputs/norm2.mp4"
filelist       = "/Users/mac/outputs/filelist.txt"

print("Normalizing video 1...")
os.system(f'ffmpeg -i "{video1}" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 30 -c:v libx264 -preset fast -crf 23 -c:a aac -ar 44100 -ac 2 "{normalized_v1}" -y')

print("Normalizing video 2...")
os.system(f'ffmpeg -i "{video2}" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 30 -c:v libx264 -preset fast -crf 23 -c:a aac -ar 44100 -ac 2 "{normalized_v2}" -y')

print("Stitching...")
with open(filelist, "w") as f:
    f.write(f"file '{normalized_v1}'\n")
    f.write(f"file '{normalized_v2}'\n")

os.system(f'ffmpeg -f concat -safe 0 -i "{filelist}" -c copy "{output}" -y')
print(f"Done! Check your Desktop for test_stitched.mp4")