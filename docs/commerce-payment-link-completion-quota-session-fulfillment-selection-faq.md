# Payment Link配额：完成结账不等于售出件数、已结算付款或已履行订单

[English](commerce-payment-link-completion-quota-session-fulfillment-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/payment-link-quota/index.html)

## ① 摘要：Payment Links按完成Session计数，不按资金或库存单位

**Stripe的`restrictions[completed_sessions][limit]`达到Checkout Session完成上限后停用Payment Link。** 指南“paid for”明确关联Session完成，而履行指南另要求核真实payment status及line items，包括延迟支付结果。不能把两种“完成”合成一个已付已发计数器。[S1][S2][S3]

**合成案例：**零售商分享限量季节性商品包付款链接，客户可买配置数量，有人选择延迟付款。智能体需分清link配额、件数、真实付款及履行。未操作链接、Session、库存、订阅、付款、expiry或消息。

本题是**Payment Link配额单位及所生成Session的履行身份**，不是通用购物车预留、分期分配或零首款setup。官方一手正文访问日期为**2026-12-23 BJT**。需核实际账户、支付方式、link配置及版本，不宣称当前费用、普遍可用、新发布或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：设自动化规则前，先说明对象与单位

### Q1：链接完成上限到底数什么？

S1说明Session complete并发`checkout.session.completed`时计入。计数单位是**Session**，不是行数量、商品件数、不同人、成功银行结算或订阅续费invoice。

同link可产生不同Session；S2支持行及其他checkout配置，S3要求允许调数量时核实际购入量，因此一笔completed checkout可含多件。不能把Session限制当通用SKU库存预留或客户限购。

S1把该功能列为限库存或一次性link的有用工具，但没有由此验证跨其他渠道、可调数量、待付款和ERP更新的通用原子库存预留。真实库存/订单系统及释放政策独立；本文未测并发配额，也不保证防超卖。

### Q2：Session完成、实际付款与履行怎么配合？

S3明确Checkout履行指导适用Payment Links。读取真实Session及完整lines，必要时分页，核`payment_status`，按**Session ID**记录履行。Webhook与redirect可能对同Session重复/并发调用；多次采购不能只用link ID去重。

延迟方式可先完成Checkout、后付款成功。S3描述`checkout.session.async_payment_succeeded`、`checkout.session.async_payment_failed`；消耗配额的完成不一定收妥，也不自动授权发货。按明确现金/授信/服务政策履行，不只看浏览器成功页。

Link完成数也不能乘目录单价当收入，实际量、折扣、税、运费、币种和订阅条款可能不同。读原生付款/发票并对财务事件去重，不用配额利用率伪造支付成功率。

S2说明link metadata复制到从其创建的Checkout Session。它是关联/配置，不是不可变客户身份或财务settlement证明。核实际Session及获批订单映射；本文未验证所有旧Session都随link更新追溯变化。

### Q3：停用link等于expire Session或取消商业义务吗？

不同。S2的`active=false`停用link URL，访问者显示inactive页；S1配额可自动停用。Inactive message是展示，不证明退款、库存释放或订阅取消。

S4另有**Checkout Session expiry**，只支持`open`。成功expire的Session不能再完成，操作对象不同于parent link。本文未验证停用link会追溯expire所有已生成Session或取消已有订阅的通用保证；应查原生状态，需结束其他生命周期时走支持且独立获批动作。

同样，退款或后续async failure不自动证明配额恢复。本文未确认每种情况provider计数修正行为；读取真实link和Sessions，不假设“退款减配额”或自动重开销售。

重新active、改配额或发替代link前，核库存、待付款、实际义务及当前商家权限。配额调整不授权多卖、取消他人订单或重收已付。

