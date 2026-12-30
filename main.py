
import os
import json
import discord
from discord.ext import commands

ALLOWED = [
    "قائد الشرطة",
    "نائب قائد الشرطة",
    "وزير الداخلية",
    "نائب وزير الداخلية",
    "وزير الدفاع",
    "رئيس الوزراء",
    "الحاكم"
]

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


def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def is_boss(member):
    return any(role.name in ALLOWED for role in member.roles)


@bot.event
async def on_ready():
    print("البوت شغال:", bot.user)
    print("الأوامر المسجلة:")
    for command in bot.commands:
        print(command.name, command.aliases)


# إضافة النقاط
@bot.command(name="نقاط", aliases=["النقاط"])
async def add_points(ctx, officer: discord.Member, amount: int):

    if not is_boss(ctx.author):
        return await ctx.send("ما عندك صلاحية.")

    if amount <= 0:
        return await ctx.send("يجب أن يكون عدد النقاط أكبر من صفر.")

    data = load()
    key = str(officer.id)

    data[key] = data.get(key, 0) + amount
    save(data)

    await ctx.send(
        f"{officer.mention} صار عنده {data[key]} نقطة."
    )


@add_points.error
async def add_points_error(ctx, error):

    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("اكتب: !نقاط @الشخص 100")

    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("ما قدرت أجد هذا العضو.")

    elif isinstance(error, commands.BadArgument):
        await ctx.send("تأكد من كتابة عدد النقاط بشكل صحيح.")

    else:
        print("خطأ:", error)
        await ctx.send("حدث خطأ أثناء إضافة النقاط.")


# عرض نقاطك
@bot.command(name="اظهار", aliases=["إظهار"])
async def my_points(ctx):

    data = load()
    points = data.get(str(ctx.author.id), 0)

    await ctx.send(f"عندك {points} نقطة.")


# قائمة النقاط
@bot.command(name="القائمة")
async def board(ctx):

    if not is_boss(ctx.author):
        return await ctx.send("القائمة للقيادة فقط.")

    data = load()

    if not data:
        return await ctx.send("ما في نقاط بعد.")

    top = sorted(
        data.items(),
        key=lambda x: x[1],
        reverse=True
    )

    lines = [
        f"{i+1}. <@{uid}> : {pts} نقطة"
        for i, (uid, pts) in enumerate(top[:20])
    ]

    await ctx.send("\n".join(lines))


# تشغيل البوت
bot.run(os.environ["DISCORD_TOKEN"])
