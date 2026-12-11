# -*- coding: UTF-8 -*-

import os
import json
import time
import yaml
import yarl
import asyncio
import aiohttp
import pyrogram
import contextlib
from loguru import logger
from pyrogram import Client, filters
from pyrogram.types import BotCommand, CallbackQuery, Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery

version_content = "1.0.0"
version_id = 2025030801
version_source = "Official"

command_description = {
    '.': {
        'Description': '配置文件',
        'type': 'dict',
        'Branch': ['SuAdmin', 'Admin', 'Bot', 'Network', 'Other'],
        'Default': {},
    },
    'Config': {
        'Description': '配置文件',
        'type': 'dict',
        'Branch': ['SuAdmin', 'Admin', 'Bot', 'Network', 'Other'],
        'Default': {},
    },
    'SuAdmin': {
        'Description': '超级管理员列表',
        'type': 'list',
        'Branch': None,
        'Default': [],
    },
    'Admin': {
        'Description': '管理员列表',
        'type': 'list',
        'Branch': None,
        'Default': [],
    },
    'Bot': {
        'Description': '机器人相关',
        'type': 'dict',
        'Branch': ['ApiHash', 'ApiId', 'CreateSession', 'Token', 'Proxy', 'HideCommand'],
        'Default': {},
    },
    'Bot.ApiHash': {
        'Description': 'ApiHash',
        'type': 'str',
        'Branch': None,
        'Default': {},
        'Hide': True,
    },
    'Bot.ApiId': {
        'Description': 'ApiId',
        'type': 'int',
        'Branch': None,
        'Default': {},
        'Hide': True,
    },
    'Bot.CreateSession': {
        'Description': '是否保存Session',
        'type': 'bool',
        'Branch': None,
        'Default': True,
    },
    'Bot.Token': {
        'Description': '机器人密钥',
        'type': 'str',
        'Branch': None,
        'Default': None,
        'Hide': True,
    },
    'Bot.Proxy': {
        'Description': '机器人代理',
        'type': 'dict',
        'Branch': None,
        'Default': None,
    },
    'Bot.HideCommand': {
        'Description': '是否隐藏命令',
        'type': 'bool',
        'Branch': None,
        'Default': False,
    },
    'Network': {
        'Description': '网络相关',
        'type': 'dict',
        'Branch': ['Proxy', 'Timeout', 'Retry', 'OverridedUA'],
        'Default': {},
    },
    'Network.Proxy': {
        'Description': '代理',
        'type': 'list',
        'Branch': None,
        'Default': None,
    },
    'Network.Timeout': {
        'Description': '超时时间',
        'type': 'int',
        'Branch': None,
        'Default': 5,
    },
    'Network.Retry': {
        'Description': '重试次数',
        'type': 'int',
        'Branch': None,
        'Default': 3,
    },
    'Network.OverridedUA': {
        'Description': '覆写UA',
        'type': 'str',
        'Branch': None,
        'Default': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36',
    },
    'Other': {
        'Description': '其他配置',
        'type': 'dict',
        'Branch': ['Log', 'Intro', 'Password', 'AvoidJoinGroups', 'RefreshFrequency'],
        'Default': {},
    },
    'Other.Log': {
        'Description': '日志相关',
        'type': 'dict',
        'Branch': ['Enable', 'Name'],
        'Default': {},
    },
    'Other.Log.Enable': {
        'Description': '是否保存日志',
        'type': 'bool',
        'Branch': None,
        'Default': True,
    },
    'Other.Log.Name': {
        'Description': '日志文件名称',
        'type': 'str',
        'Branch': None,
        'Default': 'Bot.log',
    },
    'Other.Intro': {
        'Description': '机器人介绍',
        'type': 'dict',
        'Branch': ['Enable', 'Text'],
        'Default': {},
    },
    'Other.Intro.Enable': {
        'Description': '是否开启介绍',
        'type': 'bool',
        'Branch': None,
        'Default': True,
    },
    'Other.Intro.Text': {
        'Description': '介绍文本',
        'type': 'str',
        'Branch': None,
        'Default': '这是一个用 `Telegram Bot Api` 来提供网站压力测试的平台捏 ~',
    },
    'Other.Password': {
        'Description': '密码',
        'type': 'str',
        'Branch': None,
        'Default': '1145141919810',
        'Hide': True,
    },
    'Other.AvoidJoinGroups': {
        'Description': '防拉群模式',
        'type': 'int',
        'Branch': None,
        'Default': 0,
    },
    'Other.RefreshFrequency': {
        'Description': '文本刷新频率',
        'type': 'int',
        'Branch': None,
        'Default': 5,
    },
}

