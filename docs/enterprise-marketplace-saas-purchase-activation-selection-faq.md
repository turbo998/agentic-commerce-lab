# 企业 Marketplace SaaS Agent：购买、激活与服务权益选型 FAQ

**语言**：中文 | [English](enterprise-marketplace-saas-purchase-activation-selection-faq.en.md)  
**班次**：2026-12-21 · Round 6  
[H5](../reports/2026-12-21-commerce-selection/marketplace-activate/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/marketplace-activate/index.html)

## ① 📌 核心选型结论速览

**落地页打开、SaaS购买/订阅激活、应用账号开通与款项到账不是同一状态。** Marketplace/原PSP负责商业记录，ISV控制服务负责准确映射客户与权益，不让Agent根据浏览器成功页猜已付费。

- **Microsoft Marketplace**：先区分plan auto activation。On可跳过PendingFulfillmentStart与Resolve/Activate；Off才走手动Resolve→开通→Activate。[S1][S2]
- **AWS Marketplace SaaS**：ResolveCustomer识别客户/LicenseArn，合同型再验GetEntitlements；当前新seller事件路径与旧SNS不同。[S3][S4]
- **Stripe direct Checkout**：success URL不作为唯一履约依据，check实际Session/payment与webhook；延后方式和合法free/trial政策分开。[S5]
- **AppExchange managed package**：安装创建LMA license记录，不证明商业付款；多package产生多record也不等于多客户。[S6]

实际购买/开通/收款率和TCO `not_measured`；未创建任何真实订阅或客户账户。

## ② 🎯 业务方与架构师 Q&A

### Q1：微软Marketplace一定要用户到landing page点配置才开始计费吗？

不是。当前auto activation On，购买即进入Subscribed，并向publisher发Subscribe webhook，不要求Resolve/Activate；用户稍后可配置账号。[S1][S2] Off才有PendingFulfillmentStart与publisher激活；不要把旧手动流程硬套新plan。

但“开始商业生命周期”不等于每种场景已收现金。Trial plan可处于Subscribed却免费；ISV provisioning也可能还没完成。[S2] UI分别说明平台状态、试用/合同周期与服务实际ready，失败补偿和客服不能隐藏。

### Q2：AWS ResolveCustomer成功，能直接给无限企业权益？

不能。按具体产品模型验LicenseArn/entitlements、数量与对应事件。当前contract指南要求GetEntitlements；注册页面指南还要求License Updated再激活/计量，新集成使用CustomerAWSAccountId与LicenseArn，不依赖旧CustomerIdentifier。[S3][S4]

同一客户多agreement不能只按AWS account/product覆盖成一份权益。当前setup页面对token窗口有4小时与末尾“约一小时”两种表述，故立即resolve并按实际错误/合同处理，不发明统一TTL。[S3] Agent不接触真实registration token或tenant secret。

### Q3：安装成功或Checkout completed，为什么还不能统一报“付款且开通完成”？

AppExchange每个package安装创建独立LMA record，license有Trial/Active/Suspended/Uninstalled，Org Status与package license也不同。[S6] 它是授权/安装账，不是每张付款发票。

Stripe需要幂等履约，可能并发/重复调用；延后支付Session完成后仍可能processing，稍后async success/failure才确定资金。[S5] 合法free trial、无需付款、企业账期可按真实业务权益政策开通，不一刀切等待现金，也不自动给未证实合同权限。

## ③ 🧭 端到端图解

先确定渠道与商业激活契约。

```mermaid
flowchart TD
    A["企业SaaS购买"] --> B{"销售渠道"}
    B -->|Microsoft| C{"Plan auto activation?"}
    C -->|On| D["Subscribe事件/直接Subscribed"]
    C -->|Off| E["Resolve/开通/Activate"]
    B -->|AWS合同| F["Resolve/License/Entitlements/事件"]
    B -->|Stripe direct| G["Session/payment/幂等webhook"]
    B -->|AppExchange| H["安装/License与商业账分开"]
    D --> I["ISV服务权益与原账回读"]
    E --> I
    F --> I
    G --> I
    H --> I
```

不要把购买人登录直接当目标tenant管理员批准。

```mermaid
flowchart LR
    P["受权购买/合同"] --> C["Marketplace/PSP原对象"]
    C --> V["客户/订阅/License/plan映射"]
    V --> A["目标tenant与管理员配置批准"]
    A --> E["幂等权益/服务开通"]
    E --> S["实际ready/失败"]
    C --> B["Invoice/trial/资金记录"]
    S --> R["客户解释/ERP与差异对账"]
    B --> R
```

重复事件不重复开通/购买。

```mermaid
sequenceDiagram
    participant Buyer
    participant Channel
    participant ISV
    participant Entitlement
    Buyer->>Channel: 对应offer/plan真实购买
    Channel-->>ISV: 渠道规定的事件/上下文
    ISV->>Channel: 原订阅/合同/权益回读
    ISV->>ISV: 身份/tenant/plan/数量/幂等核验
    alt 状态未知或需要管理员配置
        ISV-->>Buyer: 明确待配置/验证，不造ready
    else 权益政策满足
        ISV->>Entitlement: 原scope服务开通
        Entitlement-->>ISV: 实际服务状态
        ISV-->>Buyer: 平台商业状态与服务ready分层
    end
```

