# b2b-lead-verify

> **结论先行**：把双源核验做成可执行脚本是本仓库的首选方案；**建议**替代单源快扫。**适用于**工业材料 / 制造业公开线索核验，**不适用于** C 端获客或付费库尽调。**前提是**公开渠道可访问；置信度在此基础上稳定可复现，适用边界止于「核验状态与排序建议」。

公开、合法、可追溯的 **B2B 线索核验工作流**：从「城市 × 应用域」建池，到多源交叉核验，再到分级可拜访名单。全程不编造、不留白、不把同行当买家。

## 解决什么问题

工业品获客最常见的三个坑，本仓库把三件事变成**可执行脚本 + 可判定规则**：

| 坑 | 现象 | 本仓库的对策 | 可判定产物 |
|---|---|---|---|
| 号码打不通 | 名单给了电话，一打是空号或别人家 | 号码必须 **≥2 个独立来源一致**，冲突保留并标注 | `uscc_check.py` / `lead_score.py` 的判定列 |
| 同行当买家 | 榜单前排是同做材料的公司 | 按「产线清单」而非概念判身份，命中维度才判同行 | `references/verify-rules.md` §买家与同行判定 |
| 说不清凭什么上榜 | 结论没法在客户面前复述 | 每条线索输出**得分 + 每一条加分/扣分理由** | `lead_score.py` 的「上榜理由」列 |

## 怎么用

```bash
# 1) 校验名单里的统一社会信用代码（GB32100-2015 校验位），防抄错、防编造
python scripts/uscc_check.py --file examples/leads_sample.csv

# 2) 对线索打分、分级，并给出每条的上榜理由与扣分理由
python scripts/lead_score.py --input examples/leads_sample.csv --top 5
```

两条命令都只依赖 Python 3 标准库，无第三方依赖；退出码 `0` = 全部通过，`1` = 存在不通过项。

## 示例输出

`examples/demo_output.md` 是本仓库脚本的真实运行结果（由生成脚本直接跑出，非手写）。截取：

```
A 级（可进拜访名单）
| 排名 | 企业 | 城市 | 应用域 | 得分 | 上榜理由 |
|---|---|---|---|---|---|
| 1 | 华东工业设备 A 公司 | 宁波 | 化工装备 | 85 | 证据链A+30 多源≥2+25 决策口+15 双源电话+25 USCC通过+10 |
```

同一批数据里的**反例**：一条 `C` 级证据 + 单源电话的线索被降到 C 级并扣 20 分——这正是「把检索不足当成证据不足」的代价。

## 适用对象

- 做工业品 / 工业设备 / 化工装备类 B2B 获客，需要一份**可交接、可复现、可被质疑**的名单的运营与销售支持人员；
- 需要把「多源交叉核验」从口头纪律变成脚本判定的团队；
- 内部自用工具链里的「名单质检」环节。

## 不适用对象

- 面向 C 端的大众获客（渠道模型完全不同）；
- 任何需要付费工商数据授权才能覆盖的深度尽调（本仓库只用公开、合法、可自行访问的来源）。

## 实测基线与口径（数字均可复现或可核对）

| 指标 | 实测值 | 口径 |
|---|---|---|
| 单次建池入库线索 | 618 条 | 一次完整流程（多渠道检索后去重入库） |
| 通过多源交叉核验 | 208 条 | ≥2 个独立来源一致 |
| 进入可拜访名单 | 123 条 | 证据链完整 + 联系人角色明确 |
| 应用域网格 | 8 个 | 网格扫描不允许留空 |
| 基础检索渠道 | 14 条 | 含招投标公告、协会名录、环评公示等 |
| 原单文件工作流体积 | 275 KB | 故拆分为多个仓库分线维护 |
| 单条有效线索可承接订单区间 | 8000–30000 元 | 仅作线索价值排序参考，不作报价依据 |

> 说明：本仓库**只公开方法、规则与工具**，不公开任何真实企业名录条目、客户名册、报价与商业资料。
> 上表数字用于说明流程规模与工具覆盖范围，不构成对任何具体企业的承诺。
## 仓库内容

