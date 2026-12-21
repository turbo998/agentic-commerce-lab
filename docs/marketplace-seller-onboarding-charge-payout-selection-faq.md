# Marketplace卖家入驻Agent：注册完成、能收款和能提现，为什么要分别判断？

**语言**：中文 | [English](marketplace-seller-onboarding-charge-payout-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 11  
[交互H5](../reports/2026-12-21-commerce-selection/marketplace-sellers/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/marketplace-sellers/index.html)

## ① 📌 核心选型结论速览

**入驻Agent适合解释缺哪些材料、引导托管流程和追踪真实能力，不适合根据“注册成功页”批准收款/出款。** 平台入驻资格、支付方能力、卖家委托权限、实际余额及本次资金动作授权是不同控制。

| 路径 | 优先考虑 | 不应省略的判断 |
|---|---|---|
| Stripe Connect | 直收/平台代收分配等不同商业模型 | charge type、账户版本、具体capability、requirements与权限 |
| Adyen for Platforms | 账户/余额/分账与出款一体的企业平台 | 每项能力的requested/allowed/enabled及复核期限 |
| PayPal平台方案 | PayPal卖家网络和合作伙伴功能 | merchant integration状态、收款/邮箱/第三方权限及准入 |
| 托管/嵌入式入驻 | 降低敏感材料处理及维护负担 | 与本平台身份绑定；回跳后原系统回读 |
| 自建API入驻 | 确需自控全流程 | 材料/隐私/版本/补件与持续复核的运行成本 |

没有真实商户、KYC材料、账户创建或支付调用。入驻转化、审批耗时、资金成功率与实际TCO均 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：卖家回到return_url，为什么不能立刻标“已通过验证，可全球收付”？

Stripe hosted onboarding说明用户完成**或离开**流程都可能跳回return URL；单次Account Link也不是可公开分享的长期链接。[S1] 平台应绑定登录卖家与正确connected account，回读当前能力和待补要求，而非让LLM根据页面文案决定状态。

Stripe Accounts v1有 `charges_enabled`、`payouts_enabled`、requirements及具体capabilities；v2则需按include读取requirements/相应configuration，查看能力active/restricted/pending/unsupported及状态事件。能力与补件状态最终一致，提交了信息不保证能力已激活。[S2][S3]

也不能机械要求每个卖家都有同一组能力。Direct charges与平台先收、再转给卖家的路径不同：前者需要相应收款能力，transfers适用于相关平台资金路径；`on_behalf_of`、国家/区域和服务协议还会影响所需能力。[S4][S5] 必须按实际交易模型验证，不把两个布尔值拼成全球通用合规规则。

### Q2：Adyen显示pending/invalid，是不是一律冻结？receivePayments等于出款许可吗？

不是。Adyen明确每项能力须同时 `allowed=true` **且** `enabled=true`才能使用；requested只是请求。初次pending通常未allowed，但已有能力在资料复核期限内，pending甚至部分invalid场景仍可allowed。[S6]

所以要读能力设置与期限，再应用本平台经批准的风险政策，既不能误放行，也不能把所有复核中商户一刀切停业。`receivePayments`、`receiveFromPlatformPayments`、`sendToTransferInstrument`等能力不同，能接收一种资金不代表能向银行出款。[S6]

资料变更可能触发重新核验；`accountHolder.updated`聚焦能力变化，不是所有legal entity资料变化都会产生该事件。[S7] 事件处理、按契约回读、补件期限和客服责任人都要进入运行设计，不能只做一次注册。

### Q3：PayPal已连上账号，Agent是否就能代卖家退款或延迟放款？

不能。当前官方integration checklist要求在启用收款前读取merchant integration，确认 `payments_receivable`、`primary_email_confirmed`以及对应第三方权限；PPCP还需核验相应vetting/capability，而非把sandbox默认通过当生产证明。[S8]

所需权限取决于功能：支付、退款、平台费、延迟放款、争议读/写等不能互相代替。平台上线还要求approved partner及代表审核。[S8] “账号已连上”既不是所有工具权限，也不是自动替卖家操作资金的授权。

身份材料和签署声明应留在支付方托管/经批准的敏感数据流程中。模型只处理最小必要的状态/缺件代码，不复制证件、银行登录、验证码或替真人确认声明。

## ③ 🧭 直观可视化图解

先选资金责任模型，再选入驻UI。

```mermaid
flowchart TD
    A["Marketplace卖家入驻"] --> B{"平台资金模型/渠道"}
    B -->|Stripe| C["Direct / Destination / Separate charges-transfers"]
    B -->|Adyen| D["账户/余额/逐项capability"]
    B -->|PayPal| E["合作伙伴/merchant integration/权限"]
    C --> F["国家/主体/账户版本/动作能力"]
    D --> F
    E --> F
    F --> G{"托管/嵌入式满足体验?"}
    G -->|是| H["引导安全入驻并回读"]
    G -->|否| I["自建API + 敏感材料/持续复核责任"]
```

不要把卖家启用状态直接接成支付执行开关。

```mermaid
flowchart LR
    S["已认证的平台卖家"] --> O["托管/嵌入/API入驻"]
    O --> P["支付方身份与风险核验"]
    P --> C["原能力/权限/要求/期限"]
    C --> A["平台动作资格判定"]
    A --> L["允许相应挂牌/结账/分账流程"]
    L --> G["本次买家/卖家/平台资金授权"]
    G --> X["支付/transfer/payout适配器"]
    X --> R["原资金状态/余额/对账与异常"]
```

跳回页面或补件上传成功，只触发查询。

```mermaid
sequenceDiagram
    participant Seller as 卖家
    participant Agent
    participant Provider as 支付方
    participant Gate as 平台控制面
    Seller->>Provider: 在授权托管页面提交资料
    Provider-->>Agent: 回跳/能力变更事件
    Agent->>Gate: 请求状态刷新
    Gate->>Provider: 读取当前账户/能力/权限/要求
    alt 缺件或目标动作未允许
        Gate-->>Seller: 明确待补/受限/不支持与责任人
    else 目标动作资格满足
        Gate-->>Seller: 仅显示已允许的具体能力
        Seller->>Gate: 另行授权所需业务/资金动作
        Gate->>Provider: 范围内幂等动作
        Provider-->>Gate: 原结果或明确未知
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 方案 | 适用场景/生态 | 接入成本 | 主要风险边界 | 费用/TCO |
|---|---|---|---|---|
| Stripe Connect | 软件平台、服务/多卖家交易 | charge type、账户版本、托管/嵌入/自建、事件 | 资金路径影响退款/拒付与能力；sandbox可能不强制全部能力 | 价格管理模式、地区、active账户、出款、处理/FX/争议分别核算 |
| Adyen for Platforms | 企业分账/账户与出款 | legal entity/account holder/balance及托管或API | allowed与enabled并读；复核期限可有合法延续 | 企业方案/支付与账户/出款/运行合同 |
| PayPal平台方案 | PayPal生态卖家/合作伙伴 | Partner Referrals、merchant integration、权限/上线审核 | 账号连接非全权限；生产准入与sandbox分开 | 所在地区/产品/平台费/处理/放款与合同 |
| 托管/嵌入式路径 | 优先降低材料UI维护 | 绑定平台身份/短期链接、状态回读 | 不把资料搬进模型；支付方完成不替代平台资格 | 通常减少自建表单维护，节省未实测 |
| 自建API路径 | 特殊体验/运营流程 | 材料保管、规则/版本/补件、客服 | 持续复核/隐私/审计责任扩大，不意味着能绕过验证 | 开发、敏感数据治理、合规/复核/支持 |

实际国家/法人/交易模型须向供应商确认。本文不提供法律合规批准，也不把某家“可开户”扩写为全球所有主体/产品可用。

## ⑤ 🧪 地区费用样例、验证计划与7-Card

本次Stripe价格请求被重定向到**日本区页面，JPY**。不能把它当美元或客户所在地报价。该页“平台自行管理定价”列 active账户JPY200/月、每笔出款0.25%+JPY250。[S9]

```text
synthetic日本区样例，假设100个计费active账户、20笔出款、总出款JPY2,000,000
账户费 = 100×JPY200 = JPY20,000
出款固定费 = 20×JPY250 = JPY5,000
出款比例费 = JPY2,000,000×0.25% = JPY5,000
小计JPY30,000
不含支付处理、税/换汇/跨境、争议/损失、平台运行/人工，也非全球Connect统一价
费率 official_list_price；工作量 synthetic；实际账单/转化/验证耗时 not_measured
```

验证计划覆盖：回跳未完成、能力requested未allowed、复核期限仍allowed、出款未启用、v1/v2映射、撤销权限、重复/乱序事件以及sandbox不强制能力。不得为测试真实创建商户或扣款。

[H5三场景](../reports/2026-12-21-commerce-selection/marketplace-sellers/workbench.html)与[七卡](../reports/2026-12-21-commerce-selection/marketplace-sellers/index.html)为架构选择说明，无虚构通过率/延迟柱。

**当日能力跟踪**：本班实际浏览PayPal当前checklist（页面标12月3日更新），复核其权限与生产准入要求；Stripe当前v2文档把能力最终一致及configuration事件单列，不能沿用v1字段。[S3][S8] 没有证据证明这些是本班当日新发布或独立性能突破。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 平台资金流、卖方角色、退款/拒付与负余额责任明确。
- [ ] 按地区/主体/产品与实际账户API版本确认能力。
- [ ] 托管链接绑定当前卖家，不公开分享短期敏感入口。
- [ ] 回跳仅刷新状态，不宣告KYC/收付全完成。
- [ ] 当前能力、第三方权限、要求、期限分别保存最小元数据。
- [ ] v1/v2模型与事件分别实现，不硬套字段。
- [ ] Adyen requested/allowed/enabled及合法复核延续正确处理。
- [ ] 收款、transfer、银行payout和实际可用余额分开。
- [ ] PayPal所需features/权限及PPCP资格明确验证。
- [ ] 支付方允许不替代本平台风险政策或本次业务授权。
- [ ] 不将证件、验证码、银行登录或真人声明交给模型代办。
- [ ] 持续监测补件/权限撤销与异常，设人工责任人。
- [ ] sandbox成功不冒充生产能力/合作伙伴准入。
- [ ] 费用币种、地区、价格管理模式及所有附加成本明确。

**官方来源，访问于2026-12-22 BJT**

- [S1 Stripe hosted onboarding v1](https://docs.stripe.com/connect/hosted-onboarding.md?accounts-namespace=v1&locale=en-US)
- [S2 Stripe verification v1](https://docs.stripe.com/connect/handling-api-verification.md?accounts-namespace=v1&locale=en-US)
- [S3 Stripe verification v2](https://docs.stripe.com/connect/handling-api-verification.md?accounts-namespace=v2&locale=en-US)
- [S4 Charge types](https://docs.stripe.com/connect/charges.md?locale=en-US)
- [S5 Account capabilities](https://docs.stripe.com/connect/account-capabilities.md?accounts-namespace=v1&locale=en-US)
- [S6 Adyen能力设置](https://docs.adyen.com/platforms/verification-overview/capabilities/)
- [S7 Adyen复核流程](https://docs.adyen.com/platforms/verification-overview/)；[托管/API路径](https://docs.adyen.com/platforms/onboard-users/)
- [S8 PayPal当前checklist](https://developer.paypal.com/platforms/integration-checklist)，本班浏览器实读。
- [S9 Stripe日本区价格](https://stripe.com/jp/connect/pricing)

H5 Microsoft官方图标仅标识参考商品/履约ERP侧，不是支付方或KYC服务。AI辅助架构研究，无真实卖家或金融操作。
