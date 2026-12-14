# Changelog

遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号用 [SemVer](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-12-14

首个可用版本。

### 新增

- **SKILL.md**：常驻姿态（5 条）、三档触发词表、五步审计流程、判决模板、硬阈值表、四颗沙子。
- **references/traps.md**：八步"伪上进"陷阱诊断表 —— 每步给可观察症状、用户自我叙述、吃掉哪颗沙子、一句反问；附三层共振解释与锁定期/念头清单规则。
- **references/interventions.md**：20+ 条反制话术、按陷阱分派的处方库、休息怎么算、以及"这套东西什么时候该停"。
- **references/trigger-words.md**：完整触发词表（由 `audit.py words` 从 `triggers.json` 生成）。
- **scripts/audit.py**：审计引擎，纯标准库。命令 `init` / `log` / `audit` / `probe` / `watch` / `words` / `list`。
  - 只认带链接/文件的有效交付；"我觉得我发过了"记为疑似交付，不计分。
  - 四档判决：绿灯 / 黄灯 / 红灯 / 死循环（计划变更 ≥2 且 0 交付）。
  - 锁定期内换线强制压回黄灯，不允许判绿。
- **scripts/triggers.json**：触发词单一数据源；缺失时脚本自动退回内置词表。
- **examples/ledger.demo.json**：三周示例台账，可直接跑出红灯判决。

### 已知限制

- 判断依赖台账的真实性，用户不记账就等于没有审计。
- 第 6 步（审美枪毙）与第 8 步（护自尊）无法纯靠记录判定，需要结合对话文本。
- 按字面匹配触发词，含插入字符的表达（如"搭 AI 工作流"）可能漏判，靠同义词兜底。
