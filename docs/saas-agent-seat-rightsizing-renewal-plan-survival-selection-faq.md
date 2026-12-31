# SaaS 续费 Agent：紧急期中加席，可能删掉原本排好的续费减席

[English](saas-agent-seat-rightsizing-renewal-plan-survival-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/study.html) · [SVG](../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改用户、许可、订阅、续费指令、订单或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：优化 Agent 已安排下期减席，后来紧急新人要现在加席。必须保住客户**获批未来商业意图**，不能假设旧 schedule 仍在。

- **Microsoft CSP new-commerce** 指南明确：期中 immediate change 会删原有 scheduled renewal changes。[1]
- **CSP 减席**受时间/数量限制，通常在这些 licenses 加入后七天，含初买、renewal、midterm add；partial upgrade 不自动开新 cancellation window。[2]
- **Google Annual/Fixed-Term** 期中去掉闲置许可也不降低已承诺付款；下期减席需真实 renewal option 和 renewal 时计入的许可准备。[4][5]

先辨 CSP、Microsoft direct MCA/MOSA、Google direct Annual/Flexible 或 reseller；不是一套 API policy。Monthly billing 不等于 monthly commitment。

**有日期证据**：Partner Center scheduled changes 更新 **2026-11-16**，customer subscription **11-25**，Microsoft direct **12-15**，Google **12-17**。[1][2][3][4][5][6] 未核验 1 月 1 日新政或真实节省。

## 2. 业务与架构师问答

### Q1：紧急加席前后，Agent 该核什么？

先读 current subscription 与已存 next-term instructions；Partner Center 明确 immediate midterm change 删除之前的 scheduled changes。[1] 紧急新增成功不证明减席排程仍在。

获准立即操作后，回读当前 quantity 和 future instructions；结合新人需求重核原续费意图，不盲重放过时低 quantity。未来承诺若变，需要更新客户/预算批准。

CSP scheduling 需 auto-renew enabled，并核 scheduled eligibility；不能为使 API 成功就偷偷开启续费。新旧 instruction forms 同传时文档有 precedence，需选有意且一致模型并回读。[1]

Renewal 在 term 最后一天后 UTC 零点起排队，文档说可达 24 小时；这是厂商流程提示，非本次实测时延，也不是再买一份的理由。[1]

### Q2：员工已 unassigned，就能立即退购席位吗？

Assignment 与 purchased quantity 不同。CSP 七天针对被加入的 licenses，应读真实 reducible count/deadline，不因少量新加就推断所有席位重开窗口；partial-upgrade 新订阅继承原 cancellation window，renewal 才新开。[2]

**Microsoft direct MCA** 又独立要求先 unassign，再降低采购 quantity，并有自身购买/续费窗口；MOSA、prepaid、reseller 不同，不能拿 direct-admin 步骤改 CSP 购买。[3]

撤访问可中断服务，却不一定减合同账。HR/IT 数据保留和采购两类批准都要，不为支出看板变小就删账号。

当前不合资格则保留承诺并排支持的获批续费计划；inactive user/unused seat 不保证现金退款。

### Q3：Google Workspace 的续费减席有何不同？

**Direct Annual/Fixed-Term** 去掉无用 licenses 后至 renewal 前付款不变；指南要求选 auto-renew with fewer licenses，再于 renewal 前准备不再需要的用户/许可，列有删除账号或 unassign 后转 Cloud Identity/Archived User 的替代，且要足够容量。[4]

这些不是同样安全的数据保留操作。Agent 应提议已批准的 identity/data 处理，不默认删用户省钱；reseller 客户被明确导向 reseller，不泛化 direct console。[4]

Annual 指南区分 commitment/payment frequency，plan start date 用 **Pacific Time**；不能套 Partner Center UTC 时钟，需取真实 provider renewal/effective date。提前取消仍可能付剩余承诺。[5]

Flexible 按月内账户/proration，但有 product/addon 例外；是另一商业计划，不是即时逃出年度承诺。[6] Plan transition、purchased count、assignment、真实 invoice 分别核验。

## 3. 决策与续费架构

```mermaid
flowchart TD
    A[Agent 先减下期又需现在加席] --> B[读 channel plan term quantity future instructions]
    B --> C{Native path}
    C -->|CSP new commerce| D[核 immediate eligibility 和 schedule deletion]
    C -->|Microsoft direct| E[MCA/MOSA/prepaid 与 unassigned capacity]
    C -->|Google direct annual/flexible| F[Commitment renewal option/license preparation]
    C -->|Reseller| G[获准 reseller 商业流程]
    D --> H[批准当前操作并重核未来承诺]
    E --> H
    F --> H
    G --> H
    H --> I[获准 native change]
    I --> J[回读当前 quantity 与存续 future instructions]
    J --> K[Renewal 后核实际 term quantity/invoice]
```

```mermaid
flowchart LR
    U[客户 HR IT 采购] --> A[续费 Agent]
    A --> C[控制面<br/>Customer Subscription Channel Current/Future批准]
    C --> M[Partner Center<br/>Immediate change 和 renewal instructions]
    C --> D[Microsoft direct billing<br/>Account type 与商业 quantity]
    C --> G[Google Workspace<br/>Annual/Flexible 与 renewal/license准备]
    M --> S[商业数据面<br/>Current quantity Future instructions Renewal result]
    D --> S
    G --> S
    S --> L[用户许可/服务另核]
    S --> I[真实 invoice credit commitment]
    I --> P[付款/应收对账]
```

```mermaid
sequenceDiagram
    participant U as 客户
    participant A as 续费 Agent
    participant B as Native billing/reseller
    participant H as IT/采购 owner
    U->>A: 紧急加席，保留续费优化
    A->>B: 读 quantity eligibility future instructions
    A->>H: 当前影响与可能删除 schedule
    H-->>A: 批准准确当前/未来意图
    A->>B: 支持且获准 immediate action
    A->>B: 回读 quantity 和 future instructions
    B-->>A: 真实 schedule 仍存/已变/缺失
    A->>H: 人员需求变化时重核未来 quantity
    A->>B: 获准支持 renewal instructions
    A->>B: 实际 renewal 后读 term quantity/invoice
    A-->>U: 当前服务与未来/真实商业结果分开
```

## 4. 平台与渠道选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Microsoft CSP new-commerce | Partner 管当前/未来 quantity | Immediate 清 schedule、窗口、queued renewal | 正确 CSP/customer/subscription/商业权限 | Partner quote、seat-term、排程和对账 |
| Microsoft direct MCA/MOSA/prepaid | Direct admin/billing 采购 | Account-type 与 unassigned 前提不同 | 真实 billing owner/contributor/admin 与原渠道 | 合同许可、credits、renewal、IT 服务 |
| Google direct Annual/Fixed-Term | 稳定承诺和未来 true-down | 期中 removal 不降账，需 renewal option/准备 | Billing management privilege，原 direct 合同 | Committed seat-term、identity/data、renewal |
| Google Flexible/reseller | 人员变动或 reseller 管购买 | 非年度同义，addon/channel 另核 | 实际 plan/reseller，不是通用 direct console | 地区合同价、active-account proration、例外 |

未核验同范围通用 `official_list_price`、节省或退款额。比较 **purchased commitment**，不只 assigned/active users；列明 plan transition/数据保留成本。

## 5. 指标计划与可视化学习

计划案例：scheduled reduction 后 immediate add、未来人员变、partial upgrade inherited window、direct/reseller错配、全分配、annual monthly bill、renewal排队、Google option漏配、保数据准备。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 当前 quantity 与未来获批计划存续 | `null` | `not_measured` |
| 真实 true-down、服务中断、重复采购、P95 | `null` | `not_measured` |
| 通用减席/退款额 | 未核验 | 不是 `official_list_price` |
| Rightsizing 案例与预算 | 架构示意 | `synthetic` |

`C_rightsize = 合同审核 + 获批 seat-term + 模型变更操作 + 许可数据准备 + renewal/invoice 对账`。更少 assignment 不是已测账单节省。

[交互 H5](../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/study.html) · [SVG](../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/index.html)。

## 6. 商业上线检查表

- [ ] 绑定真实 customer/tenant/subscription/channel。
- [ ] 分 commitment term、billing frequency、assignment。
- [ ] 读 reducible count/deadline，不泛化七天。
- [ ] 保留 partial-upgrade window inheritance。
- [ ] Immediate CSP 前保存 renewal intent。
- [ ] 之后重读 future instructions，不假设仍存。
- [ ] 未来人员变化须重批 quantity。
- [ ] 不为 API 成功偷偷开 renewal。
- [ ] 尊重真实 processing/effective dates。
- [ ] 明确 service/data-retention 批准后准备许可。
- [ ] 用 Google direct/reseller 和 Annual/Flexible 真实规则。
- [ ] 核 renewed term quantity、invoice/credit、现金。

### 官方证据

1. [Partner Center scheduled changes/期中删除](https://learn.microsoft.com/en-us/partner-center/developer/create-scheduled-changes)
2. [CSP subscription、减席窗口和 partial upgrade](https://learn.microsoft.com/en-us/partner-center/customers/create-a-new-subscription)
3. [Microsoft direct account-type 买减许可](https://learn.microsoft.com/en-us/microsoft-365/commerce/buy-licenses?view=o365-worldwide)
4. [Google direct 减席续费与准备](https://knowledge.workspace.google.com/admin/billing/reduce-user-licenses)
5. [Google Annual commitment/plan-date basis](https://knowledge.workspace.google.com/admin/billing/annual-fixed-term-plan)
6. [Google Flexible 与 addon 条件](https://knowledge.workspace.google.com/admin/billing/flexible-plan)

AI 辅助综合，未真实测试 tenant、renewal 或 refund；采购、HR/IT、billing owners 须核服务和合同影响。
