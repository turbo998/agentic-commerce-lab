# OTA 酒店取消 Agent：截止时间、豁免与退款权威选型 FAQ

**语言**：中文 | [English](ota-hotel-cancellation-deadline-refund-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 19  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/hotel-cancel/index.html)  
**口径**：官方商业接口语义 + `synthetic` 时间算例；实际订单/罚金/退款/延迟 `not_measured`。

## ① 📌 核心选型结论速览

**取消成功不等于全额退款；“可请求免费取消”更不等于免费已获批。** 差旅 Agent 先核验当前预订、罚金与时间，再执行被批准的取消范围。

- **Expedia Rapid**：保留响应给出的时区偏移，使用 `current_refundability`、罚金窗口与不可退款住宿日期共同判断；预订后以 Manage Booking 事实为准。[S1][S2]
- **Booking.com Demand v3.2**：search 的简化政策不代替 preview 完整时间表或 post-booking 当前详情。普通酒店取消同步成功表示已取消，不必为确认取消机械轮询。[S3][S4]
- **Cancel for Less**：豁免依赖酒店批准，单独处理异步审核和文档歧义，不把允许请求当批准。[S5]
- **人工/专业代码控制服务**：供应商无法原子限制罚金或资料不完整时，按明确客户授权/财务规则处理，不靠本地检查声称保证零罚金。

**当前能力追踪**：Rapid 当前文档增加三态 refundability 及权威 offset 说明；Demand 当前取消指南区分酒店同步与车/保险异步，政策在不同阶段逐步丰富。[S1][S3][S4] 本篇只谈酒店，不借用车或活动规则。

## ② 🎯 业务方与架构师 Q&A

### Q1：酒店在东京，是否按东京时区计算免费取消？

不要从地址重建时区。Rapid 明确响应中的 ISO8601 offset 是权威值，通常对应酒店当地时间，但可能是供应商配置。[S1] Demand 当前政策时间戳以 UTC 返回。[S3]

合成截止 `2026-12-23T18:00:00+09:00` 对应 BJT `17:00`，不是18:00。保留原字符串与转换显示，缺 offset 时不要猜。截止边界和请求到达时点需按供应商政策核验；没有测得的网络时延不能凭空给安全缓冲数字。

### Q2：refundable=true 就能全额退？搜索价确认就已经有房？

都不能单独推出。Rapid 三态、不可退日期与 per-stay fees 等共同构成政策；部分不可退住宿日期可与额外罚金同时存在。[S1] California 等特定例外也不能外推为全球24小时免费取消。

Price Check 返回当前价格与 booking link，随后才进入预订；hold 与完整 booking 分开，Retrieve 回读日期/房型/confirmation/status。[S2][S6] Demand preview 的完整政策是下单前依据，post-booking 查当前订单，不沿用旧搜索卡片。[S3]

付款 timing、谁收款、原支付与币种另查。到店付款可能尚未收款，取消一笔未收款预订不凭空产生卡退款；取消罚金和已付款可退金额分开。

### Q3：酒店允许请求豁免，可直接告诉客户“已免费取消”吗？

不能。`refuses_free_cancellation_requests=false` 只代表酒店可能批准，`request_property_approval=true` 是请求；是否有效取决于酒店。[S5]

**窄文档歧义**：Cancel for Less 一处写当前 orders/details 不显示批准状态，后文又建议查询批准状态。未核验真实API版本前，不发明一个 approval 字段或根据其缺失判成功；查看实际取消状态/已应用费、明确供应商确认，必要时人工。[S5]

正常酒店取消的同步成功可确认取消，但退款到账仍独立。多房间状态可能聚合成最高优先级状态；不能只用订单标签判断每间房的处理。[S4] 不自动重试未知结果，也不在取消后盲目创建替代预订。

## ③ 🧭 可视化图解

以当前订单和批准边界决策。

```mermaid
flowchart TD
    A["酒店取消意图"] --> B["读取当前预订/费用/offset"]
    B --> C{"金额、范围与身份明确?"}
    C -->|否| H["人工/供应商核验"]
    C -->|是| D{"请求豁免?"}
    D -->|是| E["资格与酒店审批，未知不算批准"]
    D -->|否| F["已批准正常取消"]
    E --> G["按真实取消/费/审批事实更新"]
    F --> G
    G --> R["退款与账本独立回读"]
```

搜索、预订、取消与资金各保留权威。

```mermaid
flowchart LR
    S["Search/Price Check"] --> P["完整政策/当前价格"]
    P --> B["创建预订/hold"]
    B --> D["当前详情/确认与范围"]
    D --> A["客户罚金/取消授权"]
    A --> C["供应商取消或豁免流程"]
    C --> E["取消事实与已应用费"]
    E --> F["原收款/退款/币种账本"]
    F --> N["客户解释与企业差旅对账"]
```

