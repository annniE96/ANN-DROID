import discord
from discord.ext import commands
import requests
import json
import asyncio
import random
import os
from dotenv import load_dotenv

# --- Step 1: Set up Environment Variables ---
# Create a file named .env in the same directory and add your token like this:
# DISCORD_TOKEN=your_actual_bot_token_here

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# --- Helper Functions for APIs ---
def get_meme_from_subreddit(subreddit):
    """
    Fetches a meme from the specified subreddit and returns its data.
    Returns a dictionary with 'title', 'url', 'post_link', 'author' on success, or None on failure.
    """
    url = f'https://meme-api.com/gimme/{subreddit}'
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()  
        json_data = response.json()
        if not json_data.get('url') or json_data.get('code'):
            print(f"API returned an error for subreddit '{subreddit}': {json_data.get('message')}")
            return None
        return {
            'title': json_data.get('title', 'A cool meme!'),
            'url': json_data['url'],
            'post_link': json_data.get('postLink', url),
            'author': json_data.get('author', 'Unknown')
        }
    except (requests.exceptions.RequestException, json.JSONDecodeError, KeyError) as e:
        print(f"Error fetching meme from subreddit '{subreddit}': {e}")
        return None

def get_joke():
    """
    Fetches a random, safe-for-work programming joke.
    Returns the joke as a string, or None on failure.
    """
    url = "https://v2.jokeapi.dev/joke/Programming?blacklistFlags=nsfw,religious,political,racist,sexist,explicit&type=single"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        json_data = response.json()
        if not json_data.get('error'):
            return json_data.get('joke')
        else:
            return None
    except (requests.exceptions.RequestException, json.JSONDecodeError) as e:
        print(f"Error fetching joke: {e}")
        return None

# --- Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
# We no longer need the members intent

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# --- Bot Events ---
@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('Bot is ready to respond to ! commands.')
    print('------')

# --- Bot Commands ---

## Core Meme Commands
@bot.command(name='meme', help='Fetches a random meme from r/memes.')
async def meme(ctx):
    async with ctx.typing():
        meme_data = get_meme_from_subreddit("memes")
    if meme_data:
        embed = discord.Embed(title=meme_data['title'], color=discord.Color.blue())
        embed.set_image(url=meme_data['url'])
        embed.set_footer(text=f"Posted by u/{meme_data['author']} | From r/memes")
        await ctx.send(embed=embed)
    else:
        await ctx.send("Sorry, I couldn't fetch a meme right now. Please try again later.")

@bot.command(name='custom', help='Fetches a meme from a subreddit of your choice. Usage: !custom <subreddit_name>')
async def custom(ctx, subreddit: str = None):
    if subreddit is None:
        await ctx.send("Please provide a subreddit name. **Usage:** `!custom wholesomememes`")
        return
    async with ctx.typing():
        meme_data = get_meme_from_subreddit(subreddit)
    if meme_data:
        embed = discord.Embed(title=meme_data['title'], color=discord.Color.green())
        embed.set_image(url=meme_data['url'])
        embed.set_footer(text=f"Posted by u/{meme_data['author']} in r/{subreddit}")
        await ctx.send(embed=embed)
    else:
        await ctx.send(f"I couldn't find a meme in r/{subreddit}. It might be a private or non-existent subreddit.")

## Interactive Commands
@bot.command(name='help', help='Shows this help message.')
async def help(ctx):
    embed = discord.Embed(title="🤖 Bot Commands", description="Here's what I can do! My prefix is `!`", color=discord.Color.orange())
    embed.add_field(name="😂 Fun Stuff", value="`!meme` - Get a random meme.\n`!custom <subreddit>` - Get a meme from a specific subreddit.\n`!joke` - Get a random programming joke.", inline=False)
    embed.add_field(name="🎉 Games & Utility", value="`!rps <choice>` - Play Rock, Paper, Scissors!\n`!poll \"<question>\" \"<options>\"...` - Create a poll.\n`!8ball <question>` - Ask the magic 8-ball a question.", inline=False)
    embed.add_field(name="✨ General", value="`!hello` - I'll say hi back!\n`!help` - Shows this message.", inline=False)
    embed.set_footer(text="Have fun!")
    await ctx.send(embed=embed)

