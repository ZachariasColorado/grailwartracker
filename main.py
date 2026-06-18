# This is a sample Python script.
from asyncio.windows_events import NULL
from multiprocessing import connection

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.

#import interactions
#from interactions import listen
#from interactions import Button, ButtonStyle
#from interactions.api.events import Startup, ButtonPressed, MessageCreate
import discord
from discord import app_commands, Colour
from discord.ext import commands
import sqlite3 as sql
import logging

from typing_extensions import override

#login details for discord bot
APPID = ""
KEY = ""
TOKEN = ""
DEBUG_CHANNEL_ID = NULL
debugchannel: discord.TextChannel = None

intents = discord.Intents.default()
intents.message_content = True
#client = discord.Client(intents=intents)
bot = commands.Bot(command_prefix='!', intents=intents)

#interaction point with sqlite database
sqlcursor: sql.Cursor



def get_login(bot):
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

def start_database():
    #connect to DB
    connection = sql.connect('GrailWarOverseer.db')
    global sqlcursor
    sqlcursor = connection.cursor()

    #read DB setup instructions
    file = open('res/schema.sql', 'r')
    sql_command = file.read()

    #follow instructions
    sqlcursor.executescript(sql_command)
    connection.commit()

def get_campaign_in_channel(channelid: int):
    #get whether this is the designated admin channel
    sqlcursor.execute('SELECT CampaignID,Name FROM campaigns WHERE AdminChannelID=?', [str(channelid)])
    result = sqlcursor.fetchone()
    if result is not None:
        return result
    #otherwise get whether this is a player channel TODO
    sqlcursor.execute('SELECT campaigns.CampaignID,campaigns.Name FROM campaigns '
                      'JOIN characters  ON characters.CampaignID = campaigns.CampaignID '
                      'JOIN players ON players.CharacterID = characters.CharacterID '
                      'WHERE players.GmChannelID=? OR players.RpChannelID=?', [str(channelid),str(channelid)])
    result = sqlcursor.fetchone()
    if result is not None:
        return result
    #otherwise get whether this is an encounter channel TODO
    sqlcursor.execute('SELECT campaigns.CampaignID,campaigns.Name FROM campaigns '
                      'JOIN characters ON characters.CampaignID = campaigns.CampaignID '
                      'JOIN charactersinencounters ON charactersinencounters.CharacterID = characters.CharacterID '
                      'JOIN encounters ON encounters.EncounterID = charactersinencounters.EncounterID '
                      'WHERE charactersinencounters.PersonalEncounterChannelID=? OR encounters.EncounterChannelID=?', [str(channelid), str(channelid)])
    result = sqlcursor.fetchone()

    if result is not None:
        return result
    return None

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')
    global debugchannel
    debugchannel = await bot.fetch_channel(DEBUG_CHANNEL_ID)
    await debugchannel.send("I Have Awoken")

"""@bot.event
async def on_error(self, event, *args, **kwargs):
    await debugchannel.send(event)
    super()"""

@bot.hybrid_command(name="sync")
async def sync_commands(ctx : commands.Context):
    if ctx.author != await bot.fetch_user(292351160185257984):
        await ctx.send("You are not him")
        return
    await ctx.send("Syncing commands")
    await bot.tree.sync(guild=ctx.guild)
    await bot.tree.sync()
    await ctx.send("sync complete")

@bot.hybrid_group(fallback="get")
async def campaign(ctx: commands.Context):
    result = get_campaign_in_channel(ctx.channel.id)
    if result is None:
        await ctx.send("There is no campaign in this channel")
    else:
        await ctx.send("The campaign in this channel is " + str(result[0]) + ":" + result[1])



