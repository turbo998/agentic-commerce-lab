# 企业供应商付款 Agent：收款人校验、账户变更与批准选型 FAQ

**语言**：中文 | [English](enterprise-supplier-beneficiary-onboarding-payment-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 26  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/beneficiary/index.html)  
**口径**：官方能力 + `synthetic` 状态；实际bank/verification/付款、失败率/TCO `not_measured`。

## ① 📌 核心选型结论速览

**收款人资源创建、银行有效、名称匹配、企业批准和实际到账是五个状态。** Agent可以收集/解释差异，不自动把技术确认按钮变成客户风险接受。

- **Airwallex**：VERIFIED仅表示account有效，可能name部分/不匹配；查看details与支持的LOCAL地区。[S1]
- **Wise Platform**：先validation再verification，按币种检查不同内容；requiresCustomerAcceptance=true必须先让客户明确接受。[S2]
- **Dynamics Finance**：新vendor bank和受保护变更按配置workflow批准；data entity import行为与web client不同。[S3]
- **Stripe Connect**：connected account余额payout与任意供应商汇款不是同一产品；capability、外部账户和实际payout分开。[S4]

**当前能力追踪**：Wise当前2026Q4确认流程可绑定quoteId，名字返回受隐私/币种规则影响；Airwallex当前表把Australia标Upcoming，不能据“实时校验”宣传扩展为全世界。[S1][S2]

## ② 🎯 业务方与架构师 Q&A

### Q1：HTTP成功/VERIFIED，就能往这个账户付钱吗？

不充分。Airwallex明确VERIFIED不保证name匹配；PARTIAL_MATCH、NOT_MATCHED或entity type错误需确认。[S1] Wise创建资源也可能带非SUCCESS outcome，先看是否requiresCustomerAcceptance；格式validation不是银行身份验证。[S2]

API不要求额外确认的结果可以按企业既定风险规则使用，不强制所有结果人工；但需要明确接受的结果不能由模型自填acceptedOutcomes=true。真实收款人、采购批准、金额/币种和账户版本另核验。

### Q2：供应商发来新账户，原有Approved可直接沿用？

不能把旧批准转给新账户。Dynamics现有账户受保护字段在批准后才更新，Review status可以是Approved,pending changes；此时approved旧值与pending新值不同。[S3]

企业政策允许时可继续用旧已批准账户，不凭pending proposal造成不必要停付；但不得未经批准使用新值。付款记录绑定本次明确选择的账户版本，变更后重新核验scope、采购/付款授权和银行信息，不从PDF正文自动覆盖主数据。

### Q3：开了vendor bank workflow，是否所有导入都受保护？Connect能代替吗？

不是。Dynamics create/update与protected fields分别配置；data entity update可Allow without approval、Reject protected changes或Create change proposals。最后一种不自动开始workflow，需要提交。[S3]

Stripe Connect的payout管理权限依dashboard配置；跨区域connected accounts还需对应cross-border/Global Payouts产品。payout.pending未离开Stripe，in_transit已提交银行，paid/failed/canceled各有语义。[S4] 不用账户ready或银行资源ID当供应商付款授权，也不把pending当到账。

## ③ 🧭 可视化图解

按资金业务模型与地区选择。

```mermaid
flowchart TD
    A["企业/平台付款"] --> B{"资金模型"}
    B -->|供应商转账| C["Wise/Airwallex收款人与地区校验"]
    B -->|企业ERP批准| D["Dynamics vendor bank workflow"]
    B -->|Connect账户余额payout| E["Stripe账户配置/区域/权限"]
    C --> F["业务账户版本与付款批准"]
    D --> F
    E --> F
    F --> G["幂等执行与实际资金回读"]
```

名字、主数据与资金分层。

```mermaid
flowchart LR
    S["供应商资料/变更请求"] --> V["格式/账户/名称校验"]
    V --> C["所需客户风险接受"]
    C --> M["受权master与账户版本"]
    M --> P["采购/付款范围批准"]
    P --> T["有界转账或payout"]
    T --> R["pending/transit/paid/failed回读"]
    R --> E["ERP/资金对账与异常"]
```

明确风险接受不由LLM伪造。

