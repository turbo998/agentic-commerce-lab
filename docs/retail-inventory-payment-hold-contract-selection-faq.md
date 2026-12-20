# 零售库存预留与资金授权：双重 Hold 的架构选型 FAQ

**语言**：中文 | [English](retail-inventory-payment-hold-contract-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 9  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/inventory/index.html)  
**口径**：官方资料 + `synthetic` 零售案例；超卖率、支付成功率、成本与时延 `not_measured`。

## ① 📌 核心选型结论速览

**库存预留锁定商品，支付授权锁定资金；任何一种 Hold 都不证明订单已成立或已履约。** Agent 需要分别管理商品、资金和订单状态，不能以“有库存”或“卡授权成功”宣布购买完成。

- **单 Shopify 商户**：沿用原生 checkout。官方说明库存检查发生在结账步骤，库存 Hold 在客户提交支付信息时产生，支付失败时释放。[S1]
- **企业全渠道零售**：Inventory Visibility 可作为所有参与渠道的 available-for-reservation 权威；成功软预留返回预留 ID，但不直接改变 SCM 实物库存。[S2]
- **自建商城 + 支持的 PSP**：可设计库存预留与 authorization/capture Saga；须先核验接口和支付方式支持，不把该顺序强加给所有商户。
- **选择权威**：每个商户/库存池只有一个预留责任系统；同一笔订单只有一个资金执行者，平台托管付款不能再被外部 PSP 重复收取。

**能力追踪**：本轮核验 Inventory Visibility 文档（更新 2026-09-01），其中特别警告 sandbox 与生产默认配置可能不同。[S2] 当前 Stripe 文档提供实际 `capture_before`，不应笼统假设所有授权都有效七天。[S3] 没有声称当日新发布。

## ② 🎯 业务方与架构师 Q&A

### Q1：购物车里显示“现货”，为什么仍可能买不到？

购物车价格/库存显示不等于独占预留。用户选购期间，其他渠道可能成交；单店应让原生 checkout 复核，不给买家虚构“已为你锁定”。

全渠道防超卖还要求 **所有相关订单渠道** 使用一致的预留服务。Inventory Visibility 软预留减少可预留量，但 SCM 的实物 on-hand 未必立即减少；只读取后者会重复分配。[S2] 是否允许 oversell 是明确商业政策，不由 Agent 临时决定。

### Q2：库存接口成功，为什么还要核验商品维度？

库存池可能按站点、仓位、颜色、尺码等维度配置。当前 Inventory Visibility 文档说明某些配置会忽略未配置维度；与 SCM 软预留集成时还有特定设置要求。[S2]

因此不能只把模型传来的“蓝色 M 码”直接转成动态维度。适配层应把已知变体映射到经审核的维度，拒绝未知字段、缺失变体或不兼容的库存池。平台成功响应不证明买家要求的具体变体被正确预留。

### Q3：先锁库存还是先做支付授权？失败后怎样补偿？

取决于商户 API、付款方式与库存稀缺性。库存优先可能提高占用和弃单成本；资金授权优先可能让缺货买家看到临时资金 Hold。原生平台优先使用其自身交易契约；自建 Saga 才显式选择并验证顺序。

对支持的手动 capture 路径，可以先验证购买批准与当前报价，再预留/授权，核验订单条件后 capture。库存失效时不要 capture；已捕获则进入退款而非简单 void。读取实际授权到期字段，提前留出处理余量；不能把授权期限当库存期限。

超时后先回读原预留、付款与订单 ID。不确认资金状态就释放库存并重新下单，可能导致库存重复分配或重复收款。释放、取消和退款都可能异步，不承诺买家银行卡瞬间恢复。

## ③ 🧭 可视化图解

决策树先识别原生平台与自建双 Hold 的区别。

```mermaid
flowchart TD
    A["零售 Agent 下单"] --> B{"商户原生 checkout 托管?"}
    B -->|是| C["沿用商户库存/支付生命周期"]
    B -->|否| D{"支持预留与授权/capture 分离?"}
    D -->|否| E["受控原生付款或人工交接"]
    D -->|是| F["选择库存/资金优先并核验商业代价"]
    F --> G["批准 + 当前报价 + 变体维度"]
    G --> H["双 Hold / 订单 / Capture Saga"]
```

库存、订单和资金是三个独立状态域。

```mermaid
flowchart LR
    U["买家确认当前商品与报价"] --> P["交易控制服务"]
    P --> I["库存预留权威"]
    P --> F["资金授权服务"]
    I --> O["商户/ERP 订单"]
    F --> O
    O --> C["按条件 Capture"]
    I --> R["预留/订单/资金对账"]
    F --> R
    C --> R
    R --> H["取消、释放、退款或人工"]
```

