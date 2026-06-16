# This is a sample Python script.
from asyncio.windows_events import NULL

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.

#import interactions
#from interactions import listen
#from interactions import Button, ButtonStyle
#from interactions.api.events import Startup, ButtonPressed, MessageCreate
import discord
from discord import app_commands
from discord.ext import commands
import sqlite3 as sql
import logging

#login details for discord bot
APPID = ""
KEY = ""
TOKEN = ""
DEBUG_CHANNEL_ID = NULL

intents = discord.Intents.default()
intents.message_content = True
#client = discord.Client(intents=intents)
bot = commands.Bot(command_prefix='g!', intents=intents)

#interaction point with sqlite database
cursor = NULL

def Get_Login(bot):
    tokens = open("res/tokens.txt", "r")
    global TOKEN
    global APPID
    global KEY
    global DEBUG_CHANNEL_ID
    for line in tokens:
        if line.strip().startswith("APPLICATION ID"):
            APPID = line.split(":")[1].strip()
        if line.strip().startswith("PUBLIC KEY:"):
            KEY = line.split(":")[1].strip()
        if line.strip().startswith("TOKEN"):
            TOKEN = line.split(":")[1].strip()
        if line.strip().startswith("DEBUG CHANNEL ID"):
            DEBUG_CHANNEL_ID = line.split(":")[1].strip()
    #print(f"appid: {APPID}\nkey: {KEY}\ntoken: {TOKEN}\nchannel: {DEBUG_CHANNEL_ID}")

def Start_Database():
    connection = sql.connect('GrailWarOverseer.db')
    cursor = connection.cursor()

    file = open('res/schema.sql', 'r')
    sql_command = file.read()

    cursor.executescript(sql_command)
    connection.commit()

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')
    debugchannel = await bot.fetch_channel(DEBUG_CHANNEL_ID)
    bot.add_command(campaign)
    await debugchannel.send("I Have Awoken")

@bot.hybrid_command()
async def sync_commands(ctx):
    await ctx.bot.tree.sync(guild=ctx.guild)
    await ctx.bot.tree.sync()

@bot.hybrid_group(fallback="get")
async def campaign(ctx):
    pass

@campaign.command(name="create")
async def Create_Campaign(ctx):
    pass

@campaign.command(name="delete")
async def Delete_Campaign(ctx):
    view = Confirm()
    await ctx.send("Are you sure you want to delete this campaign and all associated channels and data",view=view)
    await view.wait()
    if view.value is None:
        print('Timed out...')
    elif view.value:
        print('Confirmed...')
    else:
        print('Cancelled...')
    pass

# Define a simple View that gives us a confirmation menu
class Confirm(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.value = None

    # When the confirm button is pressed, set the inner value to `True` and
    # stop the View from listening to more input.
    # We also send the user an ephemeral message that we're confirming their choice.
    @discord.ui.button(label='Confirm', style=discord.ButtonStyle.green)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message('Confirming', ephemeral=True)
        self.value = True
        self.stop()

    # This one is similar to the confirmation button except sets the inner value to `False`
    @discord.ui.button(label='Cancel', style=discord.ButtonStyle.grey)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message('Cancelling', ephemeral=True)
        self.value = False
        self.stop()

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    Get_Login(bot)
    Start_Database()
    #client.run(TOKEN)
    bot.run(TOKEN)


# See PyCharm help at https://www.jetbrains.com/help/pycharm/