def convert_space(s: str) -> str:
    temp = ""
    i = 0
    while i < len(s):
        try:
            if s[i] == "\\" and s[i + 1] == "s":
                temp = temp + " "
                i = i + 2
            elif s[i] == "\\" and s[i + 1] == "\\":
                temp = temp + "\\"
                i = i + 2
            else:
                temp = temp + s[i]
                i = i + 1
        except:
            temp = temp + s[i]
            i = i + 1
    return temp

def load_config(conf, path, lastpath):
    describe = command_description.get(path, 'None')
    if describe is None:
        logger.error("Config Error: Empty Path")
        os._exit(0)
    if describe['Branch'] is None:
        try:
            val = conf.get(path.split('.')[-1], None)
        except:
            return describe['Default']
        if val is None:
            return describe['Default']
        else:
            try:
                if describe['type'] == 'bool':
                    if str(val).lower() == 'true' or str(val) == '1':
                        return True
                    elif str(val).lower() == 'false' or str(val) == '0':
                        return False
                    else:
                        return bool(val)
                elif describe['type'] == 'int':
                    return int(val)
                elif describe['type'] == 'str':
                    return str(val)
                elif describe['type'] == 'list':
                    return list(val)
                elif describe['type'] == 'dict':
                    return dict(val)
                else:
                    return val
            except:
                logger.error(f"Config Error: Path {path} supposed to be {describe['type']} Instead of {type(val).__name__}")
                os._exit(0)
    else:
        thisbranch = {}
        for branch in describe['Branch']:
            if not describe['type'] == type(conf).__name__:
                logger.error(f"Config Error: Path {lastpath} supposed to be {describe['type']} Instead of {type(conf).__name__}")
                os._exit(0)
            if path == 'Config':
                thisbranch[branch] = load_config(conf, branch, branch)
            else:
                thisbranch[branch] = load_config(conf.get(path.split('.')[-1], describe['Default']), path + '.' + branch, path)
        return thisbranch

class Config:
    def __init__(self, configpath="./config.yaml"):
        logger.info('Initializing Config')
        tempconfig = {}
        try:
            with open(configpath, "r", encoding="UTF-8") as fp:
                tempconfig = yaml.safe_load(fp)
            self.config = load_config(tempconfig, 'Config', 'Config')
            with open(configpath, "w", encoding="UTF-8") as fp:
                yaml.safe_dump(self.config, fp, sort_keys = False, allow_unicode = True)
        except FileNotFoundError:
            logger.error("Config not found")
            os._exit(0)
    
    def Reload(self, configpath="./config.yaml"):
        logger.info('Reloading Config')
        tempconfig = {}
        try:
            with open(configpath, "r", encoding="UTF-8") as fp:
                tempconfig = yaml.safe_load(fp)
            self.config = load_config(tempconfig, 'Config', 'Config')
            with open(configpath, "w", encoding="UTF-8") as fp:
                yaml.safe_dump(self.config, fp, sort_keys = False, allow_unicode = True)
        except FileNotFoundError:
            logger.error("Config not found")
            os._exit(0)

    def Save(self, configpath="./config.yaml"):
        with open(configpath, "w", encoding="UTF-8") as fp:
            yaml.safe_dump(self.config, fp, sort_keys = False, allow_unicode = True)
    
    def LoadApiId(self):
        try:
            logger.info('Obtaining Bot ApiId')
            return self.config['Bot']['ApiId']
        except:
            logger.error("Bot ApiId not found")
            os._exit(0)
    
    def LoadApiHash(self):
        try:
            logger.info('Obtaining Bot ApiHash')
            return self.config['Bot']['ApiHash']
        except:
            logger.error("Bot ApiHash not found")
            os._exit(0)

    def LoadBotToken(self):
        try:
            logger.info('Obtaining Bot Token')
            return self.config['Bot']['Token']
        except:
            logger.error("Bot Token not found")
            os._exit(0)
    
    def LoadBotProxy(self):
        try:
            logger.info('Obtaining Bot Proxy')
            return self.config['Bot']['Proxy']
        except:
            logger.error("Bot Token not found")
            os._exit(0)
    
    def LoadSuAdmin(self):
        try:
            logger.info('Obtaining SuAdmin')
            return list(set(self.config['SuAdmin']))
        except:
            logger.error("SuAdmin not found")
            os._exit(0)
    
    def LoadAdmin(self):
        try:
            logger.info('Obtaining Admin')
            return list(set(self.config['SuAdmin'] + self.config['Admin']))
        except:
            return []
    
    def GetCreateSession(self):
        try:
            logger.info('Obtaining CreateSession')
            return bool((self.config['Bot']['CreateSession'] + 1) % 2)
        except:
            return False

