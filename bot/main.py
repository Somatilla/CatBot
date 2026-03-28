import discord
from discord.ext import commands
from discord import app_commands
import logging
from dotenv import load_dotenv
import os
from random import randint
import json

load_dotenv()

token = os.getenv("DISCORD_TOKEN")

handler = logging.FileHandler(filename="Discord.log", encoding="utf-8", mode="w")
intents = discord.Intents.default()
# intents.message_content = True
# intents.members = True


script_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(script_dir, "cats.json"), "r", encoding="utf-8") as f:
    cats = json.load(f)

#images:
cats["cat1"]["image"] = os.path.join(script_dir, "images", "kitty-meme.jpg")
cats["cat2"]["image"] = os.path.join(script_dir, "images", "kitty-meme2.jpg")
cats["cat3"]["image"] = os.path.join(script_dir, "images", "kitty-meme3.jpg")
cats["cat4"]["image"] = os.path.join(script_dir, "images", "kitty-meme4.jpg")
cats["cat5"]["image"] = os.path.join(script_dir, "images", "kitty-meme5.jpg")
cats["cat6"]["image"] = os.path.join(script_dir, "images", "kitty-meme6.jpg")
cats["cat7"]["image"] = os.path.join(script_dir, "images", "kitty-meme7.jpg")
cats["cat8"]["image"] = os.path.join(script_dir, "images", "kitty-meme8.jpg")
cats["cat9"]["image"] = os.path.join(script_dir, "images", "kitty-meme9.jpg")
cats["cat10"]["image"] = os.path.join(script_dir, "images", "kitty-meme10.jpg")
cats["cat11"]["image"] = os.path.join(script_dir, "images", "kitty-meme11.jpg")
cats["cat12"]["image"] = os.path.join(script_dir, "images", "kitty-meme12.jpg")

print("loaded cats and switched images") 

def get_main_cat():
    key = f"cat{randint(1, 12)}"
    return key, cats[key]


def dumplikes(likes, cat_key):
    cats[cat_key]["likes"] = likes
    with open(os.path.join(script_dir, "cats.json"), "w", encoding="utf-8") as f:
        json.dump(cats, f, indent=4)

def dumpdislikes(dislikes, cat_key):
    cats[cat_key]["dislikes"] = dislikes
    with open(os.path.join(script_dir, "cats.json"), "w", encoding="utf-8") as f:
        json.dump(cats, f, indent=4)

cat_messages = {}

Bot = commands.Bot(command_prefix="/", intents=intents)

@Bot.event
async def on_ready():
    try:
        synced = await Bot.tree.sync()
        print(f"We are ready to go in, {Bot.user.name}")
        print(f"Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"Failed to sync commands: {e}")


@Bot.event
async def on_member_join(member):
    await member.send(f"Wlecome {member.name}")

@Bot.event
async def on_message(message):
    if message.author == Bot.user:
        return
    if "kitten" in message.content.lower():
        await message.channel.send("I like kitten")
    await Bot.process_commands(message)

@Bot.tree.command(name="cat", description="Get a random cat meme!")
async def cat(interaction: discord.Interaction):
    global maincat
    cat_key, maincat = get_main_cat()

    mainname = maincat["name"]
    mainimg = maincat["image"]
    filename = os.path.basename(mainimg)

    file = discord.File(mainimg, filename=filename)
    embed = discord.Embed(title=mainname, description=maincat["description"], color=discord.Color.brand_green())
    embed.add_field(name="likes", value=str(maincat["likes"]), inline=True)
    embed.add_field(name="dislikes", value=str(maincat["dislikes"]), inline=True)
    embed.set_image(url=f"attachment://{filename}")

    await interaction.response.send_message(file=file, embed=embed)
    
    # Get the message to add reactions
    msg = await interaction.original_response()
    await msg.add_reaction("👍")
    await msg.add_reaction("👎")

    cat_messages[msg.id] = cat_key

async def _refresh_cat_embed(message):
    if message.id not in cat_messages:
        return

    likes = maincat["likes"]
    print(likes)
    dislikes = maincat["dislikes"]
    cat_key = cat_messages[message.id]
    for r in message.reactions:
        if str(r.emoji) == "👍":
            likes = r.count
            dumplikes(likes, cat_key)
        elif str(r.emoji) == "👎":
            dislikes = r.count
            dumpdislikes(dislikes, cat_key)

    if not message.embeds:
        return

    old_embed = message.embeds[0]
    new_embed = discord.Embed(title=old_embed.title, description=old_embed.description, color=old_embed.color)
    new_embed.add_field(name="likes", value=str(likes - 1), inline=True)
    new_embed.add_field(name="dislikes", value=str(dislikes - 1), inline=True)
    if old_embed.image and old_embed.image.url:
        new_embed.set_image(url=old_embed.image.url)

    await message.edit(embed=new_embed)

@Bot.event
async def on_reaction_add(reaction, user):
    if user.bot:
        return
    await _refresh_cat_embed(reaction.message)

@Bot.event
async def on_reaction_remove(reaction, user):
    if user.bot:
        return
    await _refresh_cat_embed(reaction.message)

Bot.run(token, log_handler=handler, log_level=logging.DEBUG)