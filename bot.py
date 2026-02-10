import discord
from discord.ext import commands
import json

TOKEN = "YOUR_BOT_TOKEN"
OWNER_ID = 123456789012345678

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="$", intents=intents)

def load_json(file):
    with open(file, "r") as f:
        return json.load(f)

def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

def is_admin(user_id):
    admins = load_json("admins.json")
    return user_id == OWNER_ID or user_id in admins["admins"]

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command()
async def stocks(ctx):
    data = load_json("stocks.json")
    embed = discord.Embed(title="Available Stocks", color=0x00ffcc)
    for item, info in data.items():
        embed.add_field(name=item, value=f"Price: {info['price']} | Qty: {info['quantity']}", inline=False)
    await ctx.send(embed=embed)

@bot.command()
async def setadmin(ctx, member: discord.Member):
    if ctx.author.id != OWNER_ID:
        return await ctx.send("Only owner can add admins")
    admins = load_json("admins.json")
    admins["admins"].append(member.id)
    save_json("admins.json", admins)
    await ctx.send("Admin added")

@bot.command()
async def addstock(ctx, name: str, price: int, qty: int):
    if not is_admin(ctx.author.id):
        return await ctx.send("Admin only")
    stocks = load_json("stocks.json")
    stocks[name] = {"price": price, "quantity": qty}
    save_json("stocks.json", stocks)
    await ctx.send("Stock added")

@bot.command(name="re-stock")
async def restock(ctx, name: str, qty: int):
    if not is_admin(ctx.author.id):
        return await ctx.send("Admin only")
    stocks = load_json("stocks.json")
    stocks[name]["quantity"] += qty
    save_json("stocks.json", stocks)
    await ctx.send("Restocked")

@bot.command()
async def buystock(ctx, name: str, qty: int):
    stocks = load_json("stocks.json")
    if stocks[name]["quantity"] < qty:
        return await ctx.send("Not enough stock")
    stocks[name]["quantity"] -= qty
    save_json("stocks.json", stocks)
    await ctx.send("Purchase successful")

bot.run(TOKEN)
