def build_imagen_prompt(category: str, style: str, product_name: str = "") -> str:
    name = product_name if product_name else category
    prompts = {
        "UGC Style": f"Take this exact {category} product and show it being worn by a beautiful Indian woman in her aesthetic Indian home with warm fairy lights and ethnic decor. The product must look IDENTICAL to the uploaded image — same color, same design, same pattern. Woman should look natural and candid like a real person. Vertical 9:16 format. Photorealistic. No text.",
        "Ad Style": f"Take this exact {category} product and place it on a ultra-clean white studio background. The product must look IDENTICAL to the uploaded image — same color, same design, same pattern. Professional fashion advertisement style. Sharp dramatic lighting. No people. Only the product. Vertical 9:16 format. Photorealistic. No text.",
        "Lifestyle Reel": f"Take this exact {category} product and show it worn by a stylish Indian woman in a golden hour outdoor lifestyle setting with soft bokeh background. The product must look IDENTICAL to the uploaded image — same color, same design, same pattern. Candid lifestyle photography feel. Vertical 9:16 format. Photorealistic. No text.",
        "Trending Reel": f"Take this exact {category} product in a bold trendy composition. The product must look IDENTICAL to the uploaded image — same color, same design, same pattern. Vibrant colors, high energy, Instagram trending aesthetic. No people. Only the product. Vertical 9:16 format. Photorealistic. No text."
    }
    return prompts.get(style, prompts["UGC Style"])


def build_veo3_prompt(category: str, style: str, product_name: str = "") -> str:
    name = product_name if product_name else category
    prompts = {
        "UGC Style": f"Animate this image into an 8 second vertical 9:16 UGC style video. The Indian woman looks directly at camera with a warm smile and speaks naturally in Hindi: 'Kitna accha {name} hai guys! Agar aapne live shopping try nahi ki hai toh jaldi se Zoop download karo!' Handheld camera feel, warm cozy lighting, authentic real-person energy. Indian female voice, warm and excited Hindi accent. Subtle home background sounds. Natural head and body movement.",
        "Ad Style": f"Animate this product image into a smooth 8 second vertical 9:16 commercial ad video. Slow elegant 360 degree product rotation. Clean white background with dramatic shadow play. Cinematic lighting transitions. Premium luxury feel. No people. No voiceover. Subtle elegant background music.",
        "Lifestyle Reel": f"Animate this image into an 8 second vertical 9:16 lifestyle reel. Show the Indian woman naturally moving — walking, twirling, looking away and back at camera. Multiple smooth camera angles — wide shot, mid shot, close up on the {name}. Golden hour lighting, soft cinematic blur in background. No voiceover. Natural ambient sounds.",
        "Trending Reel": f"Animate this product image into an 8 second vertical 9:16 trending reel. Fast dynamic cuts between multiple angles of the {name}. Bold vibrant colors, high energy transitions. Trending Instagram reel style. No people. No voiceover. High energy upbeat sound design."
    }
    return prompts.get(style, prompts["UGC Style"])