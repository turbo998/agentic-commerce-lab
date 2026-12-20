# 零售促销 Agent：优惠组合、价格基数与毛利选型 FAQ

**语言**：中文 | [English](retail-promotion-combinability-price-authority-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 25  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/discount-stack/index.html)  
**口径**：官方规则 + `synthetic` 折扣；真实转化、毛利、价格/时延/TCO `not_measured`。

## ① 📌 核心选型结论速览

**20%与10%可得到72，也可得到70：先看优惠类别、基数和组合配置。** 导购Agent推荐促销，不自行生成可兑现优惠或绕过商户价格权威。

- **Shopify**：product先于order；多个percentage order discounts按同一subtotal计算。组合需各方允许，Plus/渠道/discount class限制独立。[S1]
- **Dynamics Commerce**：全局concurrency control model与每个discount的mode不同；Compound与Compound on original price产生不同基数。[S2][S3]
- **Salesforce B2C Commerce**：优先级、pre-evaluated tiers与exclusivity决定流程；不穷举所有序列，不能承诺全局最优最低价。[S4][S5]
- **控制服务**：实时篮子、客户资格、优惠来源与人工price override分开；最终报价由commerce engine确认。

**当前能力追踪**：Shopify当前文档说明multi-class组合和Experiment不同discount eligibility；Dynamics当前设置移除了旧Best discount穷举选项，当前标准路径为Best performance。不是今夜测得的转化突破。[S1][S2]

## ② 🎯 业务方与架构师 Q&A

### Q1：为什么同样20%+10%有两个结果？

合成100商品先product20%，再order10%：100×0.8×0.9=72。若两项都是可组合的percentage order discounts，按同一100基数减20和10，可为70。[S1] 不是哪个计算“错”，而是规则不同。

Dynamics的Compound和Compound on original price也分别得到72/70；全球控制模型、每项mode和priority不能混作一个开关。[S2][S3] 同时要区分shipping、固定金额优惠、数量与buy-X-get-Y，不直接把所有percentage相加或相乘。

### Q2：既然有“best discount”，Agent可保证找到最省钱组合？

不能。Shopify组合取决于各discount的允许类别、渠道、plan与当前cart；multi-class savings须允许所有相关类别，单一shipping优惠不能继续叠shipping。[S1]

Salesforce按priority、类型、tiers与exclusivity处理，明确不评估所有序列。[S4][S5] Dynamics当前标准不再采用旧穷举设置。[S2] Agent应解释商户实际结果与未适用原因，而不是许诺算法全局最优或复制别人私有coupon。

### Q3：禁止discounts，就阻止人工改价了吗？

不是。Dynamics明确Prevent all discounts不限制price override；manual/system discounts与manual total discount也有不同处理。Call center price override有产品、reason code、权限与workflow规则。[S2]

Shopify手工custom discounts可绕过组合设置，因此要独立控制修改权限。[S1] 促销资格、组合规则与改价授权分层；报价变化或客户/篮子变化要重新验算并遵守原购买范围，不能以“补优惠”为名未经授权执行manual override或扩张购买范围。合法自动优惠仍由商户引擎按规则处理。

## ③ 🧭 可视化图解

以当前商户引擎而非通用算术选择。

```mermaid
flowchart TD
    A["促销导购"] --> B{"商户价格生态"}
    B -->|Shopify| C["classes/组合/plan/channel"]
    B -->|Dynamics| D["全局model + mode/priority/base"]
    B -->|Salesforce| E["priority/tiers/exclusivity"]
    C --> F["可信客户/篮子/优惠资格"]
    D --> F
    E --> F
    F --> G["引擎最终报价与购买确认"]
```

提案、资格与价格权威分开。

```mermaid
flowchart LR
    U["用户商品/偏好"] --> A["Agent促销提案"]
    M["受权优惠/合同"] --> E["资格/组合规则"]
    C["当前客户/cart"] --> E
    A --> E
    E --> P["商户pricing engine"]
    P --> Q["最终金额/分配/有效期"]
    Q --> H["客户确认/改价批准"]
    H --> T["幂等交易与原支付回读"]
```

手工改价不被当作普通组合。

