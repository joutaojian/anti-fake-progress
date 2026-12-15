# 手册：命令、台账与规则

README 只讲"是什么、怎么装、怎么用"。这份补齐剩下的细节。

---

## 一、命令参考

前置：Python 3.8+，零依赖。（让 agent 跑的话，这一步不需要你操心。）

所有命令都可以直接对 agent 说，agent 会替你跑；想自己敲也行。

| 命令 | 作用 |
|---|---|
| `audit.py init --mainline "把 demo 发出去"` | 建台账。可加 `--lock-days 90 --lock-deliverables 30 --start 2026-12-01` |
| `audit.py log --type T --title "..."` | 记一条。可加 `--url` `--file` `--date` `--amount` |
| `audit.py audit` | 完整判决。`--brief` 一行版，`--json` 机器可读 |
| `audit.py probe "一句话"` | 查这句话踩了第几步，返回反问与动作 |
| `audit.py watch` | 只在红灯 / 死循环时输出完整判决，退出码 2 |
| `audit.py words` | 打印触发词表（markdown） |
| `audit.py list --n 20` | 最近记录 |

全局参数：`--ledger <path>`（默认 `./.anti-fake-progress/ledger.json`）、`--today YYYY-MM-DD`（补算历史）。

## 二、事件类型与记分

| type | 含义 | 分数 |
|---|---|---|
| `delivery` | 公开发布、上线、交给外部的人 | **+10**（无链接 = 0，记作疑似） |
| `feedback` | 外部真实反馈（不是朋友客套） | +2 |
| `revenue` | 收入 | +20 |
| `input` | 学习、收藏、笔记、看教程 | **0** |
| `plan` | 计划、复盘、路线图 | **0** |
| `switch` | 换主线、开副线 | **−20** |

输入和计划不进分子，只进"你拿什么骗自己"的证据。

## 三、台账格式

本地 JSON，随便看、随便改，改完重跑 `audit` 即可：

```json
{
  "mainline": { "name": "把 demo 发出去", "start": "2026-12-01", "lock_days": 90, "lock_deliverables": 30 },
  "events": [
    { "date": "2026-12-10", "type": "input", "title": "看了三篇拆解", "verified": true },
    { "date": "2026-12-11", "type": "delivery", "title": "v0.1 上线", "url": "https://example.com", "verified": true }
  ],
  "ideas": ["2026-12-12 想转去做 AI 工具站（锁定期结束后再看）"]
}
```

数据只在本地，不上传（`.gitignore` 已排除 `.anti-fake-progress/`）。

## 四、判定规则（硬阈值，不打折）

| 条件 | 判决 |
|---|---|
| 近 7 天 交付=0 且 输入≥5 且（计划变更≥2 或 换线≥1） | **死循环** |
| 距上次交付 >14 天，或（交付=0 且 输入≥3） | **红灯** |
| 交付=0，或 距上次交付 >7 天 | **黄灯** |
| 交付≥1 且 距上次交付 ≤7 天 | **绿灯** |
| 锁定期内出现换线 | 越界：记一次，强制压回黄灯（不允许判绿） |

- 有效交付 = 有链接 / 有文件 / 有可核对记录。
- D 从**上次有效交付**算起，不从前天你"感觉很忙"算起。
- 死循环那条是靶心：它对应"深夜焦虑 → 复盘 → 写更详细的计划 → 恢复期待 → 跳回第 3 步"。

## 五、触发词（AI 什么时候该开口）

三档处置完全不同，完整词表见 [../references/trigger-words.md](../references/trigger-words.md)。

| 档 | 例子 | 处置 |
|---|---|---|
| **硬触发** | 我这周在… / 在打基础 / 要不要先学X / 换赛道 / 等我准备好就发 / 再打磨一版 / 我发了 | 记账，按需出判决 |
| **软触发** | 状态不错 / 挺充实 / 有点迷茫 / 你觉得我这样对吗 | 一句反问，不打断 |
| **禁触发** | 报错、调试、改文案、排版 / 生病、失业、家里 / 闲聊 | 直接干活，不审计 |

同一条消息里既有硬触发又带具体活（"我这周在准备发布，先帮我把这段改顺"）→ **先干活**，账压到最后一行。

扩词只改 `scripts/triggers.json`，然后重新生成文档：

```bash
python scripts/audit.py words > references/trigger-words.md
```

## 六、定时巡检

```bash
# cron：每天 21:00 只看红灯，红了就退出码 2
0 21 * * * cd ~/project && python ~/.dsh/skills/anti-fake-progress/scripts/audit.py watch
```

在 DSH 里更简单，直接建一条定时任务：

> 每天 21:00 跑一次 `audit.py audit --brief`，红灯就把"唯一动作"原样发我，绿灯只说一句。

## 七、安装的其他方式（README 里只写了最简单的那种）

```bash
# 手动 clone（就是 agent 帮你做的那一步）
git clone https://github.com/joutaojian/anti-fake-progress.git ~/.dsh/skills/anti-fake-progress

# 只用命令行，不进 skill 目录也行
git clone https://github.com/joutaojian/anti-fake-progress.git
python anti-fake-progress/scripts/audit.py --help

# 给别的 agent：SKILL.md 是纯 markdown 提示词，references/ 是知识库，scripts/ 可选
```

## 八、FAQ

**它会不会变成新的"计划成瘾"？**
这是本项目最当心的事。所以它的输出被限制成一种东西：**一个动作**。如果你开始花一小时加插件、调阈值、美化报表——那就是第 3 步，停，去交付。

**判错了怎么办？**
基本都是同一类原因：交付没记链接。补 `--url` 或 `--file` 重跑即可。

**不想记台账能不能用？**
能。SKILL.md 里写死了阈值，直接问三个可核对的问题（上次公开发布是哪天？链接在哪？这周有几件？），手算结果必须和脚本一致。

**同时做好几件事怎么办？**
锁定期内只允许一条主线，其余写进 `ideas`（念头清单），满 30 件或 90 天再开。

**怎么改语气？**
判词集中在 `scripts/audit.py` 的 `say_it()` / `action()` 里。但别把它改成安慰机器人——那等于删掉这个项目。

## 九、开发与自测

```bash
python docs/render.py            # 重新生成 README 里的两张图（内容来自真实运行）
python scripts/audit.py --help   # 命令参考
```

自测（任意空目录）：

```bash
P=./scripts/audit.py
python $P init --mainline 测试 --start 2026-11-20
python $P log --type input --title a --date 2026-12-10
python $P log --type input --title b --date 2026-12-11
python $P audit --today 2026-12-14        # 期望：红灯 / 第4步
python $P log --type delivery --title c --url https://x --date 2026-12-12
python $P audit --today 2026-12-14        # 期望：绿灯
```

## 十、目录

```
.
├── SKILL.md                  # agent 读的主文件：姿态、触发词、审计流程、阈值
├── references/               # 诊断表、话术库、触发词表
├── scripts/audit.py          # 审计引擎（标准库，零依赖）
├── scripts/triggers.json     # 触发词唯一数据源
├── docs/                     # README 用图 + 本手册 + 图片生成脚本
├── examples/ledger.demo.json # 三周示例台账，跑出来就是红灯
└── CHANGELOG.md
```
