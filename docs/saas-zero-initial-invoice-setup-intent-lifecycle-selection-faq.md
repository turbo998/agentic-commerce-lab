# SaaS首票零应付：支付方式设置不等于首笔收款

[English](saas-zero-initial-invoice-setup-intent-lifecycle-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/zero-initial-setup/index.html)

## ① 摘要：pending_setup_intent=null可能正常，结束订阅也不自动清全部待设置

**Stripe对无需初始付款的订阅自动使用SetupIntent；设置成功或无需验证时，也不会创建charge。** 此时`pending_setup_intent`可为null；反过来订阅结束，待设置不会自动cancel。两者是独立生命周期。[S1][S2]

**合成案例：**零售企业开通SaaS，首票被coupon或customer invoice balance覆盖。智能体需分清当前零应付服务、未来付款许可、待设置及后续真实收款。未操作订阅、SetupIntent、方式、charge、cancel或客户消息。

本题是**首票零应付设置及残留setup清理**，不是通用试用挽留、pending套餐更新或分期计划。官方一手正文访问日期为**2026-12-23 BJT**。需核实际账户、支付方式、集成及API版本；示例版本不是首发、GA、预览准入或报价承诺。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：Setup、订阅与发票状态不统一写成已付

### Q1：首票零应付为何不一定是试用或缺款？

S1列出trial、usage-based、coupon及**customer invoice balance**等原因，并明确invoice balance不等于billing credit grant。应分类真实发票及余额来源，不把所有零票标试用或失败付款。

SetupIntent为未来保存/准备方式，S2说明**不创建charge**；不是已capture定金、下票金额预留或未来账单已付。当前服务可合法按已批准零应付政策授予，不必伪称已收到现金。

S1的`pending_setup_intent=null`可能是设置成功或无需authentication/authorization。仅null不证明default method可用、未来可收或付款成功；按具体动作读取实际subscription/customer设置及发票/付款证据。

### Q2：智能体如何处理待设置，又不自行收集凭据？

S1区分`requires_action`与`requires_payment_method`。前者需客户走provider支持前端；后者通常需新方式及获授权default更新。均不表示无人值守智能体可代替客户或宣称完成。

用成熟支付前端采集/确认，卡/银行资料及setup client secret不进入模型、公开报告或普通日志。智能体说明待办并记录原生结果，不执行敏感客户步骤。

S2要求保存方式须有权限，区分未来on-session展示与off-session付款，协议须覆盖谁能发起、频率及金额确定方式。`usage`是设置路径配置，**不是客户商业同意或无限智能体权限**。

S2还说明即便已优化future use，后续仍可能要求客户验证。应有支持的客户回访/恢复路径，不保证后续全部可扣。本研究不评估或绕过验证保护。

### Q3：订阅结束后应怎样清理？

S1说明待SetupIntent不随订阅自动cancel，建议观察`customer.subscription.deleted`，**按需**取消。先核准确订阅/setup映射及当前状态；事件不授权取消所有setup或删除客户可复用支付方式。

S3仅允许在`requires_payment_method`、`requires_confirmation`、`requires_action`取消。取消是放弃该setup，不是退款、取消订阅或冲回既有收款；状态不再可取消就按当前状态处理，不重复cancel或补偿扣款。

**Checkout Session**拥有的SetupIntent，S3不允许直接cancel，应走支持的Session expiry。两者本研究都未执行，不能把standalone/subscription清理路线复制到全部Checkout。

最终setup结果、订阅状态、default映射及真实发票义务各自保留；并发或取消后重读原生状态。未来开通/扣款仍需有效客户协议和获批义务，清理不会新造授权。

## ③ 三幅图：零应付分类、生命周期映射与授权清理

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["订阅无需初始付款"] --> B["读真实发票及coupon/balance/trial原因"]
    B --> C{"存在pending SetupIntent？"}
    C -->|否| D["设置成功或无需，所需方式配置另核"]
    C -->|是| E{"原生setup状态？"}
    E -->|requires_action| F["支持的客户前端参与"]
    E -->|requires_payment_method| G["客户提供方式，获批更新映射"]
    E -->|其他| H["读真实状态，不假设完成"]
    D --> I["当前零应付政策与未来真实收款分开"]
    F --> I
    G --> I
    H --> I
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业开通控制面"]
        A["智能体开通方案"] --> P["服务政策及未来付款协议批准"]
        P --> U["客户许可及支持的支付前端"]
    end
    subgraph DP["Setup与计费数据面"]
        U --> S["SetupIntent生命周期"]
        B["订阅及零应付发票"] --> M["准确订阅/setup/default方式映射"]
        S --> M
        M --> C["按政策当前服务权益"]
        M --> I["后续真实发票及付款"]
        B --> E["订阅结束事件"]
        E --> R["获批按状态清理setup"]
        M --> R
        R --> L["原生结果及审计对账"]
        I --> L
    end
