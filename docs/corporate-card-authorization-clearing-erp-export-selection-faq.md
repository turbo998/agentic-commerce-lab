# 企业费用卡：授权控制、清算与 ERP 导出是不同责任

[English](corporate-card-authorization-clearing-erp-export-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/card-clearing-erp/index.html)

## ① 摘要：授权批准既不是最终费用，也不是已入账

**公司购买权限、卡网络金融事件和会计导出分别管理。** Stripe Issuing 文档区分冻结、capture、部分/多次 capture 及后续调整；授权时控制不在 capture 时再次运行。Ramp ERP 集成则先取 ready 交易、写 ERP，再确认导出成功。“批准、清算、待同步、已同步”不能压缩成一个费用完成标志。[S1–S7]

**合成场景**：员工为常规商务差旅和 SaaS 购买付款。助手解释政策并建议费用分类，确定性服务执行预批准卡政策，财务把实际金融事件与 ERP 分录核对。

本主题研究**授权到清算再到会计生命周期**，不是票据 OCR、费用欺诈 benchmark 或 Agent 自主发卡。Stripe Issuing 与 Ramp 是不同产品边界；未建立原生 Stripe-to-Ramp 连接器或共同底层发卡栈。未操作卡、账户、购买、交易或 ERP 记录。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为 `null`。官方正文访问日 **2026-12-23 BJT**。须核实项目、国家、审核资格和客户权限。Stripe merchant-ID 控制标为私有预览，Autopilot 选项为公开预览；Ramp 原生集成计划档位与 API-managed connection 不同。不推断新 GA 日期或普遍可用。

## ② Q1 / Q2 / Q3：把 Agent 放在硬实时金融决策链之外

### Q1：卡授权时究竟有什么权限？

批准的购买请求是公司对明确业务范围的权限，不是网络授权或结算记录。购买前解析员工、实体、卡项目、商户/分类、币种和政策版本。模型可提出例外，不能静默改变已批准控制或预算。

Stripe 同步授权 webhook 文档有**两秒响应窗口**，超时后按 timeout/Autopilot 设置处理；部分决定不会发送 real-time request。因此慢模型、搜索或交互审批不能成为同步必经依赖。预先计算已批准政策，由确定性处理器配合明确审阅的fallback执行，独立记录真实决定原因。此窗口是提供商处理合同，不是模型实测延迟或可用性 SLA。[S1][S3]

`approved=true` 不证明集成正确响应；Stripe 建议检查 `request_history.reason` 中 webhook error/timeout/fallback。Spending aggregation 明示 best-effort，可能延迟，后续小费/费用也可能突破限额。不能承诺卡限额字段提供原子化公司全局预算；可另建预算占用和例外会计，但不宣称它能阻止每个网络金融事件。[S3][S4]

### Q2：最终交易为什么可能不同于批准的冻结？

Stripe Issuing 批准后预留资金，capture 创建 transaction 并释放/核对冻结。部分、多次以及特定商户类别允许的 overcapture 令授权和交易并非一对一；官方也记录没有匹配已批准授权的金融 capture。应当作为对账/例外义务，不是让 Agent 复现此类事件的操作说明。卡设 inactive 不保证撤回先前获准 capture。[S1][S2]

授权币种金额在 capture 前可能是估计；商户币种、卡币种、实际交易金额和余额影响分别保存。冻结释放/到期不是商户退款。授权指南区分 **2025-03-31.basil** 起的 `expired` 与旧版 `reversed`；迟到 capture 可与授权 expired 并存。固定版本并读真实交易，不只看授权状态。[S1]

退款/credit 是独立交易，未必可靠关联原授权；指南警告可能无关联或关联不准确。Refund reversal 可以是类型 `refund` 但金额为负的交易。使用额外合法证据匹配，歧义交财务；不能仅凭类型或相似商户名称强行匹配。[S2]

### Q3：何时费用才真正进入 ERP？

**Ramp API-based accounting connection** 的官方纯文本 ERP 指南说：用户在 UI 标 ready 后交易才可导出。取 `sync_status=SYNC_READY`，先写 ERP，再用正确 `sync_type`、稳定 `idempotency_key` 及 ERP `reference_id` 报成功/失败。Direct accounting connection 默认禁止 API 标同步；先选连接模型。`SYNC_READY` 不证明已入 ERP。[S5]