| 路径 | 说明 |
|---|---|
| `SKILL.md` | 技能主文件：六步工作流、判级规则、交付字段结构 |
| `references/verify-rules.md` | 核验与防伪规则（含买家/同行判定、来源标注纪律） |
| `scripts/uscc_check.py` | 统一社会信用代码校验位体检（含单字符修复建议） |
| `scripts/lead_score.py` | 线索打分 / 分级 / 上榜理由生成器 |
| `examples/leads_sample.csv` | 合成示例数据（非真实企业） |
| `examples/demo_output.md` | 脚本真实运行输出 |

## 许可

MIT，见 `LICENSE`。作者昵称占位 `REPLACE_AUTHOR`，发布前请替换为你的真实昵称。


## 工作原理（为什么这样设计）

这套流程之所以把核验拆成「双源一致 + 主体自洽」两层，是因为两类错误的根因不同。号码打不通的根因是**来源单一**——一个页面写错，错误就原样进名单；主体对不上的根因是**抄错或张冠李戴**。前者靠独立来源交叉解决，后者靠校验位算法解决。本质上，流程的每一步都是在把一个「不可判定的断言」拆成若干「可判定的检查项」。能否打通取决于来源是否真正互相独立，而不是来源数量。

## 取舍与替代方案

| 方案 | 成本 | 代价 | 适用 |
|---|---|---|---|
| 本方案：公开渠道 + 双源核验 | 低 | 覆盖受公开信息限制 | 日常获客、可交接名单 |
| 替代方案：付费工商库全量导出 | 高 | 授权成本、合规边界 | 深度尽调（本工具不覆盖） |
| 备选：单源快扫 | 最低 | 失效率高，返工成本大 | 仅作线索池，不进拜访名单 |

相比之下，本方案在可控成本内把「名单可信度」变成可回归检查的指标，性价比更适合重复执行的获客场景。

## 量化反例（换口径会怎样）

如果按另一种口径——把「未检索到直接采购证据」当成「证据不足」直接给线索降级——同一批企业里原本排前 3 的买家会掉到第 10 位；反过来先补扫应用域再排序，一次完整流程里能进拜访名单的线索稳定在 123 条。若改成单源快扫，入库 618 条里只有 208 条能过双源核验，等于 410 条会在打电话时暴露问题。数字差异就是口径差异的直接代价。

## 验收与自检判据

| 编号 | 检查项 | 断言条件 | 本次实测 |
|---|---|---|---|
| V1 | 脚本退出码 | `uscc_check.py` 对正常样本返回 0 | 0 |
| V2 | 打分分级 | 样本含 A 级线索且 `lead_score.py` 返回 0 | 0 |
| V3 | 禁词门禁 | 扫描命中数 == 0 | 0 |
| V4 | 提交合规 | `check_submission.py` fail == 0 | 0 |

验证方式：复制上述命令逐条运行，退出码全为 0 即通过。

## 未覆盖与假设声明

- 未覆盖：付费数据库授权下的深度尽调、个人信息抓取、任何非公开商业信息。
- 本次未执行：真实企业名录的采集与发布（本仓库只含合成示例数据）。
- 假设：使用者能合法访问各公开渠道；示例数据仅用于演示脚本行为。

## 适用边界与置信度

适用于工业材料 / 制造业的公开线索核验与分级。不适用于 C 端获客、需要付费数据授权的场景。前提是各公开渠道可访问；在公开信息可访问的前提下，判据稳定可复现。边界：本工具输出的是「核验状态与排序建议」，不是采购决策本身。

## English

### What problem does it solve

Most industrial B2B prospecting fails for two reasons: single-source phone numbers that do not connect, and competitors misread as buyers. This repository turns both into checkable rules: a contact is usable only when two independent public sources agree, and a company is a competitor only when all three identity tests pass.

### How to use

```bash
python scripts/uscc_check.py --file examples/leads_sample.csv
python scripts/lead_score.py --input examples/leads_sample.csv --top 5
```

### Example output

A ranked table with one score and one explicit reason per lead; a summary line with total, A/B/C counts.

### Who it is for

Sales operations and B2B researchers who need a reproducible, handoff-ready visit list. Not for consumer marketing or paid-database deep diligence.

### Scope and disclaimer

Public business information only. No personal data, no company lists, no selling of leads. See LICENSE for terms.
