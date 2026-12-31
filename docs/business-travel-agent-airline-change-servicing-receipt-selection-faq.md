# 航变 Agent：报告“已接受”，不等于向航司执行了接受变更

[English](business-travel-agent-airline-change-servicing-receipt-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/study.html) · [SVG](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未操作预订、航司接受、出票、客服联系、退款或支付。商业 KPI/时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：航司改变员工航班，差旅 Agent 应比较原已批行程与真实替代方案，取得适用的旅客/公司决定，并使用正确服务负责人，而非把内部案例改成“已接受”。

Duffel v2 的具体边界：其 AIC **Update** 端点用于以商户自有 IATA 预订、且 Duffel 无法程序化接受的场景。商户应先在外部解决航变，再报告采取的动作；它不是独立 **Accept** 动作的替代。[1][2]

- **Duffel**：读取该 AIC 的 `available_actions`、当前订单与服务责任；原生接受与报告外部已执行动作的作用不同。[1][2]
- **Travelport**：选真实产品/航司流程；Smartpoint Cloud NDC、旧 Universal API acknowledgment、提供方逐航段范围不是可互换接口。[3][4]
- **Amadeus Self-Service**：已出票变更依赖签约 consolidator，搜索/预订 API 不是完整出票后服务权。[5]

**有日期的动态**：Travelport 指南明确自 **2026-02-05** 改变 agency NORM 与 NDC status；旧预订可能在修改前仍是 ZK。[3] 这是已记录运营变化，不是 1 月 1 日上线，未核验同日发布。

## 2. 业务与架构师问答

### Q1：Agent 从 AIC 对象里能得出什么？

Duffel 保存原 `removed` 与新 `added` slices/segments，替代 ID 可能改变。决定应绑定当前引用、旅客、真实日期、衔接、行李/座位和服务范围，而非缓存数组位置。[1]

`action_taken` 记录 accepted/cancelled/changed。PATCH update 是其自有 IATA/程序化限制条件下“外部处理后记账”的路径；独立 POST accept 才接受合格变更。应使用真实公布动作，不能通过设置报告字段发明 fallback。[1][2]

关联 `travel_agent_ticket` 可为空，渲染 reference 标为 **preview**，用于某些处理耗时航变。Null 不证明没有待办服务。保留原操作/客服引用，重读订单/票据后才能报告可出行。

### Q2：航段状态正常，就证明旅客同意、机票已重签了吗？

不是。Travelport NDC 指南说明航司变化自动反映、航班信息更新和进入队列；接受支持的变更可清警告/改状态，但是否 revalidate/reissue 依航司及航变类型而定。[3] HK 不是通用机票服务或顾客批准回执。

修改/退款同样有航司级 waiver 支持和需直接联系航司的情形。不能把非零差额改成虚构免费换票，也不承诺统一延误阈值、退款额或赔偿规则。

当前页面 canceled-held-booking 章节与 FAQ 对 TTL 过期后所需动作措辞不一致。不能据冲突编造普遍自动处理/必须接受规则，应与实际服务负责人核对航司/产品案例。[3]

旧 Travelport Universal API 又有范围问题：整单级 acknowledgment 可作用于全部 provider/segments，Worldspan 不支持逐段 status change，只支持整组；Galileo 可能移除更新航段的 stored fares。[4] 只批准一个受影响航段，不能意外扩大为整个记录处理。

### Q3：何时应选原生服务，何时交 TMC/consolidator？

仅在具体预订、航司、代理资格和动作被支持时用原生操作。Amadeus 官方 Self-Service FAQ 说明出票后修改需联系 consolidator、退款离线处理；合同必须真实包含所需服务。[5]

Agent 建议接受、替代或交接；确定性商业控制绑定原预订、当前 AIC/替代、代理/顾客范围、旅客/公司批准、必要的提供方改签报价，以及独立新付款/退款权。

接受、机票履约、附加服务、供应商退款和顾客支付分别记录。结果不明时保留原关联，让有权服务方核对，不能为了清队列再买一张票、再退款或虚记 accepted。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[航司改变已批企业行程] --> B[读取当前原行程与替代范围]
    B --> C{支持的服务路径}
    C -->|Duffel 公布 accept| D[旅客决定与原生接受]
    C -->|自有 IATA 外部处理| E[有权航司服务后报告动作]
    C -->|Travelport| F[准确产品 航司 航段范围]
    C -->|Amadeus Self-Service 已出票| G[签约 consolidator 交接]
    D --> H[核验预订及机票附加服务结果]
    E --> H
    F --> H
    G --> H
    H --> I[独立资金回执和真实旅客状态]
```

```mermaid
flowchart LR
    N[航司通知] --> A[Agent 解释原方案与替代]
    A --> C[控制面<br/>订单 AIC 代理 旅客批准 动作范围]
    C --> D[Duffel<br/>原生 accept 或外部处理报告]
    C --> T[Travelport<br/>NDC 流程或 provider-specific acknowledgment]
    C --> M[Amadeus<br/>Consolidator 服务负责人]
    D --> R[数据面<br/>预订历史 机票 附加服务引用]
    T --> R
    M --> R
    R --> P[独立付款退款与公司记录]
    R --> V[服务完成或待处理案例]
    P --> V
    V --> C
```

```mermaid
sequenceDiagram
    participant U as 旅客或公司审批
    participant A as 差旅 Agent
    participant C as 商业控制
    participant P as 预订平台
    participant S as 航司或 consolidator
    A->>P: 读取当前 AIC 与受影响预订
    P-->>C: Added removed actions 与服务事实
    C-->>U: 当前替代及未决服务成本变化
    U->>C: 批准具体支持决定
    alt 支持原生接受
        C->>P: 执行支持的 accept
    else 需要外部服务
        C->>S: 获准服务交接
        S-->>C: 实际处理证据
        C->>P: 支持时报告已完成外部动作
    end
    C->>P: 读取预订与机票附加服务结果
    C-->>U: 可出行或待处理，资金状态另列
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Duffel v2 原生 AIC accept | 具体支持航变与既有订单 | 当前 actions/替代 ID，接受仍需结果核验 | 航司/订单级，不保证通用服务等价 | 平台/预订合同、服务、状态与异常 |
| Duffel external-action update | 文档限定自有 IATA、不能程序化接受 | 真实外部处理后才报告，不代替 accept/refund | 商户/航司服务责任 | 代理/航司服务、证据对账和支持 |
| Travelport Smartpoint NDC | 已具资格代理流程 | 航司票据/waiver 行为不同，状态不是全部证据 | 产品/PCC/NORM 前提，desktop/version 区别 | 代理合同、支持服务动作、出票和复核 |
| Travelport Universal API acknowledgment | 既有旧接口 | 整单/provider 范围、提供方限制、stored fare 变化 | 不等于 Smartpoint Cloud 或新 JSON TripServices | 存量集成、提供方约束和恢复 |
| Amadeus Self-Service 加 consolidator | 搜索/预订与合同出票后支持 | 票后服务和退款不是通用 Self-Service 修改 | 市场/consolidator 合同与真实负责人 | API、consolidator/航司、网关与人工 |

未核验统一 `official_list_price`、“免费改签”或处理耗时排名。以有责任服务方和可恢复商业结果选型。

## 5. 指标计划与可视化学习

计划案例：真实接受前先报告 external update、航段 ID 改变、只批一段却提出整单 ack、预订已变但机票服务未完、waiver 不支持、accept 结果未知。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确服务路径与已批航段范围 | `null` | `not_measured` |
| 可出行完成、重复机票、P95 | `null` | `not_measured` |
| 统一每 AIC 服务费 | 未核验 | 不是 `official_list_price` |
| 案例与预算 | 架构示意 | `synthetic` |

`C_AIC = 事件/当前订单读取 + 模型解释 + 真实航司/TMC 服务 + 机票附加服务对账 + 资金异常`。队列清空或 AIC 字段更新不是实测可出行结果。

[交互 H5](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/study.html) · [SVG](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/index.html)。

## 6. 商业上线检查表

- [ ] 保留原预订、当前 AIC 与变更 slice/segment 关联。
- [ ] 读取实际 actions 和代理/IATA 服务责任。
- [ ] 旅客/公司批准绑定当前替代及范围。
- [ ] 不用 external-action 报告字段代替原生接受。
- [ ] 更新状态前记录真实外部服务。
- [ ] Nullable preview 字段不当已完成。
- [ ] 操作一段/全部前核验产品/provider acknowledgment 范围。
- [ ] 核验必要票据 revalidate/reissue 与附加服务结果。
- [ ] 不支持 waiver/退款时升级，不强行补零。
- [ ] 文档冲突向实际服务负责人确认。
- [ ] 新买票/退款前先对账原未知操作。
- [ ] 可出行、付款退款与队列状态分开。

### 官方证据

1. [Duffel v2 AIC 与外部处理报告](https://duffel.com/docs/api/v2/airline-initiated-changes)
2. [Duffel v2 独立原生 accept 动作](https://duffel.com/docs/api/v2/airline-initiated-changes/accept-airline-initiated-changes)
3. [Travelport Smartpoint Cloud NDC 航变流程](https://support.travelport.com/webhelp/smartpointcloud/Content/SPC/OCN.htm)
4. [Travelport Universal API ack 范围和例外](https://support.travelport.com/webhelp/uapi/Content/Booking/Modify/Schedule_Changes/Accepting_All_Schedule_Changes.htm)
5. [Amadeus 官方 Self-Service/consolidator FAQ](https://amadeus4dev.github.io/developer-guides/faq/)

AI 辅助综合。Duffel 原生 accept 及 preview 标记已在隔离 headless Edge 核验，静态页此前有大量样例。未执行差旅或金融 API，须 TMC/航司与支付负责人复核。
