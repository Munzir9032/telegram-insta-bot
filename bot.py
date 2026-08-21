import os
import asyncio
import yt_dlp
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile

# Paste your token from BotFather here
BOT_TOKEN = "8806783511:AAH-t4ucdgG7GCDIHEy4fsWUmWmTGpa0BQ4"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def send_welcome(message: types.Message):
    await message.reply(
        "👋 Send me any public video link from **Instagram** or **Twitter (X)**, and I'll fetch the video for you!"
    )

@dp.message(F.text)
async def process_video_link(message: types.Message):
    url = message.text.strip()
    supported = ["instagram.com", "twitter.com", "x.com", "tiktok.com"]
    
    if not any(domain in url for domain in supported):
        return

    status_msg = await message.reply("⏳ Downloading video, please wait...")
    
    os.makedirs("downloads", exist_ok=True)
    out_template = f"downloads/{message.from_user.id}_%(id)s.%(ext)s"
    
    ydl_opts = {
        'outtmpl': out_template,
        'format': 'best[ext=mp4]/best',
        'max_filesize': 50 * 1024 * 1024,  # 50MB limit
        'quiet': True,
        'no_warnings': True
    }

    def download():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return ydl.prepare_filename(info)

    try:
        filename = await asyncio.to_thread(download)
        
        video_file = FSInputFile(filename)
        await message.reply_video(video=video_file, caption="✅ Here is your video!")
        
        if os.path.exists(filename):
            os.remove(filename)
        await status_msg.delete()

    except Exception:
        await status_msg.edit_text("❌ Failed to download. The post might be private or deleted.")

async def main():
    print("Bot is online and running...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())