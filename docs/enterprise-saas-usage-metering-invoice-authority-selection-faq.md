# 企业 SaaS 用量计费 Agent：合同、重复上报与发票权威选型 FAQ

**语言**：中文 | [English](enterprise-saas-usage-metering-invoice-authority-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 21  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/usage-billing/index.html)  
**口径**：官方商业能力 + `synthetic` 合同/用量；实际 meter、invoice、cash 与 TCO `not_measured`。

## ① 📌 核心选型结论速览

**用量被接收，不等于已计入正确发票，更不等于已收款。** 商业 Agent 可解释合同和预测账单，计费必须来自确定性用量/合同账，不能让模型生成可收费数量。

- **Stripe Metronome**：当前官方推荐新用量计费集成优先评估；支持企业 commits、prepaid drawdown 和实时用量，但与 Connect 等有兼容缺口。[S1]
- **既有 Billing Meters**：现有集成仍受支持，异步聚合/发票时点需要核验；35天接受窗口不保证已finalized invoice更新。[S2]
- **Microsoft Marketplace**：按 SaaS subscription/resource、dimension 与日历小时封账；plan 历史有效窗口与事件提交窗口不同。[S3]
- **AWS Marketplace SaaS**：Concurrent Agreements 按 license 区分；旧 product 与新 license 双轨上报同一用量可能重复收费。[S4][S5]

**当前能力追踪**：Stripe当前比较文档把 Metronome 列为新集成入口；AWS当前文档要求新SaaS集成使用 CustomerAWSAccountId/LicenseArn，并区分24小时提交、月末6小时和退订1小时窗口。[S1][S4][S5] 不沿用旧“所有用量6小时”说法。

## ② 🎯 业务方与架构师 Q&A

### Q1：更换计费平台能直接保证不乱扣款吗？

不能。先定义客户/合同/计划/周期、计量单位、included allowance、聚合方式与价格版本。微软要求只上报 base fee 之外的用量；AWS subscriptions 与 contracts 的 entitlement 规则不同。[S3][S5]

Metronome 的实时用量可视性不自动等于应用消费硬上限。旧 basic credits 在 invoice time 才调和，周期中可能超出余额；迁移还需核验 Checkout、Connect、Adaptive Pricing 等兼容性，不能因“推荐”无条件搬迁。[S1]

### Q2：第一次100单位，晚到修正120，再发一条就好？

不一定。Microsoft 同 resource/dimension/hour 第二条是 duplicate；AWS 同 license/customer/hour/dimension 重试不会聚合，改数量仍保留原量。[S3][S5] 合成最终120不能被误相加为220，也不能把重复响应当成功覆盖。

保留业务原始记录、已封小时、provider receipt 与差异。重试同一事实用稳定ID；更正按平台支持方式、合同和财务流程处理，不伪造下一小时 timestamp 来绕过窗口。只有已知真实零用量才考虑零记录；AWS 已报零也不能再改。[S5]

### Q3：API 200/Accepted 后，还要核对什么？

Microsoft batch 要检查每个事件；Accepted 是后续处理/计费入口。[S3] AWS HTTP200里可有invalid Results或UnprocessedRecords，二者处理不同；批次状态不能替代逐记录验收。[S4]

Stripe 在35天窗口内接受迟到事件，仍可能仅更新summary、不更新已经finalized invoice或下一张invoice；threshold invoices也有单独cutoff。[S2] API v2页的同步validation不等于同步聚合/付款，本次读取版本为preview。[S6]

AWS普通SaaS的时间窗口和特定 **Agentic Commerce listing** 不同：后者由AWS按verified payments计量，不接受 seller 的 `agentic_commerce_default` 用量；不能把这条规则扩展到所有“使用AI Agent的SaaS”。[S5]

## ③ 🧭 可视化图解

先按产品/合同与渠道选择路径。

```mermaid
flowchart TD
    A["SaaS客户用量计费"] --> B{"销售与计费渠道"}
    B -->|新Stripe用量方案| C["评估Metronome与兼容性"]
    B -->|现有Billing Meters| D["保留/按需要迁移"]
    B -->|Microsoft Marketplace| E["订阅/plan/dimension/hour"]
    B -->|AWS SaaS| F["license/客户/小时/维度"]
    C --> G["确定性合同/用量/发票/现金账"]
    D --> G
    E --> G
    F --> G
```

用量账与计费平台、收款账分开。

```mermaid
flowchart LR
    U["真实业务用量"] --> L["去重原始用量账"]
    C["受权客户合同/allowance/价格"] --> R["确定性计量与周期封账"]
    L --> R
    R --> O["持久Outbox与单一provider路线"]
    O --> P["Meter接收/逐记录结果"]
    P --> I["实际summary/invoice对账"]
    I --> F["实际支付/现金账"]
    I --> A["Agent解释与差异提案"]
```

重复与迟到不伪称入账成功。

