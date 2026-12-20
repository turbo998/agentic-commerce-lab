# 零售礼卡混合支付 Agent：余款、退款分配与储值权威选型 FAQ

**语言**：中文 | [English](retail-gift-card-split-tender-refund-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 24  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/split-tender/index.html)  
**口径**：官方支付流程 + `synthetic` 同币种例；实际支付/储值/退款/TCO `not_measured`。

## ① 📌 核心选型结论速览

**礼卡是支付/储值，不是商品折扣；订单付清也不等于所有资金已settled。** Agent必须跟踪每笔tender与退款目的地，不能只处理一个总金额。

- **Shopify**：礼卡/其他支付混合退款默认先补礼卡，可调整各支付方式可退额；这不是所有PSP通用规则。[S1]
- **Square**：礼卡partial authorization用实际Payment金额计算余款，补齐后PayOrder；cross-method gift-card退款有版本/限制。[S3][S4]
- **Adyen**：Advanced与Sessions实现不同，ORDER_CLOSED=true可按文档履约而不等capture；false表示已安排取消/退款，不是退款settled。[S5]
- **自建控制层**：统一原tender、余额/状态、客户同意与实际回读，不把gift/store credit/cash混成一个余额。

**当前能力追踪**：Shopify当前文档区分store-currency/local-currency礼卡，并指出新店部分礼卡支付有third-party transaction fees；Square≥2024-08-21的跨方法退款与Adyen不同flow需分别核验。[S2][S4][S5] 不宣称礼卡自动省手续费。

## ② 🎯 业务方与架构师 Q&A

### Q1：礼卡余额40、订单100，是否已经成功支付100？

没有。合成订单100、礼卡实际支付40，余款60。Square允许partial authorization时返回实际授权Payment.amount；不能把requested amount当实际付清。[S3] 还要补第二笔payment并完成订单流程。

礼卡发行/充值、核销、订单支付与退款不同。Shopify admin发礼卡不要求客户支付，不能假定所有礼卡都有对应现金充值。[S2] 礼卡代码/支付token不要暴露给模型或日志。

### Q2：退30是否一定退现金30？能否退到另一张礼卡？

不一定。Shopify混合支付默认gift-first，合成40gift+60card退30可为gift30/card0。明确客户选择和商户权限后才调整；不强加比例分配。[S1]

Square支持规定条件下cross-method退款到已有PENDING/ACTIVE gift card，PENDING目标可被激活；并非所有退款必须到原card。[S4] 客户同意、目标归属、当地规则与支持范围由业务控制，不能为了挽留自动把现金换成储值。

正常自动退款应限制在各tender真实可退额内；平台有授权over-refund或补偿功能时，作为明确批准的独立例外，不从普通退款能力推导。

### Q3：订单closed、refund completed与银行看到钱，怎样解释？

Adyen授权支付覆盖整单可发送ORDER_CLOSED=true，官方允许履约，不应统一要求等待capture才能履约；capture/settlement仍是资金层状态。[S5]

未补齐订单取消/到期时，ORDER_CLOSED=false表示安排partial payments cancel/refund，且不会分别发每笔的CANCELLATION/REFUND webhook。不要等待不存在的回调，按原payment与账本核验。[S5]

Square PENDING不是失败/到账，COMPLETED表示已发送退款但银行显示还可能晚；确认FAILED/REJECTED后才按批准流程改用其他方式，未知时不能双重退。[S4]

## ③ 🧭 可视化图解

按商户与集成模式选择。

```mermaid
flowchart TD
    A["礼卡混合支付"] --> B{"商户支付生态"}
    B -->|Shopify| C["平台tender/退款分配"]
    B -->|Square| D["partial authorization + PayOrder"]
    B -->|Adyen| E{"Sessions或Advanced"}
    E -->|Sessions| F["Drop-in/Components管理flow"]
    E -->|Advanced| G["Orders/最新orderData/多payment"]
    C --> H["原tender、客户选择与资金回读"]
    D --> H
    F --> H
    G --> H
```

支付、储值与退款分层。

```mermaid
flowchart LR
    Q["当前订单总价"] --> P["礼卡实际授权/核销"]
    P --> R["真实余款"]
    R --> C["其他支付/订单完成"]
    C --> O["原tender分配账"]
    O --> H["客户同意/退款计划"]
    H --> G["礼卡/储值退款"]
    H --> F["原支付/cross-method退款"]
    G --> L["余额/资金实际回读"]
    F --> L
```

