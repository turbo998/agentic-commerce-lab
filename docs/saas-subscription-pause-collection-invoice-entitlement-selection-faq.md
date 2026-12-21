# SaaS暂停/恢复Agent：停回收、真正paused、旧发票与重新开权限怎么选？

**语言**：中文 | [English](saas-subscription-pause-collection-invoice-entitlement-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 30  
[交互H5](../reports/2026-12-21-commerce-selection/subscription-pauses/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/subscription-pauses/index.html)

## ① 📌 核心选型结论速览

**“暂停”不是通用boolean。** 先选暂停收款还是暂停订阅，再分别核原发票/未出账使用量、实际生效时点、恢复账单与应用权益；不能用HTTP成功或一个paused字样宣布零扣款/已恢复Pro。

| 路径 | 已证实语义 | 适用选择 |
|---|---|---|
| Stripe pause_collection | status仍active，继续生成invoice，按behavior处理 | 继续服务的回收宽限，不等于真正停订阅 |
| Stripe当前Pause subscription | flexible billing mode、真实paused与停止新invoice；原invoice仍推进 | 暂停订阅/服务，核账户/API资格与权益事件 |
| Paddle pause | 期末scheduled change与立即pause不同；resume可立即新周期扣款 | 明确effective_from/on_resume与实际状态 |
| Chargebee pause | site defaults/override锁、旧账/dunning/unbilled独立 | 用已批准site策略与实际变更范围，不由模型改默认 |

没有真实订阅/发票/暂停恢复/资金或权益操作；留存、收入、p95、费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Stripe不是只有pause_collection吗？把它打开是否立即不再开票和扣任何旧账？

不能沿用该泛化。当前官方页面**同时提供**真正Pause subscription和pause payment collection：前者要求flexible billing mode、立即生效为paused并停新invoice，后者仍active且继续生成invoice。[S1][S2]

pause_collection可选择keep_as_draft/mark_uncollectible/void；不是同一种会计效果。暂停前已生成的invoice还可能重试；mark_uncollectible路径仍应用customer balance，足额时invoice可为paid。[S2]

真正pause也不自动消除旧invoice，它们继续推进。[S1] 不要把“没有新周期invoice”当所有应收/余额/资金停止，更不能无批准void旧账来制造“零扣款”。

### Q2：客户请求期末暂停，Paddle返回成功但status还是active，是不是失败？Chargebee是否自动退未用天数？

Paddle期末pause是scheduled_change，在effective时点前维持原status；立即pause才立即paused。暂停不在当前Paddle customer portal自助功能内，需自己的app/API/dashboard路径。[S3]

Chargebee可配置立即/期末/指定时点、resume时间、unbilled处理与dunning；默认不自动给未用期间prorated credit。某些scheduled changes会被暂停移除/覆盖，cancellation另有规则；不能把它当保留全部其他计划的普通patch。[S4]

合并invoice还可能含其他active订阅，因此即使选择stop dunning，相关合并invoice也可能继续催收。原文档的暂停状态、旧账处理与商业承诺必须分别审，不因暂停一项就改整账户。

### Q3：resume返回200，Agent能否立即开通全部权益，且告诉客户不会补收？

不能。Stripe当前文档明确resume可返回200而仍paused、等待resumption invoice，须看实际status/pending_update；payment_behavior不同，失败后可能past_due或保持paused。恢复要求适用collection method，不能靠擅自标坏账/void来“修好”状态。[S1]

Paddle默认resume新billing period可立即产生transaction并尝试收款；继续原period有前提，不能把两种恢复混用。[S3] Chargebee的in-term/out-of-term、新旧invoice和unbilled也分开；支付未成功时可保持paused。[S4]

先按原合同/已批金额/付款授权预览并确认实际效果，再根据真实订阅/权益事件配置服务。有效既有授权不需无意义反复弹窗，但新费用或越界不能由模型代批。

## ③ 🧭 直观可视化图解

先确认客户要停哪一层，再选择provider的真实机制。

```mermaid
flowchart TD
    A["SaaS暂停请求"] --> B{"目标"}
    B --> C["继续服务，仅宽限回收"]
    C --> SC["Stripe pause_collection及invoice behavior"]
    B --> P["暂停订阅/适用服务"]
    P --> ST["Stripe flexible真实pause"]
    P --> PD["Paddle立即/期末pause"]
    P --> CB["Chargebee site policy/时点"]
    SC --> V["旧invoice/使用量/未出账/取消计划分别核"]
    ST --> V
    PD --> V
    CB --> V
    V --> R["原批准→实际状态/事件→应用权益"]
```

应用权益不是一条支付API的HTTP结果。

```mermaid
flowchart LR
    Intent["客户目标/已批范围"] --> Plan["机制/时点/账单效果提案"]
    Billing["原订阅/原invoice/余额/未出账"] --> Plan
    Plan --> Preview["支持的账单预览与影响审阅"]
    Preview --> Native["原provider pause/resume"]
    Native --> Status["真实status/schedule/pending与原invoice"]
    Status --> Access["按合同/权益事件更新应用访问"]
    Status --> Funds["实际付款/余额/对账"]
    Status --> Recovery["未知/失败显式恢复，不伪造坏账"]
```

恢复调用成功时仍核对是否已实际恢复。

```mermaid
sequenceDiagram
    participant Customer
    participant Agent
    participant Billing
    participant Access
    Customer->>Agent: 原订阅恢复请求
    Agent->>Billing: 读机制/原账/范围与支持的预览
    Agent->>Billing: 在实际获批范围内resume
    Billing-->>Agent: HTTP结果及真实status/pending/invoice
    alt 仍paused或付款待处理/失败
        Agent-->>Customer: 明确下一步与已知费用状态
    else 原系统实际恢复
        Billing-->>Access: 经验证的当前订阅/权益事件
        Access->>Access: 按合同恢复适用权限
    end
```

## ④ 📊 多平台横向选型矩阵

| 机制 | 业务/生态 | 接入成本 | 关键风险边界 | TCO |
|---|---|---|---|---|
| Stripe collection pause | 继续服务/宽限 | behavior、旧invoice/余额、自定义finalization协调 | active不变/继续invoice；旧账重试独立 | Billing/集成/财务/宽限成本，未测 |
| Stripe真实pause | flexible billing订阅 | 资格/版本、未用时间/usage、预览/事件/权益 | 停新invoice非撤旧账；resume200可仍paused | Billing/事件/权益/对账，未测 |
| Paddle | 原Paddle订阅 | 时点、resume周期/支付、app/API自助界面 | 期末仍原status；默认新period可能立即扣；portal不含pause | 平台/应用/支付/客服，未测 |
| Chargebee | 原Billing LogIQ/site规则 | defaults/override locks、旧账/unbilled/dunning | 不自动退未用期；合并账单/其他scheduled变更独立 | 许可/配置/财务/集成与恢复，未测 |

本轮页面提供Stripe真实pause机制，但不据此声明所有旧classic订阅/账户/API版本都可原样使用，更不自动升级计费模式。`invoice preview`是账单预览，不是本研究确认的Private Preview准入标签。

## ⑤ 🧪 留存/账单测量、成本与7-Card

```text
计划：collection-only仍active/旧invoice重试/余额已支付
      /期末scheduled尚未生效/其他计划覆盖/合并invoice仍dunning
      /resume200仍paused/新period立即扣/未出账用量/乱序或重复事件
绑定 = provider + customer/subscription + 机制 + 实际时点/版本
     + 旧新invoice/使用量 + 原批准范围 + 实际权益/付款
TCO = 平台/应用 + 事件/状态 + 财务/宽限/未出账处理 + 客服与异常恢复
真实留存/净收入/误扣款/p95/费用：not_measured
```

Stripe真实pause的invoice预览在不产生invoice的适用情形可返回404，例如pending invoice items模式或无可开票调整。[S1] 不能把所有404吞成成功或零费用；必须分清文档规定的无invoice与权限/参数/资格错误。

collection pause恢复也不自动代表所有draft补收，不能无批准批量启用旧draft的auto_advance；若要补收需正确商业授权。[S2] [H5三场景](../reports/2026-12-21-commerce-selection/subscription-pauses/workbench.html)/[七卡](../reports/2026-12-21-commerce-selection/subscription-pauses/index.html)为准备度，非实测。

**当前能力跟踪**：已实读Stripe当前真实pause与collection-only并存、Paddle pause/resume及Chargebee当前site策略。本篇不沿用“暂停=不生成任何账单/旧债清零/恢复免费”的旧概括，不伪称当前页面是12/21首次发布。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 客户要停服务、停新账单、停回收或取消分开。
- [ ] Stripe collection-only与真实paused分开。
- [ ] 真实pause的billing mode/账户/版本与限制核验。
- [ ] 旧invoice、余额、未出账使用量逐项核对。
- [ ] Behavior/credit/write-off/void须正确会计与商业批准。
- [ ] 期末/立即/指定时点与实际状态分别确认。
- [ ] 不覆盖其他已批准scheduled changes而不披露。
- [ ] Chargebee defaults/锁定与合并invoice dunning实核。
- [ ] 自助portal支持按provider当前能力，不统一假设。
- [ ] Resume账单、付款行为/周期与原授权一致。
- [ ] HTTP200不替代status/pending/invoice/权益事实。
- [ ] 预览不存在不吞掉权限/参数/资格错误、不强制记零。
- [ ] 旧draft补收有独立授权，不批量追收“修状态”。
- [ ] 重复/乱序/未知结果回原系统核验，不重复收费。
- [ ] 真实订阅/账簿/资金/访问变更测试另行批准。

**官方来源，访问于2026-12-22 BJT**

- [S1 Stripe真实subscription pause](https://docs.stripe.com/billing/subscriptions/pause)
- [S2 Stripe collection-only pause](https://docs.stripe.com/billing/subscriptions/pause-payment)
- [S3 Paddle pause/resume](https://developer.paddle.com/build/subscriptions/pause-subscriptions)
- [S4 Chargebee pause/resume](https://www.chargebee.com/docs/billing/2.0/subscriptions/pause-subscription)

AI辅助架构研究，无真实客户/财务/权益操作；不是合同/法规保证，不绘制替代服务图标。