## ③ 三幅图：配额含义、Session生成及授权履行

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["配置限量Payment Link"] --> B{"业务要限制什么？"}
    B -->|完成结账数| C["支持的completed_sessions配额"]
    B -->|SKU件数或客户资格| D["真实库存订单资格控制"]
    C --> E["读实际Session及行数量"]
    D --> E
    E --> F{"付款服务政策允许履行？"}
    F -->|待定或未知| H["等实际结果或明确授信政策"]
    F -->|是| G["按Session及真实订单幂等履行"]
    G --> I["配额、件数、资金与履行分别对账"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业销售控制面"]
        A["智能体link方案"] --> P["产品、数量、配额及库存政策批准"]
        P --> L["Payment Link配置及active状态"]
    end
    subgraph DP["Checkout及履行数据面"]
        L --> S["不同生成Checkout Sessions"]
        S --> Q["完成Session配额计数"]
        Q --> L
        S --> O["真实行及订单映射"]
        S --> M["即时或延迟付款生命周期"]
        O --> F["幂等履行门"]
        M --> F
        I["真实库存及商家策略"] --> F
        F --> R["件数、资金及真实履行对账"]
        Q --> R
    end
```

### 授权与生成Session时序

```mermaid
sequenceDiagram
    participant M as 商家负责人
    participant A as 智能体及策略服务
    participant P as Payment Link及Checkout适配器
    participant L as 订单履行台账
    M->>A: 批准产品、数量规则及Session配额
    A->>P: 支持的获批link配置
    P-->>L: 生成Session完成，配额事件
    L->>P: 读真实Session、全行及付款状态
    alt 延迟付款未解决
        L->>L: 单独记完成，不假设现金或发货
        P-->>L: 后续真实成功或失败事件
    end
    L->>L: 按Session及订单对并发handler去重
    L->>L: 应用真实库存及获批履行策略
    L-->>M: 配额、件数、财务及履行分开
    Note over A,M: 重新active、expiry、退款或订阅变更另授权
```

## ④ 比较矩阵：选择正确控制单位

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 完成Session配额 | 限配置结账完成数 | 真实completed_sessions及link状态 | 非SKU、人或settled付款数 | Payment Link可用性 | 平台支付条款及配置 |
| Session行 | 核真实产品数量 | 读取全部行及订单映射 | 多件/可调量打破一Session一件假设 | Checkout订单内容 | 行对账及库存集成 |
| Payment状态/事件 | 确认真实付款 | 当前Session/payment及延迟结果 | 完成可早于成功，redirect非可靠证明 | 资金生命周期 | 支付、监控及恢复 |
| 幂等履行 | 每份批准采购一次 | Session-ID去重、order及履行记录 | Link-ID会合并独立采购，并发回调可能 | 服务/WMS履行 | 状态、运营及例外 |
| Link停用 | 按link契约停止URL使用 | active=false及准确inactive文案 | 不是退款、库存释放或通用取消订阅 | Link对象 | 复核及支持 |
| Open Session expiry | 放弃合格单笔checkout | 准确Session/status及原生expiry | 仅open，不同parent link变化 | Checkout生命周期 | Session管理及对账 |

## ⑤ 成本收益：配额利用率不是转化或已收收入

[七卡就绪报告](../reports/2026-12-22-commerce-selection/payment-link-quota/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测并发、库存保证、转化或履行性能。

- `完成结账 = Link下不同原生completed Checkout Session`。
- `承诺件数 = 商家政策下真实订单行数量之和`，不是完成Session数。
- `已收现金 = 真实成功财务事件`，不是link次数乘标价。
- `C_total = 适用平台支付条款 + Link治理 + Session行对账 + 库存集成 + 履行 + 延迟付款例外`。
- `B_net = 核实避免的工作及错误 - 增量成本 - 核实损失`；不虚构ROI。

**官方价目：**未验证数字化Payment Links、处理费、税或App费表。文档单Session例子只是配置说明，不是价格、负载或实测。合成数量、用量和时长未指定，不归零。

## ⑥ 上线清单与官方来源

- [ ] 明确业务限Session、件数、人或金额。
- [ ] Completed-session配额只按真实含义使用。
- [ ] 读当前link配置和原生active。
- [ ] 不由配额承诺跨渠道库存预留。
- [ ] 读取每个生成Session全行与数量。
- [ ] 每Session关联批准订单。
- [ ] 履行按Session/order去重，不只parent link。
- [ ] 处理重复并发redirect/webhook。
- [ ] 读payment_status及延迟成功失败。
- [ ] 不只靠浏览器页履行。
- [ ] 配额利用率与财务成功/转化分开。
- [ ] Metadata只作关联，不作身份付款证明。
- [ ] Parent link停用与open Session expiry分开。
- [ ] 不假设退款/失败自动还配额。
- [ ] 重开销售前审待义务及库存。
- [ ] Expiry、refund、reactivation及订阅动作另授权；均未执行。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [自定义Payment Links](https://docs.stripe.com/payment-links/customize.md?dashboard-or-api=api)：完成Session配额、自动停用及link配置。
- **S2** [Update Payment Link API](https://docs.stripe.com/api/payment-link/update)：active URL、metadata复制、行配置及restrictions。
- **S3** [Checkout/Payment Links履行](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page)：真实Session/行/付款、重复并发、延迟结果及webhook要求。
- **S4** [Expire Checkout Session API](https://docs.stripe.com/api/checkout/sessions/expire)：仅open expiry及真实结果，不同link状态。

AI辅助原创架构综合。商家、库存及支付负责人批准真实link限制及生命周期动作；本研究未执行。
