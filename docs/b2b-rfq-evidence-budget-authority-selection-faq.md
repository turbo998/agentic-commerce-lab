# B2B RFQ：从供应商证据到预算授权的选型 FAQ

**语言**：中文 | [English](b2b-rfq-evidence-budget-authority-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 2  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/procurement/index.html)  
**口径**：官方资料 + `synthetic` 采购案例；节约率、审批效率与生产支付结果 `not_measured`。

## ① 📌 核心选型结论速览

**供应商比价是信息决策，采购批准是企业权限决策，支付是资金执行；三者不能合并成一次模型工具调用。** 企业采购 Agent 可以归一化 RFQ 与标出合同条款差异，但不能从“报价最低”推导出“已获预算批准”。

- **现有 Dynamics 365 / SAP 采购体系**：优先保留采购申请、审批与 PO 生命周期，Agent 提供证据和建议，不另建影子审批账本。[S1][S2]
- **长尾线上采购、已批准的有限预算**：企业虚拟卡可补充卡级消费控制，但必须另有企业预算预留、供应商主体核验与订单对账。
- **已接入 Stripe 商户的卖家范围支付**：评估 SPT；不要把它与网络级 agentic token、Visa VIC 或 Mastercard Agent Pay 当成互斥、同层的产品。
- **合同条款初审**：输出引用位置、原文、风险分类与建议；责任限制、赔偿、数据处理和自动续约等重大条款交法务，不能输出“已完成法律审核”。

**能力突破追踪**：当班取得 Stripe 官方 agentic token 文档中的 `2026-12-16.preview` 示例版本。其能力是通过 SPT 预留金额、多次 resolve 获得各次单用 cryptogram；**仍为 private preview**。文档还明确：SPT revoke 不撤销已经返回的凭证。[S3] 这是当前文档核验，不把 API 示例版本冒充公告日期或正式商用可用性。

## ② 🎯 业务方与架构师 Q&A

### Q1：供应商 A 的单价最低，为什么不能直接下单？

RFQ 比较必须对齐商品/服务规格、数量阶梯、税费、运费、币种、交付日期、质保、付款条件与报价有效期。比较的是 **可比总成本**，而不是从网页抽取的最小数字。缺项显示“不可比”，不补成零。

为每份报价保存供应商法定主体、文件版本、有效期与原文依据。公开网页用于寻源；正式报价、合同与受控供应商主数据用于批准。供应商收款账户变更走独立核验，不能由邮件内容或 LLM 摘要自动更新。

### Q2：Copilot Studio、专业代码、SAP 原生寻源怎么选？

Copilot Studio 适合内部询价助手、证据收集和既有审批入口；连接器默认用户凭证，但实际权限与执行动作必须核验。[S6] Dynamics 365 可以按采购申请整单或逐行审批；逐行流程必须完成所有行的审核才进入整体批准。[S1]

SAP Business Network 的 quote automation 存在可配置路由、送回 ERP 的报价范围和自动授标选项。[S2] 是否采用自动授标应由采购政策决定，**不是本研究断言 SAP 必须人工审批**。本轮 SAP 内容只由官方索引片段核验，直接页面返回前端壳；上线前需核验租户与具体文档版本。

Foundry + LangGraph / Semantic Kernel 适合跨系统归一化和复杂补偿；团队承担身份适配、持久状态与运维。Foundry 管理权限、运行调用权限和下游工具权限是不同边界。[S7]

### Q3：企业虚拟卡为什么不能替代原子预算账本？

Stripe Issuing 官方说明支出聚合为 best effort，可能有最长 30 秒延迟；追加费用也可能突破限制。[S4] 因此不能把卡组织的统计限额当作企业多 Agent 并发采购的原子余额。

在企业控制服务中对 `预算账户 + 已批准采购版本` 原子预留；金额变更、币种转换与有效期要重新审查。授权结果未知时保留预留并回读，不立即释放给另一笔采购。捕获与撤销事件驱动核销或释放，另设异常对账。