## ④ 📊 渠道与权益决策矩阵

| 路径 | 场景/生态 | 接入成本 | 权限/生命周期边界 | 费率/TCO |
|---|---|---|---|---|
| Microsoft auto activation | 已启用plan与企业采购 | Subscribe webhook、客户映射/开通与故障运维 | 不等landing配置；trial与现金分开；旧plan不自动迁移 | Marketplace合同、hosting/集成/支持，未测 |
| Microsoft manual | 需先配置的plan | Landing/Resolve/Activate、订阅/操作API | 正确开通后激活；更新/取消与CSP权限另验 | 同渠道合同与额外流程/人工，未测 |
| AWS SaaS contract | Cloud采购/多agreements | Registration/License、entitlements/事件、ISV账户 | Contract与subscription模型不同；新seller EventBridge，非所有SNS | Offer/marketplace、运行/审核，未测 |
| Stripe direct | 自有SaaS直接销售 | Checkout/payment/webhook/entitlements | 浏览器回调非支付保证；free/trial/net terms按政策 | Billing/processing/税、运行，未测 |
| Salesforce LMA | Managed-package应用 | Package/license与销售/账单关联 | 每package license非现金；Trial/Org/License states分开 | ISV合同/平台/支持，未测 |

渠道不是全功能替代：企业采购承诺/地区/offer资格、ISV发布审批、支付与税责任分别确认。不虚报统一市场手续费或承诺采购客户所有cloud consumption优惠都适用。

## ⑤ 🧪 激活与成本验收

**合成**：platform Subscribed=true、trial=true、ISV ready=false、cash receipt未知。应展示“试用订阅已激活、服务待配置”，不报已付现金或ready。合规试用按真实政策可用，不能把unknown全部补成false或paid。

```text
计划：手动/自动plan、重复Subscribe、错误tenant、无entitlement、延后支付、package多记录
TCO = 渠道/合同费用 + ISV运行/身份/数据 + 开通/支持/异常 + 真正退款/调整
Marketplace状态、服务激活耗时、资金settlement各自度量
真实开通/付款率、延迟、费用：not_measured
```

[H5](../reports/2026-12-21-commerce-selection/marketplace-activate/workbench.html)切换手动plan、trial+未ready和缺entitlement；[七卡](../reports/2026-12-21-commerce-selection/marketplace-activate/index.html)不是生产渠道benchmark。

**当日追踪**：微软官方auto activation GA公告日期2026-05-18：旧plan默认Off、新plan默认On并可配置；当前文档仍需验证实际offer。AWS当前资料区分2026-07-15后seller事件渠道。这是已核查能力变化，不伪称12月21日发布。[S7][S3]

## ⑥ 🛠️ 上线 Checklist

- [ ] 渠道/产品/offer/plan与auto activation真实配置明确。
- [ ] Purchaser、billing owner与目标tenant管理员不混淆。
- [ ] Resolve上下文、License/订阅ID由原渠道回读。
- [ ] 同一客户多agreement与多package映射不覆盖/重复算。
- [ ] 手动/自动activation按实际契约，不盲重复调用。
- [ ] Entitlement数量、trial、net terms与实际service ready分层。
- [ ] Webhook/原事件验证与幂等、乱序/重放处理。
- [ ] 延后支付与Checkout成功页不当即时资金。
- [ ] 无数据/错误token不升权或凭LLM开企业权益。
- [ ] 更新/取消/退款与retention由渠道/企业政策决定。
- [ ] Setup失败给真实状态与人工闭环，不报假成功。
- [ ] 测试购买也可能真实收费，本篇未执行。

**官方来源，检索于2026-12-22 BJT**

- [S1 SaaS plan auto activation](https://learn.microsoft.com/partner-center/marketplace-offers/create-new-saas-offer-plans)
- [S2 Microsoft lifecycle](https://learn.microsoft.com/partner-center/marketplace-offers/pc-saas-fulfillment-life-cycle)
- [S3 AWS onboarding](https://docs.aws.amazon.com/marketplace/latest/userguide/saas-product-customer-setup.html)
- [S4 AWS contract](https://docs.aws.amazon.com/marketplace/latest/userguide/saas-integrate-contract.html)
- [S5 Stripe fulfillment](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page)
- [S6 Salesforce LMA](https://developer.salesforce.com/docs/platform/pkg2-dev/guide/lma-license-details.html)
- [S7 Auto activation GA](https://techcommunity.microsoft.com/blog/marketplace-blog/now-available-close-deals-faster-and-transact-at-scale-with-auto-activation-for-/4519517)，官方索引2026-05-18。

AI辅助商业架构研究，非实际Marketplace认证、客户开通或账单承诺。
