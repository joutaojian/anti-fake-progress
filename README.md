# anti-fake-progress

**一个会拒绝安慰你的进度审计 skill。**

它不让 AI 当军师、不当安慰剂，只按**外部交付物**给你的进度打分；命中"伪上进"陷阱就当场说破，并且一次只给一个动作。

[![license](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](scripts/audit.py)
[![deps](https://img.shields.io/badge/dependencies-0-black.svg)](scripts/audit.py)

![终端输出示例](docs/demo.png)

---

## 它为什么存在

有一类"上进"是不会失败的：收藏教程、搭工作流、写五年计划、研究新风口——**每一步都挑不出毛病，但五年后手里什么都没有**。这不是懒，也不是不自律，而是一台能自我回收的机器：投入越多，越舍不得上场；越不敢上场，越需要更多"准备"来维持自我形象。

那篇拆"八步温柔废掉一个年轻人"的长文，把这台机器拆成了八个零件。本项目的判断是：**破法不在意志力，在于往齿轮里塞它消化不了的东西。**

![八步闭环 × 四颗沙子](docs/loop.png)

四颗沙子对应四件事：

| 沙子 | 打法 | 打掉什么 |
|---|---|---|
| 01 | 强制每周交付"丢人的第一版" | 无限准备、审美枪毙、护自尊 |
| 02 | 记分牌切换为外部交付物（输入/计划/复盘 = 0 分） | 认知透支、多目标、计划成瘾 |
| 03 | 单一主线 + 无聊锁定期（30 件 / 90 天） | 多目标、伪长期主义、追风口 |
| 04 | 把 AI 降级为一线执行工 | AI 时代新增的那一层放大器 |

---

## 安装

前置条件只有一个：**Python 3.8+**，不需要装任何依赖（`pip install` 都不用）。

### 方式一：作为 DSH skill 安装（推荐）

```bash
git clone https://github.com/joutaojian/anti-fake-progress.git ~/.dsh/skills/anti-fake-progress
```

DSH 的技能根目录是 `$DSH_HOME/skills`（默认 `~/.dsh/skills`）。放进去后重开会话，它就会出现在技能列表里，并在你汇报进度时自动触发——不需要点名。

### 方式二：只想用命令行

```bash
git clone https://github.com/joutaojian/anti-fake-progress.git
cd anti-fake-progress
python scripts/audit.py --help
```

`audit.py` 是自包含的，可以拷到任何地方单独跑。

### 方式三：给别的 agent 用

`SKILL.md` 是纯 markdown 提示词，`references/` 是知识库，`scripts/` 是可选加速器。把整个目录喂给任何支持 skill / system prompt 的 agent 即可；没有 python 也能用，判决规则在 SKILL.md 里写死了，手算结果必须一致。

---

## 五分钟上手

### 1. 建台账

```bash
cd 你的项目目录
python ~/.dsh/skills/anti-fake-progress/scripts/audit.py init --mainline "把 demo 发出去"
```

`--mainline` 写你**现在真的在死磕**的那一件事，不要写"提升自己"。

```
台账已建：.anti-fake-progress\ledger.json
主线：把 demo 发出去｜开始 2026-12-14｜锁定期 90 天 或 30 件
下一步：log 至少一条 delivery，否则第一次审计必然红灯。
```

### 2. 记一条真实的进展

```bash
# 输入（学习、收藏、笔记）—— 记 0 分，但仍然建议记，好知道自己在拿什么骗自己
python scripts/audit.py log --type input --title "看了三篇爆款拆解"

# 外部交付 —— 必须有链接或文件，否则记作"疑似交付"，不参与计分
python scripts/audit.py log --type delivery --title "《我用 90 天做了个没人看的东西》" --url https://mp.weixin.qq.com/s/xxxx
```

```
已记：2026-12-14 输入「看了三篇爆款拆解」（0 分）
提醒：这类记录不产生进度。今天还欠一件外部交付。
```

### 3. 出判决

```bash
python scripts/audit.py audit
```

```
【进度审计 · 2026-12-14】
事实：距上次公开交付 17 天（2026-11-27）｜近7天 交付 0 / 输入 3 / 计划变更 1｜独立开发·第一个付费用户（锁定期第 25/90 天 · 已交 1/30 件）
     有 1 件“交付”没有链接/记录，不计分
判定：红灯 · 命中第 4 步「无限准备」（已 17 天没有公开交付）
     另有：第 3 步「计划成瘾」；第 8 步「护住自尊」
说破：你不是在准备，是在用准备替代交付。
唯一动作：把手里最新的半成品原样发出去，一个字都不改，链接回填台账。
回填：log 一条 delivery（带链接）；下次巡检 2026-12-15
本周记分：0 分（交付 +10/件，反馈 +2/条，收入 +20，换线 −20）
```

### 4. 让它自己盯着（可选）

不想手动跑，就挂一条定时任务。例如每天 21:00 只看红灯：

```bash
# cron
0 21 * * * cd ~/project && python ~/.dsh/skills/anti-fake-progress/scripts/audit.py watch
```

`watch` 在红灯/死循环时打印完整判决并**返回退出码 2**，绿灯/黄灯只打一行，方便接通知、CI 或 bot。

在 DSH 里更简单，直接建一条定时任务，让它把 `audit --brief` 的结果推给你：

> 每天 21:00 跑一次 `audit.py audit --brief`，红灯就把"唯一动作"原样发我，绿灯只说一句。

---

## 命令参考

| 命令 | 作用 | 退出码 |
|---|---|---|
| `init --mainline "X"` | 建台账；可加 `--lock-days 90 --lock-deliverables 30 --start 2026-12-01` | 0 |
| `log --type T --title "..."` | 记一条；`--date` `--url` `--file` `--amount` | 0 |
| `audit` | 完整判决；加 `--brief` 一行版，`--json` 机器可读 | 0 |
| `probe "一句话"` | 查这句话踩了第几步，返回反问与动作 | 0 |
| `watch` | 只在红/死循环时输出完整判决 | 红/死循环 = 2 |
| `words` | 打印触发词表（markdown），改词表后重新生成文档 | 0 |
| `list --n 20` | 最近记录 | 0 |

全局参数：`--ledger <path>`（默认 `./.anti-fake-progress/ledger.json`）、`--today YYYY-MM-DD`（补算历史）。

## 事件类型与记分

| type | 含义 | 分数 |
|---|---|---|
| `delivery` | 公开发布、上线、交付给外部的人 | **+10**（无链接 = 0，记作疑似） |
| `feedback` | 外部真实反馈（不是朋友客套） | +2 |
| `revenue` | 收入 | +20 |
| `input` | 学习、收藏、笔记、看教程 | **0** |
| `plan` | 计划、复盘、路线图 | **0** |
| `switch` | 换主线、开副线 | **−20** |

记分牌是第 2 颗沙子的核心：**输入和计划不进分子，只进"你拿什么骗自己"的证据。**

## 台账格式

就是一个本地 JSON，随便看、随便改（改完重跑 audit 即可）：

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

数据只在你本地，不上传任何地方（`.gitignore` 已排除 `.anti-fake-progress/`）。

## 判定规则（硬阈值，不打折）

| 条件 | 判决 |
|---|---|
| 近 7 天 交付=0 且 输入≥5 且（计划变更≥2 或 换线≥1） | **死循环** |
| 距上次交付 >14 天，或（交付=0 且 输入≥3） | **红灯** |
| 交付=0，或 距上次交付 >7 天 | **黄灯** |
| 交付≥1 且 距上次交付 ≤7 天 | **绿灯** |
| 锁定期内出现换线 | 越界：记一次，强制压回黄灯（不允许判绿） |

- 有效交付 = 有链接 / 有文件 / 有可核对记录。**"我觉得我发过了"不算。**
- D 从**上次有效交付**算起，不从前天你"感觉很忙"算起。
- 死循环那一条是整个项目的靶心：它对应"深夜焦虑 → 复盘 → 写更详细的计划 → 恢复期待 → 跳回第 3 步"。

## 触发词（AI 什么时候该开口）

三档处置完全不同，完整词表见 [references/trigger-words.md](references/trigger-words.md)。

| 档 | 例子 | 处置 |
|---|---|---|
| **硬触发** | 我这周在… / 在打基础 / 要不要先学X / 换赛道 / 等我准备好就发 / 再打磨一版 / 我发了 | 记账，按需出判决 |
| **软触发** | 状态不错 / 挺充实 / 有点迷茫 / 你觉得我这样对吗 | 一句反问，不打断 |
| **禁触发** | 报错、调试、改文案、排版 / 生病、失业、家里 / 闲聊 | 直接干活，不审计 |

一条消息里既有硬触发又带具体活（"我这周在准备发布，先帮我把这段改顺"）→ **先干活**，账压到最后一行。扩词只改 `scripts/triggers.json`：

```bash
python scripts/audit.py words > references/trigger-words.md
```

---

## 目录

```
.
├── SKILL.md                      # 主文件：常驻姿态、触发词、审计流程、判决模板、阈值
├── references/
│   ├── trigger-words.md          # 完整触发词表（自动生成，别手改）
│   ├── traps.md                  # 八步诊断表：症状 / 自我叙述 / 吃哪颗沙子 / 一句反问
│   └── interventions.md          # 反制话术库 + 处方库 + 休息怎么算 + 何时该停
├── scripts/
│   ├── audit.py                  # 审计引擎（标准库，无依赖）
│   └── triggers.json             # 触发词唯一数据源
├── docs/
│   ├── demo.png / loop.png       # README 用图
│   └── render.py                 # 从真实输出重新生成两张图
├── examples/ledger.demo.json     # 三周示例台账，跑出来就是红灯
├── CHANGELOG.md
└── LICENSE
```

---

## FAQ

**它会不会变成新的"计划成瘾"？**
这是本项目最当心的事。所以它的输出被限制成一种东西：**一个动作**。如果你开始花一小时给 audit.py 加插件、调阈值、美化报表——那就是第 3 步，停，去交付。

**判错了怎么办？**
基本都是同一类原因：交付没记链接。补 `--url` 或 `--file` 重跑即可。判错的另一种可能是"你确实交了但没记"，那不是判错，那是记录问题。

**不想记台账，能不能用？**
能。SKILL.md 里写死了阈值，直接问三个可核对的问题（上次公开发布是哪天？链接在哪？这周有几件？），手算结果必须和脚本一致。

**同时在做好几件事怎么办？**
锁定期内只允许一条主线，其余写进 `ideas`（念头清单），满 30 件或 90 天再开。这不是效率建议，是防止"每条路都正确，所以每条都能逃"。

**它会不会很烦？**
有明文边界：你在干活时不审、真实危机时不审、两次拒绝后降级为周检一次。

**怎么改语气？**
判词集中在 `audit.py` 的 `say_it()` / `action()` 两个函数里，改那几行就行——但注意别把它改成安慰机器人，那等于删掉这个项目。

## 开发

```bash
python docs/render.py                # 重新生成 README 图（内容来自真实运行）
python scripts/audit.py --help       # 命令参考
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

## 许可证

[MIT](LICENSE)。改词表、改阈值、改判决语气都随意——尤其是欢迎提 issue 说"它开始变成新的第 3 步陷阱"这种反馈。