ERP 业务唯一性与确认幂等都要有。若 ERP 写成功但确认响应丢失，先查外部分录再重试，不能再记一笔费用。验证实体、科目、税/分类、收据、金额符号、币种和会计期间。Ramp 指出：适用未入账卡交易的 direct sync 日期可移到首个开放期间，CSV 不可假定同样自动处理；已入账保留日期，manual close-date 控制标为 Beta。[S6]

Ramp bill-match 指南要求已有卡交易已 cleared、尚未作为卡交易同步、且在 bill 原币种与选定账单等额。已导出的卡交易不能从 Ramp 撤回再匹配，修正应在会计软件执行。不能为强配改正确 bill，也不能把同一购买同时记卡费用和 bill 费用。[S7]

## ③ 三幅图：生命周期决策、架构与授权/订单顺序

图中使用文字逻辑角色，不用自造服务图标。

### 金融事件决策树

```mermaid
flowchart TD
    A["合成员工费用事件"] --> B{"哪一阶段证据？"}
    B -->|购买请求| C["批准公司范围，预备确定性政策"]
    B -->|授权请求| D["现有政策及已审阅fallback"]
    B -->|Capture或credit| E["记录实际金额、符号、币种和引用"]
    B -->|ERP导出候选| F["校验分类、实体和会计期间"]
    E --> G{"与授权范围及金融证据一致？"}
    G -->|否或未知| H["财务例外，保留真实金融事件"]
    G -->|是| I["生成会计记录，不重复记冻结费用"]
    F --> J["ERP唯一入账，核对丢失响应"]
    I --> J
    J --> K["核实ERP结果后才确认已导出"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["员工及财务负责人"] --> A["Agent解释政策和分类提案"]
        A --> P["批准范围和政策库"]
    end
    subgraph DP["不同产品边界的可选路径"]
        P --> S["如用Stripe Issuing：发卡授权服务"]
        S --> T["发卡冻结及真实交易"]
        R["如用Ramp：原生费用及会计记录"] --> E["Ramp API-managed或direct导出路径"]
        T --> L["项目专属金融对账"]
        E --> L
        L --> V["实体、分类、币种及期间校验"]
        V --> O["ERP唯一入账outbox"]
        O --> G["ERP分录和外部引用"]
        G --> L
        L --> X["例外、credit和账单核对"]
    end
```

### 授权、清算与会计顺序

```mermaid
sequenceDiagram
    participant U as 员工
    participant A as Agent
    participant P as 公司政策服务
    participant I as 所选卡项目
    participant L as 金融台账
    participant E as ERP适配器
    U->>A: 解释并申请允许的业务购买
    A->>P: 范围和政策提案
    P-->>U: 批准范围或人工例外决定
    U->>I: 在正常商户流程使用批准的卡
    I->>P: 在支持场景发送授权请求
    P-->>I: 确定性决定或已审阅fallback
    I-->>L: 冻结和后续真实capture/调整
    L->>L: 核对真实交易、币种和例外
    opt 费用获准且达到导出条件
        L->>E: 唯一会计记录及证据
        E-->>L: 核实的ERP引用或真实错误
        L->>L: 只有ERP证据后标已导出
    end
    L-->>U: 分别说明授权、金融和会计状态
```

## ④ 比较矩阵：选择控制面，不是通用费用 Agent

| 路径 | 适配 | 集成 | 风险及前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Stripe Issuing授权控制 | 已准入卡项目需消费前政策决定 | Card/cardholder控制、确定性webhook、fallback和原因监控 | 国家/项目资格、预览限定、聚合非原子、capture不重检 | 发卡授权，不是ERP入账或商户退款权限 | 卡项目合同、资金、决策服务、对账和例外 |
| Stripe Issuing金融事件 | 项目需记录真实capture/credit/调整 | Auth/transaction/balance引用、符号、币种和一对多事件 | 迟到/无关联/多笔事件；停卡不撤销已准capture | 卡项目真实金融记录，不是公司批准 | 金融操作、合同FX/费用、资金及争议 |
| Ramp原生会计集成 | 财务采用支持的厂商托管连接 | 提供商字段、收据、sync设置和计划 | 访问页F&O/Workday/Oracle Fusion标Enterprise，NetSuite/Intacct/Business Central标Plus；需核合同 | 厂商管理连接，不默认允许自定义API标同步 | 实际计划/提供商合同、配置、审核和修正 |
| Ramp API-managed ERP连接 | 自定义ERP数据交换 | 必需scope、ready、写ERP、确认及引用 | 不同于direct；迁移、实体/分类和丢失响应 | 自定义导出，不是支付送达或新发卡控制 | API集成、ERP许可、对账、运营和例外 |
| 财务例外流程 | 无关联credit、异常capture或重复入账 | 保留事件，在正确系统批准修正/争议 | 不虚构零值、强配或静默删台账 | 人负责的解决流程，不是预防保证 | 审核、修正、适用争议费及已核实损失 |

