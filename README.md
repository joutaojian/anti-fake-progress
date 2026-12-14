# anti-fake-progress

> 一个反"伪进度"的 skill：不让 AI 当军师、不当安慰剂，只按**外部交付物**给你的进度打分，命中陷阱当场说破，一次只给一个动作。

[![license: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)

它来自一篇拆"八步温柔废掉一个年轻人"的长文的实操化改造：那八步（认知透支 / 多目标逃避 / 计划成瘾 / 无限准备 / 伪长期主义 / 高审美枪毙 / 风口清零 / 护自尊）不是靠意志力破的，而是靠**往机器齿轮里扔四颗沙子**：

| 沙子 | 打法 |
|---|---|
| 01 | 强制每周交付"丢人的第一版" |
| 02 | 记分牌硬切为外部交付物（输入、计划、复盘 = 0 分） |
| 03 | 单一主线 + 无聊锁定期（30 件 / 90 天） |
| 04 | 把 AI 降级为一线执行工 |

## 目录

```
.
├── SKILL.md                      # 主文件：常驻姿态、触发词、审计流程、判决模板、阈值
├── references/
│   ├── trigger-words.md          # 完整触发词表（由 audit.py words 生成，别手改）
│   ├── traps.md                  # 八步诊断表：症状/自我叙述/吃哪颗沙子/一句反问
│   └── interventions.md          # 反制话术库 + 处方库 + 休息怎么算 + 何时该停
├── scripts/
│   ├── audit.py                  # 审计引擎（标准库，无依赖）
│   └── triggers.json             # 触发词唯一数据源
├── examples/
│   └── ledger.demo.json          # 一份示例台账
├── LICENSE
└── CHANGELOG.md
```

## 装

```bash
git clone https://github.com/joutaojian/anti-fake-progress.git ~/.dsh/skills/anti-fake-progress
```

DSH 的技能根目录是 `$DSH_HOME/skills`（默认 `~/.dsh/skills`），放进去重开会话即可被检索到。
不想用 DSH 也行——`SKILL.md` 是纯说明文档，把 `references/` 和 `scripts/` 一起拷走，任何支持 markdown 提示词的 agent 都能用。

## 触发词（三档，处置不同）

## 用

```bash
cd 你的项目目录
python ~/.dsh/skills/anti-fake-progress/scripts/audit.py init --mainline "公众号日更"
python ~/.dsh/skills/anti-fake-progress/scripts/audit.py log --type input --title "看了三篇拆解"
python ~/.dsh/skills/anti-fake-progress/scripts/audit.py log --type delivery --title "《xxx》" --url https://...
python ~/.dsh/skills/anti-fake-progress/scripts/audit.py audit
```

输出：

```
【进度审计 · 2026-12-14】
事实：距上次公开交付 24 天（自建账起无交付）｜近7天 交付 0 / 输入 3 / 计划变更 0｜公众号日更（锁定期第 25/90 天 · 已交 0/30 件）
判定：红灯 · 命中第 4 步「无限准备」（已 24 天没有公开交付）
说破：你不是在准备，是在用准备替代交付。
唯一动作：把手里最新的半成品原样发出去，一个字都不改，链接回填台账。
回填：log 一条 delivery（带链接）；下次巡检 2026-12-15
```

其他命令：

```bash
python scripts/audit.py probe "我最近在搭一套 AI 工作流"   # 一句话查陷阱
python scripts/audit.py audit --brief                     # 一行，塞进聊天回复
python scripts/audit.py watch                             # 只看红/死循环，退出码 2 便于接 CI 或定时任务
```

## 判定规则（硬阈值，不打折）

| 条件 | 判决 |
|---|---|
| 近7天 交付=0 且 输入≥5 且（计划变更≥2 或 换线≥1） | 死循环 |
| 距上次交付 >14 天，或（交付=0 且 输入≥3） | 红灯 |
| 交付=0，或 距上次交付 >7 天 | 黄灯 |
| 交付≥1 且 距上次交付 ≤7 天 | 绿灯 |

- 有效交付 = 有链接 / 有文件 / 有可核对记录。**"我觉得我发过了"不算**，脚本会记成"疑似交付"，不参与计分。
- 输入、计划、复盘永远 0 分——这正是第 2 颗沙子。
- 锁定期内换线：记一次越界，新方向只准写进念头清单。

## 设计上刻意不做的事

- **不列清单**。一次只给一个动作——给清单等于亲手复刻"多目标逃避 + 计划成瘾"。
- **不羞辱**。说破的是记录（"24 天没交付"），不是人。靠打击自尊推动的干预一定会触发第 8 步的自我保护，然后失效。
- **不陪聊**。用户在做具体活时闭嘴干活；真实危机（健康/家庭/经济）时审计全部暂停。
- **不自我繁殖**。这个工具本身也可能是"爱上制定计划"的新变种，所以它的输出被限制成一种东西：一个动作。

## 自测

```bash
cd .  # 任意空目录
P=~/.dsh/skills/anti-fake-progress/scripts/audit.py
python $P init --mainline 测试 --start 2026-11-20
python $P log --type input --title a --date 2026-12-10
python $P log --type input --title b --date 2026-12-11
python $P audit --today 2026-12-14        # 期望：红灯 / 第4步
python $P log --type delivery --title c --url https://x --date 2026-12-12
python $P audit --today 2026-12-14        # 期望：绿灯
```

## 许可证

[MIT](LICENSE)。改词表、改阈值、改判决语气都随意，欢迎提 issue 说哪条不灵 —— 尤其是"它开始变成新的第 3 步陷阱"这种反馈。
