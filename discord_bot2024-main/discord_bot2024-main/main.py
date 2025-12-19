import os
import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio
from flask import Flask
from threading import Thread

# ================= [ 1. ระบบ Web API สำหรับรันบอท 24 ชม. ] =================
app = Flask('')

@app.route('/')
def home():
    return "<b>NEWSIX AI SYSTEM: ONLINE</b><br>สถานะ: กำลังทำงานผ่าน Web API"

def run_web():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_web)
    t.daemon = True
    t.start()

# ================= [ 2. ตั้งค่าบอทและ API ] =================
GROQ_API_KEY = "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"
DISCORD_TOKEN = "MTQwODQzMDc1NTYwNDA3NDQ5Ng.GXFExE.vPCTuRRdOPKY0WuMyF5DLvGe4NSxoIsXl1HiaA"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

# ตัวแปรระบบ
allowed_chat_channel = {} # เก็บไอดีห้องแชท {guild_id: channel_id}

# ================= [ 3. ระบบ AI Chat Engine ] =================
async def get_ai_chat(user_message, user_name):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": f"คุณคือ 'นิว' แอดมินจอมกวนประจำ NEWSIX CITY ตอบสั้น กวนประสาท ใช้ภาษาวัยรุ่นไทย คุยกับคุณ {user_name}"},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.8,
        "max_tokens": 200
    }
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(url, json=payload, headers=headers, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    return data['choices'][0]['message']['content']
                return "เน็ตเมืองเรากระตุกว่ะพี่ พิมพ์ใหม่ดิ้"
        except:
            return "สมองรวนแป๊บพี่ พิมพ์ใหม่นะ"

# ================= [ 4. ระบบ Events ] =================
@bot.event
async def on_ready():
    print(f"✅ บอท {bot.user} ออนไลน์พร้อมระบบ AI และ Web API!")
    await bot.change_presence(activity=discord.Streaming(name="ดูแล NEWSIX 24 ชม.", url="https://twitch.tv/newsix"))
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"Sync error: {e}")

@bot.event
async def on_member_join(member):
    channel = bot.get_channel(1140633489520205934)
    if channel:
        embed = discord.Embed(title='ยินดีต้อนรับ!', description=f"สวัสดีคุณ {member.mention} ยินดีต้อนรับสู่เซิร์ฟเวอร์เรา!", color=0x66FFFF)
        await channel.send(embed=embed)

@bot.event
async def on_message(message):
    if message.author.bot: return

    # เช็คว่าพิมพ์ในห้องที่ตั้งค่าไว้หรือไม่
    allowed_id = allowed_chat_channel.get(message.guild.id)
    
    if allowed_id and message.channel.id == allowed_id:
        async with message.channel.typing():
            reply = await get_ai_chat(message.content, message.author.display_name)
            await message.reply(reply)
    
    # คำสั่ง chatbot ปกติ (ตามโค้ดเดิมของคุณ)
    elif message.content.lower() == 'hello':
        await message.reply("Hello It's me")

    await bot.process_commands(message)

# ================= [ 5. Slash Commands ] =================
@bot.tree.command(name='setchat', description='ตั้งค่าห้องแชทให้ AI นิวมาสแตนบายคุย')
@app_commands.describe(channel="เลือกห้องแชท")
async def setchat(interaction: discord.Interaction, channel: discord.TextChannel):
    allowed_chat_channel[interaction.guild_id] = channel.id
    await interaction.response.send_message(f"🚀 เรียบร้อย! นิวจะรอคุยกับทุกคนในห้อง {channel.mention} นะครับ", ephemeral=True)

@bot.tree.command(name='help', description='ดูวิธีใช้งานบอท')
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(title='NEWSIX AI Help', color=0x66FFFF)
    embed.add_field(name='/setchat', value='ให้แอดมินตั้งห้องแชท AI', inline=False)
    embed.add_field(name='/hellobot', value='ทักทายบอท', inline=True)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name='hellobot', description='ทักทาย')
async def hellocommand(interaction: discord.Interaction):
    await interaction.response.send_message("ไงพี่! นิวเอง มีอะไรให้ช่วยป่าว")

# ================= [ 6. เริ่มการรัน ] =================
if __name__ == "__main__":
    keep_alive() # เริ่มระบบ Web Server
    bot.run(DISCORD_TOKEN)
