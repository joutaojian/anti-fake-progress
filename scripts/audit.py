#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""anti-fake-progress：反"伪进度"审计引擎（仅标准库）

用法：
  python audit.py init --mainline "公众号日更" [--lock-days 90] [--lock-deliverables 30] [--start 2026-12-01]
  python audit.py log --type input --title "看了三篇拆解" [--date 2026-12-10] [--url URL] [--amount 0]
  python audit.py audit [--brief] [--json] [--today 2026-12-14]
  python audit.py probe "我最近在搭一套 AI 工作流"
  python audit.py watch [--today ...]
  python audit.py list [--n 20]

台账默认：./.anti-fake-progress/ledger.json
事件类型：delivery 外部交付 | input 输入 | plan 计划/复盘 | switch 换线 | feedback 外部反馈 | revenue 收入
"""

import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta

# ---------------------------------------------------------------- 编码
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

LEDGER_DIR = ".anti-fake-progress"
LEDGER_FILE = "ledger.json"
TYPES = ("delivery", "input", "plan", "switch", "feedback", "revenue")
TYPE_ZH = {
    "delivery": "交付",
    "input": "输入",
    "plan": "计划/复盘",
    "switch": "换线",
    "feedback": "反馈",
    "revenue": "收入",
}
SCORE = {"delivery": 10, "feedback": 2, "revenue": 20, "switch": -20, "input": 0, "plan": 0}

TRAP_NAME = {
    1: "认知透支",
    2: "多目标逃避",
    3: "计划成瘾",
    4: "无限准备",
    5: "伪长期主义",
    6: "高审美枪毙",
    7: "风口清零",
    8: "护住自尊",
}

PRESCRIPTION = {
    1: "把最近一次“看懂了”的东西写成 300 字发出去，带观点，不复述。",
    2: "今天只碰一件。写下它的名字，其余从今日清单划掉。",
    3: "今天禁止新增任何计划/模板/仪表盘；把已有计划的第 1 步做完并截图。",
    4: "把手里最新的半成品原样发出去，一个字都不改，链接回填台账。",
    5: "报三个数：本月交付件数、真实反馈条数、收入。三个都是 0 就换打法。",
    6: "设一个“烂版发布日”：故意发一版粗糙的，专练“被看见”。",
    7: "念头清单写一行，退出调研，回主线交一件。",
    8: "找一件 24 小时内能全力以赴完成的小事，做完，允许失败。",
}

TRIGGERS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "triggers.json")

# 内置兜底表：triggers.json 缺失时脚本仍可独立运行，语义与 json 一致
DEFAULT_TRAPS = [
    (1, ["懂了", "看明白", "底层逻辑", "认知", "方法论", "框架", "研究", "拆解", "趋势", "洞察", "看透"],
     "你上个月看懂的东西，变成了谁的什么？",
     "把最近一次“看懂了”的东西写成 300 字发出去，带观点，不复述。"),
    (2, ["同时", "兼顾", "几个方向", "都想要", "一边", "除了", "并行", "多头"],
     "如果只准留一个，你留哪个？",
     "今天只碰一件。写下它的名字，其余从今日清单划掉。"),
    (3, ["计划", "规划", "复盘", "模板", "系统", "工作流", "仪表盘", "打卡", "知识库", "效率", "自动化"],
     "这套系统上一次让你多交了哪一件东西？",
     "今天禁止新增任何计划/模板/仪表盘；把已有计划的第 1 步做完并截图。"),
    (4, ["准备", "打基础", "先学", "等我", "准备好", "再打磨", "调研", "对标", "沉淀", "补一下"],
     "第一版哪天发？给日期，不要“下个月左右”。",
     "把手里最新的半成品原样发出去，一个字都不改，链接回填台账。"),
    (5, ["长期主义", "复利", "延迟满足", "坚持", "熬", "十年", "沉淀期", "默默"],
     "说出这三个月交付的件数——不是字数，不是学习时长。",
     "报三个数：本月交付件数、真实反馈条数、收入。三个都是 0 就换打法。"),
    (6, ["不够好", "不满意", "拿不出手", "丢人", "粗糙", "再改", "打磨到", "等成熟"],
     "你是在要求质量，还是在要求不丢人？",
     "设一个“烂版发布日”：故意发一版粗糙的，专练“被看见”。"),
    (7, ["风口", "红利", "机会", "agent", "新模型", "赛道", "窗口期", "新玩法", "变现", "独立开发"],
     "上一个转向留下了什么？",
     "念头清单写一行，退出调研，回主线交一件。"),
    (8, ["状态不好", "不适合我", "时机不对", "方法有问题", "没睡好", "最近忙", "环境不行", "要是认真"],
     "有没有一件事，是你全力以赴之后仍然没成的？",
     "找一件 24 小时内能全力以赴完成的小事，做完，允许失败。"),
]


def load_triggers():
    """triggers.json 是词表唯一来源；坏了就退回内置表，不阻塞 probe。"""
    if os.path.exists(TRIGGERS_PATH):
        try:
            with open(TRIGGERS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("traps"):
                data["traps"] = [
                    (t["step"], t["words"], t["ask"], t.get("action", "")) for t in data["traps"]
                ]
                return data
        except Exception as e:  # noqa: BLE001 —— 词表坏了也要能跑
            print(f"⚠ triggers.json 读取失败，改用内置词表：{e}", file=sys.stderr)
    return {"hard": {}, "soft": [], "never": [], "traps": DEFAULT_TRAPS}


# ---------------------------------------------------------------- 台账 IO
def ledger_path(explicit=None):
    if explicit:
        return explicit
    return os.path.join(LEDGER_DIR, LEDGER_FILE)


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def parse_date(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


# ---------------------------------------------------------------- 指标
def compute(led, today):
    start = parse_date(led["mainline"]["start"])
    lock_days = int(led["mainline"].get("lock_days", 90))
    lock_items = int(led["mainline"].get("lock_deliverables", 30))
    ev = [e for e in led.get("events", []) if parse_date(e["date"]) <= today]

    week_from = today - timedelta(days=6)
    week = [e for e in ev if parse_date(e["date"]) >= week_from]

    deliveries = [e for e in ev if e["type"] == "delivery" and e.get("verified", True)]
    unverified = [e for e in ev if e["type"] == "delivery" and not e.get("verified", True)]
    week_del = [e for e in deliveries if parse_date(e["date"]) >= week_from]
    week_in = [e for e in week if e["type"] == "input"]
    week_plan = [e for e in week if e["type"] == "plan"]
    plan_total = [e for e in ev if e["type"] == "plan"]
    week_sw = [e for e in week if e["type"] == "switch"]
    week_fb = [e for e in week if e["type"] == "feedback"]
    week_rev = [e for e in week if e["type"] == "revenue"]

    if deliveries:
        last = max(parse_date(e["date"]) for e in deliveries)
        d_days = (today - last).days
        last_str = last.isoformat()
    else:
        d_days = (today - start).days
        last_str = None

    since_start = [e for e in deliveries if parse_date(e["date"]) >= start]
    elapsed = (today - start).days + 1
    locked = elapsed <= lock_days and len(since_start) < lock_items

    # 只进不出的天数：上次交付之后、有输入或计划的日子数（空白天不算，避免靠不记账洗白）
    by_day = {}
    for e in ev:
        by_day.setdefault(e["date"], set()).add(e["type"])
    streak_from = (parse_date(last_str) if last_str else start)
    streak = 0
    cursor = streak_from + timedelta(days=1)
    while cursor <= today:
        kinds = by_day.get(cursor.isoformat(), set())
        if "delivery" in kinds:
            break
        if "input" in kinds or "plan" in kinds:
            streak += 1
        cursor += timedelta(days=1)

    score = sum(
        SCORE.get(e["type"], 0)
        for e in week
        if e["type"] != "delivery" or e.get("verified", True)
    )

    W, IN, P, SW = len(week_del), len(week_in), len(week_plan), len(week_sw)

    if W == 0 and IN >= 5 and (P >= 2 or SW >= 1):
        verdict = "DEAD"
    elif d_days > 14 or (W == 0 and IN >= 3):
        verdict = "RED"
    elif W == 0 or d_days > 7:
        verdict = "YELLOW"
    else:
        verdict = "GREEN"

    # 锁定期内换线：即便今天交了东西，也压回黄灯（越界不等于崩盘，但不许判绿）
    if locked and SW >= 1 and verdict == "GREEN":
        verdict = "YELLOW"

    traps = []
    if IN >= 4 and W == 0:
        traps.append((1, f"近7天输入 {IN} 条、交付 0 件"))
    if SW >= 1:
        traps.append((2, f"近7天换线 {SW} 次"))
        traps.append((7, f"又一次“机会来了”（{SW} 次）"))
    if P >= 1 or len(plan_total) >= 3:
        traps.append((3, f"近7天计划/复盘 {P} 次，累计 {len(plan_total)} 次"))
    if W == 0 and d_days >= 10:
        traps.append((4, f"已 {d_days} 天没有公开交付"))
    if d_days >= 30 and IN > 0:
        traps.append((5, f"{d_days} 天无交付，仍在读/学"))
    if unverified:
        traps.append((6, f"有 {len(unverified)} 件“发了但没链接”的记录"))
    if streak >= 5 and W == 0:
        traps.append((8, f"连续 {streak} 天只进不出"))

    seen, ordered = set(), []
    for step, why in traps:
        if step not in seen:
            seen.add(step)
            ordered.append((step, why))

    pri = (
        {3: 0, 2: 1, 7: 2, 1: 3, 4: 4, 5: 5, 8: 6, 6: 7}
        if verdict == "DEAD"
        else {4: 0, 1: 1, 2: 2, 7: 3, 3: 4, 5: 5, 8: 6, 6: 7}
    )
    ordered.sort(key=lambda t: pri.get(t[0], 9))

    return {
        "today": today.isoformat(),
        "mainline": led["mainline"].get("name", "未命名"),
        "lock": {
            "days": lock_days,
            "items": lock_items,
            "elapsed": elapsed,
            "done": len(since_start),
            "locked": locked,
        },
        "d_days": d_days,
        "last_delivery": last_str,
        "week": {
            "delivery": W,
            "input": IN,
            "plan": P,
            "switch": SW,
            "feedback": len(week_fb),
            "revenue": len(week_rev),
            "score": score,
        },
        "streak_in_only": streak,
        "plan_total": len(plan_total),
        "verdict": verdict,
        "traps": [{"step": s, "name": TRAP_NAME[s], "why": w} for s, w in ordered],
        "unverified": len(unverified),
        "next_check": next_check(verdict, today),
    }


def next_check(verdict, today):
    delta = {"GREEN": 7, "YELLOW": 3, "RED": 1, "DEAD": 0}[verdict]
    return (today + timedelta(days=delta)).isoformat()


VERDICT_ZH = {"GREEN": "绿灯", "YELLOW": "黄灯", "RED": "红灯", "DEAD": "死循环"}


# ---------------------------------------------------------------- 渲染
def render(m):
    v = m["verdict"]
    name = VERDICT_ZH[v]
    lock = m["lock"]
    lock_txt = (
        f"{m['mainline']}（锁定期第 {lock['elapsed']}/{lock['days']} 天 · 已交 {lock['done']}/{lock['items']} 件）"
        if lock["locked"]
        else f"{m['mainline']}（锁定期已解锁）"
    )
    lock = m["lock"]
    lines = []
    lines.append(f"【进度审计 · {m['today']}】")
    if m["last_delivery"]:
        facts = f"事实：距上次公开交付 {m['d_days']} 天（{m['last_delivery']}）"
    else:
        facts = f"事实：建账第 {lock['elapsed']} 天，尚无公开交付"
    lines.append(
        facts + f"｜近7天 交付 {m['week']['delivery']} / 输入 {m['week']['input']} / 计划变更 {m['week']['plan']}"
        f"｜{lock_txt}"
    )
    if m["week"]["switch"]:
        lines.append(f"     近7天换线 {m['week']['switch']} 次 —— 越界")
    if m["unverified"]:
        lines.append(f"     有 {m['unverified']} 件“交付”没有链接/记录，不计分")
    if m["traps"]:
        top = m["traps"][0]
        lines.append(f"判定：{name} · 命中第 {top['step']} 步「{top['name']}」（{top['why']}）")
        rest = [t for t in m["traps"][1:]][:2]
        if rest:
            lines.append("     另有：" + "；".join(f"第 {t['step']} 步「{t['name']}」" for t in rest))
    else:
        lines.append(f"判定：{name}")
    lines.append(f"说破：{say_it(m)}")
    lines.append(f"唯一动作：{action(m)}")
    nxt = m["next_check"]
    nxt_txt = "今天内" if nxt == m["today"] else nxt
    lines.append(f"回填：log 一条 delivery（带链接）；下次巡检 {nxt_txt}")
    lines.append(f"本周记分：{m['week']['score']} 分（交付 +10/件，反馈 +2/条，收入 +20，换线 −20）")
    return "\n".join(lines)


def say_it(m):
    v, d, w = m["verdict"], m["d_days"], m["week"]
    if v == "DEAD":
        n = m.get("plan_total", 0)
        return f"这不是复盘，是第 {n + 1} 次重启同一套循环。"
    if v == "GREEN":
        return f"这周交付 {w['delivery']} 件，距离 {d} 天。保持。"
    if v == "RED":
        if w["input"] >= 3 and w["delivery"] == 0:
            return "你不是在准备，是在用准备替代交付。"
        return f"{d} 天没有东西到外面去。"
    if not m["last_delivery"] and w["input"] == 0:
        return "账上还是空的。先交一件，不用完美。"
    return "没有交付，只有动静。"


def action(m):
    if not m["traps"]:
        if not m["last_delivery"]:
            return PRESCRIPTION[4]
        return "维持节奏：确认下一件交付的日期，写进台账。"
    if m["verdict"] == "DEAD":
        return "今天不写计划、不复盘、不看方法论；只做一件 2 小时内能发出去的东西。"
    step = m["traps"][0]["step"]
    return PRESCRIPTION.get(step, PRESCRIPTION[4])


def brief(m):
    t = m["traps"][0] if m["traps"] else None
    tag = f"第{t['step']}步·{t['name']}" if t else "无命中"
    head = (
        "今天已交付"
        if m["last_delivery"] and m["d_days"] == 0
        else (f"{m['d_days']}天未交付" if m["last_delivery"] else "尚无交付")
    )
    return (
        f"[进度] {head} · 近7天 {m['week']['delivery']}交/{m['week']['input']}输 · "
        f"{VERDICT_ZH[m['verdict']]}({tag}) · 动作:{action(m)[:40]}"
    )


# ---------------------------------------------------------------- 命令
def cmd_init(a):
    path = ledger_path(a.ledger)
    if load(path) and not a.force:
        print(f"台账已存在：{path}（加 --force 覆盖）")
        return 0
    start = a.start or date.today().isoformat()
    led = {
        "mainline": {
            "name": a.mainline,
            "start": start,
            "lock_days": a.lock_days,
            "lock_deliverables": a.lock_deliverables,
        },
        "events": [],
        "ideas": [],
    }
    save(path, led)
    print(f"台账已建：{path}")
    print(f"主线：{a.mainline}｜开始 {start}｜锁定期 {a.lock_days} 天 或 {a.lock_deliverables} 件")
    print("下一步：log 至少一条 delivery，否则第一次审计必然红灯。")
    return 0


def cmd_log(a):
    path = ledger_path(a.ledger)
    led = load(path)
    if not led:
        print("没有台账，先 init。", file=sys.stderr)
        return 1
    if a.type not in TYPES:
        print(f"类型必须是：{', '.join(TYPES)}", file=sys.stderr)
        return 1
    d = a.date or date.today().isoformat()
    parse_date(d)
    verified = True
    if a.type == "delivery":
        verified = bool(a.url or a.file)
        if not verified:
            print("⚠ 没有链接/文件 → 记作“疑似交付”，不参与计分（防止自欺）")
    ev = {"date": d, "type": a.type, "title": a.title, "verified": verified}
    if a.url:
        ev["url"] = a.url
    if a.file:
        ev["file"] = a.file
    if a.amount:
        ev["amount"] = a.amount
    led.setdefault("events", []).append(ev)
    save(path, led)
    pts = 0 if (a.type == "delivery" and not verified) else SCORE[a.type]
    tail = "（0 分）" if pts == 0 else ("（+10 分）" if pts == 10 else f"（{pts:+d} 分）")
    print(f"已记：{d} {TYPE_ZH[a.type]}「{a.title}」{tail}")
    if a.type in ("input", "plan"):
        print("提醒：这类记录不产生进度。今天还欠一件外部交付。")
    if a.type == "switch":
        print("提醒：锁定期内换线 = 越界，已计入。新方向请写进念头清单。")
    return 0


def cmd_audit(a):
    path = ledger_path(a.ledger)
    led = load(path)
    if not led:
        print("没有台账，先 init。", file=sys.stderr)
        return 1
    today = parse_date(a.today) if a.today else date.today()
    m = compute(led, today)
    if a.json:
        print(json.dumps(m, ensure_ascii=False, indent=2))
    elif a.brief:
        print(brief(m))
    else:
        print(render(m))
    return 0


def cmd_probe(a):
    trig = load_triggers()
    text = a.text.lower()

    hard = [(cat, m) for cat, ws in trig["hard"].items()
            if (m := [w for w in ws if w.lower() in text])]
    soft = [w for w in trig["soft"] if w.lower() in text]
    plain = [w for w in trig["never"] if w.lower() in text]

    hits = []
    for step, keys, ask, act in trig["traps"]:
        matched = [k for k in keys if k.lower() in text]
        if matched:
            hits.append((step, matched, ask, act))
    hits.sort(key=lambda x: -len(x[1]))

    if hard:
        print(f"「{a.text}」")
        print("硬触发：" + "；".join(f"{c}（{', '.join(m[:3])}）" for c, m in hard))
    elif soft:
        print(f"「{a.text}」")
        print(f"软触发：{', '.join(soft[:3])} —— 只加一句反问，最长一行")
    elif plain and not hits:
        print(f"看起来是执行请求（命中：{', '.join(plain[:3])}），不审计，直接干活。")
        return 0
    else:
        print(f"「{a.text}」")

    if not hits:
        if any(k in text for k in ("发出去", "发了", "发布", "上线", "交付", "交了")):
            print("听起来是交付。要的是链接和日期，不是叙述。")
            print('  回填：log --type delivery --title "..." --url <链接>')
        else:
            print("没闻到明确的陷阱。可以直接问：上一件公开交付是几号？")
        return 0

    for step, matched, ask, act in hits:
        print(f"  命中第 {step} 步「{TRAP_NAME[step]}」← {', '.join(matched[:4])}")
        print(f"  反问：{ask}")
        print(f"  动作：{act or PRESCRIPTION[step]}")
    if len(hits) > 2:
        print("  （命中超过两条：先别选，说明此刻最该做的是交付，不是判断）")
    print("  记 0 分。这句话不产生进度。")
    return 0


def cmd_words(a):
    trig = load_triggers()
    print("<!-- 由 scripts/audit.py words 从 scripts/triggers.json 生成，别手改 -->")
    print("")
    print("# 触发词表")
    print("")
    print("按**意思**判，不按字面判。下面的词只是最常见的说法，同义表达一样算数。")
    print("")
    print("## 硬触发 —— 命中就记账，并按需出判决")
    print("")
    print("| 类别 | 触发词 |")
    print("|---|---|")
    for cat, ws in trig["hard"].items():
        print(f"| {cat} | {' / '.join(ws)} |")
    print("")
    print("## 软触发 —— 只加一句反问，不打断")
    print("")
    print(" / ".join(trig["soft"]))
    print("")
    print("## 禁触发 —— 优先级高于上面所有")
    print("")
    print(" / ".join(trig["never"]))
    print("")
    print("## 词 → 陷阱映射")
    print("")
    print("| 步 | 陷阱 | 触发词 | 反问 | 唯一动作 |")
    print("|---|---|---|---|---|")
    for step, ws, ask, act in trig["traps"]:
        name = TRAP_NAME.get(step, f"第{step}步")
        print(f"| {step} | {name} | {' / '.join(ws)} | {ask} | {act or PRESCRIPTION.get(step, '')} |")
    print("")
    return 0


def cmd_watch(a):
    path = ledger_path(a.ledger)
    led = load(path)
    if not led:
        print("没有台账，先 init。", file=sys.stderr)
        return 1
    today = parse_date(a.today) if a.today else date.today()
    m = compute(led, today)
    if m["verdict"] in ("RED", "DEAD"):
        print(render(m))
        return 2
    print(brief(m))
    return 0


def cmd_list(a):
    path = ledger_path(a.ledger)
    led = load(path)
    if not led:
        print("没有台账，先 init。", file=sys.stderr)
        return 1
    ev = sorted(led.get("events", []), key=lambda e: e["date"])[-a.n:]
    for e in ev:
        flag = "" if e.get("verified", True) else " [未验证]"
        print(f"{e['date']}  {TYPE_ZH[e['type']]:<4}  {e['title']}{flag}")
    print(f"共 {len(led.get('events', []))} 条，显示最近 {len(ev)} 条。")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="audit.py", description="反伪进度审计")
    p.add_argument("--ledger", help="台账路径（默认 ./.anti-fake-progress/ledger.json）")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("init", help="建台账")
    pi.add_argument("--mainline", required=True)
    pi.add_argument("--lock-days", type=int, default=90, dest="lock_days")
    pi.add_argument("--lock-deliverables", type=int, default=30, dest="lock_deliverables")
    pi.add_argument("--start")
    pi.add_argument("--force", action="store_true")
    pi.set_defaults(func=cmd_init)

    pl = sub.add_parser("log", help="记一条")
    pl.add_argument("--type", required=True, choices=TYPES)
    pl.add_argument("--title", required=True)
    pl.add_argument("--date")
    pl.add_argument("--url")
    pl.add_argument("--file")
    pl.add_argument("--amount", type=float)
    pl.set_defaults(func=cmd_log)

    pa = sub.add_parser("audit", help="出判决")
    pa.add_argument("--brief", action="store_true")
    pa.add_argument("--json", action="store_true")
    pa.add_argument("--today")
    pa.set_defaults(func=cmd_audit)

    pp = sub.add_parser("probe", help="一句话查陷阱")
    pp.add_argument("text")
    pp.set_defaults(func=cmd_probe)

    pw = sub.add_parser("watch", help="只看红灯（红/死循环返回码 2）")
    pw.add_argument("--today")
    pw.set_defaults(func=cmd_watch)

    ps = sub.add_parser("list", help="最近记录")
    ps.add_argument("--n", type=int, default=20)
    ps.set_defaults(func=cmd_list)

    pw2 = sub.add_parser("words", help="打印触发词表（markdown）")
    pw2.set_defaults(func=cmd_words)

    a = p.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
