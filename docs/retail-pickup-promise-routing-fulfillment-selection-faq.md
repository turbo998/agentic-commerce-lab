# 零售自提 Agent：库存承诺、调拨与交付权威选型 FAQ

**语言**：中文 | [English](retail-pickup-promise-routing-fulfillment-selection-faq.en.md)  
**班次**：2026-12-21 · Round 2  
[交互H5](../reports/2026-12-21-commerce-selection/pickup/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/pickup/index.html)

## ① 📌 核心选型结论速览

**“可选这家店自提”不是“现在可以来拿”；Ready、Picked up与支付完成也不能合成一枚状态。** 导购Agent的承诺必须依赖商户当前履约记录，而不是搜索缓存或调拨计划。

- **Shopify原生pickup**：可涉及store transfers与调整后的预计时间；ship+pickup同单按计划/opt-in与fulfillment粒度处理。[S1][S2]
- **Dynamics Commerce + SCM**：适合既有店仓体系；预留、店员备货、ready通知、实际交付与资金/库存posting分层。[S3][S4]
- **Adobe Commerce**：Source/stock/channel与pickup搜索分开；ready操作会创建shipment并通知客户，是有副作用的动作。[S5][S6]
- **专业代码Agent/OMS**：只协调真实记录，不把推荐门店/到店预测当成拣货或交付批准。

本篇无真实订单、库存或付款；所有商业测量 `not_measured`。

## ② 🎯 业务方与架构师 Q&A

### Q1：页面显示available for pickup，为什么不能通知“今天立即可取”？

Shopify文档允许缺货门店通过store transfer提供pickup，并显示调整后的预计时间；transfer-required不是物理到店或prepared。[S1] 同一订单可能部分pickup、部分shipping；要按每条fulfillment/line解释承诺，不能把整单改成ready。

Dynamics参考流程也区分inventory reservation与店员拣货/ready。[S3] Agent显示来源时间与订单范围，调拨未到/备货未完成时只能显示预计/处理中，不凭模型推断承诺分钟数。

### Q2：发Ready通知只是发送消息，能让客服Agent随意调用吗？

不应。Adobe ready endpoint会创建shipment并发邮件，需要特定资源权限，返回还包含失败订单；这是履约动作，不是无副作用文案。[S6]

Shopify也由staff set aside并mark ready/picked up；员工操作与通知各有真实依据。[S1] 控制服务核验店、订单/line、实物准备与权限，发送幂等通知；不允许“用户催得急”生成假ready或重复交付。

### Q3：Quick pickup不打开checkout，是跳过付款？Unpick就是退款？

不是。Dynamics当前文档在10.0.50起描述modernized pickup，需要feature、profile与1070配置分发。Quick pickup可按条件应用已有授权或企业账期，仍会invoice/capture或计入客户账户。[S4]

额外carry-out商品需要checkout-based流程及配置，不是给旧批准免费加商品。Unpick撤销备货，不自动取消订单，也不是已交付商品return/refund。[S4] 当前部署是否支持这些版本/输入要求必须另验，不把文档版本说明当今日GA发布。

## ③ 🧭 端到端图解

先选生态和实际履约粒度。

```mermaid
flowchart TD
    A["零售自提导购"] --> B{"现有商户平台"}
    B -->|Shopify| C["Pickup/transfer/fulfillment"]
    B -->|Dynamics| D["Commerce/SCM/POS"]
    B -->|Adobe| E["Source/stock/pickup API"]
    C --> F["当前订单line/门店与承诺"]
    D --> F
    E --> F
    F --> G["备货→ready→身份/付款→实际交付"]
```

搜索、库存与门店交付是不同数据面。

```mermaid
flowchart LR
    I["用户需求/Agent"] --> S["候选店/展示库存"]
    S --> O["当前cart/订单资格"]
    O --> R["预留/调拨/履约单"]
    R --> P["店员备货事实"]
    P --> N["受权ready动作/通知"]
    N --> H["到店身份/金额/交付范围"]
    H --> L["Picked up/支付/库存与财务回读"]
```

调拨/状态未知不发真实ready。

```mermaid
sequenceDiagram
    participant Agent
    participant OMS
    participant Store
    participant Buyer
    participant Pay
    Agent->>OMS: 当前订单line与pickup店
    OMS-->>Agent: 预留/调拨/预计，不是ready
    Store->>OMS: 实际备货/受权ready
    OMS-->>Buyer: 对应line通知
    Buyer->>Store: 到店领取与身份核验
    Store->>Pay: 当前金额/原授权或合格账期
    alt 交付/支付条件未知
        Store-->>Buyer: 明确人工处理，不伪造交付
    else 条件满足
        Store->>OMS: 实际已取数量与资金/posting结果
    end
```

