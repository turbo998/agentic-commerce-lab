# 跨境零售到岸成本：税费估算、DDP 与交易记账选型 FAQ

**语言**：中文 | [English](cross-border-retail-landed-cost-tax-duty-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 17  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/landed-cost/index.html)  
**口径**：官方能力/定价 + `synthetic`；转化、实际关税、到账与总成本 `not_measured`。

## ① 📌 核心选型结论速览

**“算出税费”不等于“保证到门总价”，付款成功也不等于税务记录正确。** 跨境导购要把商品、运费、税费、承运方式与谁承担差额一起讲清楚，不能只展示低商品价。

- **Shopify 自营国际市场**：商户仍是 MoR。Checkout 收的是当时估算；产品资料、DDP 标签与商业发票一致性决定是否出现到门二次收费。[S1][S2]
- **Managed Markets**：符合条件的商户由 Global-e 承担约定 MoR 工作，并保证适用订单 checkout 的税费差额；不是所有商户、目的地都自动适用。[S3]
- **Stripe Tax**：销售税/VAT/GST 的计算、记录与申报服务分开；custom 与 basic 自动税务记录路径不同。不是仅加一个税额字段就完成跨境清关。[S4][S5]
- **AvaTax**：`SalesOrder` 是临时估算，`SalesInvoice` 是永久记录；commit 另有业务确认边界。`CustomsOrder/Invoice` 文档标 Beta，不是通用生产保证。[S6]

**当前能力追踪**：Stripe basic Tax/PaymentIntent 文档明确正式 tax hook、记录去重与回读；12月16日价格说明区分 Tax API call 和支付交易，以及月末 calculation rebate。[S5][S7] 不把文档更新称作已测性能突破。

## ② 🎯 业务方与架构师 Q&A

### Q1：客户已经支付税费，为什么快递还要钱？

Shopify 明确：checkout 已收税费却用普通标签，客户可能被重复收费；DDP 标签信息也要与原订单一致。[S2] 原产地、HS 分类、优惠后价格和数量变化会导致估算与海关不同。[S1][S2]

自营方案须明示估算性质、费用责任与差额处理，Agent 不得为修正差额自动突破客户确认上限。Managed Markets 由 Global-e 在适用范围承担差额，但少数不能计算税费的目的地仍可能 DDU，到门收费不能被隐去。[S3]

### Q2：付款成功后再写一条 Tax Transaction，总没错吧？

不是。**先确定税务集成模式**：custom/manual 需要在合适时机记录；basic 会自动管理税 transaction 与 refund reversals。[S4][S5] 同时跑自动记录与手工 webhook 会重复。

Basic 路径必须用正式 tax hook 关联 calculation；只存 `metadata` 不算关联。更改购物车/地址要重算并同步支付金额及关联；Stripe 不会仅因 PaymentIntent 金额变化自动重算税，也不会据实际 capture 金额自动调整税记录。[S5]

此外，没有有效 registration 时计算可能为零，不等于法律免税。[S5] 平台返回零、资料缺失和真正免税是不同状态；交税务负责人核验。

### Q3：用 Tax API 和 AvaTax，能否把 MoR、申报和关税保证都外包？

不能仅由 API 名称推导。Stripe Tax Basic、Complete、registration/filing 的范围和区域不同；API 计费与付款交易也不同。[S7] AvaTax 估算、永久 invoice 与 committed reporting 不等价：创建 invoice 尚不代表销售已确认，order 估算不会永久保存。[S6]

若选择 Managed Markets，先验商户国家、计划、Shopify Payments 与商品/目的地范围，再接受不可隐藏的 MoR 声明。[S3] 普通税务引擎、托管 MoR 和 DDP 承运服务是不同责任层。

## ③ 🧭 可视化图解

先决定谁承担商业和税务责任，再选工具。

```mermaid
flowchart TD
    A["跨境零售到岸报价"] --> B{"选择责任模型"}
    B -->|商户自己MoR| C["税务引擎 + 注册/申报 + DDP承运"]
    B -->|符合托管条件| D["Managed Markets / Global-e"]
    C --> E["估算、差额责任与订单回读"]
    D --> F["适用保证、MoR声明与例外"]
    E --> G["客户确认总价与费用责任"]
    F --> G
```

报价、付款、税务和海关四本账不能混成一个状态。

```mermaid
flowchart LR
    A["用户与商品/地址"] --> Q["商品、运费、税费报价"]
    Q --> H["总价与责任确认"]
    H --> P["幂等订单/支付"]
    P --> T["单一税务记录路径"]
    P --> S["承运标签/商业发票"]
    S --> C["海关与承运实际费用"]
    T --> R["订单/资金/税务/承运对账"]
    C --> R
```

模式确定后，不重复制造税务记录。

