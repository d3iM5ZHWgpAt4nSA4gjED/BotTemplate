# Telegram Bot 模板

一个基于 Pyrogram 的单文件 Telegram Bot 模板。[`main.py`](main.py) 已经处理机器人启动、YAML 配置读写、管理员授权、命令菜单和群组加入限制。开发时可以直接添加异步命令处理函数，复用现有配置和权限列表。

## 快速开始

1. 在项目目录安装 Python 依赖。

   ```shell
   python -m pip install Pyrogram PyYAML aiohttp yarl loguru
   ```

2. 向 Telegram 的 `@BotFather` 发送 `/newbot`，按提示创建机器人并取得 Token。在 Telegram 开发者站点的 **API development tools** 获取自己的 `api_id` 和 `api_hash`。[创建机器人](https://core.telegram.org/bots/tutorial#obtain-your-bot-token) · [获取 API 凭据](https://core.telegram.org/api/obtaining_api_id)

3. 在 `main.py` 同级目录创建 `config.yaml`，替换示例中的用户 ID、凭据和关闭密码。`SuAdmin` 填写你自己的 Telegram 数字用户 ID，YAML 中用整数表示。

   ```yaml
   SuAdmin: [123456789]
   Admin: []

   Bot:
     ApiId: 123456
     ApiHash: "YOUR_API_HASH"
     Token: "YOUR_BOT_TOKEN"

   Other:
     Password: "CHANGE_ME"
     Intro:
       Text: "欢迎使用我的机器人！"
   ```

4. 在项目目录启动机器人，然后在 Telegram 私聊中发送 `/start`、`/help` 和 `/stats`。用超管账号发送 `/stats`，可以确认管理权限和超管权限均已生效。

   ```shell
   python main.py
   ```

如果还不知道自己的数字用户 ID，可以先用 `SuAdmin: []` 启动。给机器人发送 `/start` 后，终端日志中 `Start Bot` 前的数字就是你的用户 ID。将它填入 `SuAdmin` 后重启。

发布到 GitHub 时，请将含有真实凭据的 `config.yaml`、`Bot.session` 及其附属文件保留在本地。

## 权限与命令

`Admin` 保存普通管理员的用户 ID，`SuAdmin` 保存超级管理员的用户 ID。代码中的 `admin_list` 已包含超管，`su_admin_list` 仅包含超管。需要调整超级管理员时，编辑 `config.yaml` 的 `SuAdmin`，再由当前超管执行 `/reload` 或重启程序。

| 权限 | 命令 | 用途 |
| --- | --- | --- |
| 所有用户 | `/start`、`/help`、`/version`、`/stats` | 查看机器人介绍、帮助、版本和自己的权限。帮助内容随权限变化。 |
| 管理员 | `/ping` | 测试机器人的消息延迟。模板中 `pub_ping` 的装饰器默认已注释，取消注释后即可使用。 |
| 超级管理员 | `/grant <用户 ID>`、`/ungrant <用户 ID>` | 授予或撤销普通管理员权限，并保存到 `config.yaml`。支持以空格分隔的多个 ID，也可以直接回复目标用户的消息并发送命令。 |
| 超级管理员 | `/reload` | 重读 `config.yaml`，刷新权限列表和 Telegram 命令菜单。 |
| 超级管理员 | `/leave` | 让机器人退出当前群组。 |
| 超级管理员 | `/stop <密码>` | 校验 `Other.Password` 后停止机器人进程。 |

当前的启动菜单包含 `/ping`。可以在 `init()` 和 `reloadbot()` 中统一菜单条目，让它们与已启用的命令一致。

## 常用配置

`command_description` 定义了配置路径、类型和默认值。启动或执行 `/reload` 时，程序会补齐缺失的字段，并将解析后的配置写回 `config.yaml`。自定义字段需要先登记，文件中的注释会在写回时丢失。

| 配置项 | 作用 |
| --- | --- |
| `Bot.CreateSession` | 默认 `true`，将会话保存为 `Bot.session`。设为 `false` 时使用内存会话。 |
| `Bot.Proxy` | Telegram 客户端的代理配置，默认留空。 |
| `Bot.HideCommand` | 设为 `true` 时清空 Telegram 命令菜单。已注册的命令仍可手动输入，`/help` 仍会回复。 |
| `Network.Proxy`、`Network.Timeout`、`Network.Retry`、`Network.OverridedUA` | 供 `requests_normallink()` 使用的 HTTP 请求配置。直连时将 `Network.Proxy` 设为 `null`，超时以秒计。 |
| `Other.Log.Enable`、`Other.Log.Name` | 控制启动时是否写日志文件，默认文件名为 `Bot.log`。 |
| `Other.Intro.Enable`、`Other.Intro.Text` | 控制 `/start` 是否回复及其回复内容。 |
| `Other.AvoidJoinGroups` | `0` 允许加入群组，`1` 仅允许管理员拉群，`2` 仅允许超管拉群。触发限制后机器人会自行退群。 |

可用 `/reload` 应用权限、菜单、简介、群组限制和 HTTP 请求配置。机器人凭据、Telegram 代理、会话模式和日志设置在启动时应用，修改后需要重启。

## 添加自己的命令

打开 `main.py`，在文件末尾的 `if __name__ == '__main__':` 之前加入下面的函数。这个 `/hello [名字]` 示例复用 `admin_list`，允许管理员和超管调用。

```python
@app.on_message(filters.command(["hello"]))
async def hello_command(client: Client, message: Message):
    if message.from_user is None or message.from_user.id not in admin_list:
        await message.reply_text("此命令仅限管理员使用。")
        return

    name = " ".join(message.command[1:]) or "管理员"
    await message.reply_text(f"你好，{name}！", parse_mode=pyrogram.enums.ParseMode.DISABLED)
```

1. 重启机器人，用管理员账号发送 `/hello 小明`，应收到 `你好，小明！`。省略名字时会回复 `你好，管理员！`。
2. 如果希望命令出现在 Telegram 菜单中，在 `init()` 和 `reloadbot()` 的列表中都加入 `BotCommand("hello", "向指定用户问好")`。
3. 如果希望命令出现在 `/help` 中，在 `help_bot()` 的管理员分支追加 `/hello [权限]` 和说明。公开命令可以去掉示例中的权限判断，并将帮助说明放在所有用户可见的部分。仅限超管的命令应检查 `su_admin_list`。

业务功能需要自己的配置时，先在 `command_description` 的父级 `Branch` 中加入键名，再定义该字段的完整路径、`type`、`Default` 和 `Branch: None`。例如，在 `Other` 下登记 `Greeting` 和 `Other.Greeting` 后，处理函数就能从 `config.config['Other']['Greeting']` 读取问候语。