## ⑤ 成本与收益：冻结和 capture 不能记两次费用

[七卡就绪报告](../reports/2026-12-22-commerce-selection/card-clearing-erp/index.html)为合成研究；`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。迟到capture和导出重放用例未执行。

- `C_total = 项目或平台合同 + 集成 + 政策运营 + 资金成本 + 实际适用FX费用 + ERP导出 + 对账 + 例外`。
- `Exposure_view = 实际已记卡义务 + 剩余开放预算占用 + 已知未记调整`，按提供商去重，不保证未来网络最大敞口。
- `Net_card_financial_effect = Σ(实际有符号capture、credit及reversal影响)`，按提供商符号和币种；冻结不再算一笔已发生费用。
- `ERP_unreconciled = 需入账金融事件 - 已核实对应ERP分录`，按身份和金额核对，非简单条数相减。
- `B_net = 已核实节省工作 + 已核实避免重复成本 - 增量成本 - 已核实损失`；未实测收益或模型性能。

**官方价目表单列**：未核实/引用任何数值 Issuing、Ramp、卡、FX、interchange/rebate或ERP费率；按国家/项目/计划/实体获取合同。官方价格、合成用量和真实账单分开；未知费用或损失不为零。

## ⑥ 上线清单与官方来源

- [ ] 核实项目、发卡国家、审核、实体及实际产品准入。
- [ ] 区分公司购买批准与卡网络授权。
- [ ] 预先计算批准政策，模型/搜索不进入硬实时必经链。
- [ ] 明确审阅timeout/fallback及真实授权原因。
- [ ] 正确标明merchant-ID私有预览和Autopilot公开预览。
- [ ] 不将best-effort聚合承诺为原子全局预算。
- [ ] 分别核对冻结、部分/多次capture、迟到事件及有符号credit。
- [ ] 固定授权API版本及expired/reversed解释。
- [ ] 无关联退款/reversal歧义交财务，不强配。
- [ ] 选择Ramp direct或API-managed，核实计划/scope。
- [ ] ERP唯一入账后才确认导出，保留外部引用。
- [ ] 核对丢失ERP/确认响应，不重复记费。
- [ ] 入账前验证实体、期间、税/分类和票据。
- [ ] 避免卡/bill重复费用并遵守已同步交易匹配限制。
- [ ] 规划未知capture、fallback、无关联credit和重放；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [Stripe Issuing authorizations](https://docs.stripe.com/issuing/purchases/authorizations)：冻结、决定路径、incremental/expired及币种估计。
- **S2** [Stripe Issuing transactions](https://docs.stripe.com/issuing/purchases/transactions)：真实金融事件、capture控制边界、部分/多次capture及credit关联。
- **S3** [Stripe实时授权](https://docs.stripe.com/issuing/controls/real-time-authorizations)：两秒合同、fallback原因及公开预览。
- **S4** [Stripe spending controls](https://docs.stripe.com/issuing/controls/spending-controls)：merchant-ID私有预览、best-effort聚合及后续超额。
- **S5** [Ramp官方ERP指南纯文本正文](https://docs.ramp.com/llms-guides/erp-integrations.txt)：API/direct边界、ready、先ERP后确认及身份。HTML只回页面壳，已读官方正文。
- **S6** [Ramp Accounting概览](https://support.ramp.com/overview-of-ramp-accounting/)：提供商/计划、会计日期、票据支持和Beta close-date限定。
- **S7** [Ramp已有卡交易bill-match资格](https://support.ramp.com/troubleshooting-transaction-not-appearing-for-bill-match/)：清算、已同步和原币种匹配约束。

AI 辅助原创综合，无源文批量复制或金融操作。生产政策、会计及争议需责任人复核。