实时发卡授权需要在厂商限定响应时间内完成；Stripe 当前文档说明 2 秒超时按配置决定批准或拒绝。[S5] 该路径使用已批准事实与确定性规则，**不能等待联网大模型审合同**。明确配置超时策略，默认值不是企业风控设计。

## ③ 🧭 可视化图解

选型决策树：先看企业已有的采购批准体系。

```mermaid
flowchart TD
    A["采购 Agent"] --> B{"已有 ERP 采购审批?"}
    B -->|是| C["复用申请 / 审批 / PO；Agent 补充证据"]
    B -->|否| D{"能否明确预算与付款责任?"}
    D -->|否| E["仅寻源建议，不执行支付"]
    D -->|是| F["建立受控预算预留与供应商核验"]
    F --> G{"供应商付款方式"}
    G -->|账期发票| H["ERP 应付流程"]
    G -->|卡支付| I["虚拟卡或已接入受限支付"]
```

端到端架构：采购证据、预算控制与资金工具分层。

```mermaid
flowchart LR
    R["公开寻源 + 正式 RFQ"] --> A["Agent 可比成本与条款初审"]
    A --> E["供应商主数据 + 法务/采购审批"]
    E --> B["原子预算预留"]
    B --> P["版本绑定的采购指令"]
    P --> O["ERP PO / 商户订单"]
    P --> C["受限凭证 / 企业卡"]
    O --> L["订单-授权-捕获-发票对账"]
    C --> L
    L --> X["撤销 / 退款 / 人工异常队列"]
```

授权与下单时序：未知结果不等于可用预算恢复。

```mermaid
sequenceDiagram
    actor Approver as 采购审批人
    participant Agent as RFQ Agent
    participant ERP
    participant Budget as 预算控制
    participant Pay as 资金执行
    Agent->>ERP: 报价证据与采购申请
    ERP-->>Approver: 对齐条款、币种与供应商
    Approver->>ERP: 批准指定申请版本
    ERP->>Budget: 原子预留批准预算
    Budget->>Pay: 受限的执行指令
    Pay-->>Budget: 已知结果或 outcome_unknown
    alt 结果未知
        Budget->>Pay: 原交易 ID 回读与对账
        Note over Budget: 不提前释放预算
    else 明确撤销
        Pay->>Budget: 可核验撤销事件
        Budget->>Budget: 按账本规则释放预留
    end
```

## ④ 📊 平台与付款方案决策矩阵

| 方案 | 适用场景 / 层级 | 接入成本 | 风控能力与局限 | 生态与可用性 | 费率 / API 成本 |
|---|---|---|---|---|---|
| Dynamics 365 / SAP 原生采购 | 申请、寻源、审批与 PO | 复用现有体系；定制需治理 | 企业签字权限与正式主数据；按租户配置 | 企业 ERP / 供应商网络 | 许可证与项目合同，未核验金额 |
| Copilot Studio + 连接器 | 内部 RFQ 与审批辅助入口 | 相对较低；连接器与数据政策 | 连接器权限不自动授权付款 | Microsoft 与受支持外部系统 | 许可证 + 流程运行，`not_measured` |
| Foundry + 专业代码 | 跨 ERP 复杂编排 | 较高；自管适配与运维 | 可以自定义原子预算与 Saga；不是平台自动保证 | 定制 ERP / CRM / PSP | 模型 + 工具 + 运维，`not_measured` |
| Stripe 卖家范围 SPT | 已接入卖家的受限付款 grant | 商户 profile + 支付集成 | 卖家、币种、限额、到期；仍需付款状态处理 | 官方国家范围；不等于任意供应商可收 | 收单和服务条款分别核验 |
| Visa VIC | 网络级 agentic credential 与指令 | 直接接入需注册、证书与认证 | 网络控制、购买指令；不能代替企业 PO 批准 | 生产需 VIC/TAP/VTS/VPP 等准入 [S8] | 未公开核验报价；不是免费 API |
| Mastercard Agent Pay | 网络级可信代理支付 | 按网络与合作伙伴准入 | 注册代理与网络 token 的公开产品定位 | 本轮仅官方索引描述；完整页面 403 | 未核验，不能推测费率 |
| PayPal Agent Toolkit | PayPal API 工具包装 | SDK 与 merchant API 接入 | create/pay/refund 工具不是预算批准；最小化暴露动作 | 官方代码含订单、发票、退款等 [S9] | 按账户与地区合同，未核验 |
| 企业预算虚拟卡 | 发卡侧卡控 | 发卡程序、资金与授权服务 | 卡限额并非原子预算；merchant ID 控制可能预览 [S4] | 发卡机构、商户与地区覆盖需确认 | 卡计划、FX、运营费用，未核验 |