```mermaid
sequenceDiagram
    participant Agent
    participant Quote as 报价服务
    participant Buyer as 客户
    participant Pay as 支付/订单
    participant Tax as 税务记录
    Agent->>Quote: 商品、地址、责任模式与来源
    Quote-->>Buyer: 总价、估算/保证范围与DDP/DDU
    Buyer->>Pay: 确认限额与报价版本
    Pay->>Pay: 重验金额/关联/权限后执行
    alt basic自动路径
        Pay->>Tax: provider自动记录，回读关联
    else custom手工路径
        Pay->>Tax: 原事件去重并记录
    end
    Tax-->>Agent: 实际税务记录，不推导清关成功
```

## ④ 📊 平台与责任矩阵

| 方案 | 场景/生态 | 接入成本 | 风控与责任边界 | 官方费率 / API 成本 |
|---|---|---|---|---|
| Shopify 自营 duties | 已有商户国际 checkout | 商品主数据、承运/发票与对账 | 商户 MoR；估算；DDP 能力匹配 | 当前临时 0.5% 计算交易费；零税费也可能收费 |
| Managed Markets | 符合商户/市场条件 | MoR 条款、物流、退款与支付 | Global-e 约定责任；DDU/品类/地区例外 | Plus 3.25%；Basic/Grow/Advanced 3.5%；FX、PSP 等另计 |
| Stripe basic Tax API | PaymentIntent 自动税记录 | 注册、税码、amount/hook 一致 | 自动 flat reversal，不额外重复手工记录 | Tax API USD $0.50 transaction、$0.05 calculation；配额/地区另核 |
| Stripe custom Tax API | 明确记录时点/逐项退款 | 手工记录、回读、幂等与异常 | 税务记录与支付不同；清关责任不由 API 名称确定 | 同官方 API 模式，合同与地区核验 |
| AvaTax + 承运/申报 | 多 ERP/电商税务流程 | 类型、确认/commit、连接器与申报 | 临时 order 不入正式账；Customs 类型 Beta | 具体产品/地区报价，`not_measured` 总费 |

这里的百分比与 USD 是 `official_list_price`，不是关税税率或实际商户账单。自营临时费率非永久承诺；普通费率与临时费率不同时相加。[S1][S3][S7]

## ⑤ 🧪 到岸价与 API 成本算例

**合成**税外商品100 + 运费10 + 关税5 + 进口税12 = 客户确认127。金额只演示相加，不绑定国家或真实税率。税已经包含在某项金额时不能再加；未知税费保持未知，不能补零。

Stripe custom Tax API 的**合成同月**工作量：100个适用收费的 Tax Transaction API calls、1100个 Calculation calls，假设美国商户、有效注册与标准 PAYG，无定制折扣。以官方 USD rates 为输入，最多1000个 calculation calls 计入配额，超出100个：

```text
合成月度净小计 = 100 × $0.50 + 100 × $0.05 = $55
不是实时只扣$55：日计费与月末rebate的时点不同
未包括支付、hosting、registration/filing、承运或关税
不是100个有效订单的实测；Tax Transaction不是支付交易
```

[七卡](../reports/2026-12-20-commerce-selection/landed-cost/index.html)保持订单、海关差额、p95与转化指标 `not_measured`。完整 TCO 包括主数据治理、税务服务、物流、退款损失与人工；不得把客户退税和承运商追回资金当同一事件。

Shopify 文档指出已履约订单可以退客户税费，但用于 DDP label 的资金并不会由承运商自动退回；政策和法定义务须先评审。[S2]

## ⑥ 🛠️ 上线 Checklist

- [ ] 明确 MoR、税务注册/申报与进口责任。
- [ ] 商户可开户国家不与可卖目的地混淆。
- [ ] 商品 HS/原产地/折扣与商业发票来源可审。
- [ ] 总价包含/另加与未知税费有独立状态。
- [ ] DDP/DDU、承运标签与客户费用责任一致。
- [ ] 自营估算不被展示为托管保证。
- [ ] 自动或手工税务记录只选一条权威路径。
- [ ] 正式 calculation 关联、金额、账号与报价版本匹配。
- [ ] Invoice 创建、业务确认和 tax commit 分开。
- [ ] 零税額、缺 registration 与免费调用不混淆。
- [ ] 日费用、月度 rebate、申报与退款追回分账。
- [ ] 缺资料、清关差额或超客户限额显式人工处理。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Shopify duties calculation/fees](https://help.shopify.com/en/manual/international/duties-and-import-taxes/charging-duties)。
- [S2 DDP/invoice/refunds](https://help.shopify.com/en/manual/international/duties-and-import-taxes/additional-tasks)。
- [S3 Managed Markets](https://help.shopify.com/en/manual/international/managed-markets/overview)。
- [S4 Custom payment tax](https://docs.stripe.com/payments/advanced/tax)。
- [S5 Basic Tax/PaymentIntent](https://docs.stripe.com/tax/payment-intent/simplified)。
- [S6 AvaTax document types](https://developer.avalara.com/vat-ecom/transactions/simple-transactions/document-types.md)。
- [S7 Tax pricing](https://support.stripe.com/questions/understanding-stripe-tax-pricing)，更新 2026-12-16；USD 示例按商户地点定价。

AI 辅助架构研究，非税务法律意见；账户资格、最新报价与当地义务由专业人员确认。