```

### 授权、设置与残留清理时序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant U as 授权客户
    participant S as 订阅适配器
    participant P as Provider前端及setup适配器
    participant O as 商业负责人
    A->>S: 读零应付原因、订阅及pending映射
    alt 需客户动作或新方式
        A-->>U: 说明支持的客户待办，不暴露凭据
        U->>P: 完成批准的provider设置
        P-->>S: 原生setup结果与真实映射
    else 无需或已完成setup
        S-->>A: 无pending，不推断charge
    end
    opt 订阅结束且有已映射待setup
        S-->>A: 真实deleted事件及当前setup
        A->>O: 准确清理范围及ownership
        O->>P: 支持状态下cancel或Session expiry授权
        P-->>S: 真实清理结果
    end
    Note over A,S: 后续发票收款仍是独立获授权生命周期
```

## ④ 比较矩阵：选择setup契约，不是paid标签

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 首票零应付 | 已批准coupon/balance/trial/usage | 真实发票、余额来源及订阅 | 零不总是trial，invoice balance非grant | 计费义务 | Billing及服务条款 |
| 订阅pending setup | 无首付款时准备后续收款 | 准确SetupIntent映射及状态 | Null可能正常，setup不charge | 订阅与支付设置 | 集成及设置恢复 |
| 客户前端处理 | 解决action/method要求 | 托管成熟provider流程及获批映射 | 智能体不冒充客户、不处理secret | 客户参与 | 支持及前端运营 |
| Future-use协议 | 合法on/off-session许可 | Usage、同意、频率与金额基准 | Usage非同意，后续仍可要求动作 | 商业许可与provider设置 | 治理及恢复 |
| 按状态取消setup | 合格放弃设置的清理 | 准确ownership及可取消状态 | 订阅结束不自动清理，非退款或删方式 | Setup生命周期 | 监控及例外 |
| Checkout-owned清理 | 放弃合格Session流程 | 支持的Session expiry，不直接cancel setup | 与standalone不同 | Checkout ownership | Session管理及复核 |

## ⑤ 成本收益：设置成功不是已收收入

[七卡就绪报告](../reports/2026-12-22-commerce-selection/zero-initial-setup/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测首扣成功、转化、恢复或setup延迟。

- `当前应付 = 已批准调整后的原生发票余额`。
- `已收现金 = 真实payment事件`，不把setup完成或零票状态算现金。
- `清理候选 = 已映射、真实订阅结束且动作受支持的pending setup`，仍受当前ownership/状态/权限限制。
- `C_total = 适用Billing支付条款 + 同意前端集成 + Setup监控 + 清理复核 + 后续收款恢复`。
- `B_net = 核实避免的工作及设置错误 - 增量成本 - 核实损失`；不虚构ROI。

**官方价目：**未验证数字化SetupIntent/Billing/支付费表。首票零不代表平台/运营零成本；合成金额、业务量及时长未指定，不归零。

## ⑥ 上线清单与官方来源

- [ ] 分类真实零应付原因。
- [ ] Invoice balance与billing grants分开。
- [ ] 不将setup完成报告为现金收款。
- [ ] Null pending不虚构成功或失败。
- [ ] 核default method及客户/订阅映射。
- [ ] 区分requires_action与requires_payment_method。
- [ ] 用支持的客户前端处理。
- [ ] 凭据及client secret不进入模型/公开日志。
- [ ] 核on/off-session同意及金额频率协议。
- [ ] Usage只是配置，不是无限授权。
- [ ] 规划合法后续客户验证及恢复。
- [ ] 订阅结束不假定setup自动取消。
- [ ] 找准确映射setup及当前可取消状态。
- [ ] Checkout Session expiry与直接cancel分开。
- [ ] 竞态后保留状态，不取消无关可复用方式。
- [ ] 服务、setup、发票及后续付款独立；均未执行。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [无初始付款订阅](https://docs.stripe.com/billing/subscriptions/deferred-payment)：零票原因、自动setup、null、action/method及订阅后残留。
- **S2** [Setup Intents API指南](https://docs.stripe.com/payments/setup-intents)：不charge、future-use同意、usage及后续仍可能验证。
- **S3** [Cancel SetupIntent API](https://docs.stripe.com/api/setup_intents/cancel)：支持状态、放弃设置与Checkout ownership例外；示例版本不是首发声明。

AI辅助原创架构综合。商业、支付及服务负责人批准真实开通、清理及收款；本研究未执行。
