# 零售换货Agent：换出件、补差价、退款和发货如何不互相误触发？

**语言**：中文 | [English](retail-exchange-replacement-price-difference-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 21  
[交互H5](../reports/2026-12-21-commerce-selection/retail-exchanges/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/retail-exchanges/index.html)

## ① 📌 核心选型结论速览

**换尺码/颜色或换更贵商品，不是一张RMA单就完成。** 退回资格、换出variant/可售、差价与费用、实际资金和两向履约分别回读；也不要对零差价换货强塞一次收款。

| 商家平台 | 优先路径 | 关键门禁 |
|---|---|---|
| Shopify | 当前Return Processing + exchange line items | returnCreate只记录意图；returnProcess后确认/创建换出履约单 |
| Adobe Commerce | 原生RMA与对应履约/财务流程 | 不是Magento Open Source功能；RMA resolution非实际换出/退款 |
| Dynamics 365 Commerce call center | 关联RMA/return sales order/replacement order | 退款后另收款，或预先配置Apply credit；不能混逻辑 |

未创建真实退货、换货、付款请求、退款或发货；转化/成功率/时延/成本 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Shopify returnCreate返回OPEN/return ID，是否代表换货已确认、补发单已建？

不是。当前官方exchange guide明确 `returnCreate`只记录意图；`returnProcess`才确认return/exchange items、创建exchange fulfillment orders并更新商家财务报表。[S1] 不要沿用旧流程创建即确认/全部hold的假设。

应查询真实returnable fulfilled items、换出variant、数量、费用与suggested financial outcome，按客户/商家授权执行；退货权限、protected customer data要求和实际API版本也需满足。未fulfilled商品变更走相应order-edit流程，不当已交付退货。[S1][S2]

当前指南示例的 `@idempotent` 还注明自2027-01才适用于returnCreate/returnProcess；该版本在本班日期仍RC，不能直接把最新示例复制到2026-10稳定版。[S1][S6] 幂等设计按项目实际版本验收，不只看示例有个key。

### Q2：所有换货都要等补差价付款或先发退款，才能出换出件吗？

不能一概而论。Shopify当前流程只对buyer净应付余额的换货设置payment hold；even/refundable exchange在processing后不因该原因hold，可按适用流程履约。需要补款的情况则发送相应invoice，回读付款并释放具体AWAITING_PAYMENT hold，再履约。[S1]

发送invoice不代表已付，return CLOSED也不代表银行退款到账；实际financial transfer/transaction与履约状态分别核验。不支持的差价/支付或客户更改variant时，不静默换成普通新购买或重复收钱。

Adobe客户可选择Exchange/Refund/Store Credit作为RMA resolution；RMA另有授权、收到、批准/拒绝等状态。[S3][S4] 这不是所有版本自动创建替换库存预留或完成资金交易的保证。虚拟/下载/礼品卡等商品也不适用其列明的RMA范围。[S3]

### Q3：Dynamics的Apply credit开关，是否随时打开就会取消原退款并自动抵扣新单？

不是。Call center replacement会生成另一张销售订单并关联原RMA/return sales order；可选择原退货退款后另收新单款，或按Apply credit使用客户credit voucher抵换出单。[S5]

后一种路径要求正确配置与**在Complete前**设定；文档指出Complete后再改不会重新计算原refund payment。两张财务凭证生成后还需相应手动settlement，不等于已经自动银行退款/收款。[S5] Agent不能看到开关变化就宣告旧资金动作已撤销。

同一文档还描述advance credit等经授权例外，因此不强行一律“先收回货才退钱”。但政策/权限、原支付方式、适用处理方和真实凭证要先核验，不让模型擅自选择不同退款账户或更改全局参数。

## ③ 🧭 直观可视化图解

按平台换货对象和财务分支选，不只比退货标签。

```mermaid
flowchart TD
    A["零售尺码/颜色/价格换货"] --> B{"平台"}
    B -->|Shopify| S["Return Processing/exchange lines"]
    B -->|Adobe Commerce| C["RMA + 适用替换/财务流程"]
    B -->|D365 call center| D["关联return/replacement orders"]
    S --> V["资格/variant/数量/费用与真实差价"]
    C --> V
    D --> V
    V --> F{"财务结果"}
    F -->|净应付| P["客户批准/原收款与适用hold"]
    F -->|相等| E["不造多余付款"]
    F -->|应退| R["原退款/credit路径"]
    P --> O["两向履约与资金分别回执"]
    E --> O
    R --> O
```

多语客服或模型解释不能改变退回商品与换出variant。

```mermaid
flowchart LR
    U["客户订单身份/换货意图"] --> E["原订单/可退行/政策"]
    E --> X["准确换出variant/可售/履约"]
    X --> F["实际差价/税费/运费/费用建议"]
    F --> A["客户确认与商家授权"]
    A --> P["平台processing/RMA/关联新单"]
    P --> R["退回物流/处置"]
    P --> D["换出fulfillment/hold"]
    P --> M["补款/退款/credit原交易"]
    R --> C["原业务键对账"]
    D --> C
    M --> C
```

零差价不伪造一次支付，结果未知不重建一套退换货。

```mermaid
sequenceDiagram
    participant Buyer as 顾客
    participant Agent
    participant Commerce
    participant Pay as 支付/财务
    Buyer->>Agent: 原订单与具体换出选项
    Agent->>Commerce: 验证身份/可退行/variant/价格政策
    Commerce-->>Buyer: 当前明细/差价/履约方案
    Buyer->>Commerce: 批准当前换货范围
    Commerce->>Commerce: 按版本幂等创建/处理换货
    alt 净需补款
        Commerce->>Pay: 已授权适用付款流程
        Pay-->>Commerce: 原付款状态
        Commerce->>Commerce: 按实际条件释放具体payment hold
    else 相等或应退
        Commerce->>Pay: 仅执行适用credit/退款，不额外收款
    end
    Commerce-->>Agent: 退回/换出/资金逐项状态
    Agent-->>Buyer: 如实回执与异常人工路径
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 应用/生态 | 接入成本 | 关键风险/运维 | TCO |
|---|---|---|---|---|
| Shopify current returns | Shopify换货/应用 | returnable items、Process、financial outcome、payment hold/fulfillment | 新旧流程不同；API版本/保护数据/scopes；只处理真实可退行 | 应用/开发、逆向物流、收退款/库存与支持 |
| Adobe Commerce RMA | Adobe原生售后 | 商品RMA资格、resolution、收货/批准与财务衔接 | Commerce-only；不把RMA状态当补发/资金证明 | 许可/扩展/物流、替换与财务适配 |
| D365 call center | 已有总部客服/财务 | RMA/return/replacement链接、completion与Apply credit | 开关时序/settlement/付款方法/advance政策 | Commerce/ERP、客服权限、库存/资金对账 |

本篇比较不同平台对象，不保证POS、网店、call center同一配置通用；具体商家计划/模块/权限与处理方应项目核验。

## ⑤ 🧪 验证计划、成本与7-Card

```text
计划：returnCreate未Process/零差价/净补款/应退款/换出缺货
      /部分退回/重复processing/迟到付款/错误hold/Apply credit时序
TCO = 售后应用/平台 + 逆向与换出物流 + 库存/替换适配
    + 费用/税/收退款/credit对账 + 客服与异常
换货转化、误补发/重复款、退款到账时延、成本：not_measured
```

不把“return已关闭”“invoice已发”“退款已创建”当同一种完成。客户看到的净差价需来自实际财务规则，不简单用旧/新标价相减代替折扣、税费与原收款。

[H5三场景](../reports/2026-12-21-commerce-selection/retail-exchanges/workbench.html)覆盖只有returnCreate、零差价无payment hold、Complete后更改Apply credit；[七卡](../reports/2026-12-21-commerce-selection/retail-exchanges/index.html)为准备度，非效果benchmark。

**当日能力跟踪**：现读Shopify exchange guide的current/legacy差异与2027-01 idempotency要求；该版本仍RC，不能从旧摘要/未来示例推导当前店铺已迁移或当日发布。[S1][S2][S6] 未做商家真实换货验收。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 客户身份/原订单/fulfilled可退行与政策一致。
- [ ] 正确换出variant、数量、卖家与地点可售。
- [ ] 原return/RMA、换出order/fulfillment和资金保持关联。
- [ ] 不将returnCreate/OPEN当交换已确认/可履约。
- [ ] Shopify当前/legacy流程与API版本/幂等支持分别验证。
- [ ] 净补款、零差价和应退分支正确，不强造支付。
- [ ] 付款回读后仅处理正确的payment hold，不误释其他hold。
- [ ] 费用/税/折扣/原实付进入真实financial outcome。
- [ ] Adobe商品范围、Commerce-only与RMA resolution含义明确。
- [ ] D365 call center与其他渠道不混同。
- [ ] Apply credit/Complete时序及凭证settlement验证。
- [ ] Advance/退款方式变更需适用政策与权限，不由模型自行切换。
- [ ] 重复/乱序/未知结果不重建退换单或重复收退款。
- [ ] 真实客户通知、物流/支付/生产试验另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Shopify exchanges](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps/manage-exchanges)
- [S2 Shopify returns生命周期/限制](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps)
- [S3 Adobe RMA状态/商品范围](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/order-management/returns/returns)
- [S4 Adobe Commerce storefront/RMA](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/order-management/returns/rma-customer-experience)
- [S5 D365 call center退款/替换](https://learn.microsoft.com/dynamics365/commerce/call-center-refund-payments)
- [S6 Shopify2027-01 RC](https://shopify.dev/changelog/release-notes/2027-01)

H5图标仅标识参考库存/履约ERP Supply Chain Management，不代替Commerce应用图标。AI辅助方案研究，无真实售后或财务操作。
