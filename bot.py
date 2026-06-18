import os
import discord
from dotenv import load_dotenv
from openai import OpenAI
from archive.sync import init_db, test_database, save_message, get_message_count



# .env 파일 읽기
load_dotenv()
with open("prompts/system_prompts.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# ⭐ 여기에 네 Discord User ID를 넣으세요.
OWNER_ID = 1368236397550501959

# OpenAI 클라이언트
ai = OpenAI(api_key=OPENAI_API_KEY)

# Discord 설정
intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    init_db()
    test_database()
    print(f"✅ Logged in as {bot.user}")



@bot.event
async def on_message(message):
    # 봇 자신의 메시지는 무시
    if message.author == bot.user:
        return
    # 서버 메시지는 저장
    if message.guild is not None:
        save_message(message)
    # DM만 처리
    if not isinstance(message.channel, discord.DMChannel):
        return

    # 너만 사용 가능
    if message.author.id != OWNER_ID:
        return

    if message.content == "/stats":
        count = get_message_count()
        await message.channel.send(f"Archive DB에 저장된 메시지 수: {count}")
        return
    
    try:
        # GPT에게 질문
        response = ai.responses.create(
            model="gpt-5.5",
            instructions=SYSTEM_PROMPT,
            input=message.content
        )

        # 답장
        await message.channel.send(response.output_text)

    except Exception as e:
        await message.channel.send(f"오류가 발생했습니다.\n{e}")


bot.run(DISCORD_TOKEN)