## ④ 📊 平台/运维决策矩阵

| 路径 | 场景/生态覆盖 | 接入成本 | 关键安全/履约边界 | 费率/TCO |
|---|---|---|---|---|
| Shopify native | 已有门店/商户checkout | Location、库存/transfer、通知与fulfillment适配 | 可pickup含transfer；mixed order非整单ready | 计划/支付/物流/人工，未测 |
| Dynamics Commerce/SCM | 企业全渠道店仓 | HQ/POS/库存同步、payment与profile配置 | Reservation非备货；quick pickup非无付款；unpick非refund | ERP/POS、同步/运行/店员，未测 |
| Adobe Commerce | 已有stock/source架构 | 搜索/地理数据、API/权限、shipment流程 | Ready有副作用；Cloud Service查询surface不同 | 版本/hosting/扩展/店员，未测 |
| Custom OMS + Agent | 异构商户/门店 | 较高；原对象、权限、事件去重与对账 | 框架不赋交付/退款权限；不自动改变门店/方式 | Model/tools/DB/人工/补偿，未测 |

Adobe Cloud Service不支持所述REST pickup-locations endpoint，文档要求用GraphQL query；不要把传统部署API外推至Cloud Service。[S6] 该query示例不是本篇实际运行。

## ⑤ 🧪 承诺与成本验收

**合成**：同sku需求2件、门店A现场1件、另1件transfer in transit。没有证据证明2件都ready；仅通知已被真实备货并获准交付的范围。是否允许分次pickup由实际商户/订单能力决定。

```text
计划：部分库存、调拨未达、重复ready、错店取货、重复领取、付款未知
TCO = 平台/POS/库存同步 + 调拨/备货/人工 + 退款/补偿/消息
每有效交付成本用真实交付line/数量，不用available-store点击数
转化、等待时间、库存准确率和实际成本：not_measured
```

[H5](../reports/2026-12-21-commerce-selection/pickup/workbench.html)切换部分库存、调拨与ready/交付场景；[七卡](../reports/2026-12-21-commerce-selection/pickup/index.html)不含实测性能条形图。

**当日能力追踪**：已核查Shopify官方分阶段路线：Plus/Enterprise同单ship+pickup、2026-10-12 Cart支持partial availability、合格商户默认迁移目标2027-07-01。原文发布日期为2026-07-07，非12月21日新launch；当前商户opt-in/资格独立核验。[S2]

## ⑥ 🛠️ 上线 Checklist

- [ ] 展示库存、reservation、transfer、ready与picked up分层。
- [ ] Store/line/quantity、delivery method与用户选择一致。
- [ ] 混合shipping/pickup不整单错误完成。
- [ ] Transfer预计不是物理到货承诺。
- [ ] Ready操作的shipment/通知副作用与权限明示。
- [ ] 原事件/交付数量幂等，重复领取被拒绝。
- [ ] 代领身份与隐私/留存政策真实核验。
- [ ] Quick pickup版本、feature/profile和付款条件逐项验收。
- [ ] Carry-out新增商品不扩大原购买批准。
- [ ] Unpick、cancel、return、refund分别回读。
- [ ] Cloud/传统API与商户计划范围不混淆。
- [ ] 无实时测量不编造等待/转化/库存SLA。

**官方来源，检索于2026-12-21/22 BJT**

- [S1 Shopify pickup](https://help.shopify.com/en/manual/fulfillment/setup/delivery-methods/pickup-in-store)，官方索引，正文直取403。
- [S2 Fulfillment roadmap](https://shopify.dev/changelog/blog/next-gen-fulfillment)，原文日期2026-07-07。
- [S3 BOPIS architecture](https://learn.microsoft.com/dynamics365/guidance/reference-architectures/supply-chain-commerce-bopis-architecture)
- [S4 POS pickup](https://learn.microsoft.com/dynamics365/commerce/process-order-pickup-pos)
- [S5 Adobe configuration](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/delivery/basic-methods/shipping-in-store-delivery)，更新2026-10-27。
- [S6 Adobe pickup API source](https://github.com/AdobeDocs/commerce-webapi/blob/main/src/pages/rest/inventory/in-store-pickup.md)

AI辅助商业架构研究，非门店/支付或实际API互通验收。