@campaign.command(name="create")
async def create_campaign(ctx : commands.Context, name: str):
    if get_campaign_in_channel(ctx.channel.id) is not None:
        await ctx.send("There is already a campaign in this channel: " + get_campaign_in_channel(ctx.channel.id)[0])
        return
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You are not an administrator, perhaps have an admin create the campaign and transfer it to you?")
        return

    # create a player channel category
    player_channel_category = await ctx.guild.create_category(name=f"{name} Players",reason="automatically created by the campaign bot on campaign creation")
    # create an encounter channel category
    encounter_channel_category = await ctx.guild.create_category(name=f"{name} Encounters",reason="automatically created by the campaign bot on campaign creation")

    player_role = await ctx.guild.create_role(name= name+ " Player",color=Colour.blue(), hoist=True,mentionable=True,reason="automatically created by the campaign bot on campaign creation")
    spectator_role = await ctx.guild.create_role(name= name+ " Spectator",color= Colour.greyple(),mentionable=True,reason="automatically created by the campaign bot on campaign creation")

    #hide other players' channels from all players
    await player_channel_category.set_permissions(player_role,view_channel=False,send_messages=False, reason="automatically created by the campaign bot on campaign creation")
    await encounter_channel_category.set_permissions(player_role,view_channel=False,send_messages=False,reason="automatically created by the campaign bot on campaign creation")
    #let spectators see and say whatever they want
    await player_channel_category.set_permissions(spectator_role,view_channel=True,send_messages=True,reason="automatically created by the campaign bot on campaign creation")
    await encounter_channel_category.set_permissions(spectator_role,view_channel=True,send_messages=True,reason="automatically created by the campaign bot on campaign creation")

    sqlcursor.execute("INSERT INTO campaigns (AdminChannelID,GMUserID,Name, PlayerChannelGroupID, EncounterChannelGroupID, PlayerRoleID, SpectatorRoleID) VALUES (?,?,?,?,?,?,?)",[str(ctx.channel.id),str(ctx.author.id),name,str(player_channel_category.id),str(encounter_channel_category.id),str(player_role.id),str(spectator_role.id)])
    sqlcursor.connection.commit()

    await ctx.send("Campaign created with name " + name)

@campaign.command(name="delete")
async def delete_campaign(ctx: commands.Context):
    campaign = get_campaign_in_channel(ctx.channel.id)
    if campaign is None:
        await ctx.send("There is no campaign in this channel")
        return
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You are not an administrator, perhaps have an admin create the campaign and transfer it to you?")
        return
    view = Confirm()
    await ctx.send("Are you sure you want to delete this campaign and all associated channels and data (ENSURE ALL CHANNELS ARE BACKED UP)",view=view)
    await view.wait()
    if view.value is None:
        print('Timed out...')
    elif view.value:
        print('Confirmed...')
        sqldata = None
        deletedChannels =[]
        #delete all related channels
        sqlcursor.execute("SELECT campaigns.PlayerChannelGroupID, campaigns.EncounterChannelGroupID, players.GmChannelID,players.RpChannelID,charactersinencounters.PersonalEncounterChannelID,encounters.EncounterChannelID "
                          "FROM campaigns "
                          "LEFT JOIN characters ON campaigns.CampaignID=characters.CampaignID "
                          "LEFT JOIN players ON players.CharacterID=characters.CharacterID "
                          "LEFT JOIN charactersinencounters ON charactersinencounters.CharacterID=characters.CharacterID "
                          "LEFT JOIN encounters ON charactersinencounters.EncounterID=encounters.EncounterID "
                          "WHERE campaigns.CampaignID=?",[str(campaign[0])])
        sqldata = sqlcursor.fetchall()
        for row in sqldata:
            for col in row:
                if col is None:
                    continue
                print(col)
                deletedChannels.append(col)
                await (await bot.fetch_channel(col)).delete(reason="Campaign deletion")

        # delete all related roles
        sqlcursor.execute("SELECT PlayerRoleID, SpectatorRoleID FROM campaigns WHERE campaigns.CampaignID=?",[str(campaign[0])])
        sqldata = sqlcursor.fetchone()
        await (await ctx.guild.fetch_role(sqldata[0])).delete(reason="Campaign deletion")
        await (await ctx.guild.fetch_role(sqldata[1])).delete(reason="Campaign deletion")

        #delete the campaign entries TODO check whether cascade deletes associated data
        sqlcursor.execute("DELETE FROM campaigns WHERE CampaignID=?",[str(campaign[0])])
        sqlcursor.connection.commit()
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
    get_login(bot)
    start_database()
    #client.run(TOKEN)
    bot.run(TOKEN)
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
