# 零售售后追踪Agent：一个包裹Delivered，能否结案整单或视为已有签收证据？

**语言**：中文 | [English](retail-tracking-delivered-split-fulfillment-evidence-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 31  
[交互H5](../reports/2026-12-21-commerce-selection/delivery-evidence/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/delivery-evidence/index.html)

## ① 📌 核心选型结论速览

**原订单、逐fulfillment/包裹状态、承运扫描与可取得POD不是一个对象。** 单包裹Delivered不能自动结案整单；缺签名图片也不能自动认定丢失或拒绝客户申诉，退款/补发仍按原事实和已批售后政策。

| 路径 | 优先考虑 | 核心边界 |
|---|---|---|
| Shopify2026-10 | 原order/line/fulfillment映射 | 单order可多fulfillments；事件绑定具体fulfillment |
| EasyPost购标+tracking | 原购标与适用证据能力 | delivery_evidence需账户启用/支持carrier-service，非每票都有 |
| EasyPost standalone | 外部购标的独立tracking | 不因此获得购标路径POD或USPS claims资格 |
| Shippo tracking | 多carrier归一化状态/通知 | carrier限制、UNKNOWN与非幂等webhooks；通知不是整单售后授权 |

没有真实订单/运单、POD图片、tracking注册、承运联系或退款；时效、解决率、损失/节省、费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Shopify上有Delivered event，是不是客户整单已经收齐？

不是。Fulfillment表示一个order的一部分line items及数量的发运，同一个order可因分开发运/不同location有多个fulfillments。FulfillmentEvent是某次fulfillment在某时点的状态/地点记录。[S1][S2]

售后Agent须先在授权客户/订单范围内映射应配送的lines、fulfillment和各tracking对象，区分部分发运、部分交付、剩余件与退回。数字商品不应被强制要求物流扫描。

保留原事件发生时点、接收/创建时点、来源与时区，不把较晚收到的一条旧扫描覆盖成最新事实；也不把预计送达时间当真实Delivered。当前API还要求适用scope及protected customer data访问，不能公开拼接其他客户订单。[S1][S2]

### Q2：接上EasyPost tracking，就一定能取签名/照片，或者向USPS索赔吗？

不是。官方delivery_evidence只返回**通过EasyPost购买Shipment而建的Tracker**，且须账户启用、carrier/service支持。数组为空只表示没有可用证据；类型schema包含图片类型，不代表所有承运服务都提供所有类型。[S3]

Standalone tracker可追踪外部购标，但不自动取得该购标证据路径。文档也明确bring-your-own tracking不是USPS Claims API，相关EP Guard USPS索赔适用EasyPost购标路径，不把tracking接入当保险/赔偿资格。[S3]

证据图片URL为公开只读且不保证长期有效；确有授权目的需保存时应受控、最小化并设保留期限，不将签名/地址或图片链接放公开卡片。承运索赔资格与商家对客户的售后义务也要分开。

### Q3：Shippo UNKNOWN是否代表丢件？重复回调能否触发多次退款？

UNKNOWN按当前文档表示在carrier tracking system未找到，不是“已判丢失”。FAILURE是承运交付问题，不等于API技术错误；应核原status/substatus与action_required，不让模型猜成统一结果。[S4]

Shippo明确tracking webhooks非幂等，重复注册可导致同事件多通知；webhook/API版本也影响payload。原始承运更新受carrier节奏影响，不能拿“实时通知”营销文字当独立端到端SLA。[S4][S5]

在原订单/客户/付款范围内按已批政策处理可自动化部分；高风险/未知转适当人。Delivered与空POD都不单独决定拒诉/退款；每个合法退款/补发动作独立幂等、回读原结果，不以回调次数计补偿次数。

## ③ 🧭 直观可视化图解

先找原订单覆盖，再选tracking/证据路径。

```mermaid
flowchart TD
    A["零售配送售后询问"] --> O["授权客户/原order与需配送lines"]
    O --> F["逐fulfillment/parcel映射"]
    F --> S["Shopify原履约/事件"]
    F --> E["EasyPost购标或standalone"]
    F --> P["Shippo原carrier状态/历史"]
    S --> V["当前逐包裹事实/来源/时点"]
    E --> V
    P --> V
    V --> D{"整单覆盖与适用证据明确?"}
    D -->|是| R["按已批售后policy处理"]
    D -->|否/冲突| H["明确未知/补证/人工，不猜结案"]
```

不要让tracking或POD可用性直接成为扣退款指令。

```mermaid
flowchart LR
    Order["原order/line/fulfillment"] --> Map["客户范围/包裹/原tracking身份"]
    Carrier["获准carrier/aggregator事件"] --> Ingest["版本/模式/来源/事件去重"]
    Ingest --> Map
    Map --> Facts["逐包裹事实与缺口"]
    Evidence["适用POD与受控保存"] --> Facts
    Facts --> Policy["原售后政策/人工与金额权限"]
    Policy --> Action["合法补发/退款/承运跟进"]
    Action --> Original["原订单/付款/新发运结果"]
```

多个通知只更新证据，不重复执行资金动作。

```mermaid
sequenceDiagram
    participant Carrier
    participant Intake
    participant Order
    participant Review
    participant Action
    Carrier->>Intake: 原tracking更新/事件模式与时点
    Intake->>Intake: 校验来源/去重/保留原事件
    Intake->>Order: 映射原包裹/fulfillment/lines
    Order-->>Review: 已交付/剩余/证据与未知
    Review->>Action: 仅在实际已批售后范围内处理
    Action->>Action: 原动作幂等与结果回读
    Carrier->>Intake: 同一事件再次通知
    Intake->>Intake: 不重复退款或补发
```

## ④ 📊 平台/能力横向选型矩阵

| 路径 | 业务/生态 | 接入成本 | 关键能力边界 | TCO |
|---|---|---|---|---|
| Shopify2026-10 | 原订单/拆分履约/客服 | Scope/客户数据授权、line/fulfillment/event映射 | 单fulfillment非整单；事件与资金动作不同 | 原平台/集成/客服/售后，未测 |
| EasyPost购标路径 | 原Shipment/Tracker及适用POD | 购标关联、账户启用、carrier/service核验 | 非所有服务有证据，公开URL不保证长期可用 | 运费/追踪/适用证据/存储/运营，未测 |
| EasyPost standalone | 外部购标后追踪 | Carrier+tracking与原shipment/order上下文 | 追踪不自动附带购标POD/claims资格；号码可重用 | 追踪/映射/人工补证，未测 |
| Shippo | 多carrier归一化/通知 | 注册/活动webhook、版本、历史与去重 | carrier限制/非幂等通知；UNKNOWN非确认丢件 | 文档说明外部购标按tracking number收费，费率未核 |

EasyPost tracking codes非全局唯一且可被carrier复用；平台去重窗口不能替代企业长期原订单/账户/mode/tracker identity。[S3] 不把一串运单号当客户认证或永久订单主键。

## ⑤ 🧪 售后/成本验收与7-Card

```text
计划：拆分订单仅一包Delivered/数字商品/退回/旧扫描晚到
      /standalone无POD/账户未启用/签名图失效/UNKNOWN
      /重复webhook/运单号重用/test模式canned状态/未知退款结果
绑定 = provider/account/mode + 原order/line/fulfillment + tracker/carrier/包裹
     + 事件发生/接收时点 + 适用证据 + 已批售后动作/原资金结果
TCO = 平台/追踪/购标或外部运单 + 事件/存储/权限 + 人工/补证/退款补发运营
真实交付/解决率、损失避免、p95/费用：not_measured
```

EasyPost test tracking states为canned数据，不是生产物流/时效测量。[S3] Shippo文档的通知时效描述也不是本研究SLA；需按carrier、服务、市场、更新链路和最终售后结果实测。

[H5三场景](../reports/2026-12-21-commerce-selection/delivery-evidence/workbench.html)覆盖部分交付、standalone证据和UNKNOWN；[七卡](../reports/2026-12-21-commerce-selection/delivery-evidence/index.html)为准备度，非真实客户/物流benchmark。

**当前能力跟踪**：已实读Shopify2026-10原对象、EasyPost当前购标/证据/standalone边界与Shippo当前归一化/非幂等通知。未以schema有字段就宣称所有账户/承运商可用，也不伪称本班首发。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 授权客户/原order/需配送line范围明确。
- [ ] 多fulfillment/多包裹/剩余件覆盖，不一包代表全单。
- [ ] Tracking原身份包含provider/account/mode/carrier与时间范围。
- [ ] 事件发生/接收时间与时区分别保存。
- [ ] ETA不当真实Delivered，UNKNOWN不当确认丢失。
- [ ] EasyPost购标/standalone/POD/claims资格分别核验。
- [ ] 账户启用、carrier/service及证据类型按真实能力确认。
- [ ] 图片/签名/地址受控，不放公开报告或日志。
- [ ] 不只存可能失效的图片URL作为长期证据。
- [ ] Shippo重复注册/非幂等webhook与API版本处理明确。
- [ ] Test/canned状态不冒充生产交付或SLA。
- [ ] Delivered/无POD都不单独自动拒诉或退款。
- [ ] 合法自动售后与高风险人工范围明确。
- [ ] 退款/补发独立幂等，未知先核原结果。
- [ ] 真实客户数据/追踪注册/POD/承运联系/资金测试另行批准。

**官方来源，访问于2026-12-22 BJT**

- [S1 Shopify2026-10 Fulfillment](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/Fulfillment)
- [S2 Shopify2026-10 FulfillmentEvent](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/FulfillmentEvent)
- [S3 EasyPost Tracker/POD/standalone](https://docs.easypost.com/docs/trackers)
- [S4 Shippo tracking](https://docs.goshippo.com/tracking/tracking)
- [S5 Shippo webhooks](https://docs.goshippo.com/tracking/webhooks)

AI辅助架构研究，无真实运单/POD/客户/资金操作；非法律或承运赔偿保证，不绘制替代服务图标。
