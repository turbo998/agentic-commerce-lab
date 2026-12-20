# 商业消息 Agent：同意、服务窗口与渠道计费选型 FAQ

**语言**：中文 | [English](commercial-messaging-consent-window-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 14  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/messaging-consent/index.html)  
**口径**：官方资料与 `synthetic` 场景；实际发送、转化、费用与响应时延 `not_measured`。

## ① 📌 核心选型结论速览

**渠道允许发送、客户/企业同意和实际费用是三条独立门禁。** WhatsApp 的 24 小时窗口不等于营销许可，也不保证所有消息免费；CRM 的 Will send 不是法律或公司政策批准。

- **Dynamics Customer Insights – Journeys**：按 contact point、purpose/topic 和配置的 enforcement model 管理同意；产品默认设置不是法律建议。[S1]
- **Twilio + 第三方 AI**：核验 WhatsApp 窗口、模板、Meta 费用与 BSP/模型费用，不把旧文档免费描述当当前账单。[S2][S3]
- **Meta Business Agent**：当前官方定价将其列为单独消息类别，不与第三方 AI 的 Service 消息混用。[S3]
- **Salesforce Marketing Cloud Next**：标准 CRM Email Opt Out 与专用 consent layer 不是自动等价；核验同步和具体产品版本。[S4]

**能力与定价追踪**：当前 Meta 定价文档说明 **2026-10-01** 起的更新，并列出独立 Meta Business Agent token 计费。Twilio 当前概念页仍有旧 Utility 免费说明；本轮明确记录差异，以目标账户当前 Meta rate card/合同核验，不默认费用为零。

## ② 🎯 业务方与架构师 Q&A

### Q1：客户已经订阅 SaaS，就能发所有挽留营销消息吗？

不能。购买、服务沟通、营销和行为追踪分别按目的与渠道处理。Dynamics 同意记录基于具体邮件地址/电话号码等 contact point，不只是 Contact 对象。[S1]

purpose、topic 和组织 enforcement model 共同决定技术发送结果。Nonrestrictive 或 Disabled 的产品配置不证明公司已获所需权限；Agent 不能为提高转化自行更改同意策略。退款收据等交易通知也不应被盲目套用营销退订逻辑，具体范围由法务/运营审查。

### Q2：WhatsApp 24 小时窗口，究竟解决什么问题？

官方描述从最后一条客户 inbound 消息起计算窗口，窗口内可用非模板消息，窗口外需符合模板规则。[S2][S3] 模型回复、员工 outbound 或客户口头声称“刚发过消息”不能替代平台时间记录。

这不是成本保证。当前 Meta 文档区分 Marketing、Utility、Authentication、Service 和 Meta Business Agent，按实际类别/市场或 token 计费；混合促销内容不能任意标成 Utility 来降低费用。批准模板也不自动替代同意或发送预算。

### Q3：Meta 原生 Agent、第三方 AI 和 CRM 平台怎么比较成本？

当前 Meta Business Agent 的官方费率是 **$2/1M 输入+输出 tokens**，不收费 cache tokens，且针对该原生类别。[S3] 第三方 AI/人工回复属于不同 Service 路径，还需自己的模型、BSP/CRM 与渠道成本。不能把此费率贴到 Foundry 或所有 WhatsApp Bot。

Meta 当前文档把计费责任关联到实际 Messaging account，并可能按市场、类别、tier 或特定营销计价方式变化。[S3] 所以需要实际 delivered 消息与 account/category 标识；sending attempt、手机号码或用户语言都不是统一费用分母。

Salesforce 官方索引说明 Marketing Cloud Next 有独立 consent records，标准 Email Opt Out 不会自动同步。[S4] 跨 CRM/营销/渠道的同步和数据治理也进入接入 TCO。

## ③ 🧭 可视化图解

发送先经过目的、同意、窗口和预算核验。

```mermaid
flowchart TD
    A["商业 Agent 消息提案"] --> B["核验目的与 contact point 同意"]
    B --> C{"公司/渠道允许?"}
    C -->|否或未知| D["不发送，人工/补证"]
    C -->|是| E{"WhatsApp 服务窗口内?"}
    E -->|否| F["已批准且适用的模板"]
    E -->|是| G["适用非模板或模板路径"]
    F --> H["当前类别、账户与发送预算"]
    G --> H
    H --> I["执行与 delivered/费用回读"]
```

模型不拥有同意策略或渠道准入。

```mermaid
flowchart LR
    U["用户需求/事件"] --> A["Agent 拟稿与目的提案"]
    A --> P["CRM 同意与公司政策"]
    P --> W["渠道窗口/模板/账户能力"]
    W --> B["类别与费用预算"]
    B --> S["渠道/BSP 发送"]
    S --> D["Delivered 状态与费用账本"]
    D --> C["客户偏好/CRM 可审计记录"]
```

