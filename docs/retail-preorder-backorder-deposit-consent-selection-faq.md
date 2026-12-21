# 零售预售 Agent：超卖、订金与延后交付同意选型 FAQ

**语言**：中文 | [English](retail-preorder-backorder-deposit-consent-selection-faq.en.md)  
**班次**：2026-12-21 · Round 3  
[H5](../reports/2026-12-21-commerce-selection/preorder/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/preorder/index.html)

## ① 📌 核心选型结论速览

**允许缺货下单，只改变库存准入，不自动建立订金、交付日期与尾款授权。** 预售导购需说明“现在付多少、以后付多少/何时收、何时发货、延误可怎样取消”，不能用“有货”覆盖欠货。

- **Shopify selling plans/deferred options**：有pricing/billing/delivery/inventory政策与checkout同意；预售app/受保护scope/支持渠道独立核验。[S1][S2]
- **Adobe backorders**：库存低于零仍可卖，negative threshold扩充salable量；文档流程描述立即授权/capture，不能默认等价Shopify deposit。[S3]
- **commercetools库存模式**：Track only、Reserve on order/cart各自影响检查/预留；不是完整预售财务/用户协议。[S4]
- **ERP/OMS控制层**：可信补货与交付信息、延期处置和资金账分开，Agent无权凭预测自动承诺交付。

商业指标 `not_measured`；未执行订单、扣款或预测模型。

## ② 🎯 业务方与架构师 Q&A

### Q1：Shopify保存了payment method，是否可以以后任意补扣尾款？

不能把可收款能力当无限同意。官方预售checkout要求客户确认purchase option；billing/delivery政策描述具体延后安排。[S1][S2] Agent展示总价、订金、尾款、时点和产品/取消范围，恢复时核验原mandate/实际余额，不修改条款偷扣。

合成总价100、订金20、尾款80：订金不是20%商品折扣，也不证明实收20；实际Payment、应收尾款与履约分账。延期或条款超原范围按平台/合同和当地要求处理。

### Q2：Backorder salable quantity是75，就有75件可以立即发货？

不是。Adobe示例physical25与threshold -50得salable75，是允许继续接单容量，不是现场库存。[S3] Backorders enabled且threshold0可允许无限backorder，不能误读为禁止超卖或零库存上限。

commercetools Track only可允许缺货下单；Reserve on order通常下单检查库存，但设置restock period存在例外；Reserve on cart有expiry，expired reservation在下单时重建也可能失败。[S4] 具体mode/line/supply channel必须保留，不能凭模式名承诺不缺货。

### Q3：多个预售商品各自到期，Agent能按每行独立承诺吗？

必须按真实checkout聚合规则。Shopify当前文档：specific due dates取最早日期，due-on-fulfillment优先，订金合并；Payment Customization Functions对mixed cart内非预售商品的影响也有限定。[S2]

Shopify还限制支持的accelerated/local payment methods、渠道与Shop Promise；不能用普通现货路径兜底预售。[S2] 对发货日期要有合理依据；不能按承诺发货时，官方要求提供修订日期并解释取消/退款权利。文档中的30天说明不作为所有地区统一法律意见。

## ③ 🧭 端到端图解

库存能力与商业购买协议分别选。

```mermaid
flowchart TD
    A["零售预售/欠货"] --> B{"核心需要"}
    B -->|延后付款/订金| C["Shopify受权selling plan"]
    B -->|缺货继续销售| D["Adobe backorder政策"]
    B -->|定制库存模式| E["commercetools + 协议/计费服务"]
    C --> F["真实交付依据/金额时点/客户同意"]
    D --> F
    E --> F
    F --> G["订单/资金/延期与取消回读"]
```

不要把库存阈值当财务授权。

```mermaid
flowchart LR
    P["当前商品/补货依据"] --> O["预售或backorder资格"]
    O --> T["完整价格/订金/尾款/交付政策"]
    T --> H["客户与商户批准"]
    H --> I["库存commit/预留"]
    H --> B["原mandate/订金/尾款计费"]
    I --> F["真实履约/延期"]
    B --> L["现金/应收/退款账"]
    F --> L
```

延期不自动扩大扣款权限。

