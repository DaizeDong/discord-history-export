# discord-history-export

<!-- generated:languages -->
[English](README.md) | **简体中文**
<!-- /generated:languages -->

把已获授权的 Discord 历史记录导出成经过校验的 HTML 和 JSON 归档，存进一个私有的 Git 伴生仓。

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v1.2.2](https://img.shields.io/badge/Version-v1.2.2-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Engine: DiscordChatExporter](https://img.shields.io/badge/Engine-DiscordChatExporter-green)](https://github.com/Tyrrrz/DiscordChatExporter)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## 能做什么，不做什么

这是一个 Claude Code skill，它调用 [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter)，每次导出一个已授权的服务器（guild）或频道，可以按 ISO 日期限定范围，也可以把媒体文件一并下载。导出整个服务器时会带上其中的子区（thread）。导出格式是 HTML 和 JSON，以 Discord ID 作为身份标识，会检查本地媒体链接是否有效，每次运行都写一份带校验和的清单（manifest）。重试会写进新的尝试目录，不会覆盖之前的结果。另有一个整理工具，可以把从别处带进来的导出整理成按频道 ID 归档、经过校验的存档。

它是一次性的归档工具。它不做持续监控，不会越过机器人（bot）的权限去拿数据，也不导出个人账号数据或群组私信；这两类请用 Discord 官方的 **Request my Data**。它从不暂存、提交或推送归档。

每一步怎么做写在 [SKILL.md](skills/discord-history-export/SKILL.md)，为什么这样设计写在 [PHILOSOPHY.md](PHILOSOPHY.md)（英文）。

## 安装

<!-- generated:install -->
```text
/plugin install github:DaizeDong/discord-history-export
```
<!-- /generated:install -->

从源码安装：

```bash
git clone https://github.com/DaizeDong/discord-history-export.git
cd discord-history-export
pip install -r requirements.txt
pip install -e "$(git config --get fleet.guards)"
git config core.hooksPath .githooks
```

`fleet.guards` 指向本机的 fleet-guards 检出。辅助脚本通过 `fleet_guards` 包找到私有伴生仓，装不上这个包就直接报错。此外还需要 Python 3.10+、Git，以及一个受支持的 [DiscordChatExporter CLI 版本](https://github.com/Tyrrrz/DiscordChatExporter/releases)。脚本会探测导出器，但从不替你下载。

设置、命名目标（target）和 bot 令牌的来源都放在另一个私有伴生仓里。先建一个空的私有仓库并克隆下来，再初始化它，并填上导出器的路径：

```bash
python skills/discord-history-export/scripts/config_cli.py init --config-dir <private-clone>
python skills/discord-history-export/scripts/config_cli.py set --config-dir <private-clone> settings /exporter/path <exporter>
```

每项设置的含义、默认值和覆盖方式见 [CONFIG.md](CONFIG.md)（英文）。归档的目录结构、怎么搬迁和清理见 [DATA.md](DATA.md)（英文）。

用合成的值跑一次 plan，可以检查导出范围和目标位置，这一步不读取凭据，也不写任何文件：

```powershell
python "$SkillDir/scripts/export_history.py" plan --run-id synthetic-demo --guild-id 700000000000000001
```

## 局限

Discord 上的实际权限、导出器在各个平台上的兼容性、插件目录里是否已经启用、能否无人值守运行，这些本仓库都没有证明过。受支持的导出器版本列在 [credential transport](skills/discord-history-export/reference/credential-transport.md) 里。媒体如果只保留了远程 URL，打开时仍要联网；想存到本地就加 `--media`。导出器报错时，结果一律不算成功的归档。

## 文档

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)（英文）
- [DATA.md](DATA.md)（英文）
- [PHILOSOPHY.md](PHILOSOPHY.md)（英文）
- [ROADMAP.md](ROADMAP.md)（英文）
<!-- /generated:docs -->

## 致谢与引用

本仓库用 [skill-smith](https://github.com/DaizeDong/skill-smith)（MIT）构建，discord-history-export 使用自己的 [LICENSE](LICENSE)。引用 discord-history-export 请用 [CITATION.cff](CITATION.cff)（GitHub 上的 "Cite this repository"）。

## 许可

MIT 许可，见 [LICENSE](LICENSE)。
