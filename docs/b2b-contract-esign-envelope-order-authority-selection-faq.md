# B2B合同签署Agent：信封完成之后，谁有权下PO和付款？

**语言**：中文 | [English](b2b-contract-esign-envelope-order-authority-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 7  
[交互H5](../reports/2026-12-21-commerce-selection/esign/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/esign/index.html)

## ① 📌 核心选型结论速览

**电子签署完成是一个可触发后续流程的事实，不是合同生效、采购授权、ERP订单和资金到账的同义词。** 自动化不必处处再点一次确认，但必须使用事先批准、适用于当前合同版本和交易范围的权限。

| 首要问题 | 优先路径 | 不要越过的边界 |
|---|---|---|
| 定制客户签署体验、事件回写 | Docusign eSignature + Connect | recipient-completed不等于整个envelope-completed |
| 已有Adobe文档/签署应用 | Acrobat Sign REST + agreement状态 | 能下载PDF不证明已经全部签完 |
| 企业采购合同全生命周期 | SAP Ariba Contracts + 签署提供方 | 签署、工作区发布、有效日期分别核验 |
| 合同驱动CRM/ERP执行 | 已授权编排 + Dynamics 365等业务系统 | Sales订单不是采购PO；PO也不是付款 |

本文是集成架构建议，不判断具体合同的法律效力。未调用签署、下单或支付API；商业指标均为 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：客户点过签名，为什么Agent还不能告诉采购“合同生效，已下单”？

Docusign把 `recipient-completed` 定义为某个收件人完成动作，通常但不总是签名；`envelope-completed` 才是所有收件人完成。`delivered` 指在签署网站查看，不是邮件送达证明；`signed` 是随后转入 `completed` 的临时状态。[S1][S2]

业务系统还需匹配被批准的文档版本、法人、签署人业务权限、有效日期和先决条件。这些是企业授权规则，不应伪装成签署供应商自动保证的属性。若条款/金额更改，旧审批不能无条件套用。

SAP Ariba官方流程本身区分：业务/采购负责人审批、签署任务、完成或取消工作区任务后发布；未来有效日期对应 `Pending`，并非当下已经 `Published`。[S4] 对未来生效合同，可以依政策提前准备草稿，但不能擅自宣告已生效或释放采购承诺。

### Q2：Adobe已返回PDF、CRM已建Order，能否据此核销应付？

不能。Adobe先上传 transient document，再创建agreement；后续按 `agreementId` 读取状态。`combinedDocument` 在签署前也能下载，未指定 `versionId` 时返回最新状态，因此“下载成功”不是完整签署验收。[S3]

Dynamics 365 Sales可以把接受的报价转成销售订单，也允许不依赖已接受报价创建订单。[S5] 它是销售业务记录，不是买方法人的采购PO。Supply Chain Management又分别维护PO审批/确认、收货、供应商发票及付款流程；没有审批流的PO也可能立即为 `Approved`，不能仅凭该词声称有人审批过。[S6]

正确回执应是“签署完成；有效日待到；采购草稿X已创建/待审批”，而不是把多个系统拼成一个虚假的成功状态。

### Q3：把签署和付款放在同一页面，是否就不需要单独核对支付？

不能一概否定集成支付，也不能默认任何签署都会付款。Docusign目前的 **payments extension为early access**：支持签署时收费、仅保存支付方式、收费并保存；授权预留并不移动资金，capture才完成扣款；作废已授权信封触发void。[S7]

采用这种集成时，要明确唯一的支付编排责任方，按该提供方契约读取payment状态；不要再由Agent另开一条“补扣”链。仅保存方式的流程，信封完成后无即时扣款本就是预期。独立支付/账期同样可以合法成立，不能强行一律cash-first。

Connect投递失败会重试；不能把一次事件对应一个新PO。先可靠保存事件、快速确认，再幂等编排。官方对状态轮询有限制，不能为“实时”每秒轮询每个信封。[S8]

## ③ 🧭 直观可视化图解

选择签署引擎，还是采购合同控制面？

```mermaid
flowchart TD
    A["B2B合同Agent"] --> B{"系统承担什么责任"}
    B -->|签署体验/事件| C["Docusign + Connect"]
    B -->|Adobe文档体系| D["Acrobat Sign agreement"]
    B -->|采购合同生命周期| E["SAP Ariba Contracts + 签署服务"]
    C --> F["合同版本/主体/权限/生效条件"]
    D --> F
    E --> F
    F --> G{"预授权执行政策满足?"}
    G -->|是| H["幂等创建ERP草稿或批准范围内PO"]
    G -->|否/未知| I["保留pending并交人工"]
```

LLM整理条款和解释状态；确定性控制面决定执行范围。官方Microsoft图标在H5中仅表示参考ERP目标Supply Chain Management，不代表签署产品。

```mermaid
flowchart LR
    U["采购/法务/有权签署人"] --> V["版本固定与业务审批"]
    V --> S["签署引擎/原始agreement状态"]
    S --> I["事件收件箱与审计存储"]
    I --> P["身份/法人/生效条件/执行政策"]
    P --> E["ERP PO适配器与去重记录"]
    E --> O["PO审批/确认/收货/发票"]
    S --> M["可选：契约化集成支付"]
    O --> F["应付/支付系统"]
    M --> R["资金回执与对账"]
    F --> R
```

不把“读取状态”当成“发起支付”，也不在未知结果时盲建第二张PO。

```mermaid
sequenceDiagram
    participant Human as 授权负责人
    participant Agent
    participant Sign as 签署服务
    participant Gate as 执行控制面
    participant ERP
    Human->>Gate: 批准文档版本/法人/执行范围
    Gate->>Sign: 已授权的签署请求
    Sign-->>Gate: 完成事件（可重复投递）
    Gate->>Sign: 按契约回读原始状态/版本
    Gate->>Gate: 去重并核验角色/条件/有效日期
    alt 条件待满足或版本不一致
        Gate-->>Agent: 明确pending/需重新审批
    else 已有有效执行授权
        Gate->>ERP: 唯一业务键创建/推进PO
        ERP-->>Gate: 原始PO与审批/确认状态
        Gate-->>Agent: 分别显示签署/合同/PO/资金状态
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 方案 | 最适用 | 接入成本/生态 | 风控与权限重点 | 费率/API成本边界 |
|---|---|---|---|---|
| Docusign eSignature/Connect | 自建签署体验、跨系统事件 | 信封/收件人/Connect监听及归档 | 区分收件人和信封；处理重试与更正 | 签署套餐/API/身份检查/存储，以实际合同为准 |
| Acrobat Sign REST | Adobe既有工作流 | transient→agreement、webhook、下载/版本 | PDF可提前下载；agreement才是状态对象 | 交易额度、集成授权、归档/运维，未测 |
| SAP Ariba Contracts + e-sign | 采购审批/发布/修订 | 工作区、任务、Docusign/Adobe衔接 | 审批/签署/发布/未来有效日分离 | Ariba与签署方可能分别计费，须核合同 |
| Dynamics业务系统 + 授权编排 | CRM报价到ERP履约 | CRM/采购PO适配、权限与补偿 | Sales Order、PO、发票、付款不可混同 | 产品/连接器/执行与数据运行成本 |
| Docusign payments extension | 经准入的签署内支付集成 | early access、支付方扩展动作/能力 | 只保存方式、authorize、capture、void分开 | 签署/支付方费用与准入，不能当通用GA |

这不是同层API排行榜：Ariba承担合同管理控制面，Docusign/Adobe承担签署能力，CRM/ERP承担业务记录。可组合，不是简单五选一。实际支持国家、身份核验、归档和法律审查需项目核验。

## ⑤ 🧪 转化率/成本测算与7-Card

**合成场景**：全部收件人完成，但合同下月生效；原采购授权尚未覆盖新金额。答案是签署完成、合同/采购执行待满足条件，而不是“已生效且付款成功”。

```text
月TCO = 签署/API合同 + 身份核验 + 合同/ERP/编排运行
       + 文档归档/保留 + 人工复核 + 异常/争议/支付方费用
人工复核小时 = 每月合同数 × 复核比例 × 每份分钟 / 60
synthetic输入：1000份、5%、10分钟 → 8.33小时/月
该算术不是实际用量、劳动节约、报价或模型性能。
conversion_lift_pct/p95_latency_ms/payment_success_pct = null / not_measured
```

[H5三场景](../reports/2026-12-21-commerce-selection/esign/workbench.html)覆盖单个收件人完成、未来有效日、仅保存支付方式；[七卡](../reports/2026-12-21-commerce-selection/esign/index.html)为架构准备度说明，非benchmark，不画虚构概率/时延柱。

**当日能力跟踪**：本班核验了签署内支付扩展的动作边界；官方检索索引标记2026-12-17更新，而正文仍明确early access。[S7] 这不是12月21日GA发布证据，不据此宣称生产可用或转化提升。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 批准的合同版本、法人、金额、币种、附件及交易范围固定。
- [ ] 自然人身份、企业签署权限、采购授权、付款权限分别核验。
- [ ] recipient完成、envelope完成、修订/作废/拒签正确映射。
- [ ] PDF下载成功不替代agreement状态/版本核验。
- [ ] 合同发布、有效日期和先决条件有明确责任人。
- [ ] 已批准自动执行范围内不强塞无意义二次确认。
- [ ] 新版本/新金额超出范围时重新审批，不复用旧批准。
- [ ] CRM销售单、买方PO、收货、发票、付款分别对账。
- [ ] 无审批流的Approved不伪称人工批准。
- [ ] 回调可靠入库、按契约确认、重复/乱序不重复下单。
- [ ] 未知PO结果先查询/对账，补偿不是盲重试。
- [ ] 集成支付明确唯一owner；保存/授权/capture/void分别跟踪。
- [ ] 签署和资金凭证保留、访问控制、区域及删除策略经审查。
- [ ] 法务/采购/财务批准具体业务政策；不将本文当法律结论。

**官方来源，访问于2026-12-22 BJT**

- [S1 Docusign事件](https://developers.docusign.com/platform/webhooks/connect/event-triggers/)
- [S2 Envelope状态](https://developers.docusign.com/docs/esign-rest-api/esign101/concepts/envelopes/status-codes/)
- [S3 Adobe API流程/下载与版本](https://developer.adobe.com/acrobat-sign/docs/overview/developer_guide/apiusage)
- [S4 SAP合同定稿与发布](https://learning.sap.com/courses/sap-ariba-contracts-overview/finalizing-contracts_b2f95cf3-2d1a-43b3-9266-6071399478bb)
- [S5 Dynamics Sales订单](https://learn.microsoft.com/dynamics365/sales/create-edit-order-sales)
- [S6 Dynamics采购PO](https://learn.microsoft.com/dynamics365/supply-chain/procurement/purchase-order-overview)
- [S7 Payments extension/early access](https://developers.docusign.com/extension-apps/extension-apps-101/supported-extensions/payments/)
- [S8 Connect重试与轮询边界](https://developers.docusign.com/platform/webhooks/connect/)

AI辅助架构研究；不含真实合同、个人签署信息或生产交易。
