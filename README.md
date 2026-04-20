# 🎬 ZOOP Reel Generator

A Telegram bot that automatically generates short-form product reels for the **Zoop live shopping app** using Google's Gemini image generation and Veo video generation models.

Send a product image → choose a category and style → get a fully AI-generated, CTA-stitched reel in minutes.

---

## ✨ How It Works

```
User sends product image
        ↓
Bot asks for product name
        ↓
User selects category (Women's Apparel, Jewellery, etc.)
        ↓
User selects video style (UGC, Ad, Lifestyle, Trending)
        ↓
Gemini styles the product image for the chosen scene
        ↓
Veo 3.1 animates it into an 8-second vertical reel
        ↓
FFmpeg stitches a Zoop CTA clip to the end
        ↓
Bot sends the final .mp4 back to the user
```

---

## 🗂 Project Structure

```
.
├── bot.py              # Telegram bot — handles user flow & sessions
├── pipeline.py         # Core pipeline — image styling, video generation, CTA stitching
├── prompt_builder.py   # Builds Gemini Imagen & Veo prompts per category/style
├── pipeline_runner.py  # CLI runner for testing the pipeline manually
├── config.py           # API keys and configuration
├── run.py              # Entry point
├── test_stitch.py      # FFmpeg stitch testing utility
└── outputs/            # Generated images and videos (gitignored)
```

---

## 🎨 Supported Video Styles

| Style | Description |
|---|---|
| **UGC Style** | Indian woman in a cozy home setting, speaks Hindi to camera |
| **Ad Style** | Clean studio product showcase with cinematic lighting |
| **Lifestyle Reel** | Outdoor golden-hour shoot with natural movement |
| **Trending Reel** | Fast cuts, bold colors, Instagram-native energy |

---

## 🛠 Tech Stack

- **[python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)** — Telegram bot framework
- **Google Gemini** (`gemini-3.1-flash-image-preview`) — Product image styling
- **Google Veo** (`veo-3.1-generate-preview`) — AI video generation from image
- **FFmpeg** — Video normalization and CTA stitching
- **Pillow** — Image processing

---

## ⚙️ Setup

### 1. Clone the repo

```bash
git clone git@github.com:Ashishxdd/Reel-feature.git
cd Reel-feature
```

### 2. Install dependencies

```bash
pip install python-telegram-bot google-genai pillow requests
```

Make sure **FFmpeg** is installed and available in your PATH:

```bash
brew install ffmpeg   # macOS
```

### 3. Configure API keys

Edit `config.py` and fill in your credentials:

```python
TELEGRAM_BOT_TOKEN = "your-telegram-bot-token"
GEMINI_API_KEY     = "your-gemini-api-key"
NANO_BANANA_API_KEY = "your-imagen-api-key"
VEO3_API_KEY       = "your-veo3-api-key"
```

### 4. Run the bot

```bash
python run.py
```

---

## 🧪 Testing

Run the pipeline directly without the bot:

```bash
python pipeline_runner.py
```

Test video stitching only:

```bash
python test_stitch.py
```

---

## 📁 Output Files

All generated assets are saved in the `outputs/` directory:

| File | Description |
|---|---|
| `raw_product.jpg` | Downloaded product image |
| `styled_image.jpg` | Gemini-styled scene image |
| `final_reel.mp4` | Raw Veo-generated video |
| `final_with_cta.mp4` | Final reel with Zoop CTA stitched |

---

## 📄 License

Private repository — for internal Zoop use only.
