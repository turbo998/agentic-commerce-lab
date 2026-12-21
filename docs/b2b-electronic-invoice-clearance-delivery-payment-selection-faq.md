# B2B电子发票Agent：处理Completed，为什么税务端仍可能Rejected？

**语言**：中文 | [English](b2b-electronic-invoice-clearance-delivery-payment-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 12  
[交互H5](../reports/2026-12-21-commerce-selection/electronic-invoice/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/electronic-invoice/index.html)

## ① 📌 核心选型结论速览

**业务发票、提交管道、税务/网络回执、客户交付、应付审批与资金状态必须分别保存。** Microsoft官方明确：Electronic invoicing提交为Completed时，发票本身仍可能被外部服务Rejected。[S1]

| 业务基础 | 优先路径 | 关键边界 |
|---|---|---|
| Dynamics 365 Finance/SCM | Electronic invoicing + 适用国家配置/服务商 | 云服务；处理配置成功不等于法定发票获准 |
| SAP S/4HANA | SAP Document and Reporting Compliance及适用本地化 | 业务源凭证、eDocument与税务状态不同 |
| 多ERP/需要独立合规API | Avalara E-Invoicing and Live Reporting等适用方案 | mandate/版本、document与业务/authority状态、产物归档 |
| Stripe Invoicing | App Marketplace合作方或自建webhook到e-invoice服务 | Stripe本身不独立生成/传送合规e-invoice文件 |

本文是集成与状态架构，不判断任何具体发票或税务义务。未提交真实税务文档、发送客户邮件或触发付款；真实指标 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：ERP显示Completed，为什么不能告诉客户“已通过税务认证，可核销”？

Microsoft提交日志的Completed只代表按配置成功处理电子开票feature，不是发票最终状态；其文档给出的反例正是Completed但发票Rejected。[S1] Agent应说“管道已处理，外部审批被拒，原因X待处理”，而不是把绿色处理状态覆盖到业务票据。

SAP官方定制教学流程也把“Track ID Received”与后续“Accepted/Rejected by Tax Authority”分开。[S3] 这是该定制示例，不是所有SAP国家本地化都使用这些相同枚举。HTTP成功、拿到跟踪ID、网络交付、税务接受和买方AP批准分别映射。

Avalara状态接口进一步区分document `status`、`businessStatus`和`authorityStatus`，完整定义随mandate；状态还可能包含业务回传如Fully Paid。[S4] 应尊重来源与契约，资金结论对应实际ERP/收款系统，不能从HTTP200或Complete凭空推导。

### Q2：被拒后按Resubmit，就能把改好的新数据重新开出去吗？

不能把命令名称当语义。Microsoft `Resubmit document` **重跑之前已提交的数据，不发送新数据**；`Send related submission`是另一命令。取消外部已批准发票的功能还有默认关闭的flight门禁，不是通用“回滚所有发票”。[S1]

须由财务确认适用的更正、重发、贷项或撤销流程，固定业务发票版本、提交版本、外部document ID与回执，防止一次纠错产生重复法定凭证或重复催收。合规文档被拒不等于已收资金自动退回，贷项也不自动证明退款到账。

Avalara指南要求Complete/Error都保留对应事件信息、下载适用产物，入站Complete用UBL创建**AP草稿**，不是直接批准付款；有些mandate不提供入站文档。[S5] 这正是合规交换与企业应付控制之间的界面。

### Q3：Stripe已经有PDF、税额、invoice.paid，为什么还需e-invoice服务？

Stripe官方说明Invoicing提供记录/API/webhook，但不独立生成和传送法律要求的e-invoice文件，需Billit等App或自建集成。[S6] PDF邮件不应被当成结构化合规交换已经完成。

集成可监听invoice.created；若等finalized再提交，被拒时大部分字段已不能原地修改。最终化后金额更正、客户字段更正等有不同受支持路径。[S6][S7] 哪个阶段生成法定编号/报送/最终化/交付/收款，必须按本地规则与提供方契约设计，不能一律“所有国家先等政府批准才收款”，也不能无条件自动收费。

若经批准使用自管生命周期，可配置 `auto_advance=false`；但它同时关闭大部分自动催收/提醒等能力，责任转给集成方，不能当只暂停一个回调的开关。[S8] 不要通过故意让webhook失败来充当可靠的长期合规门禁。

## ③ 🧭 直观可视化图解

选择的是ERP本地化/合规交换路径，不是OCR识别率。

```mermaid
flowchart TD
    A["B2B电子发票"] --> B{"源业务系统与适用mandate"}
    B -->|Dynamics云ERP| C["Electronic invoicing + 国家配置/服务商"]
    B -->|SAP| D["DRC + 适用本地化/集成"]
    B -->|多ERP/独立服务| E["Avalara等合规API"]
    B -->|Stripe Billing| F["App或webhook到合规提供方"]
    C --> G["业务/管道/authority/交付分别验收"]
    D --> G
    E --> G
    F --> G
    G --> H["企业AP/AR与资金原系统独立核对"]
```

LLM解释错误和准备修订建议；授权人员和确定性规则控制正式提交/更正。

```mermaid
flowchart LR
    ERP["ERP/Billing业务发票版本"] --> V["主体/标识/税额/格式/收件方规则"]
    V --> A["已批准的最终化/提交顺序"]
    A --> P["合规交换适配器"]
    P --> N["税务/认证网络/服务商"]
    N --> R["原始回执/状态/产物存档"]
    R --> S["业务状态映射，不覆盖其他维度"]
    S --> C["客户交付/企业AP与AR"]
    C --> M["独立审批/收款/付款对账"]
```

Completed但Rejected，不进行盲目重复开票。

```mermaid
sequenceDiagram
    participant Finance as 财务负责人
    participant Agent
    participant Adapter as 合规控制层
    participant Service as 开票/税务服务
    participant ERP
    Finance->>Adapter: 批准文档版本与适用流程
    Adapter->>Service: 幂等提交已批准文档
    Service-->>Adapter: 处理完成/跟踪ID
    Adapter->>Service: 查询最终文档/authority状态与产物
    alt 外部拒绝
        Adapter-->>Agent: 处理完成但文档拒绝及原原因
        Agent-->>Finance: 提议更正，不自动重开/退款
        Finance->>ERP: 批准适用更正/贷项/重发流程
    else 满足适用交付条件
        Adapter->>ERP: 回写真实回执和产物
        ERP-->>Agent: 交付/AP/AR与资金状态各自呈现
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 场景/生态 | 接入成本 | 关键风控与运维 | 费用边界 |
|---|---|---|---|---|
| Dynamics Electronic invoicing | Finance/SCM云ERP | Globalization配置、管道、地域/国家方案及服务商 | 不支持on-prem；Completed非最终发票；重跑与新数据不同 | 应用许可条款、服务商/文档/存储/运行 |
| SAP DRC | S/4HANA源凭证/法定报告 | 适用本地化、eDocument/云交换或定制扩展 | 本地化覆盖不能由一个定制教学示例推出 | 产品/国家方案/交换与实施合同 |
| Avalara ELR API | 多ERP/独立合规适配 | mandate/版本、document status、产物与事件 | 不同生命周期字段；缺失可选字段不是零错误 | 地区/文档/通道/归档与服务合同 |
| Stripe + e-invoice App | Stripe既有Billing | 合作App及主体/客户标识配置 | App覆盖范围、权限与原回执；非Stripe独立法定文件能力 | Billing/收款与第三方费用分别算 |
| Stripe webhook自建 | 已有指定提供方或特殊覆盖 | 事件/取数/转换/提交/异步状态与恢复 | finalized不可随意改；自管推进影响自动催收 | 第三方+自建编排/对账/人工成本 |

Microsoft服务支持Finance和SCM客户，但国家功能范围应逐项查最新文档；地理部署可用不等于所有国家方案/法定义务都已覆盖。[S2] 不给未经核验的全球统一价格或合规承诺。

## ⑤ 🧪 成本测算、验证计划与7-Card

```text
月TCO = ERP/服务许可 + 按文档/通道服务费 + 国家方案/适配
       + 存档/追踪/恢复 + 财务复核与异常 + Billing/收款成本
synthetic人工预算：2000张 × 2%需复核 × 6分钟 / 60 = 4小时
不是实际拒绝率/劳动节约，也不是厂商报价
单位价格未核定；实际转化、处理p95、批准率/资金成功率 not_measured
```

验证计划：管道Completed但文档Rejected、重复提交未知结果、修改后误重跑旧数据、缺可选errorAnalysis、入站Complete但AP未批准、Stripe最终化后被拒，以及国家流程/文件格式差异。

Avalara v1.6 `availableMediaTypes`需显式 `$include`；`errorAnalysis`还要求Error状态，已请求但分析尚无时可为null。**未返回或null不等于没有错误。**[S4]

[H5三场景](../reports/2026-12-21-commerce-selection/electronic-invoice/workbench.html)和[七卡](../reports/2026-12-21-commerce-selection/electronic-invoice/index.html)为架构准备度，无虚构benchmark柱。

**当日能力跟踪**：本班读取Microsoft法国配置文档，页面更新2026-12-17，明确云Finance、已签约Approved Platform及示例Edicom等前提。[S9] 不能把一个国家的连接路径当全球开箱即用，也不伪称本班当日新发布或法律合规验收。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 由财税负责人确定主体、国家/场景、格式/网络与适用时间。
- [ ] 业务发票版本、提交ID、外部document ID与回执关联。
- [ ] 管道/文档/authority/交付/AP/AR/资金状态分别保存。
- [ ] Completed/HTTP200/Track ID不覆盖Rejected或未知状态。
- [ ] 缺失/尚未提供的可选分析字段不默认“无错误”。
- [ ] 国家/mandate和API版本明确，未知可选字段兼容但关键字段缺失报错。
- [ ] 原始事件、response keys、文件及版本按政策归档。
- [ ] 入站合规完成不绕过AP草稿、匹配与付款审批。
- [ ] 更正/贷项/重发/撤销由授权流程决定，不盲重开。
- [ ] Microsoft重跑旧数据与发送相关提交语义分清。
- [ ] Stripe最终化/报送/交付/收款顺序与本地规则一致。
- [ ] 自管auto_advance时承担提醒/收款生命周期，不以失败回调代替控制。
- [ ] 税号/客户标识等只进经批准业务系统，不进模型原始日志。
- [ ] 沙箱/税务生产提交与真实资金测试另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Microsoft提交日志语义](https://learn.microsoft.com/dynamics365/finance/localizations/global/e-invoicing-submission-log)
- [S2 服务概览/部署边界](https://learn.microsoft.com/dynamics365/finance/localizations/global/gs-e-invoicing-service-overview)
- [S3 SAP定制教学：创建/发送/获取状态](https://learning.sap.com/courses/applying-localization-as-a-self-service-for-sap-s-4hana-cloud-public-edition/creating-electronic-document-and-legal-report)
- [S4 Avalara v1.6状态契约](https://developer.avalara.com/products/e-invoicing/api/v1.6/methods/Documents/GetDocumentStatus.md)
- [S5 Avalara回执与文件](https://developer.avalara.com/products/e-invoicing/integration-guides/elr/pse9014344707594.md)
- [S6 Stripe e-invoicing职责](https://docs.stripe.com/invoicing/e-invoicing.md?locale=en-US)
- [S7 最终化/更正限制](https://docs.stripe.com/invoicing/integration/workflow-transitions.md?locale=en-US)
- [S8 自动推进控制](https://docs.stripe.com/invoicing/integration/automatic-advancement-collection.md?locale=en-US)
- [S9 Microsoft法国方案](https://learn.microsoft.com/dynamics365/finance/localizations/france/emea-fra-einv-ereport)

H5图标为真实参考产品Dynamics 365 Supply Chain Management；不替代Finance图标或表示财税批准。AI辅助架构研究，无真实票据。