config = Config()

app = Client("Bot", api_id = config.LoadApiId(), api_hash = config.LoadApiHash(), bot_token = config.LoadBotToken(), in_memory = config.GetCreateSession(), proxy = config.LoadBotProxy())

admin_list = config.LoadAdmin()
su_admin_list = config.LoadSuAdmin()

bot_me = None

proxy_pos = 0

wait_send = {}

def get_proxy():
    global proxy_pos
    proxy = None
    if not config.config['Network']['Proxy'] is None:
        proxy = config.config['Network']['Proxy'][proxy_pos]
        if proxy_pos + 1 == len(config.config['Network']['Proxy']):
            proxy_pos = 0
        else:
            proxy_pos = 1
    return proxy

async def requests_normallink(url: str, round: int):
    headers = {
        'User-Agent': config.config['Network']['OverridedUA']
    }
    proxy = get_proxy()
    org_url = url
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(yarl.URL(url, encoded=True), headers=headers, proxy=proxy, timeout=config.config['Network']['Timeout']) as res:
                content = await res.text()
                return content, res
    except:
        if round >= config.config['Network']['Retry']:
            return None, None
        return await requests_normallink(org_url, round + 1)

async def deletecommand(msg, message, t: int):
    await asyncio.sleep(t)
    try:
        await app.delete_messages(msg.chat.id, msg.id)
    except:
        pass
    try:
        await app.delete_messages(message.chat.id, message.id)
    except:
        pass

async def reloadbot():
    global admin_list, su_admin_list
    admin_list = config.LoadAdmin()
    su_admin_list = config.LoadSuAdmin()
    if config.config['Bot']['HideCommand'] == False:
        await app.set_bot_commands([
            BotCommand("help", "获取帮助菜单"), 
            BotCommand("version", f"获取版本信息 - {version_content} ({version_id})"),
            BotCommand("stats", "获取权限状态"),
            BotCommand("ping", "测试消息延迟")
        ])
    else:
        await app.set_bot_commands([])

@app.on_message(filters.command(['start']))
async def start_command(client: Client, message: Message):
    if len(message.text.split()) == 1:
        if config.config['Other']['Intro']['Enable'] == True:
            logger.info(f"{str(message.from_user.id)} Start Bot")
            await client.send_message(chat_id = message.chat.id, text = config.config['Other']['Intro']['Text'], reply_to_message_id = message.id)

@app.on_message(filters.command(['help']))
async def help_bot(client: Client, message: Message):
    logger.info(f"{str(message.from_user.id)} Get Help")
    content = f"欢迎使用 `{bot_me.first_name}` 呢 你可以使用以下指令呢 ~\n\n/help `获取帮助菜单`\n/version `获取版本信息 - {version_content} ({version_id})`\n/stats `获取权限状态`"
    if message.from_user.id in admin_list:
        content = content + "\n/ping `[管理]测试消息延迟`"
    if message.from_user.id in su_admin_list:
        content = content + "\n/grant `[超管]授权一个用户`\n/ungrant `[超管]取消用户授权`\n/stop `[超管]停止运行程序`\n/reload `[超管]重载配置文件`"
    msg = await client.send_message(chat_id = message.chat.id, text = content, reply_to_message_id = message.id)
    if not message.chat.type == pyrogram.enums.ChatType.PRIVATE:
        await deletecommand(msg, message, 10)

@app.on_message(filters.command(['version']))
async def get_version(client: Client, message: Message):
    logger.info(f"{str(message.from_user.id)} Get Version")
    cont = f"Version: `{version_content} ({str(version_id)})`\nSource: `{version_source}`"
    msg = await client.send_message(chat_id = message.chat.id, text = cont, reply_to_message_id = message.id)
    await deletecommand(msg, message, 10)

@app.on_message(filters.command(['stats']))
async def get_stats(client: Client, message: Message):
    logger.info(f"{str(message.from_user.id)} Get Stats")
    content = "你当前的权限状态是:\n\n管理权限: "
    if int(message.from_user.id) in admin_list:
        content = content + "✔"
    else:
        content = content + "❌"
    content = content + "\n超管权限: "
    if int(message.from_user.id) in su_admin_list:
        content = content + "✔"
    else:
        content = content + "❌"
    if int(message.from_user.id) in su_admin_list:
        content = content + f"\n\n超管数量: `{len(su_admin_list)}`" + f"\n管理数量: `{len(admin_list) - len(su_admin_list)}`"
    msg = await client.send_message(chat_id = message.chat.id, text = content, reply_to_message_id = message.id)
    await deletecommand(msg, message, 10)