这是 **不同层级** 的比较：ERP 管采购批准，Toolkit 管 API 适配，SPT 管授权 grant，VIC / Agent Pay 管网络能力，虚拟卡管发卡侧控制。它们可以组合，不能从表格推导一对一替换。

## ⑤ 🧪 成本测算与 7-Card

```text
可比采购总成本 = 货/服务价 + 税费 + 物流 + FX + 资金成本
完整 Agent 成本 = 模型 + 搜索 + 文档处理 + 集成 + 人工评审 + 运营
净采购收益 = 对照组可比总成本 - 实验组可比总成本 - 增量 Agent 成本
缺少正式报价 / 实验分母：not_measured，不计算“节省百分比”
```

分别测量证据收集、审核等待、预算预留、资金执行与异常处理。不要把“自动生成 RFQ”与“完成采购”混为效率分子。以采购申请为实验单位，固定可比规格和供应商集合，保留弃标、取消、支付失败与人工升级样本。

[七卡报告](../reports/2026-12-20-commerce-selection/procurement/index.html)保留未测结果，提供预先定义的验收与扰动计划。官方消费控制时限是 **文档约束**，不是我们测得的端到端时延。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] RFQ 比较包含规格、数量、含税到手价、币种与有效期。
- [ ] 不可比项与缺失条款不会被填成零或默认通过。
- [ ] 重大合同条款有可定位原文与法务签核。
- [ ] 供应商银行账户变更使用独立可信核验渠道。
- [ ] 采购批准绑定具体申请版本与法定主体。
- [ ] 并发预算预留在企业账本中原子执行。
- [ ] 未知授权结果保留预留并回读，不释放后重复采购。
- [ ] 发卡授权路径不等待 LLM；超时策略有明确配置。
- [ ] SPT revoke 不被误当作已返回凭证撤销。
- [ ] 生产准入、地区、费用与异常对账责任全部已签认。

**官方来源（检索于 2026-12-20 BJT）**

- [S1 Dynamics 365 采购申请工作流](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-requisitions-workflow)；更新 2026-11-12。
- [S2 SAP Business Network Quote Automation](https://help.sap.com/docs/sap-business-network-for-procurement/quote-automation-configuration-and-integration-guide/about-configuring-quote-automation-in-sap-business-network)；本轮官方索引片段核验，直接页未取到正文。
- [S3 Stripe agentic tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens?locale=en-US)；private preview，示例版本不是发布日期。
- [S4 Stripe Issuing spending controls](https://docs.stripe.com/issuing/controls/spending-controls?locale=en-US)。
- [S5 Stripe real-time authorizations](https://docs.stripe.com/issuing/controls/real-time-authorizations?locale=en-US)。
- [S6 Copilot Studio connectors](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)。
- [S7 Foundry identity boundaries](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/identity-access-overview)。
- [S8 Visa Intelligent Commerce 开发者准入](https://developer.visa.com/docs/visa-intelligent-commerce)。
- [S9 PayPal 官方 Agent Toolkit](https://github.com/paypal/agent-toolkit)。
- [Mastercard Agent Pay 官方产品页面](https://www.mastercard.com/us/en/business/artificial-intelligence/mastercard-agent-pay.html)；直接读取 403，仅使用已检索官方产品摘要。

AI 辅助研究；非法律意见、厂商认证或真实付款验证。
