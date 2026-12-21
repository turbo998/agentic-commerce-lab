# 企业采购Agent预算虚拟卡：Stripe Issuing、Lithic、Marqeta与SPT怎么组合？

**语言**：中文 | [English](enterprise-agent-virtual-card-spend-controls-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 20  
[交互H5](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/index.html)

## ① 📌 核心选型结论速览

**虚拟卡与Shared Payment Token不是互斥方案。** 发卡程序控制资金/卡/授权政策，SPT约束特定卖家的凭据使用；交易协议、网络token和企业采购批准又是其他层。

| 需求 | 优先路径 | 关键门禁 |
|---|---|---|
| 在Stripe Issuing程序中管企业卡 | 卡/持卡人spend controls + 适用实时授权 | 程序/地区/余额、真实控制范围与fallback |
| 自控发卡授权与额度规则 | Lithic Authorization Rules/ASA | 新旧规则语义、scope/时间窗、程序准入与余额系统 |
| 结合卡程序与JIT资金流程 | Marqeta适用Gateway/Managed JIT模型 | 不混两类JIT；程序默认/控制与timeout账务恢复 |
| 支持Stripe程序化付款的卖家 | Issuing→PaymentMethod→SPT（满足准入） | 该转换路径private preview，卖家需支持；卡控与SPT限制同时适用 |

没有真实发卡、卡数据、token签发、授权或付款；正确性/时延/成本/采购收益 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：SPT已经限制卖家和金额，是否不再需要企业虚拟卡/发卡授权？

不是。Stripe官方组合流程中，Issuing card是资金源，buyer-owned PaymentMethod留在买方账户，卖家使用seller-scoped SPT；卖家扣款仍经过原Issuing实时授权，再到capture/settlement。[S1]

卡控制持续的spend/类别/生命周期政策，SPT控制该卖家的currency/max amount/expiry，两层都须满足。SPT并非天然只能用一次：该文档说到过期、撤销或**累计captured达到max**才不可继续使用。[S1] 不把“每交易发一个”推断成一次使用保证。

该组合需Issuing、双方Stripe profile、支持相应Stripe程序化流程的卖家，并需PaymentMethod-from-Issuing-card private preview与该指南版本条件。[S1] 普通网站有信用卡输入框，不代表能接SPT；也不应把PAN/CVC交给模型作为通用集成捷径。

### Q2：把LLM放实时卡授权webhook里，等它看完采购合同再批准，可行吗？

不适合把未界定时延的推理/人工审批放关键同步路径。Stripe要求两秒内响应，否则按timeout/适用Autopilot设置处理；原spend controls还可能在webhook之前拒绝，资金不足也可能不进入自定义请求。[S2][S3]

Lithic ASA文档建议三秒内响应，无响应六秒则拒绝；Marqeta该Gateway JIT路径标准超时为三秒，并需按实际Commando/fallback模式核验。[S4][S5] **这些是文档响应窗口，不是三家p95性能排名或保证。**

采购Agent应事先准备订单/预算批准，确定性服务在同步路径读取可信政策/状态；之后用原网络/授权/clearing事件对账。Stripe的 `approved=true` 可能伴随webhook_error/timeout并由fallback批准，不证明本系统成功执行过自定义规则。[S2] 必须记录决策来源。

### Q3：设了MCC/月限额，就等于精确SKU预算与最终账余额吗？

不能。MCC是商户类别，不是采购SKU、合同供应商或每行订单批准；需要由企业系统把本次交易与正确供应商/订单/范围关联。Stripe merchant-ID controls当前还标private preview，不能假定所有程序已有该能力。[S3]

Stripe明确spend聚合best effort可有延迟、后续tips/fees可能导致超限；Lithic velocity也明确最终一致，不适合余额/对账级准确性。[S3][S6] 授权额度、在途hold、最终clearing、退款及企业预算分别核对，不承诺单个velocity规则绝对零超额。

迁移也不能照抄默认：Lithic新Velocity Limit值0会阻断对应授权，而legacy Spend Limits的0语义不同；新程序应采用新规则，旧默认也不能假设仍有。[S6][S7] 周期边界、card/account scope、币种和退款计数按具体产品核验。

## ③ 🧭 直观可视化图解

先分资金源/发卡控制、凭据scope和卖家交易接口。

```mermaid
flowchart TD
    A["企业Agent采购付款"] --> B["批准订单/供应商/预算与角色"]
    B --> C{"现有发卡程序"}
    C --> S["Stripe Issuing"]
    C --> L["Lithic规则/ASA"]
    C --> M["Marqeta适用JIT/controls"]
    S --> D{"卖家支持且有SPT转换准入?"}
    D -->|是| T["Issuing→PaymentMethod→受限SPT"]
    D -->|否| H["已批准安全支付路径/人工步骤"]
    T --> P["卡政策与SPT范围同时满足"]
    L --> P
    M --> P
    P --> R["原授权/capture/clearing/退款对账"]
```

不要让LLM成为发卡程序的同步决策SLA。

```mermaid
flowchart LR
    Agent["Agent准备采购候选/证据"] --> Approval["企业批准/确定性政策"]
    Approval --> Ledger["可信预算/在途与卡生命周期"]
    Ledger --> Auth["同步授权决策服务"]
    Issuer["发卡平台原请求/原生规则"] --> Auth
    Auth --> Issuer
    Issuer --> Events["原授权/决策来源/clearing/退款事件"]
    Events --> Reconcile["资金与采购/AP对账"]
    Reconcile --> Ledger
```

timeout后本地“批准了”不等于网络也批准。

```mermaid
sequenceDiagram
    participant Buyer as 企业批准方
    participant Agent
    participant Gate as 确定性授权
    participant Issuer as 发卡平台
    participant Seller as 卖家
    Buyer->>Gate: 批准供应商/订单/预算范围
    Agent->>Seller: 支持路径内的购买请求
    Seller->>Issuer: 支付/卡授权
    Issuer->>Gate: 适用同步授权请求
    Gate-->>Issuer: 在窗口内按可信规则决策
    Issuer-->>Gate: 原结果/fallback来源/状态
    Gate->>Gate: 对账并释放/保留正确在途金额
    Issuer-->>Gate: 后续capture/clearing/退款
    Gate-->>Agent: 真实采购与资金回执
```

## ④ 📊 多平台/支付层横向选型决策矩阵

| 路径 | 应用/生态 | 接入成本 | 控制与运行边界 | TCO |
|---|---|---|---|---|
| Stripe Issuing | 已有Stripe发卡程序 | card/cardholder、余额/原生controls、实时授权与事件 | 类别非SKU；MID preview；聚合/clearing与fallback | 发卡/处理/跨境、资金、控制/对账、支持合同 |
| Lithic | 需自控授权/规则与程序 | Authorization Rules/ASA、card/account、余额/事件 | velocity非精确余额；新旧0语义/时间窗；ASA前置检查 | 程序/平台/银行安排、实时服务、余额与争议 |
| Marqeta | 卡程序/JIT模式 | 程序默认allow/block、authcontrols、Gateway或Managed JIT | Gateway超时与fallback；本地账必须恢复，不能套到Managed JIT | 程序/资金/处理、JIT运行与恢复 |
| Stripe Issuing + SPT | 支持卖家的程序化企业采购 | 私有预览转换/买方PM/卖家profile/范围化凭据 | 并非卡替代；卖家兼容/地区/准入；累计cap非天然单次 | 同时评估发卡/交易与集成条款 |
| 网络token/商业协议层 | 底层网络及卖家生态 | 通过适用提供方/网络/协议接入 | Visa/Mastercard程序、SPT、UCP不是同层互斥选项 | 实际网络/PSP/平台商业条款 |

Stripe SPT卡支付文档说提供方可能代表你使用Mastercard Agent Pay/Visa Intelligent Commerce等网络token程序。[S8] 不能仅凭几个产品名就画成四选一，亦不据此声称所有国家/商家/资金源都支持。

## ⑤ 🧪 验证计划、成本与7-Card

```text
计划：程序/卖家不支持SPT、preview未开、正确供应商映射
      /MCC不替代SKU批准/新旧规则迁移/timeout与fallback
      /重复事件/授权与最终金额差异/退款/币种与周期边界
TCO = 程序/发卡/银行与资金 + 交易/跨境/争议
    + 确定性低延迟授权 + 预算/在途/clearing/采购对账 + 人工恢复
真实授权p95、fallback率、超额/误拒率、费用与节省：not_measured
```

不把公开响应窗口画成实测时延柱，也不把银行卡程序价格/适用地区从第三方博客抄成官方统一报价。

[H5三场景](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/workbench.html)覆盖SPT转换未准入、approved但webhook超时、新Velocity值0；[七卡](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/index.html)为准备度，非支付或安全benchmark。

**当日能力跟踪**：现读Issuing→SPT组合的private preview、Stripe MID controls preview与Lithic新规则/旧默认变更。[S1][S3][S6][S7] 这些不是本班当日新发布或可直接生产开通的保证；重点是正确分层与准入。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 确认企业/地区/发卡程序/资金安排与适用业务准入。
- [ ] 订单/供应商/SKU预算批准不由MCC或模型自行替代。
- [ ] 卡controls、账户预算、SPT scope、卖家协议各自有权威。
- [ ] SPT从Issuing转换与卖家兼容/preview/版本条件满足。
- [ ] 不将SPT自动当单次，也不把原卡/长期凭据交给模型。
- [ ] 同步授权走确定性已批准政策，不等待无界LLM/人工。
- [ ] 原生前置拒绝、缺资金、timeout与fallback来源可观测。
- [ ] 供应商响应窗口不冒充p95或端到端成功SLA。
- [ ] 新旧规则0/null、card/account、周期/币种分别验证。
- [ ] 预算/hold/velocity/clearing/refund分别对账。
- [ ] Marqeta Gateway/Managed模式与程序默认不混淆。
- [ ] 决策晚到、重复/乱序和本地预留恢复有幂等业务键。
- [ ] required customer action按适用受信流程交回，不能绕过。
- [ ] 真实发卡/凭据/授权/资金与生产测试另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Issuing卡到SPT组合](https://docs.stripe.com/issuing/agents/programmatic-checkout.md?locale=en-US)
- [S2 Stripe实时授权/fallback](https://docs.stripe.com/issuing/controls/real-time-authorizations.md?locale=en-US)
- [S3 Stripe spending controls](https://docs.stripe.com/issuing/controls/spending-controls.md?locale=en-US)
- [S4 Lithic ASA](https://docs.lithic.com/docs/auth-stream-access-asa)
- [S5 Marqeta Gateway JIT timeout](https://www.marqeta.com/docs/developer-guides/managing-timeouts)；[程序控制](https://www.marqeta.com/docs/core-api/authorization-controls)
- [S6 Lithic Velocity Rules](https://docs.lithic.com/v1.0/docs/velocity-limit-rules)
- [S7 Lithic legacy Spend Limits](https://docs.lithic.com/docs/spend-limits)
- [S8 SPT agents/网络程序](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent&locale=en-US)

H5官方Microsoft图标仅标识参考企业采购ERP Supply Chain Management，不是发卡或网络产品。AI辅助方案研究，无真实卡或交易。