```mermaid
sequenceDiagram
    participant Agent
    participant Verify
    participant Customer
    participant Finance
    participant Pay
    Agent->>Verify: 支持地区的收款资料/版本
    Verify-->>Agent: outcome、检查范围与接受要求
    alt requiresCustomerAcceptance
        Agent->>Customer: 明示差异与风险
        Customer-->>Agent: 真实选择，不默认接受
    end
    alt 所需接受未满足或资料无效
        Agent-->>Customer: 不执行付款，明确更正/拒绝
    else 接受条件满足且资料有效
        Agent->>Finance: 主数据/账户版本与购买批准
        Finance-->>Pay: 明确获准付款范围
        Pay->>Pay: 账户/金额/幂等再次核验
        Pay-->>Agent: 实际资金状态，不以created作paid
    end
```

## ④ 📊 平台矩阵

| 路径 | 场景/覆盖 | 接入成本 | 权限与成熟度边界 | TCO |
|---|---|---|---|---|
| Airwallex | 支持LOCAL地区供应商转账 | Validate/verify/details、recipient与转账 | VERIFIED非name guarantee；Australia在当前表Upcoming | 校验/FX/转账/人工/风险，未测 |
| Wise Platform | 支持币种recipient/transfer | Requirements、验证、confirmations/quote | 检查内容依币种；明确接受不是技术默认 | 费用/FX/运行与差异处理，未测 |
| Dynamics Finance | 企业供应商主数据 | Protected字段、create/update/import/workflow | Import与web不同；旧approved与pending值区分 | ERP/集成/审核/资金，未测 |
| Stripe Connect | connected平台账户余额结算 | account配置、payout权限与区域产品 | 非任意收款人转账；ready、payout与到账不同 | Connect/payout/跨币种/运营，未测 |
| 专业代码控制层 | 多ERP/支付机构 | 最大；账户版本/批准/事件账 | 不用框架或AI评分代替银行/客户/财务权威 | 模型/工具/治理/损失，未测 |

覆盖与检查类型按官方地区表核验，不把“account existence”升级为通用“name ownership验证”。没有统一全球价或真实失败率排行。

## ⑤ 🧪 状态与成本验收

**合成**：recipient已创建，outcome为PARTIAL_FAILURE，requiresCustomerAcceptance=true，acceptedOutcomes=false。不能自动执行transfer；客户明确接受或修正后按平台流程与企业批准处理。[S2]

```text
可付款 = 业务批准 + 指定账户版本 + 支持的校验/所需接受 + 当前金额/币种
技术ready ≠ 企业购买批准 ≠ actual paid
TCO = 校验/FX/转账 + ERP/运行/人工 + 有证据的失败/追回损失
未知结果不补SUCCESS；返回的名字为空也不自行猜
```

[七卡](../reports/2026-12-20-commerce-selection/beneficiary/index.html)无真实账户资料或支付。本文不生成收款账号、不做银行验证请求；全部运行与损失指标未测。

## ⑥ 🛠️ 上线 Checklist

- [ ] 区分validation、verification/name与企业批准。
- [ ] 读取检查类型、地区/币种和完整details。
- [ ] 明确风险接受由真实客户作出，不由LLM补true。
- [ ] 结果可用但无需接受的场景遵循既定风险政策。
- [ ] Invoice/邮件新bank不直接覆盖主数据。
- [ ] 旧批准和pending新账户版本分别处理。
- [ ] Web/import/create/update与protected fields核验。
- [ ] Change proposals需实际submit/approval。
- [ ] Connect业务模型/区域与payout权限单独核验。
- [ ] 幂等付款前重验账户、金额和原批准。
- [ ] Created/pending/transit/paid/failed不混淆。
- [ ] 不保存真实bank/身份资料至研究包或模型日志。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Airwallex verification](https://www.airwallex.com/docs/payouts/beneficiaries/verify-a-beneficiary-account)。
- [S2 Wise verification](https://docs.wise.com/guides/product/send-money/recipients/recipient-verification)，当前文档版本/币种范围另核。
- [S3 Vendor bank workflow](https://learn.microsoft.com/dynamics365/finance/accounts-payable/vendor-bank-account-workflow)。
- [S4 Connect payouts](https://docs.stripe.com/connect/manage-connected-account-payouts?locale=en-GB)。

AI辅助商业架构研究，非实际银行/KYB/付款验收；地区、费用、法律与企业政策由专业人员核验。