```mermaid
sequenceDiagram
    participant Usage
    participant Ledger
    participant Provider
    participant Finance
    Usage->>Ledger: 原事件/合同/周期与真实数量
    Ledger->>Ledger: 去重、allowance、聚合与封账
    Ledger->>Provider: 稳定标识的有界上报
    Provider-->>Ledger: Accepted/Duplicate/invalid/unprocessed
    Ledger->>Provider: 回读已记录量与实际invoice
    alt 差异或迟到未入invoice
        Ledger->>Finance: 证据与支持的更正方案
    else 数量/合同一致
        Ledger-->>Usage: 上报/账单状态，不声明已收现金
    end
```

## ④ 📊 平台矩阵

| 路径 | 适用场景 | 接入成本 | 计费与运营边界 | TCO/费用 |
|---|---|---|---|---|
| Metronome + Stripe | 新复杂SaaS计费、commits/credits | 合同、SDK/API、产品兼容与迁移 | 实时usage非授权/硬cap；Connect等缺口 | 当前产品/合同、支付、税、hosting与运营，未测 |
| 既有 Billing Meters | 当前稳定basic集成 | meter/events/errors、invoice时点 | 异步summary；接受不保证finalized账单更新 | Billing/支付与运行报价，未测 |
| Microsoft Marketplace | 企业SaaS商店采购 | Fulfillment/active plan、小时计量 | 24h usage与plan-history窗口分别核验；只overage | 市场条款、运行、退款与财务，未测 |
| AWS SaaS Concurrent Agreements | 同客户多有效合同 | ResolveCustomer/license/entitlement、记录结果 | license维度；旧/新上报互斥；窗口不同 | offer/marketplace/运行与运营，未测 |
| 特定AWS Agentic Commerce listing | 正式该产品类型 | 单独产品/支付契约 | AWS verified-payment计量，不发seller专用dimension | 按该产品条款，未测；非普通SaaS规则 |
| 自建内部用量服务 | 多渠道统一真实用量 | 原账、封账、Outbox、对账 | 不凭自建账宣称所有provider可重写 | 应用/存储/人工/错账损失，未测 |

这是商业生命周期选择，不以不同meter/API limit做吞吐排名。不报价未核验的全球统一手续费。

## ⑤ 🧪 合成账单与验收

**合成**：最终真实overage120单位，首次已封100单位，晚到修正差额20；两条数据不应相加为220。假设客户合同价 `$1/unit`（`synthetic_contract`，不是vendor定价），应计价值120、待处理差异20；实际invoice/cash仍未知。

```text
若合同按超额计费且数据已知：overage = max(0, 真实聚合量 - 已包含额度)
缺数据不补零；本例120已经是overage，不能再减一次included额度
计费记录 = 正确客户/合同/plan/维度/周期 + provider已记录结果
invoice/cash各自回读；API Accepted不能替代
TCO = 平台/支付/税 + 运行/治理/财务 + 更正/退款损失
```

[七卡](../reports/2026-12-20-commerce-selection/usage-billing/index.html)不含实测计费成功率或时延。AWS当前Batch参考的月末06:00UTC对应BJT14:00，不能当普通事件期限或当前夜班发布门禁。[S4]

## ⑥ 🛠️ 上线 Checklist

- [ ] 使用真实业务用量，不让LLM生成收费数量。
- [ ] 客户、合同/license、plan与allowance来源受权。
- [ ] 聚合/单位/价格/周期版本清晰。
- [ ] 原事件和封账量有持久去重与receipt。
- [ ] 新/旧渠道迁移不同时上报同一用量。
- [ ] Microsoft事件与plan-history窗口分别验收。
- [ ] AWS24h、月末6h与退订1h按产品/协议区分。
- [ ] Batch每条结果、invalid和unprocessed明确处理。
- [ ] 迟到事件不靠改timestamp冒充当前用量。
- [ ] Summary、finalized invoice与现金不混淆。
- [ ] 实时credit visibility不宣称消费硬cap。
- [ ] 真实零、缺数据与未测量保持独立状态。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Metronome comparison](https://docs.stripe.com/billing/subscriptions/usage-based/compare-metronome?locale=en-GB)。
- [S2 Recording API](https://docs.stripe.com/billing/subscriptions/usage-based/recording-usage-api?locale=en-GB)。
- [S3 Microsoft metered APIs](https://learn.microsoft.com/partner-center/marketplace-offers/marketplace-metering-service-apis)。
- [S4 BatchMeterUsage](https://docs.aws.amazon.com/marketplace/latest/APIReference/API_marketplace-metering_BatchMeterUsage.md)。
- [S5 AWS SaaS metering](https://docs.aws.amazon.com/marketplace/latest/userguide/metering-for-usage.html)。
- [S6 Meter Events v2](https://docs.stripe.com/api/v2/meter-events?api-version=2026-12-16.preview)。

**证据置信度中等**：多个官方来源，无账户/实际账单验收。AI辅助架构研究；实际合同、条款和[Azure运行成本](https://azure.microsoft.com/pricing/calculator/)另核验。
