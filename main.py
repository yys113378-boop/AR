import os, json, discord
from discord.ext import commands

POINTS_PER_CRIMINAL = 100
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

@bot.command(name="قبض")
async def arrest(ctx, officer: discord.Member, count: int = 1):
    if not is_boss(ctx.author):
        return await ctx.send("ما عندك صلاحية.")
    d = load()
    key = str(officer.id)
    d[key] = d.get(key, 0) + POINTS_PER_CRIMINAL * count
    save(d)
    await ctx.send(f"{officer.mention} صار عنده {d[key]} نقطة.")

@bot.command(name="نقاطي")
async def my_points(ctx):
    d = load()
    await ctx.send(f"جمعت {d.get(str(ctx.author.id), 0)} نقطة.")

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
