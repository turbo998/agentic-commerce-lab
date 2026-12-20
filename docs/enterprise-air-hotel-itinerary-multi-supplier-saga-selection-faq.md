# 企业机酒差旅 Agent：跨供应商行程与补偿 Saga 选型 FAQ

**语言**：中文 | [English](enterprise-air-hotel-itinerary-multi-supplier-saga-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 30  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/trip-saga/index.html)  
**口径**：官方接口 + `synthetic` 企业行程；真实预订/ticket/资金/补偿/成本 `not_measured`。

## ① 📌 核心选型结论速览

**一张行程卡不等于一个原子交易；机票已确认1项，不代表机酒2项都保障。** 编排层汇总用户体验，供应商各自决定价格、预订、取消与退款。

- **Duffel flight + Demand hotel**：业务层维护两个原对象；hotel preview不预订，flight hold不自动成为已付票。[S1][S2]
- **Rapid lodging + flight渠道**：使用各自确认/hold/管理语义，不把lodging API扩展成通用机票接口。[S3]
- **统一差旅服务/人工渠道**：先验其真实供应商和合同责任，不凭统一UI推导机酒atomic rollback。
- **持久Saga**：明确partial、unknown、compensation pending；购买/取消/退款各有有界批准。

**当前能力追踪**：Demand当前创建指南要求current preview/token，区分total/online-now/后付和空金额；Duffel当前取消schema区分airline credits、现金原渠道、grand-total refund与unknown金额。[S1][S2][S4] 不用统一状态隐去这些差异。

## ② 🎯 业务方与架构师 Q&A

### Q1：能先买机票再订酒店，失败就自动退款吗？

不是通用保证。每个supplier有独立有效期、hold/payment条件和取消损失。先按企业政策决定顺序、可逆性、资金占用与最坏补偿范围；不能在前一项结果未知时盲目创建替代订单。

合成机酒计划300+200=500，机票一项达到本模型要求的确认证明、酒店未确认：这是partial itinerary，不是已保障500的完整行程，也不证明已收款300。人工决定替代、等待或取消须遵守原scope与真实政策。

### Q2：供应商order ID或preview成功够不够？

不够单独推出所有业务结果。Demand preview consultative，不创建reservation；create成功的酒店确认与其付款timing分开。原selection/房型/日期/客人变化要重新preview，不能悄悄更换。[S1]

Duffel orders有instant/hold、payment_status、documents、booking references及airline source/sync信息；available_actions与conditions也不同，条件允许不一定API可操作。[S2] Rapid有price-check、booking/hold与retrieve流程，不假设每家hold功能一样。[S3]

### Q3：取消后refund_amount，能全部退客户卡吗？

不应自动这样解释。Duffel先create prospective cancellation再confirm最近一条；退款回原渠道（例如Duffel balance）后仍需处理客户退款。[S4] 混合cash/airline-credit的void中refund_amount可能是两者grand total；unknown可为null，不能把credits当现金。

酒店取消有同步成功语义与独立资金状态；费用豁免/不可退日期也需核验。[S5] Saga补偿不是数据库rollback，更不能以统一“取消完成”宣称旅客已收全部现金。原refund、credit、FX与ERP差旅账分层。

## ③ 🧭 可视化图解

按供应商责任与可逆性选择。

```mermaid
flowchart TD
    A["企业机酒行程"] --> B{"真实渠道/责任"}
    B -->|独立flight/hotel| C["各provider确认与持久Saga"]
    B -->|统一差旅服务| D["合同/底层supplier核验"]
    B -->|接口或范围未知| E["人工接管"]
    C --> F["总预算/各leg批准/最坏补偿"]
    D --> F
    E --> F
    F --> G["完整/partial/unknown与真实资金"]
```

两个供应商对象不是一个事务。

```mermaid
flowchart LR
    U["用户/企业差旅批准"] --> Q["机酒当前报价/币种/政策"]
    Q --> S["持久行程Saga"]
    S --> A["Flight原order/hold/ticket证据"]
    S --> H["Hotel原preview/create/confirmation"]
    A --> R["订单/资金/credit与状态账"]
    H --> R
    R --> C["Partial/unknown/补偿提案"]
    C --> P["有权决定与有界执行"]
```