最后发送前重新核验，不使用旧会话许可。

```mermaid
sequenceDiagram
    participant Agent
    participant Consent as 同意/政策
    participant Channel as 渠道规则
    participant Sender
    participant Ledger
    Agent->>Consent: 目的、contact point 引用与消息版本
    Consent-->>Agent: 当前许可或拒绝/未知
    Agent->>Channel: 窗口、模板与类别核验
    Channel-->>Sender: 已批准发送范围
    Sender->>Consent: 发送前最终校验
    alt 同意失效或范围变化
        Sender-->>Agent: 阻断/人工处理
    else 条件满足
        Sender->>Channel: 有限发送操作
        Channel-->>Ledger: 实际 delivered 与 billing 标识
    end
```

## ④ 📊 平台与渠道选型矩阵

| 路径 | 适用场景 | 接入成本 | 权限与合规边界 | 生态覆盖 | 官方计费 / TCO |
|---|---|---|---|---|---|
| Customer Insights + Copilot Studio | 企业客户生命周期与员工协作 | 许可、contact point 与流程治理 | Purpose/topic、同意、enforcement；默认不是法律批准 | 受支持邮件/SMS/custom channel 与连接器 | 许可 + 发送 + 模型/人工，未测 |
| Twilio + 自有 Agent | 可控多语种客服/营销 | BSP、模板、模型、CRM 同步 | 窗口、模板、同意与当前 Meta 政策分开 | 实际 WABA/Messaging account 资格 | BSP + Meta + 模型 + 运营，未知不置零 |
| Meta Business Agent | 原生 Meta AI 服务 | 账户资格、渠道和业务集成 | 单独类别；不等于购买/退款授权 | 具体平台与账户支持 | 官方 $2/M input+output tokens；非所有 Bot 的费率 |
| Marketing Cloud Next | 既有 Salesforce 营销体系 | Consent layer 与 CRM/渠道同步 | 标准 Opt Out 不自动同步；具体产品与版本核验 | 已配置 Salesforce/渠道能力 | 许可、渠道、动作与运维，未测 |
| Foundry + 专业代码 | 自定义跨系统控制 | 最高；同意、状态、模板与账本 | 模型只拟稿；业务服务核验发送与费用权限 | 受支持 CRM/BSP/渠道 API | 模型 + 工具 + 渠道 + 人工，未测 |

不会用单一技术“Will send”或模板 approved 替代公司和适用法律审查。

## ⑤ 🧪 成本与 7-Card

**合成算例**：假设一条已 delivered 的 Meta Business Agent 消息计 **20,000 input+output tokens**，按官方 $2/M 计算该类别费用 **$0.04**。这不是实测 token 用量、实际账单或第三方 AI 的费用；cache、类别、账户与合同需按当前规则核验。

同一消息只计一个 Meta 类别；原生该类别涵盖其 AI 处理与交付，不再加同条 Service 费或重复计算同一原生 token 成本。BSP、额外模型或其他服务是否另计按实际合同核验。

```text
完整消息 TCO = 当前渠道类别费用 + BSP/CRM + 自有模型/编排
             + 同意/模板治理 + 人工与失败处理
实际 delivered、类别、市场、account 和账单分别记账
发送许可、营销转化与费用独立验收
无真实数据：not_measured，不能把 24h 窗口写成零成本
```

[七卡](../reports/2026-12-20-commerce-selection/messaging-consent/index.html)区分同意、窗口与费用，并封存合成算例。没有向任何客户发送消息或读取实际 CRM 联系人。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 购买、服务、营销与追踪目的分别确认。
- [ ] 同意来自受控 contact point/purpose/topic 记录。
- [ ] Will send 与公司/法律许可明确区分。
- [ ] Agent 不修改 enforcement、退订或发送预算策略。
- [ ] 窗口以平台最后 inbound 时间计算。
- [ ] 模板、类别与当前账户资格发送前复核。
- [ ] 不把旧免费政策或窗口开放当实际零费用。
- [ ] Meta 原生类别与第三方 AI/BSP 费用分开。
- [ ] CRM/营销 consent 同步有核验与审计。
- [ ] 客户偏好、失败、delivered 和账单进入完整 TCO。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Customer Insights consent](https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-email-text-consent)，更新 2026-10-13。
- [S2 Twilio WhatsApp concepts](https://www.twilio.com/docs/whatsapp/key-concepts)，更新 2026-12-01；其中部分费用描述与当前 Meta 文档不同。
- [S3 Meta current pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md/)，正文说明 2026-10-01 更新；未来 rate cards 不当作当前规则。
- [S4 Marketing Cloud Next consent sync](https://help.salesforce.com/s/articleView?id=005386642&language=en_US&type=1)，官方索引核验；直接页面仅 Loading。

AI 辅助研究；具体同意、政策、费用与法律适用需企业及渠道核验。
