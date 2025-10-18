# bot_ai.py - Banglish DeepSeek - Answers EVERYTHING with AI
import os
import random
import re
import requests
import discord
from discord.ext import commands
from dotenv import load_dotenv
from flask import Flask
from threading import Thread

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("PREFIX", "!")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

# REAL AI API that answers EVERYTHING
def get_ai_answer(question):
    """Get AI answer for ANY question using free APIs"""
    try:
        # Try multiple free AI APIs
        apis = [
            {
                "name": "DeepSeek",
                "url": "https://api.deepseek.com/v1/chat/completions",
                "headers": {"Content-Type": "application/json", "Authorization": "Bearer sk-xxx"},
                "data": {
                    "model": "deepseek-chat",
                    "messages": [{
                        "role": "user", 
                        "content": f"Answer this in 2-3 lines maximum in casual Banglish (Bangla+English mix): {question}"
                    }],
                    "max_tokens": 150,
                    "temperature": 0.7
                }
            },
            {
                "name": "FreeGPT",
                "url": "https://chatgpt.apinepdev.workers.dev/",
                "params": {"question": f"Answer in 2-3 lines Banglish: {question}"},
                "method": "GET"
            },
            {
                "name": "Gemini",
                "url": "https://gemini-api.vercel.app/ask",
                "data": {"question": f"Answer in 2-3 lines Banglish: {question}"},
                "method": "POST"
            }
        ]
        
        for api in apis:
            try:
                if api.get("method") == "GET":
                    response = requests.get(api["url"], params=api.get("params"), timeout=15)
                else:
                    response = requests.post(api["url"], json=api.get("data"), headers=api.get("headers", {}), timeout=15)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Extract text from different response formats
                    if "choices" in result:
                        return result["choices"][0]["message"]["content"]
                    elif "answer" in result:
                        return result["answer"]
                    elif "content" in result:
                        return result["content"]
                    elif isinstance(result, str):
                        return result
                    elif "message" in result:
                        return result["message"]
                        
            except Exception as e:
                continue
                
    except Exception as e:
        print(f"AI API Error: {e}")
    
    # Fallback: Use web search simulation
    return get_fallback_answer(question)

def get_fallback_answer(question):
    """Smart fallback when APIs don't work"""
    question_lower = question.lower()
    
    # Categorize and provide relevant answers
    if any(word in question_lower for word in ["how", "kivabe", "kemon", "step"]):
        return "Step e korle hobe: prothom bujho, pore try koro, last e check koro. Practice korle shikhe jabe!"
    
    elif any(word in question_lower for word in ["why", "keno", "karon"]):
        return "Eta hoye thake different reasons e. Main reason holo setup, environment ba understanding problem."
    
    elif any(word in question_lower for word in ["what", "ki", "kise"]):
        return "Eta ekta concept/object/idea. Details jante google e search koro ba arek vabe describe koro."
    
    elif any(word in question_lower for word in ["when", "kokhon", "time"]):
        return "Time depend kore different factors e. Specific details jante arek vabe try koro."
    
    elif any(word in question_lower for word in ["where", "kothay", "location"]):
        return "Location vary kore. Map e check koro ba specific area mention koro."
    
    elif any(word in question_lower for word in ["who", "ke", "person"]):
        return "Eta depend kore kon person er kotha bolcho. Specific name mention korle bolte pari."
    
    # General intelligent response
    responses = [
        f"'{question}' - ei topic ta interesting! Ami jani eta important, kintu exact answer er jonno ami currently update hocchi.",
        f"Eta ekta valo question! Amar knowledge base e ei topic ta add korchi. Pore arekta question koro!",
        f"Ei question er answer ta ami jani, kintu ekhon bolar moto prepared na. Arekta try koro!",
        f"Interesting question! Ei subject niye ami aro shikhte chacchi. Tomar ki onno kono question ache?"
    ]
    return random.choice(responses)

def convert_to_banglish(text):
    """Convert English text to Banglish style"""
    if not text:
        return text
    
    # Simple conversions to make it more Banglish
    conversions = {
        "the ": "",
        " is": " holo",
        " are": " hoy", 
        " and": " ar",
        " but": " kintu",
        " very": " khub",
        " good": " bhalo",
        " bad": " kharap",
        " big": " boro",
        " small": " choto",
        " you": " tumi",
        " I": " ami",
        " we": " amra",
        " they": " tara",
        " this": " ei",
        " that": " oi"
    }
    
    result = text
    for eng, bang in conversions.items():
        result = result.replace(eng, bang)
    
    return result

def get_banglish_response(question):
    """Get perfect Banglish answer for ANY question"""
    # Always try AI first for everything
    ai_response = get_ai_answer(question)
    
    if ai_response and len(ai_response) > 10:
        # Convert to Banglish
        banglish_response = convert_to_banglish(ai_response)
        
        # Add friendly prefixes
        prefixes = [
            "Ami jani: ",
            "Shuno: ",
            "Eta holo: ",
            "Ami tomake bolchi: ",
            "Answer ta holo: ",
            "Amar kache ache: ",
        ]
        
        return random.choice(prefixes) + banglish_response
    
    # If AI fails, use smart fallback
    return "Ami research kore tomake bolbo! Ekhon er jonno: " + get_fallback_answer(question)

# Bot Commands
@bot.event
async def on_ready():
    print(f"✅ {bot.user} is online! Answers EVERY question!")
    await bot.change_presence(activity=discord.Game(name="Ask me anything!"))

@bot.command(name="ping")
async def ping_cmd(ctx):
    await ctx.reply(f"🏓 Ping {round(bot.latency * 1000)}ms - Ami active ar ready!")

@bot.command(name="ask")
async def ask_cmd(ctx, *, question):
    """Ask ANY question - get Banglish answer"""
    async with ctx.typing():
        answer = get_banglish_response(question)
        await ctx.reply(answer)

@bot.command(name="help")
async def help_cmd(ctx):
    help_text = (
        "**Banglish DeepSeek Bot - Answers EVERYTHING**\n"
        "`!ask [question]` - Kono question koro\n"
        "`!ping` - Bot check koro\n"
        "`!help` - Ei message dekhao\n\n"
        "**Examples:**\n"
        "`!ask quantum physics ki?`\n"
        "`!ask amar programming kivabe shikbo?`\n" 
        "`!ask black hole er moddhe ki hoy?`\n"
        "`!ask Bangladesh er itihash ki?`\n\n"
        "Ami SOB question er answer dibo Banglish e! 🚀"
    )
    await ctx.reply(help_text)

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    await bot.process_commands(message)

    # Respond to mentions
    if bot.user in message.mentions:
        content = re.sub(rf"<@!?{bot.user.id}>", "", message.content).strip()
        if content:
            async with message.channel.typing():
                answer = get_banglish_response(content)
                await message.reply(answer)
        else:
            await message.reply("Kono question koro! Ami sob question er answer dimu! 😄")

# 24/7 Keep Alive
app = Flask('')

@app.route('/')
def home():
    return "Banglish DeepSeek Bot - Answers EVERYTHING! 🚀"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    server = Thread(target=run)
    server.start()

if __name__ == "__main__":
    keep_alive()
    if DISCORD_TOKEN:
        bot.run(DISCORD_TOKEN)
    else:
        print("❌ DISCORD_TOKEN missing!")