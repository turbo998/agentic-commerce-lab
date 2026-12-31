# 商旅 Agent：部分退款，不等于只取消一名旅客

[English](business-travel-agent-traveler-subset-cancellation-scope-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未 divide、建/确认取消报价、出票、credit 或退款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：员工不能出差，但同 booking 的同事继续飞。Agent 的批准必须指向真实 traveler/segments，不只是共享 booking reference。

- **Travelport reservation divide** 可把指定 traveler 移到新 child reservation，未发送者留 parent；divide 是独立动作，不是取消。[1]
- **NDC 有 channel/carrier 边界**：API 文档指向 Smartpoint Cloud，plugin guide 有条件支持，而 Cloud cancellation page 仍写多旅客一起取消。[1][2][3]
- **Duffel 引用 v2 cancellation 是 order scope**，body 只有 `order_id`，没有 passenger-subset selector；airline credit 结果里的 passenger ID 不是取消目标。[4][5]

选核实支持的 divide/servicing 或获准 TMC，不因不支持 subset 就执行更广取消。

**版本/资格**：Travelport 为 JSON Air **v11** 及明确区分的 NDC plugin/Smartpoint Cloud help，需核实际 PCC/carrier/channel；Duffel **v2**。所引 CFAR 条款最后更新 **2024-05-23**，不是新发布，也不证明当前商户可开通。[6] 未核验 1 月 1 日同日发布或真实航司操作。

## 2. 业务与架构师问答

### Q1：Divide 完，就等于取消了那个人的票吗？

不是。Travelport 将指定 traveler identifiers 从原 reservation 移入新 reservation，未指定者仍留 parent；响应为 child，divide receipt 含 parent/child locator。[1]

获准 divide 后回读**双方**旅客、保留航班与关联 locator，再为真实新目标取得 cancel/change quote。Divide 成功不代表票已取消、已退款或新行程获批。

NDC plugin guide 说 divide 不可混其他变更，一次一个 child，child 不可再次 divide；另有 infant/primary traveler 关联和 name-entry 限制。[2] 不应反复拆分或改旅客身份来绕过。

员工只可按公司规则批准自己的目标服务；agency connection/PCC 是另一道能力门，不意味着可取消同事票。

### Q2：Travelport Agent 应用哪条具体路径？

先分产品面。JSON Air reference 说当前 NDC divide 仅用 Smartpoint Cloud。[1] NDC plugin guide 对支持航司有条件 divide，带 booking eligibility 等约束。[2] 所引 Smartpoint Cloud Cancel 又说该多旅客取消流程一起取消所有人。[3]

这些页没有建立“每家 NDC 航司通用且安全隔离旅客”的 API/UI。应记录具体 channel/version、carrier、agency capability；未核实范围就交获准人工服务，不执行更广取消。

Traditional/GDS 也区分 segment 与 ticket；Travelport 文档支持只取消 flight segments 而不处理票，以及不同 void/refund。“Cancel all traditional reservations”还可能涵盖 hotel/car/passive，部分 NDC/hotel API/rail 不在内。[3] 含 all 的名字不是“仅此员工”的安全简写。

### Q3：Duffel refund quote 或 CFAR 能帮忙指定一名旅客吗？

所引 create schema body selector **只有 `order_id`**。先核真实 `available_actions`，建 unconfirmed quote，另行确认前审范围、金额、去向、时效。[4][5] 不从 credit 的 `passenger_id` 推导取消 selector。

`refund_amount` 可为未知 null 或零，均不改变取消范围；适用 void 中总数可含 cash 与 reissued airline credit。Refund destination 有别，供应商/agency 收到退款也不自动代表客户卡已退。[5] 仅确认真实获准 order 的最新有效 quote。

CFAR 是**另一合同产品**，不是 subset switch。所引条款要求 booking 时买、覆盖所有旅客/legs，行权取消所有 legs，paid addons 不在退款基数；不是保险、不可事后简单补买，并有时间/资格/exclusions。[6] 部分金额退款不代表只取消部分出行人。

仅获批一名旅客时，未建立支持隔离 booking 与匹配权限前，不执行 whole-order/party 操作；保留同事原行程，不先误取消再买新票修补。

## 3. 决策与商旅服务架构

```mermaid
flowchart TD
    A[Agent 被要求仅取消一名旅客] --> B[绑定 traveler segments booking 批准]
    B --> C{已核实支持 subset servicing}
    C -->|Travelport 支持 divide| D[独立获准 divide]
    D --> E[回读 parent/child 旅客票与 locators]
    E --> F[为真实新目标取得取消报价]
    C -->|Order-only 或 NDC 未核实| G[获准 TMC 审核，不扩大取消]
    F --> H{Quote scope 等于批准}
    H -->|否| G
    H -->|是| I[确认最新有效 scoped quote]
    I --> J[核目标取消、同事保留]
    J --> K[供应商 refund/credit 与客户资金分开]
```

```mermaid
flowchart LR
    U[员工请求] --> A[商旅 Agent 提案]
    A --> C[控制面<br/>Traveler Segment Company approval Agency/PCC]
    C --> T[Travelport<br/>核实 carrier/channel divide 与关联 booking]
    C --> D[Duffel v2<br/>Order-scoped quote 和 available actions]
    C --> H[获准 TMC<br/>不支持或范围模糊]
    T --> Q[真实目标 quote 与独立 confirmation]
    D --> Q
    H --> Q
    Q --> O[航司 reservation/ticket 数据面]
    O --> R[目标已取消 同事仍保留 资金另核]
    R --> A
```

```mermaid
sequenceDiagram
    participant U as 员工
    participant A as 商旅 Agent
    participant T as 获准 TMC/platform
    participant L as 航司记录
    U->>A: 取消我，保留同事
    A->>T: 读准确旅客票与支持 channel
    T-->>A: Subset 能力或人工要求
    A->>T: 如支持，仅独立获准 divide
    T->>L: 只 divide 指定旅客
    T-->>A: Parent/child ID 和实际成员
    A->>T: 为隔离目标报价
    A-->>U: 范围费用 退款去向和过期
    U-->>A: 批准准确支持取消
    T->>L: 仅确认获准目标
    A->>T: 读双方 booking/ticket/refund
    A-->>U: 目标取消、同事保留与资金状态
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Travelport 支持的 GDS divide/servicing | 先隔离旅客再后续操作 | 新 child ID；divide 不等于 cancel/refund | JSON Air v11、agency/PCC 和真实票规 | GDS/TMC 合同、divide/retrieve、票务资金对账 |
| Travelport NDC carrier/channel | 有条件多旅客服务 | Help-family 不同、carrier/name/infant/child 限制 | 核具体 plugin/Cloud，不假设通用 API | 航司/TMC 服务、能力维护、人工例外 |
| Duffel 文档 v2 order cancellation | 整个已获准 order 取消 | 引用请求无 passenger selector，最新 quote/去向 | available_actions、supplier 支持、商户退客户责任 | 合同、报价确认、取消和资金对账 |
| 获准人工 TMC fallback | Subset 不支持/不明 | 范围明确指令与真实 servicing receipt | 原 booking/航司 channel 仍权威 | 人工、响应跟踪、票/退款跟进 |

CFAR 是独立 whole-booking 产品，不是便宜绕过 subset 的办法。未核验通用 `official_list_price` 或实际节省。

## 5. 指标计划与可视化学习

计划案例：多人中一名、未指定者留 parent、divide 响应丢失、child 目标、NDC 不支持、infant 关联、whole order 部分退款、quote 更新、airline credit、同事票保留。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确 traveler/segment 与同事保留 | `null` | `not_measured` |
| 服务完成、误取消、P95 | `null` | `not_measured` |
| 通用逐旅客取消费用 | 未核验 | 不是 `official_list_price` |
| Divide/cancel 案例与预算 | 架构示意 | `synthetic` |

`C_subset = 模型建议 + 能力权限核验 + 获准 divide/servicing + quote/confirm + 双 booking/ticket/资金对账`。统计旅客和票，不只 locator 更新。

[交互 H5](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/index.html)。

## 6. 商业上线检查表

- [ ] 绑定准确旅客、segments、tickets、原 booking。
- [ ] 员工/公司批准与 agency/PCC 能力分开。
- [ ] 核实际 carrier/channel subset support。
- [ ] 不因 subset 不支持就扩大取消。
- [ ] Divide 与后续服务分开授权。
- [ ] 留 parent/child locator，回读双方成员。
- [ ] 尊重 infant/name/child-division 限制。
- [ ] 不从 credit 结果推断旅客选择范围。
- [ ] 审最新 quote、时效、金额、退款去向。
- [ ] Segment、ticket action、资金分开。
- [ ] CFAR/部分退款不当部分旅客权限。
- [ ] 核同事原订票保留，客户资金独立对账。

### 官方证据

1. [Travelport JSON Air v11 divide 与 parent/child 回执](https://support.travelport.com/webhelp/jsonapis/airv11/content/air11/book/APIRef_ReservationDivide.htm)
2. [Travelport NDC plugin 有条件 divide 限制](https://support.travelport.com/webhelp/ndcplugin/Content/SPC/NDCModify.htm)
3. [Smartpoint Cloud 取消范围与 segment/ticket 选择](https://support.travelport.com/webhelp/smartpointcloud/Content/SPC/Cancel.htm)
4. [Duffel v2 quote 和独立确认](https://duffel.com/docs/guides/cancelling-an-order)
5. [Duffel schema 与 order-only selector](https://duffel.com/docs/api/order-cancellations/create-order-cancellation)
6. [Duffel CFAR whole-booking 条款，2024-05-23](https://duffel.com/cfar_terms_and_conditions)

AI 辅助综合，未真实核验航司资格或记录；TMC/travel-policy owners 上线前须解决 channel 文档差异。