```mermaid
sequenceDiagram
    participant Agent
    participant Engine
    participant Buyer
    participant Merchant
    Agent->>Engine: 当前cart/客户/可信优惠候选
    Engine-->>Agent: 实际适用优惠、基数与最终价
    alt 需manual override
        Agent->>Merchant: 原因/权限/批准提案
        Merchant-->>Engine: 有权决定，不由LLM伪造
        Engine-->>Agent: 重新确认价格
    end
    Agent->>Buyer: 最终报价与优惠解释
    Buyer-->>Agent: 对应购买范围确认
```

## ④ 📊 平台矩阵

| 路径 | 场景/生态 | 接入成本 | 规则与权限边界 | TCO |
|---|---|---|---|---|
| Shopify | 商户在线/POS组合 | Discount classes、plan/channel、cart | product/order基数不同；multi-class/手工独立 | 商户计划、app/运行与优惠成本；未测 |
| Dynamics Commerce | 全渠道/企业定价 | global model、mode/priority、价格/权限 | concurrency model≠mode；discount block≠override block | Commerce/ERP/集成/人工与毛利，未测 |
| Salesforce B2C | 既有Commerce promotions | tiers、priority、exclusivity、资格 | 不穷举所有序列；多个优惠不保证同时适用 | 合同/集成/运行与营销，未测 |
| 专业代码 + 原生引擎 | 多商户/自定义策略 | 来源、规则适配、scope与持久报价 | 不用自算结果替代merchant authority | 模型/工具/治理/运维，未测 |
| 人工批准改价 | 特例/客诉/企业合同 | reason/role/workflow与留痕 | 非普通coupon组合，不默认赋Agent权限 | 人工/价格补偿/毛利风险，未测 |

真实收费/许可按合同核验；折扣20%/10%是合成优惠参数，不是API费率。

## ⑤ 🧪 合成价格与贡献评估

同USD、无额外shipping/tax的声明算例：base100，product20%+order10%=72；two-order/common-base=70，差2。未运行真实checkout；不把这2当转化或性能差异。

```text
价格按discount class/base/规则计算，保留原line分配
贡献 = 折后实际收入 - 商品/支付/退款/运营成本
折扣已经在收入中：不要再次减同一折扣
TCO = 平台/集成/运行/人工 + 有证据的营销与退款成本
```

Experiment内不同客户可能有不同eligible discounts；预注册cohort与当前资格，不用不等价客户群证明“更便宜提升转化”。[S1] [七卡](../reports/2026-12-20-commerce-selection/discount-stack/index.html)只含算例与计划，所有商业KPI未测。

## ⑥ 🛠️ 上线 Checklist

- [ ] 优惠候选来自受权来源，不由LLM生成优惠资格。
- [ ] 当前customer/cart/合同/渠道/plan核验。
- [ ] 区分product/order/shipping与multi-class。
- [ ] Percent/fixed/base/顺序明确。
- [ ] 全局concurrency model与单项mode/priority分开。
- [ ] 不承诺所有引擎全局最优或全组合。
- [ ] Manual discount/price override有独立权限/批准。
- [ ] 报价变化按原购买范围重新核验。
- [ ] Line分配、退货与原折扣保持一致。
- [ ] 折后收入不再扣一次同折扣。
- [ ] Cohort与eligible discounts差异可审。
- [ ] 真实转化/毛利/费用缺数据保持not_measured。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Shopify combinations](https://help.shopify.com/en/manual/discounts/discount-combinations.md)。
- [S2 Commerce pricing settings](https://learn.microsoft.com/dynamics365/commerce/price-settings)。
- [S3 Retail multiple discounts](https://learn.microsoft.com/dynamics365/commerce/dev-itpro/apply-multiple-retail-discounts)。
- [S4 B2C priority](https://help.salesforce.com/s/articleView?id=cc.b2c_promotion_priority_rules.htm&language=en_US&type=5) 与 [S5 compatibility](https://help.salesforce.com/s/articleView?id=cc.b2c_promotion_compatibility.htm&language=en_US&type=5)，官方索引，直取仅Loading。

AI辅助商业架构研究，非真实优惠/税务或ROI承诺；实际配置/许可另验。