下图仅表示接口支持时的自建库存优先路径。

```mermaid
sequenceDiagram
    actor Buyer
    participant Gate as 交易控制
    participant Stock as 库存服务
    participant PSP
    participant Order as 订单服务
    Buyer->>Gate: 批准当前报价
    Gate->>Stock: 预留确切变体与数量
    Stock-->>Gate: 预留 ID 与状态
    Gate->>PSP: 授权但不捕获
    PSP-->>Gate: 原付款 ID 与实际到期信息
    Gate->>Order: 同一购买意图创建订单
    alt 条件已核验
        Gate->>PSP: 幂等 Capture
    else 库存/订单失效
        Gate->>PSP: 取消授权或按真实资金状态处理
        Gate->>Stock: 按账本释放预留
    else 任一结果未知
        Gate->>Order: 原对象回读与对账
        Gate-->>Buyer: 明确处理中，不重复下单
    end
```

## ④ 📊 方案决策矩阵

| 路径 | 适用场景 | 接入成本 | 风控与安全边界 | 生态覆盖 | 费率 / API 成本 |
|---|---|---|---|---|---|
| Shopify 原生 checkout | 单商户电商 | 相对较低 | 购物车非独占预留；原生付款失败/库存规则 | 商户支持的渠道/支付方式 | 商户套餐和 PSP 合同，未核验金额 |
| Dynamics Inventory Visibility | 企业全渠道库存 | 配置、维度与渠道接入 | 所有渠道参与；soft/hard/physical 状态区分 | SCM 与经适配的外部渠道 | 许可 + API/集成 + 运维，`not_measured` |
| Stripe manual capture | 支持付款方式的自建商城 | 支付、订单和取消映射 | 实际到期字段；授权不等于捕获/履约 | 支付方式与账户资格限定 | 收单合同与运营成本，未核验 |
| 自建库存/资金 Saga | 多商户或异构后台 | 最高；账本与补偿 | 每商户独立责任、回读、幂等、人工异常 | 取决于实际 API 能力 | 服务、人工、资金占用、补偿完整核算 |
| Copilot Studio / Foundry 入口 | 导购与员工协同 | 许可/模型与工具接入 | 模型不直接扩展库存或付款权限 | 商户/ERP/PSP 适配 | 模型 + 平台 + 连接器，`not_measured` |

这里没有宣称跨商户原子预留，也没有宣称任何支付方式都支持先授权后 capture。

## ⑤ 🧪 成本测算与 7-Card

```text
单订单完整成本 = 检索/模型 + 库存与订单 API + 支付
               + 弃单占用 + 人工 + 取消/退款与对账
合格履约率 = 商品/资金/订单均符合批准条件的已履约订单 / 合格购买请求
预留成功、授权成功、订单成立、capture 与履约分别记录
缺少分母或真实数据：not_measured，不把未知库存写成 0
```

预注册库存优先/资金优先的适用分组，记录缺货、弃单、挑战、超时与取消。比较需控制商户、变体稀缺性、支付方式与地区，不能用单一 API 成功率替代整体体验。

[七卡](../reports/2026-12-20-commerce-selection/inventory/index.html)提供维度校验、双 Hold 与异常处理的计划验收，不包含实测延迟或超卖收益。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 购物车显示与独占库存预留明确区分。
- [ ] 全部相关渠道采用一致可预留量权威。
- [ ] 商品变体与库存维度映射经审核。
- [ ] 未配置维度处理与 sandbox/生产差异已核验。
- [ ] 购买确认绑定当前商品、数量、币种与金额。
- [ ] 支付方式确实支持所选 authorization/capture 路径。
- [ ] 读取真实授权到期，不使用统一七天假设。
- [ ] 库存、资金、订单未知结果先回读，不重复执行。
- [ ] Void、release、refund 与已履约售后明确分流。
- [ ] 占用、失败与人工费用计入完整 TCO。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Shopify Checkout](https://help.shopify.com/en/manual/checkout-settings.md)，公开官方 Markdown。
- [S2 Inventory Visibility reservations](https://learn.microsoft.com/en-us/dynamics365/supply-chain/inventory/inventory-visibility-reservations)，更新 2026-09-01。
- [S3 Stripe authorization and capture](https://docs.stripe.com/payments/place-a-hold-on-a-payment-method?locale=en-US)。

AI 辅助研究；具体商户、库存配置、付款方式、资格与资金处理需目标环境验证。