@bot.command(name='hello', help='A friendly greeting.')
async def hello(ctx):
    await ctx.send(f"Hi {ctx.author.mention}! I'm here to bring you memes and fun. Type `!help` to see what I can do.")

@bot.command(name='rps', help='Play Rock, Paper, Scissors with the bot.')
async def rps(ctx, user_choice: str = None):
    if user_choice is None:
        await ctx.send("Oops! You forgot to make a choice. Please try again like this: `!rps rock`")
        return
    choices = ['rock', 'paper', 'scissors']
    user_choice = user_choice.lower()
    if user_choice not in choices:
        await ctx.send("Invalid choice! Please choose `rock`, `paper`, or `scissors`.")
        return
    bot_choice = random.choice(choices)
    result = ""
    if user_choice == bot_choice:
        result = "It's a tie! 🤝"
    elif (user_choice == 'rock' and bot_choice == 'scissors') or \
         (user_choice == 'paper' and bot_choice == 'rock') or \
         (user_choice == 'scissors' and bot_choice == 'paper'):
        result = "You win! 🎉"
    else:
        result = "I win! 💻"
    await ctx.send(f"You chose **{user_choice}**. I chose **{bot_choice}**. \n{result}")

@bot.command(name='poll', help='Create a simple poll. Usage: !poll "Question" "Option 1" "Option 2"')
async def poll(ctx, question: str = None, *options: str):
    if question is None:
        await ctx.send('Oops! You forgot the poll details. **Usage:** `!poll "Your Question" "Option A" "Option B"`')
        return
    if len(options) < 2:
        await ctx.send("You need a question and at least two options to create a poll.")
        return
    if len(options) > 5:
        await ctx.send("You can have a maximum of 5 options.")
        return
    emoji_numbers = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣']
    description = []
    for i, option in enumerate(options):
        description.append(f"{emoji_numbers[i]} {option}")
    embed = discord.Embed(title=f"📊 {question}", description="\n\n".join(description), color=discord.Color.dark_purple())
    embed.set_footer(text=f"Poll created by {ctx.author.display_name}")
    poll_message = await ctx.send(embed=embed)
    for i in range(len(options)):
        await poll_message.add_reaction(emoji_numbers[i])

# --- NEW FEATURES ---

@bot.command(name='joke', help='Tells a random programming joke.')
async def joke(ctx):
    async with ctx.typing():
        the_joke = get_joke()
    if the_joke:
        embed = discord.Embed(title="Here's a joke for you!", description=the_joke, color=discord.Color.teal())
        await ctx.send(embed=embed)
    else:
        await ctx.send("Sorry, I couldn't think of a joke right now.")

@bot.command(name='8ball', help='Ask the magic 8-ball a question.')
async def eight_ball(ctx, *, question: str = None):
    if question is None:
        await ctx.send("You need to ask me a question! **Usage:** `!8ball Will I have a good day?`")
        return
        
    responses = [
        "It is certain.", "It is decidedly so.", "Without a doubt.", "Yes – definitely.",
        "You may rely on it.", "As I see it, yes.", "Most likely.", "Outlook good.",
        "Yes.", "Signs point to yes.", "Reply hazy, try again.", "Ask again later.",
        "Better not tell you now.", "Cannot predict now.", "Concentrate and ask again.",
        "Don't count on it.", "My reply is no.", "My sources say no.", "Outlook not so good.",
        "Very doubtful."
    ]
    
    embed = discord.Embed(title="🎱 The Magic 8-Ball Says... 🎱", color=discord.Color.dark_blue())
    embed.add_field(name="Your Question", value=question, inline=False)
    embed.add_field(name="My Answer", value=random.choice(responses), inline=False)
    await ctx.send(embed=embed)

# --- Run the Bot ---
if TOKEN:
    bot.run(TOKEN)
else:
    print("Bot token not found. Please set the DISCORD_TOKEN in your .env file.")