失败不默认无限重订或退款。

```mermaid
sequenceDiagram
    participant Agent
    participant Saga
    participant Air
    participant Hotel
    participant Reviewer
    Agent->>Saga: 当前机酒选择、总预算与各leg范围
    Saga->>Air: 政策允许的有界预订
    Air-->>Saga: 原order/payment/履约事实
    Saga->>Hotel: 当前preview后有界create
    Hotel-->>Saga: 确认/明确失败/未知
    alt 全部满足
        Saga-->>Agent: 完整行程与各资金状态
    else Partial或unknown
        Saga->>Reviewer: 原状态、费用与替代/补偿提案
        Reviewer-->>Saga: 明确批准，不无限扩张
        Saga->>Saga: 回读未知原对象，按批准执行
    end
```

## ④ 📊 路径矩阵

| 路径 | 场景 | 接入成本 | 权威/补偿边界 | TCO |
|---|---|---|---|---|
| Duffel + Demand | 定制机酒平台 | 两套schema、资金、状态与Saga | 独立order/confirmation；原退款/credit分别处理 | 合同/交易、集成/人工/罚金，未测 |
| Flight + Rapid lodging | 多渠道酒店行程 | Token links、hold/retrieve、flight适配 | 不互换不同hold与成功语义 | 渠道/运行/对账/补偿，未测 |
| 企业差旅服务 | 既有企业渠道 | 实际合同/API/审批/ERP | 统一UI不证明原子取消或统一资金责任 | 服务/合同/运营，未测 |
| 专业代码Saga | 跨供应商控制 | 最大；持久原对象/去重/状态 | 能协调，不能制造supplier可逆性 | Model/tools/DB/人工/损失，未测 |
| 人工接管 | 不确定费用/履约 | 当前证据、客户与supplier沟通 | 不能把未验证API强自动化 | 人工与真实政策，未测 |

这是商业编排选择，不给未经验证的航空/酒店全生态覆盖或最低总价保证。

## ⑤ 🧪 行程与成本算例

**合成同USD**：flight300、hotel200，总计划500，已确认1/2 legs。这个比例是声明场景状态，不是预订成功率；实际付款、refund和完整行程未知。

```text
完整行程 = 每个必需leg满足业务确认条件 + 总/各leg批准一致
总预算用有效同币种金额，未知费用不補0
补偿 = provider允许操作 + 有界批准 + 原资金/credit回读
TCO = 渠道/交易/运行 + 人工 + 实际罚金/FX/退款/资金占用
```

[七卡](../reports/2026-12-20-commerce-selection/trip-saga/index.html)未运行真实预订或退款。预计退款、confirmed cancellation、issuer authorization与客户到账保持独立。

## ⑥ 🛠️ 上线 Checklist

- [ ] 当前价格、timing、币种与每个leg政策齐全。
- [ ] 原旅客/房型/日期选择不静默修改。
- [ ] Preview、hold、create、ticket/confirmation分开。
- [ ] 总预算与各leg/补偿批准有明确定义。
- [ ] 持久Saga保存原supplier对象与幂等结果。
- [ ] Partial/unknown不当完整行程。
- [ ] 未知原结果先回读，不盲重订。
- [ ] Supplier退款、airline credit与客户现金分账。
- [ ] 取消/豁免成功含义按provider核验。
- [ ] 不宣称跨supplier atomic rollback。
- [ ] 原资金/FX/ERP对账，失败有人工闭环。
- [ ] 未测成本/速度/预订率不构造排行榜。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Demand create](https://developers.booking.com/demand/docs/orders-api/order-preview-create)。
- [S2 Duffel orders](https://duffel.com/docs/api/orders)。
- [S3 Rapid booking path](https://developers.expediagroup.com/rapid/lodging?locale=en_US)。
- [S4 Duffel cancellations](https://duffel.com/docs/api/v2/order-cancellations)。
- [S5 Demand hotel cancellation](https://developers.booking.com/demand/docs/orders-api/cancel-order)。

AI辅助企业商业架构研究，非真实差旅/付款保证或法定旅行套餐分类。