@app.on_message(filters.command(['ping']))
async def pub_ping(client: Client, message: Message):
    if not int(message.from_user.id) in admin_list:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 您没有权限呢 请联系超管授权 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)
        return
    logger.info(f"{str(message.from_user.id)} Ping Bot")
    try:
        start = time.time() * 1000
        msg = await client.send_message(chat_id = message.chat.id, text = f"✔ Ping:", reply_to_message_id = message.id)
        end = time.time() * 1000
        msg_delay = (end-start)
        start = time.time() * 1000
        await client.edit_message_text(chat_id = msg.chat.id, message_id = msg.id, text = f"✔ Ping: `{msg_delay:.2f}ms`")
        end = time.time() * 1000
        msg_delay = (msg_delay + (end-start)) / 2
        start = time.time() * 1000
        await client.edit_message_text(chat_id = msg.chat.id, message_id = msg.id, text = f"✔ Ping: `{msg_delay:.2f}ms`")
        end = time.time() * 1000
        msg_delay = (msg_delay + (end-start)) / 2
        await client.edit_message_text(chat_id = msg.chat.id, message_id = msg.id, text = f"✔ Ping: `{msg_delay:.2f}ms`")
        await deletecommand(msg, message, 10)
    except Exception as e:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 测试延迟失败呢 ~\n\n错误: `{e}`", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)

@app.on_message(filters.command(['reload']))
async def reload_config(client: Client, message: Message):
    if not int(message.from_user.id) in su_admin_list:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 您没有权限呢 请在配置文件中设置呢 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)
        return
    config.Reload()
    msg = await client.send_message(chat_id = message.chat.id, text = f"✔ 配置重载完毕啦 ~", reply_to_message_id = message.id)
    await reloadbot()

@app.on_message(filters.command(['grant']))
async def grant(client: Client, message: Message):
    if not int(message.from_user.id) in su_admin_list:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 您没有权限呢 请在配置文件中设置呢 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)
        return
    if message.reply_to_message is not None:
        if message.reply_to_message.from_user.id in su_admin_list:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 对象已经是超管了呢 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
        elif message.reply_to_message.from_user.id in admin_list:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 对象已经是管理员了呢 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
        else:
            config.config['Admin'].append(message.reply_to_message.from_user.id)
            config.Save()
            await reloadbot()
            msg = await client.send_message(chat_id = message.chat.id, text = f"✔ 已将 `{message.reply_to_message.from_user.id}` 授权为管理员 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
    else:
        if len(message.text.split()) >= 2:
            content = ""
            grant_list = []
            for i in message.text.split()[1:]:
                try:
                    i = int(i)
                    if i not in su_admin_list and i not in admin_list:
                        config.config['Admin'].append(i)
                        grant_list.append(i)
                        content = content + "`" + str(i) + "` "
                except:
                    pass
            config.Save()
            await reloadbot()
            if len(grant_list) > 0:
                msg = await client.send_message(chat_id = message.chat.id, text = f"✔ 已将 {content} 授权为管理员 ~", reply_to_message_id = message.id)
                await deletecommand(msg, message, 10)
            else:
                msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 没有可授权的id呢 ~", reply_to_message_id = message.id)
                await deletecommand(msg, message, 10)
        else:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 命令格式不对哦 ~ 要这样使用呢: `/grant <可选:id>`", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)

@app.on_message(filters.command(['ungrant']))
async def ungrant(client: Client, message: Message):
    if not int(message.from_user.id) in su_admin_list:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 您没有权限呢 请在配置文件中设置呢 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)
        return
    if message.reply_to_message is not None:
        if message.reply_to_message.from_user.id in su_admin_list:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 对象已经是超管了呢 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
        elif message.reply_to_message.from_user.id not in admin_list:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 对象还不是管理员哦 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
        else:
            config.config['Admin'].remove(message.reply_to_message.from_user.id)
            config.Save()
            await reloadbot()
            msg = await client.send_message(chat_id = message.chat.id, text = f"✔ 已取消 `{message.reply_to_message.from_user.id}` 的授权 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
    else:
        if len(message.text.split()) >= 2:
            content = ""
            grant_list = []
            for i in message.text.split()[1:]:
                try:
                    i = int(i)
                    if i not in su_admin_list and i in admin_list:
                        config.config['Admin'].remove(i)
                        grant_list.append(i)
                        content = content + "`" + str(i) + "` "
                except:
                    pass
            config.Save()
            await reloadbot()
            if len(grant_list) > 0:
                msg = await client.send_message(chat_id = message.chat.id, text = f"✔ 已取消 {content} 的授权 ~", reply_to_message_id = message.id)
                await deletecommand(msg, message, 10)
            else:
                msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 没有可取消授权的id呢 ~", reply_to_message_id = message.id)
                await deletecommand(msg, message, 10)
        else:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 命令格式不对哦 ~ 要这样使用呢: `/ungrant <可选:id>`", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)

@app.on_message(filters.command(['stop']))
async def stop_bot(client: Client, message: Message):
    if not int(message.from_user.id) in su_admin_list:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 您没有权限呢 请在配置文件中设置呢 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)
        return
    try:
        logger.info(f"SuAdmin {str(message.from_user.id)} Stop Bot")
        if config.config['Other']['Password'] != message.text.split()[1]:
            msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 密码错误哦 ~", reply_to_message_id = message.id)
            await deletecommand(msg, message, 10)
        else:
            msg = await client.send_message(chat_id = message.chat.id, text = f"✔ 正在关闭 `Bot` ~", reply_to_message_id = message.id)
            os._exit(1)
    except:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 密码错误哦 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)

