# B2B邮箱接单Agent：转发人、报价、收货地址与实际销售订单怎样分清？

**语言**：中文 | [English](b2b-email-sales-order-agent-quote-review-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 29  
[交互H5](../reports/2026-12-21-commerce-selection/email-order-intake/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/email-order-intake/index.html)

## ① 📌 核心选型结论速览

**收到客户PO/PDF，不等于身份已绑定、库存已锁、销售订单已创建或可以扣款。** 邮箱接单要把发件人/客户上下文、商品/variant/UoM、原报价/订单、适用确认和原履约结果串起来。

| 路径 | 优先考虑 | 核心边界 |
|---|---|---|
| BC Sales Order Agent | 既有Business Central、多轮邮箱询单 | 发件人email匹配contact；先quote，按设置转order；所有外发消息先review |
| SAP Public Edition自动提取 | 客户PO文件→销售订单request | 提取/complete/simulation/create不同；需核sales area/company与ship-to |
| Odoo19 portal确认 | 原报价接受/适用签名/支付 | 是原接受路径，不是同功能邮箱AI；Sign & Pay按钮不代表已付款 |

没有启用邮箱Agent、发送消息、上传真实PO、创建订单或付款；转化、准确率、节省、p95、费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：内部员工转发客户邮件，PDF写着客户公司名，BC Agent会自动用该客户的合同价吗？

不能按公司名推。当前BC文档明确以**实际sender email匹配contact卡E-Mail**建立上下文，再限定其customer/contact的quotes/orders；不以名字或公司名建立security context。[S1]

转发时用forwarder地址而非原sender。对未知contact，原系统提供新建contact、Use another contact once、永久更新现有contact email等不同路径。内部代转/采购助理场景可由授权人用task-only联系绑定，不能为了省事永久覆盖客户邮箱。[S1]

模型提取的公司名称/PO号是候选字段，不是客户授权；邮箱映射也不替代组织的采购委托、付款和邮件渠道安全控制。

### Q2：Agent已生成报价或SAP显示数据complete，是否能说“货已留好，必定送对地址”？

不能。BC始终先建sales quote，即使客户要order；quote不影响planning、reservations、availability calculations或cash-flow forecast。按配置可先发quote让客户确认，也可不把中间quote发给客户而直接转order。[S1]

SAP当前实读Public Edition2608：提取后是sales order request，complete与simulation、实际create分开。Simulation只反映当时条件，净额/行数可能因真实业务规则不同；ship-to默认不是required，提取未定出而仍建单时，实际ship-to可能不同于客户PO。[S2]

因此需要配送时核正确ship-to/合法替代、sales area/company、variant/UoM、原价格与交付规则。不要把本架构的业务门禁说成厂商默认都已启用，也不靠模型把未知地址/价格填成成功。

### Q3：所有订单都必须再发一份报价？Copilot Credits耗尽是否就等于Agent停机？

都不是。BC quote/order文档review按配置；当前overview明确**所有outgoing messages都由指定用户review/approve后发送**。可以保留获批的直接转order配置，而不是额外创造无意义客户确认；B2B合法账期也不等于必须先在线扣款。[S1]

BC按AI交互复杂度使用收费Copilot Credits。耗尽后停止处理新邮件，但Agent仍active/scheduled；额度恢复会自动处理积压未处理邮件。若业务要真正停止，不能把“没额度”当deactivated。[S1]

Odoo19的原portal可配置Signature，适用时再选在线payment；应回读实际报价/订单/支付，而不是凭Sign & Pay按钮文字宣告Paid。[S3] 三条路径覆盖不同层，不是同等邮箱AI功能。

## ③ 🧭 直观可视化图解

按输入和既有业务系统选，不从“AI已读PDF”推断正式成交。

```mermaid
flowchart TD
    A["B2B客户PO/邮箱询单"] --> B{"现有入口"}
    B --> C["BC邮箱多轮Agent"]
    B --> S["SAP PO文件提取/request"]
    B --> O["Odoo原报价portal"]
    C --> V["客户范围/商品variant/UoM/地址/价格"]
    S --> V
    O --> V
    V --> R["原quote/request与配置确认"]
    R --> Order["实际销售order/状态"]
    Order --> D["适用履约与独立资金结果"]
```

不要让来件中的公司名改写客户权限，也不要把quote当库存预留。

```mermaid
flowchart LR
    Mail["原来件/附件/实际sender"] --> Context["原contact/customer/task绑定"]
    Context --> Agent["范围内提取与澄清"]
    Catalog["原item/variant/UoM/可用性/价格"] --> Agent
    Agent --> Draft["原quote或sales order request"]
    Draft --> Review["客户/地址/总额与适用批准"]
    Review --> Native["原order创建/转换"]
    Native --> Fulfill["原履约事实"]
    Native --> Pay["合法账期/付款流程另验"]
    Credit["Copilot额度/真实active状态"] --> Queue["积压与恢复控制"]
    Queue --> Agent
```

BC的转发场景用一次性任务绑定，不擅改永久主数据。

```mermaid
sequenceDiagram
    participant Sender
    participant Agent
    participant BC
    participant Reviewer
    participant Customer
    Sender->>Agent: 转发客户需求/PO
    Agent->>BC: 用实际sender email找contact
    alt 未找到正确客户上下文
        BC-->>Reviewer: Unknown contact与受支持选择
        Reviewer->>BC: 核实后Use another contact once
    end
    Agent->>BC: 当前商品/quote与配置转换
    BC-->>Reviewer: 原文档与待外发内容
    Reviewer->>BC: 按配置审文档并批准所有外发消息
    BC-->>Customer: 原报价或订单结果，不伪造付款
```

## ④ 📊 平台/流程横向选型矩阵

| 路径 | 场景/生态 | 接入成本 | 关键边界 | TCO |
|---|---|---|---|---|
| BC Sales Order Agent | 原BC/email/多轮clarification | 邮箱/contacts/商品与profile/permissions/reviewer | 始终中间quote；外发review；额度恢复可跑积压 | Copilot Credits交互收费、产品/主数据/人工/运营，未测单价 |
| SAP Public Edition2608 | 客户PO文件/原销售组织 | Scope4X9、Document AI、sales area/company/request检查 | 提取≠实际order；simulation是时点参考；ship-to需核 | 产品/提取/配置/审核/异常；未测 |
| Odoo19 | 已有报价portal接受 | Signature/适用payment配置、原销售/履约 | 不是原生同等邮箱AI；按钮/签名/订单/支付不混淆 | 产品/portal/支付/集成/运营，未测 |
| 自有入口+原ERP | 多格式/多ERP | 最大；身份、候选、版本/任务与授权编排 | 不替换原价格/客户/订单权限；未知显式求助 | 模型/提取/工具/状态/人工与重复恢复，未测 |

SAP文档说不需额外BTP enterprise account才能用该提取服务，不代表整个销售方案或全部用量免费。[S2] 角色profile可见动作与真正数据权限也应分别核验。

## ⑤ 🧪 接单/成本验收与7-Card

```text
计划：内部转发/未知contact/一次性绑定与永久改邮箱
      /quote当预留/variant或UoM错/ship-to未确定
      /simulation后条件变化/额度耗尽后恢复积压/重复PO来件/未知转换结果
绑定 = company + 实际customer/contact/task + 外部PO引用 + 原quote/order版本
TCO = 产品/AI交互或提取 + 邮箱/主数据/权限 + 审阅/通信 + 原ERP/履约/对账
真实识别/转化/重复订单率、处理时长/p95/费用：not_measured
```

外部PO号用来关联，但不能据此宣称所有原系统自动exactly-once。未知创建/转换先核原task/quote/order，不重复下单；避免把“新建销售订单”当已发货或已收款。

[H5三场景](../reports/2026-12-21-commerce-selection/email-order-intake/workbench.html)覆盖转发身份、quote非预留与额度恢复；[七卡](../reports/2026-12-21-commerce-selection/email-order-intake/index.html)为准备度，非邮件/ERP实测。

**当前能力跟踪**：已实读BC当前sender/variant/直接转order与积压恢复契约、SAP Public Edition2608正文和Odoo19 portal；不把文档版本或支持附件变化伪称本班首发。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 实际sender/contact/customer上下文与文档访问范围一致。
- [ ] 不用PDF公司名/名字替代安全上下文。
- [ ] 转发/代购使用授权task-only绑定，不擅改永久email。
- [ ] 原item/variant/UoM、价格/税/交付与地址核验。
- [ ] Quote/request、simulation、order与履约分开。
- [ ] Quote不当planning/reservation承诺。
- [ ] SAP sales area/company与必要ship-to按原PO核验。
- [ ] 文档review与所有外发消息review按当前原产品配置/契约。
- [ ] 保留合法直接转order与B2B账期，不伪造额外批准。
- [ ] Agent profile/数据权限与批准角色分别核验。
- [ ] 原portal Signature/Payment/订单状态分别回读。
- [ ] 额度耗尽不当停机，恢复积压/停用策略明确。
- [ ] 外部引用/重复来件/未知转换先核原结果。
- [ ] 不用修复validation为由改预算/价格/客户权限。
- [ ] 真实邮箱/附件/外发/订单/付款测试另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 BC Sales Order Agent](https://learn.microsoft.com/en-us/dynamics365/business-central/sales-order-agent)
- [S2 SAP Create Sales Orders - Automatic Extraction](https://help.sap.com/docs/SAP_S4HANA_CLOUD/a376cd9ea00d476b96f18dea1247e6a5/2dcf49a616b842b096e0a3cad4dac458.html?locale=en-US)，浏览器实读，显示Public Edition2608 Latest。
- [S3 Odoo19原报价签名/支付入口](https://www.odoo.com/documentation/19.0/applications/sales/sales/sales_quotations/get_signature_to_validate.html)

AI辅助架构研究，无真实来件、客户/订单/通信或财务操作；不绘制替代服务图标。
