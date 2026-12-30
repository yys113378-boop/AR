import os, json, discord
from discord.ext import commands

ALLOWED = ["قائد الشرطة", "نائب قائد الشرطة", "وزير الداخلية",
           "نائب وزير الداخلية", "وزير الدفاع", "رئيس الوزراء", "الحاكم"]
FILE = "points.json"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def load():
    if os.path.exists(FILE):
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save(d):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

def is_boss(member):
    return any(r.name in ALLOWED for r in member.roles)

@bot.event
async def on_ready():
    print("البوت شغال:", bot.user)

@bot.command(name="نقاط")
async def add_points(ctx, officer: discord.Member, amount: int):
    if not is_boss(ctx.author):
        return await ctx.send("ما عندك صلاحية.")
    d = load()
    key = str(officer.id)
    d[key] = d.get(key, 0) + amount
    save(d)
    await ctx.send(f"{officer.mention} صار عنده {d[key]} نقطة.")

@add_points.error
async def add_points_error(ctx, error):
    if isinstance(error, (commands.MissingRequiredArgument, commands.BadArgument)):
        await ctx.send("اكتبها كذا: !نقاط @الشخص 100")

@bot.command(name="اظهار", aliases=["إظهار"])
async def my_points(ctx):
    d = load()
    await ctx.send(f"عندك {d.get(str(ctx.author.id), 0)} نقطة.")

@bot.command(name="القائمة")
async def board(ctx):
    if not is_boss(ctx.author):
        return await ctx.send("القائمة للقيادة فقط.")
    d = load()
    if not d:
        return await ctx.send("ما في نقاط بعد.")
    top = sorted(d.items(), key=lambda x: x[1], reverse=True)
    lines = [f"{i+1}. <@{uid}> : {pts} نقطة" for i, (uid, pts) in enumerate(top[:20])]
    await ctx.send("\n".join(lines))

bot.run(os.environ["DISCORD_TOKEN"])