每笔结果未知时不制造第二次付款/退款。

```mermaid
sequenceDiagram
    participant Buyer
    participant Gate
    participant Gift
    participant Card
    participant Order
    Buyer->>Gate: 确认总价与混合支付
    Gate->>Gift: 有界礼卡支付
    Gift-->>Gate: 实际支付/授权量
    Gate->>Card: 真实余款
    Card-->>Gate: 实际payment状态
    Gate->>Order: 对应平台完成/确认流程
    Buyer->>Gate: 退款与目的地选择
    Gate->>Gate: 原tender/可退额/权限/幂等
    Gate->>Gift: 被批准的礼卡退款份额
    Gift-->>Gate: 真实余额/退款状态
```

## ④ 📊 平台矩阵

| 路径 | 场景/生态 | 接入成本 | 权威与运营边界 | TCO |
|---|---|---|---|---|
| Shopify | 商户gift/card/refund | 原订单/权限/分配与储值 | 默认gift-first，不硬编码到别家；货币类型不同 | 计划、gift支付费/PSP、退款与运营，未测 |
| Square | 本商户礼卡/多payment | token、partial授权、PayOrder与refund | 实际授权不等requested；cross-method有版本/目标限制 | 支付/储值、合规、资金与运行，未测 |
| Adyen Sessions | 标准组件礼卡flow | Sessions与支持组件 | Drop-in/Components管理flow，不重复搭Advanced流程 | 合同/交易、退款与运营，未测 |
| Adyen Advanced | 定制多tender | Orders、最新orderData、事件与分账 | ORDER_CLOSED成功可履约；失败仅安排补偿 | 处理/集成/异常与对账，未测 |
| 自建多商户控制 | 多渠道/ERP | 最大；持久分配账/同意/回读 | 不互换不同vendor成功语义或礼卡 | 工具/存储/人工/错账与储值风险，未测 |

Shopify普通店礼卡不能跨店原生转移；不同currency gift卡按平台规则处理，不自行假定统一FX。[S2] Shopify本轮refund/overview结论为官方索引，refund正文直取403；不称已完成API验收。

## ⑤ 🧪 合成退款与成本

**同USD合成**：订单100=gift40+card60；请求退30。按声明的Shopify默认示例，gift退款30/card退款0，礼卡仍可退10、card仍可退60。这里的0是明确示例分配，不是把实际未知补零。

```text
余款 = 当前订单应付 - 已确认且未重复计算的各tender金额
退款计划 = 原tender + 实际可退额 + 支持目的地 + 客户选择/批准
新现金、储值核销/恢复与商品收入不混记
TCO = 平台/支付/储值 + 合规/运行 + 退款资金/人工/补偿
```

礼卡充值/发放、兑换与收入确认按会计政策处理，不能把充值和同笔兑换再当两次新现金。[七卡](../reports/2026-12-20-commerce-selection/split-tender/index.html)无真实余额、退款成功率或时延。

## ⑥ 🛠️ 上线 Checklist

- [ ] 礼卡、discount、store credit与cash分开。
- [ ] 实际partial授权金额，而非requested金额入余款。
- [ ] 原tender与每次payment/refund唯一ID保留。
- [ ] Square completion与Adyen不同flow分别实现。
- [ ] 最新orderData/版本与当前状态一致。
- [ ] 不把order closed当capture/settled。
- [ ] 每个目的地/可退额/币种和客户选择可审。
- [ ] Cash转储值/over-refund例外明示批准。
- [ ] 礼卡代码与tokens不进入LLM/日志。
- [ ] 不等待Adyen未提供的每笔补偿webhook。
- [ ] PENDING/FAILED/COMPLETED与实际到账分层。
- [ ] 充值/兑换/新现金/收入不重复计数。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Shopify refunds](https://help.shopify.com/en/manual/fulfillment/managing-orders/refunding-orders)，官方索引，直取403。
- [S2 Gift-card considerations](https://help.shopify.com/en/manual/products/gift-card-products/overview)，官方索引。
- [S3 Square partial payments](https://developer.squareup.com/docs/web-payments/gift-card-walkthrough)。
- [S4 Square refunds](https://developer.squareup.com/docs/payments-api/refund-payments)。
- [S5 Adyen partial payments](https://docs.adyen.com/online-payments/partial-payments/)。

AI辅助商业架构研究，非实际储值/支付/会计验收；费用与账户能力另核验。
