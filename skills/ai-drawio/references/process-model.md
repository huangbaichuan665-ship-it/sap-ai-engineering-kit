# SAP 咨询练习的公开模型

使用 UTF-8 JSON，字段固定。每个对象的 `id` 在全模型唯一，用 1 至 24 个英文字母、数字、连字符或下划线，首字符为字母或数字。引用必须能指向已有对象，不能重复。文字使用非空单行，去掉首尾空白。

| 顶层字段 | 内容 |
| --- | --- |
| `schema` | 固定为 `sap-process/public-1` |
| `title`、`revision` | 短标题、从 1 开始递增的整数版本 |
| `mode` | 现状 `as_is`、目标 `to_be`、未说明 `unspecified` |
| `status` | 无未决项用 `ready`，仅有非阻塞项用 `ready_for_draft`，有阻塞项用 `blocked` |
| `sources` | 每项含 `id`、`line` 和 `quote`。行号从 1 开始，空行也计数。原句须与练习文件对应整行一致 |
| `lanes` | 每项含 `id`、角色名 `label`、来源编号数组 `refs`。数组顺序决定左右位置 |
| `steps` | 每项含 `id`、`kind`、泳道编号 `lane`、短动作 `label`、`system`、`refs` |
| `flows` | 每项含 `id`、起点编号 `from`、终点编号 `to`、`label`、`refs`。判断的所有出线都要写不同条件，其他线的 `label` 用 null |
| `questions` | 未解决问题数组。每项含 `id`、`severity`（`blocking` 或 `nonblocking`）、`text` 和受影响的泳道、步骤或线编号数组 `affects` |
| `proposals` | 建议字符串数组。没有建议时用空数组。建议不进入图中 |

每组 `refs` 至少引用一个来源。一个 `start`，至少一个 `end`，边界的 `system` 均为 null。中间节点用 `activity` 或 `decision`，编号按 `010`、`020` 这样的三位字符串递增。判断至少有两个不同去向，其他非终点只有一个去向。所有节点均须从起点可达且可以到达终点。不要把并行任务改写成二选一。

动作或判断的 `system` 填原文明确的系统名或原文中的“手工”。未知用 null，并在问题的 `affects` 列出受影响的步骤。系统名称出现在所引原句中只是最低要求，仍需逐一检查句意。解决问题要补充练习依据、更新对应引用并移出未决项。

## 最小完整示例

练习原文只有一行，内容为“学员手工检查练习卡后结束。”。文件只保留引号内的文字。

```json
{
  "schema": "sap-process/public-1",
  "title": "自检练习",
  "revision": 1,
  "mode": "unspecified",
  "status": "ready",
  "sources": [{"id": "S1", "line": 1, "quote": "学员手工检查练习卡后结束。"}],
  "lanes": [{"id": "L1", "label": "学员", "refs": ["S1"]}],
  "steps": [
    {"id": "START", "kind": "start", "lane": "L1", "label": "开始", "system": null, "refs": ["S1"]},
    {"id": "010", "kind": "activity", "lane": "L1", "label": "检查练习卡", "system": "手工", "refs": ["S1"]},
    {"id": "END", "kind": "end", "lane": "L1", "label": "结束", "system": null, "refs": ["S1"]}
  ],
  "flows": [
    {"id": "F1", "from": "START", "to": "010", "label": null, "refs": ["S1"]},
    {"id": "F2", "from": "010", "to": "END", "label": null, "refs": ["S1"]}
  ],
  "questions": [],
  "proposals": []
}
```

## 单页绘制范围

最多 4 条泳道、16 个节点，版本号最大 9999。尽量用短词。活动标签最多约 11 个汉字，判断最多约 6 个汉字。分支条件与来源编号需一起放入线上的标签。布局空间不足时停止并说明哪一处需要复核。输入符合结构要求并不保证能在一页排下。