@app.on_message(filters.command(['leave']))
async def leave_group(client: Client, message: Message):
    if not int(message.from_user.id) in su_admin_list:
        msg = await client.send_message(chat_id = message.chat.id, text = f"❌ 您没有权限呢 请在配置文件中设置呢 ~", reply_to_message_id = message.id)
        await deletecommand(msg, message, 10)
        return
    logger.info(f"Leave Group {str(message.chat.id)}")
    await client.leave_chat(chat_id = message.chat.id)

@app.on_message(filters.new_chat_members)
async def auto_leave(client: Client, message: Message):
    for member in message.new_chat_members:
        if member.is_self == True:
            if config.config['Other']['AvoidJoinGroups'] == 1 and message.from_user.id not in admin_list:
                await client.send_message(chat_id = message.chat.id, text = f"❌ 机器人已启动防拉群模式 请联系管理员拉群", reply_to_message_id = message.id)
                await client.leave_chat(chat_id = message.chat.id)
            elif config.config['Other']['AvoidJoinGroups'] == 2 and message.from_user.id not in su_admin_list:
                await client.send_message(chat_id = message.chat.id, text = f"❌ 机器人已启动防拉群模式 请联系超管拉群", reply_to_message_id = message.id)
                await client.leave_chat(chat_id = message.chat.id)

@app.on_callback_query()
async def callback_query_handler(client: Client, callback_query: CallbackQuery):
    global wait_send
    if callback_query.data.split()[0] == 'stop':
        if not callback_query.from_user.id in admin_list:
            await client.answer_callback_query(callback_query.id, text = "❌ 您没有权限呢 ~ 请不要点击哦 ~", show_alert = True)
            return
        await client.answer_callback_query(callback_query.id, text = "✔ 已停止 ~", show_alert = True)
    else:
        await client.answer_callback_query(callback_query.id, text = "❌ 未知错误", show_alert = True)

def init():
    if config.config['Bot']['HideCommand'] == False:
        app.set_bot_commands([
            BotCommand("help", "获取帮助菜单"), 
            BotCommand("version", f"获取版本信息 - {version_content} ({version_id})"),
            BotCommand("stats", "获取权限状态"),
            BotCommand("ping", "测试消息延迟")
        ])
    else:
        app.set_bot_commands([])
    if config.config['Other']['Log']['Enable'] == True:
        logger.add(config.config['Other']['Log']['Name'])
        logger.enable(config.config['Other']['Log']['Name'])
    else:
        logger.disable(config.config['Other']['Log']['Name'])

def main():
    global bot_me
    while True:
        try:
            app.start()
            logger.info('Initializing Bot')
            bot_me = app.get_me()
            init()
            for admin_id in su_admin_list:
                try:
                    app.send_message(chat_id = admin_id, text = "`Bot` 启动啦 ~")
                except:
                    pass
            logger.info('Bot Start')
            pyrogram.idle()
        except:
            app.stop()
            os._exit(0)

if __name__ == '__main__':
    main()
