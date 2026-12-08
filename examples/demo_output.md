# 示例输出（脚本真实运行结果）

## 1) 统一社会信用代码校验

```
$ python scripts/uscc_check.py --file examples/leads_sample.csv
OK  | 91330100MA1AB12XYY | 结构自洽
OK  | 91330100MA1CD34XYD | 结构自洽
OK  | 91330200MA1EF56XY1 | 结构自洽
OK  | 91330200MA1GH78XYF | 结构自洽
OK  | 91330300MA1LJ90XYP | 结构自洽
OK  | 91330300MA1KL23XY3 | 结构自洽
OK  | 91330100MA1MN45XY7 | 结构自洽
OK  | 91330200MA1PQ67XYT | 结构自洽
SUMMARY | total=8 ok=8 bad=0 pass_rate=100.0%
```

退出码: 0

## 2) 线索打分与上榜理由

```
$ python scripts/lead_score.py --input examples/leads_sample.csv --top 5
| 排名 | 企业 | 城市 | 应用域 | 得分 | 级别 | 上榜理由 |
|---|---|---|---|---|---|---|
| 1 | 华东工业设备 A 公司 | 宁波 | 化工装备 | 90 | A | 证据链A+30 多源4+10 电话verified+25 关键角色decision+15 USCC通过+10 |
| 2 | 沿海化工装备 H 公司 | 嘉兴 | 化工装备 | 90 | A | 证据链A+30 多源4+10 电话verified+25 关键角色tech+15 USCC通过+10 |
| 3 | 江海电力设备 F 公司 | 湖州 | 电力设备 | 86 | A | 证据链A+30 多源3+6 电话verified+25 关键角色decision+15 USCC通过+10 |
| 4 | 长三角装备 B 公司 | 宁波 | 化工装备 | 86 | A | 证据链A+30 多源3+6 电话verified+25 关键角色purchase+15 USCC通过+10 |
| 5 | 江南食品机械 C 公司 | 嘉兴 | 食品包装机械 | 72 | A | 证据链B+18 双源2+4 电话verified+25 关键角色tech+15 USCC通过+10 |

SUMMARY | total=8 A=5 B=1 C=2 top=5
```

退出码: 0
