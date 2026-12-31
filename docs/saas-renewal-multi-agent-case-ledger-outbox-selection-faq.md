# SaaS续费多Agent协作：checkpoint保存对话，谁阻止过期批准、并发旧命令和未知结果重做？

[English](saas-renewal-multi-agent-case-ledger-outbox-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 2027-01-01 BJT本地参考实验，归2026-12-31夜班。合成续费服务case：客服想修功能、营销想发挽留、客户又转人工。输入 `synthetic`；本地SQL结果已观察，模型/商家/工作流引擎与商业指标 `not_measured`。

## 📌 核心选型结论速览

**工作流持久化、商业命令准入、真实供应商效果分别建账。** LangGraph/Temporal解决恢复/重试编排，不把一次保存的`approved=true`变成永久采购权，也不与ERP/支付原子提交。[S1][S2]

本轮提供可离线运行的[stdlib Python+SQLite参考实现](../reports/2026-12-31-commerce-peer/renewal-case-ledger/case_ledger.py)：准确case revision/actor/operation/期限绑定、单case在途预留、事务outbox、相同key恢复、派发前重验与原意图回读。

**封存本地观察：8个并发repair提案，1个准入、7个STALE_CASE、1条outbox；不是8个模型或1笔真实效果。** 17项本地检查与[sealed proof](../reports/2026-12-31-commerce-peer/renewal-case-ledger/functional-proof.json)可重新验证；数据库只在自有临时目录，不归档。

## 🎯 Q&A：谁能动同一续费case，转人工以后旧任务怎么办？

### Q1：给每个Agent加checkpointer或把API包成activity，不就exactly-once了吗？

不是。LangGraph完成task可重用结果，但开始未完成的task可能再次运行；Temporal Activity成功后若Worker未把完成记录上报也可重试。API/资金幂等由实际被调用服务及业务键负责，不由节点名/对话ID自动保证。[S1][S2]

将workflow thread、商业case、批准记录、command key与provider原资源分别关联。模型只提命令；实际适配器重新读权威状态。恢复时不要复用缓存的“allow dispatch”布尔值或checkpoint里的旧时间作为当前许可。

### Q2：本地实现到底保证什么，为什么要在真正派发前再核一次？

单次SQL事务在写锁内读当前case/批准与fresh clock，核revision/owner/operation/期限及已知证据，插outbox、消费批准并预留case。准入会把revision从N升到N+1，command保存accepted revision；其他仍持N的提案被拒。

真正claim dispatch时，再核N+1是否仍当前、owner、批准期限与冻结payload。期间handoff/证据变化会再升版本，**尚未派发的旧命令标superseded**；已派发或结果未知的命令不因版本变化被虚构取消。

默认证据是unknown，不自动给grant或营销同意。已付续费拒重收，marketing未知/拒绝不被支持工单或预算批准覆盖。两个事务故障注入检查确认：outbox插入失败或case reservation失败，不留下部分批准消费/预留。

### Q3：进程重启、批准过期或人工接手后，能换key重新做吗？

不能把未知当失败。已claim但未得结果，无论是否来得及标UNKNOWN，恢复都不自动再次dispatch。相同key/相同冻结request返回原记录；相同key变更request拒绝。

本地轨迹里，派发后handoff再reopen，UNKNOWN与active intent仍保留，新key被`UNRESOLVED_COMMAND`拒绝。模拟原意图回读可在批准过期/owner变化后记录原事实，保留当前human owner；这不是授予新执行权，更不是供应商验签或真实支付确认。

**边界必须保留：**本lab是单tenant、单续费incident/case级控制；actor是fixture标签，receipt是预先核好的模拟输入。没有身份认证、多tenant隔离、真实权威读回、worker fencing、跨系统事务或分布式exactly-once。目标去重也限本case；生产资金键应以真实provider/账户/订单或invoice语义全局协调，不能另开case绕过或替代原生幂等。

## 🧭 图解：工作流、case命令与供应商账三层

[交互式已封存轨迹](../reports/2026-12-31-commerce-peer/study.html#renewal-case-ledger) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/renewal-case-ledger/architecture.svg)

```mermaid
flowchart TD
    A["客服/营销/人工对同一续费case提案"] --> B["核受控身份/原生证据与当前case版本"]
    B --> C{"准确批准/当前policy满足？"}
    C -->|否/未知/旧版| H["结构化拒绝/补证，不改key兜底"]
    C -->|是| T["本地事务：消费批准 + case预留 + outbox"]
    T --> D{"派发前仍有效？"}
    D -->|未派发且变更| S["标superseded，不假装外部已撤销"]
    D -->|有效| P["原业务键调用原生服务"]
    P -->|未知| U["保原意图/预留，回读与有owner恢复"]
    P -->|原生事实已核| R["原目标绑定回执，另核真实业务结果"]
```

```mermaid
flowchart LR
    W["LangGraph / Temporal / flow<br>编排checkpoint与重试"] --> C["Case authority适配器"]
    C --> A["受控批准/证据投影"]
    C --> O["本地事务outbox / command"]
    O --> P["真实provider / ERP / billing"]
    P --> R["原生读取/验证/幂等结果"]
    R --> O
    H["人工接手：改变case owner/version"] --> C
    O --> V["客户真实状态，非模型成功话术"]
```

```mermaid
sequenceDiagram
    participant A as 自动化提案
    participant L as Case/command账
    participant H as 人工owner
    participant P as Provider适配器
    A->>L: 同一case版本下提交已批命令
    L-->>A: 原command ID与QUEUED，不是效果
    L->>L: claim前重验版本/期限/证据
    L-->>P: 可开始原意图（生产仍须原生校验）
    P--xL: 结果丢失/未知
    H->>L: 接手case，保原active intent
    A->>L: 新key重做
    L-->>A: UNRESOLVED_COMMAND
    P->>L: 经核原意图回读（lab为fixture）
    L->>L: 只记录原事实，保留当前human owner
```

本地锁不能冻结外部合同变化；生产适配器要临执行核原生状态/条件，使用供应商语义幂等与恢复，不能把本地evidence投影当永久权威。

## 📊 编排与准入机制选型矩阵

| 机制 | 负责什么 | 不自动负责什么 | 架构/TCO |
|---|---|---|---|
| LangGraph task/checkpoint | 保存任务结果、恢复thread/HITL | 未完成task可能重跑；不原子包含外部效果 | 工程可组合case后端，实际存储/恢复另测 [S1] |
| Temporal workflow/activity | durable编排、activity重试/history | observed completion与多次执行不同；callee仍需幂等 | Worker/服务/运维，不以关闭重试当资金保证 [S2] |
| 此SQLite参考边界 | 本地case版本、批准/outbox原子准入与未知保留 | 非生产身份/多机资金事务/原生adapter | stdlib离线教学，不替代企业数据库/ERP权威 |
| 原ERP/CRM/数据库控制服务 | 生产case/批准/语义意图与原生条件 | 不能仅靠LLM摘要或GUI owner字段 | 复用现有真实系统，明确版本/时钟/租户/审计责任 |
| Provider订单/支付账 | 真正提交、幂等、资金状态/回读 | 不知道任意应用的全部case/批准政策 | 凭证/接口准入与财务对账，跟本地事务不同层 |

这些机制可组合，不是“SQLite代替LangGraph”或“装Temporal就没有重复扣款”。

## 🧪 可复现本地实验与成本

在仓库或离线materialized整合树根运行，Python3.12 stdlib，无需安装依赖/网络：

```powershell
python -B -m unittest discover -s reports\2026-12-31-commerce-peer\renewal-case-ledger -p test_case_ledger.py -q
python -B reports\2026-12-31-commerce-peer\renewal-case-ledger\case_ledger_demo.py --verify reports\2026-12-31-commerce-peer\renewal-case-ledger\functional-proof.json
```

`--verify`在新自有临时目录重跑，核三份源码SHA-256、检查汇总与确定性观察值，不改旧proof；它是完整性比对，不是生产签名验证。生成新历史使用`--output`新路径，拒覆盖已有文件。

| 合成用例 | 观察到的本地结果 |
|---|---|
| 8个并发repair提案、相同case revision | 1准入、7 stale、1 outbox row |
| 相同key/冻结request | 同一个command，outbox仍1条 |
| 派发前handoff | 不允许dispatch、superseded、释放未发送预留 |
| 派发后未知/handoff/reopen | UNKNOWN与原active保留，新key被拒 |
| 原fixture receipt晚到 | 原target保留、当前owner仍human |
| 已付续费再charge | ALREADY_PAID、0条该case outbox |

这些是`synthetic_inputs_observed_local_functional_results`，不是LLM正确率/供应商吞吐。测试含过期边界、错误scope/回执、未知证据、已确认目标新key、进程在claim后丢失以及事务失败rollback。

业务转化、真实功能恢复/收费、端到端P95、原生effects与TCO均`not_measured`；三项商业KPI为null。没有numeric official_list_price。生产成本含编排、权威读回/锁、outbox/worker、原生API、对账与人工未知恢复；不从1条本地记录推“零孤儿扣款”。

[七卡](../reports/2026-12-31-commerce-peer/renewal-case-ledger/index.html)所有本地计数来自proof；[H5轨迹](../reports/2026-12-31-commerce-peer/study.html#renewal-case-ledger)只展示已封存数据，不在浏览器执行SQL。

**能力雷达**：核当前LangGraph恢复与Temporal activity语义，避免把持久化误当业务exactly-once。实质新交付是此可运行case实验，不伪称框架今日发布或真实平台benchmark。

## 🛠️ 上线评审 Checklist

- [ ] 工作流thread、case、批准、command key与provider资源分开绑定。
- [ ] 模型只提案，真实身份/tenant/批准/原生证据由受控通道核。
- [ ] 准入消费批准、case预留与outbox在同一本地事务。
- [ ] 写锁后采fresh授权时钟；checkpoint旧时间不当当前许可。
- [ ] 派发前核当前版本/owner/期限/实际业务条件，不重放cached allow。
- [ ] 未派发可supersede；已派发/unknown不能靠handoff虚构取消。
- [ ] 新key不绕未知；同key改payload明确拒绝。
- [ ] 资金语义键跨case/系统按provider账户/原资源全局协调。
- [ ] 原生效果仍需provider幂等、验证回读与worker fencing设计。
- [ ] 模拟receipt、actor标签与本地confirmed绝不当生产认证/付款证明。
- [ ] 本地投影可能滞后，不能原子冻结下游合同/库存/资金状态。
- [ ] 实验DB只存自己temp，不归档；商业/性能结论另测。

### 官方来源

- [S1 · LangGraph Functional API恢复、task与幂等](https://docs.langchain.com/oss/python/langgraph/functional-api)
- [S2 · Temporal Activity重试/完成记录与callee幂等](https://docs.temporal.io/activity-definition)
- [S3 · Python sqlite3事务与connection context manager](https://docs.python.org/3/library/sqlite3.html)

原创 AI 辅助研究与离线参考，不是生产授权/金融系统、法律保证或真实付款。
