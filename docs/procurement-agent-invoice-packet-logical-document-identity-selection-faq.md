# 应付 Agent：一份 PDF 处理成功，不等于一张完整可付款发票

[English](procurement-agent-invoice-packet-logical-document-identity-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/study.html) · [SVG](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未上传供应商文件、训练、posting 或付款。Extraction/KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：AP Agent 收到多张 invoice、PO、supporting pages 合并扫描包；先辨 logical documents、保原页证据，再提议业务发票。

- **Azure classifier v4** 默认**不拆分**；none/perPage/auto 商业结果不同，一次成功 classification 不证明全包发票均提取。[1]
- **Textract ExpenseDocuments** 用 ExpenseIndex 关联 summary/lines，异步有 pagination/partial success；index/一次response都不是 ERP invoice identity/完整回执。[3][4]
- **Google splitter** 预测 class/pages，app/Toolbox 才物理拆文件；prediction 不是已拆好的可付款文档。[5]

选 packet-aware 流程，再由原 AP 核 supplier/entity/invoice identity；不按一 file、一 page 或一 parser result 盲建 payable。

**版本/动态**：Azure 两页更新 **2026-10-19**，锁定 **v4.0/2024-11-30 GA**。Google stable 为 pretrained-splitter-v1.5-2025-07-14；**2026-03-09 v1.6 RC 不支持 data residency**；AWS 回 AnalyzeExpenseModelVersion，本轮未运行。[1][2][4][5] 未核验 1 月 1 日新发布或 benchmark。

## 2. 业务与架构师问答

### Q1：Azure packet 流程何处会漏件或碎裂？

v4 none 把整包作一个 document 分类，perPage 每页独立，auto 找 logical documents/ranges。[1] PerPage 可将多页 invoice 碎成多票；none 不是自动多票流程。

所引 composed-model comparison 还说该多文档场景仅对第一个 instance 调 component，忽略后面；只限所描述 composed workflow，不外推所有 prebuilt API。[1]

类型也重要：prebuilt-invoice 支持 invoice、utility bill、sales order、PO；从 PO 提取结构不使其变买方欠款发票。[2]

还要看 analyzed scope：F0 只处理 PDF/TIFF 前两页。保留原页数、requested/analyzed pages、logical groups、unmatched/other，不拿成功回包当全包完成。[1][2]

### Q2：Textract 如何接成建议 AP records？

保 analysis job/source 和每个 ExpenseIndex 的 SummaryFields/LineItemGroups 关联；不将生成 index 替供应商 invoice number/业务去重键。[3]

ExpenseGroupProperties 分 vendor remit-to/supplier 与 receiver ship-to/sold-to/bill-to，不能因地址名字挨近就混组；隐含字段可能无 LabelDetection，但已有 value/type。[3]

按输入选 sync/async；固定配额区分同步一页 PDF/TIFF 与异步较大文档。[7] Expenses array 不代表同步支持任意多页包。

异步看 JobStatus、Warnings、所有 NextToken；PARTIAL_SUCCESS 为真实状态。DocumentMetadata 每页结果重复，不累加成新源页数。文档 JobId 有效七天，按实际 retention 保存必要获准证据。[4]

### Q3：Google splitter 产出什么，谁批准拆分？

预测 logical-doc pages/classes，不直接产生独立文件。指南建议物理拆分前人工复核；可按历史错误/业务容忍度校准 confidence route，不能造全平台统一 threshold。[5]

锁定真实 processor/version/data handling；stable/RC、region/residency 不互换，v1.6 RC 明确无 residency 支持，影响私有供应商资料路由。[5]

保 packet→logical doc→originalpage anchors→fields→proposed AP invoice。续页跟 header，cover/receipt/credit note 不因有 total 就变正应付。

Agent 提议 grouping/correction，独立 AP 服务核 supplier/entity/currency/invoice identity 后 create/post/approve；文档处理凭据不授权 ERP/银行。本轮未测 confidence、税或付款计算。

## 3. 决策与 packet 架构

```mermaid
flowchart TD
    A[AP Agent 收多文档扫描包] --> B[绑定 company source 原页]
    B --> C{Native packet path}
    C -->|Azure classifier| D[明确 grouping 后逐文档提取]
    C -->|Textract Expense| E[Expense关联 job status 全 pagination]
    C -->|Google splitter| F[边界预测复核后物理拆分]
    D --> G[核 logical documents 与原页 coverage]
    E --> G
    F --> G
    G --> H{模糊漏页或其他类型}
    H -->|是| I[审核，不编应付]
    H -->|否| J[核真实 supplier/entity/invoice identity]
    J --> K[获准 AP 流程与独立付款]
```

```mermaid
flowchart LR
    U[Supplier packet intake] --> A[AP intake Agent]
    A --> C[控制面<br/>Company Source access Model/version Grouping policy]
    C --> Z[Azure<br/>Classifier ranges 后 invoice extraction]
    C --> W[AWS<br/>ExpenseIndex summary/lines async results]
    C --> G[Google<br/>Boundary prediction review extraction]
    Z --> P[证据数据面<br/>Logical doc Original page Field provenance]
    W --> P
    G --> P
    P --> V[Supplier/entity/currency/duplicate checks]
    V --> R[Native AP creation/approval]
    R --> B[Posting 与独立 bank payment]
```

```mermaid
sequenceDiagram
    participant U as AP staff
    participant A as Intake Agent
    participant D as Document service
    participant H as Reviewer
    participant E as Native AP
    U->>A: 处理获准 supplier packet
    A->>D: 范围内 classification/expense analysis
    D-->>A: Groups/predictions 与 job/page证据
    A->>D: 有分页则取全
    A->>H: 模糊边界与未匹配页
    H-->>A: 批准 logical grouping
    A->>D: 必要时逐获批文档 extraction
    A->>E: 带原页证据的 invoice提案
    E-->>A: 真实 supplier/entity/dedup/approval
    A-->>U: Packet coverage/AP records分开，不冒充付款
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Azure classifier/extraction | 混合/重复类型、明确页段 | none/perPage/auto、composed范围、F0截页 | v4 GA、训练类、实际tier/region | Classification/extraction工作量、训练复核、AP异常 |
| Textract Expense | Invoice/receipt summary与line关联 | Index不是业务身份、partial/pagination/inputlimits | 实际operation/model、storage/IAM/region | 处理量、结果保留、关联和复核 |
| Google splitter/parser | Composite包class/boundary路由 | Prediction非file、校准复核、RC residency | 真实processor/version/region/data path | Splitting/extraction、训练复核、物理拆分 |
| Native AP adapter | 已核 logical invoices 到业务单据 | File/page/result 不等于 payable；源文本非主数据权 | ERP/AP规则，posting/payment独立主体 | 集成、dedup、审批、对账 |

这些是 intake/extraction，不是付款系统。未核验通用 `official_list_price`、准确率、省人工或SLA；工作量计数非声称各家共用计费meter。

## 5. 指标计划与可视化学习

用独立标注 packet，含多页invoice、重复版式、PO、cover、receipt、creditnote、duplicate。测 grouping、页截断、partialjobs、pagination、field-doc关联。

| 指标 | 值 | 证据类型 |
|---|---|---|
| Logical-doc数/边界/sourcecoverage | `null` | `not_measured` |
| 重复/遗漏应付单、获准posting、P95 | `null` | `not_measured` |
| 通用 complete-packet 处理单价 | 未核验 | 不是 `official_list_price` |
| Packet/identity 案例与预算 | 架构示意 | `synthetic` |

`C_packet = intake/classify + 逐logicaldoc extraction + review/split + evidence retention + AP exceptions`。Codelab confidence 百分比是示例，不是本轮评测。

[交互 H5](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/study.html) · [SVG](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/index.html)。

## 6. 商业上线检查表

- [ ] 绑定 company/source 与原packet页。
- [ ] Pin真实model/processor/API/tier/region。
- [ ] 明确grouping，不假设每页/文件一票。
- [ ] 核实际analyzedpage与inputlimits。
- [ ] 保留重复logicaldoc，不只首instance。
- [ ] Expense/group index 不替业务invoiceID。
- [ ] 取全pagination，核partial/warnings。
- [ ] 保vendor/receiver、summary/line关联。
- [ ] 校准policy，物理split前审边界。
- [ ] 尊重RC/residency/retention。
- [ ] AP create前核documenttype/supplier/entity。
- [ ] Extraction、posting批准、payment各回执。

### 官方证据

1. [Azure v4 grouping/composed比较](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/train/custom-classifier?view=doc-intel-4.0.0)
2. [Azure invoice支持类型/F0页范围](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/invoice?view=doc-intel-4.0.0)
3. [Textract expense/document/field关联](https://docs.aws.amazon.com/textract/latest/dg/expensedocuments.html)
4. [Textract async pagination/status/jobretention](https://docs.aws.amazon.com/textract/latest/dg/API_GetExpenseAnalysis.html)
5. [Google splitter预测/review/stable-RC](https://docs.cloud.google.com/document-ai/docs/custom-splitter)
6. [Google classify与invoiceextraction codelab](https://codelabs.developers.google.com/codelabs/docai-specialized-processors-python)
7. [Textract sync/async固定文档约束](https://docs.aws.amazon.com/textract/latest/dg/limits-document.html)

AI辅助综合，未真实供应商文档/云模型处理；AP/data-governance owners须验证packet行为和商业权限。