```mermaid
sequenceDiagram
    participant Agent
    participant Merchant
    participant Buyer
    participant Billing
    Agent->>Merchant: 当前预售方案/合理交付依据
    Merchant-->>Buyer: 总价/订金/尾款时点/交付与取消
    Buyer-->>Merchant: 对应purchase option同意
    Merchant->>Billing: 有界原付款授权
    alt 延期/范围变化/状态未知
        Merchant-->>Buyer: 明确修订与支持的取消/退款选项
        Billing->>Billing: 原条款/状态核验，不任意补扣
    else 原条件满足
        Billing->>Billing: 幂等原订金/尾款与实际资金回读
    end
```

## ④ 📊 方案矩阵

| 路径 | 场景/生态 | 接入成本 | 授权/库存边界 | 费率/TCO |
|---|---|---|---|---|
| Shopify deferred/selling plans | 发布前商品、订金/延期交付 | App approval/scopes、checkout与政策 | 预售不是任意支付方式；组合due-date可能改变整单时点 | Plan/app/processing、对账/人工，未测 |
| Adobe backorders | 已有Adobe库存且允许欠货 | Global/product阈值与通知、PSP/OMS | salable非physical；商品配置可override global | Hosting/license、资金/客服/补偿，未测 |
| commercetools + 定制协议 | Headless库存/多supply channel | 模式、周期、原对象与支付/交付协议 | TrackOnly与reserve不同；None不做库存检查；line mode优先 | Platform/tools/hosting/DB/人工，未测 |
| ERP/OMS + 人工确认 | 补货依据不完整或高额预售 | 数据整合、条款/审批与延期管理 | Agent不自授日期/收款；有证据才执行 | ERP/运营/资金占用/退款，未测 |

commercetools quantity limits按line生效，Order Edits/Imports另有边界；企业总量/客户限购需独立业务校验，不能把其当全渠道customer cap。[S4]

## ⑤ 🧪 商业测算与阅读卡

合成100=20订金+80尾款；无真实现金/库存。不同方案不能用“订金20”与“立即capture100”直接比较支付费率或转化。

```text
计划：缺同意、过期reservation、延误、聚合due date、重复尾款、取消与退款
TCO = 平台/应用/支付 + ERP/运行/客服 + 资金占用/有依据的补偿
订金/尾款回读原payment；同一总价不重复记收入或现金
转化/及时交付/退款率/延迟：not_measured
```

[H5](../reports/2026-12-21-commerce-selection/preorder/workbench.html)展示缺同意、虚拟可售量、延期三种声明场景。[七卡](../reports/2026-12-21-commerce-selection/preorder/index.html)为架构，不是实测benchmark。

**当日追踪**：已核查当前Shopify受保护scope与Dev Dashboard创建路径、Adobe10月8日文档、commercetools现行reserve-on-cart/line rules；没有建立12月21日同日launch或最热排名证据，不作新发布声明。

## ⑥ 🛠️ 上线 Checklist

- [ ] Preorder、backorder、subscription与TBYB分开。
- [ ] 可信补货/交付依据，不编造日期。
- [ ] 总价/订金/尾款/时点与真实同意绑定。
- [ ] 支持渠道/支付方式/merchant/app资格验证。
- [ ] Mixed cart聚合due-date/deposit规则明示。
- [ ] Salable、physical与reserved量分开。
- [ ] Mode、line/supply channel与restock/expiry边界核验。
- [ ] Total/customer限购不靠line limit代替。
- [ ] 延期给真实选择，不任意改价或补扣。
- [ ] 原资金、应收、履约、取消/退款回读。
- [ ] 重复订金/尾款幂等，结果未知不重扣。
- [ ] 未测指标不补零，不报法律/交付保证。

**官方来源，检索于2026-12-22 BJT**

- [S1 Purchase options](https://shopify.dev/docs/apps/build/purchase-options)
- [S2 Preorder setup](https://help.shopify.com/en/manual/products/purchase-options/pre-orders/setup)
- [S3 Adobe backorders](https://experienceleague.adobe.com/en/docs/commerce-admin/inventory/configuration/backorders)
- [S4 commercetools inventory](https://docs.commercetools.com/commerce/inventory-overview)

AI辅助架构研究，非实际交付/税务/支付或法律承诺。