正常取消与豁免的成功含义分别处理。

```mermaid
sequenceDiagram
    participant Agent
    participant Supplier
    participant Buyer
    participant Funds
    Agent->>Supplier: 当前房间/预订/政策与费用
    Supplier-->>Agent: deadline、币种、scope与状态
    Agent->>Buyer: 当前取消费用和不确定性
    Buyer-->>Agent: 有界授权
    alt 普通Demand酒店取消
        Agent->>Supplier: 指定住宿预订取消
        Supplier-->>Agent: 同步成功可确认已取消
    else 请求豁免
        Agent->>Supplier: 资格满足的豁免请求
        Supplier-->>Agent: 审核/实际状态与费用，非保证
    end
    Agent->>Funds: 核验原收款与实际退款
    Funds-->>Agent: 资金事实，不根据取消响应补零/到账
```

## ④ 📊 酒店平台决策矩阵

| 路径 | 场景/生态 | 接入成本 | 风控与成功语义 | 费用/TCO |
|---|---|---|---|---|
| Expedia Rapid | 酒店房型与itinerary管理 | 供应商合作、tokenized links、政策与币种 | 当前三态/offset/nonrefundable dates；房间scope | 合同、房价/费用、退款与集成；未测 |
| Demand v3.2正常取消 | Booking住宿预订 | preview/create/details/取消与权限 | 酒店同步成功表示已取消；不是卡退款 | 合同、当前cancellation fee与资金；未测 |
| Demand Cancel for Less | 有罚金且酒店可接受请求 | eligibility/审批异步与人工 | 可能批准非保证；当前批准字段歧义需核验 | 未批准可能有罚金；未测 |
| 专业代码控制层 | 多OTA/企业差旅 | 状态、批准、事件去重与对账 | 不凭框架保证供应商fee cap；未知结果人工 | 模型/工具/hosting/人工/罚金，未测 |
| 人工/供应商接管 | 缺资料或接口范围不明 | 沟通、证据与客户确认 | 不声称未验证自动取消能力 | 运营成本与当前政策，未测 |

本次未取得 Hotelbeds 酒店专项或 Amadeus 目标FAQ正文的充分证据；不把活动/接送或航班 API 能力外推到酒店。

## ⑤ 🧪 时间与完整成本算例

**合成时间换算**：18:00 `+09:00` = 17:00 BJT = 09:00 UTC，三个表示是同一时刻。不假定来源一定使用酒店所在地时区。

```text
现金效果 = 实际退款到账 - 另行扣收且未在退款中扣除的费用/汇差
退款中已扣罚金不再重复减；保留provider金额符号与币种
到店未收款：不存在凭空卡退款
完整TCO = 平台/接口 + 编排/人工 + 罚金 + 退款/汇差/补偿
金额、币种或状态未知：not_measured，不把未知写零
```

不能用一条通用减法覆盖所有不可退日期、per-stay fee 或供应商政策；实际报价与已应用费用决定现金分录。[七卡](../reports/2026-12-20-commerce-selection/hotel-cancel/index.html)不含真实取消、p95或退款成功率。

## ⑥ 🛠️ 上线 Checklist

- [ ] 使用当前订单，不只看搜索价格/布尔标签。
- [ ] Offset原样保存，UTC/BJT显示与边界测试一致。
- [ ] 房间、住宿日期与reservation范围准确。
- [ ] 不可退日期、罚金tiers与per-stay fees完整。
- [ ] 客户批准罚金范围，不宣称本地check原子保证。
- [ ] 正常同步取消与审批异步豁免分开。
- [ ] 豁免资格、请求和实际批准不混淆。
- [ ] 真实API与歧义文档字段由窄实验核验。
- [ ] 未知结果先回读/人工，不盲重试或重订。
- [ ] 原收款方、金额、币种与退款方式明确。
- [ ] 卡退款到账与取消状态分别说明。
- [ ] 供应商例外和未验证渠道不强行自动化。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Rapid cancellation](https://developers.expediagroup.com/rapid/lodging/shopping/constructing-cancellation-policies?locale=en_US)。
- [S2 Manage Booking](https://developers.expediagroup.com/rapid/lodging/manage-booking/about-mg-booking-api?locale=en_US)。
- [S3 Demand policies](https://developers.booking.com/demand/docs/orders-api/cancellation-policies)，当前指南检索版本；3.1/3.2类型分开。
- [S4 Demand cancellation](https://developers.booking.com/demand/docs/orders-api/cancel-order)。
- [S5 Cancel for Less](https://developers.booking.com/demand/docs/orders-api/3.2/cancel-for-less)，包含上述窄歧义。
- [S6 Rapid booking path](https://developers.expediagroup.com/rapid/lodging?locale=en_US)。

AI 辅助架构研究，非真实旅客预订或退款；当地政策与供应商合同另核验。
