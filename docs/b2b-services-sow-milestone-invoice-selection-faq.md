# 企业服务采购Agent：工时批准、里程碑验收和供应商发票如何衔接？

**语言**：中文 | [English](b2b-services-sow-milestone-invoice-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 18  
[交互H5](../reports/2026-12-21-commerce-selection/service-procurement/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/service-procurement/index.html)

## ① 📌 核心选型结论速览

**采购CRM实施/多语客服等专业服务，不能把“填过工时”“供应商标完成”“发票Ready for Payment”当同一验收。** 先选SOW/项目成本/采购收货各自的权威系统，再定义授权验收、发票和付款。

| 业务核心 | 优先路径 | 关键门禁 |
|---|---|---|
| 项目分包、资源与成本实际值 | Dynamics 365 Project Operations + 适用Finance流程 | 部署/分包类型限制；工时成本不等付款 |
| 外部服务商SOW、交付/工时与人员 | SAP Fieldglass Services | 供应商完成→买方批准→适用自动开票→AP |
| 已有Oracle采购进度付款PO | Oracle Fusion26D Work Confirmations | 适用complex-work/progress schedule配置；批准后收货/发票 |

这三条可组合，不是同层“都是SOW API”的替代品。未提交真实工时、验收、发票或付款；指标 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Dynamics Project Operations看到Fixed Price/Milestone概念，就能承诺所有部署支持固定价SOW吗？

不能。官方分包概览同时列出Fixed Price/Time and Material，但明确resource/non-stocked场景不支持Fixed Price，work-based subcontract lines当前也不支持。[S1] 应按目标部署与实际功能核验，不能从一个概念表推导全部实施路径。

该流程中，批准分包工时会按采购价记录project cost actuals；供应商发票可匹配这些实际值，验证后可Ready for Payment并转会计/AP处理。[S1] 这些不是银行付款，也不自动证明外部客户对项目成果的合同验收。

若采用其他SOW系统而Project Operations只汇总项目成本，官方也描述可处理不引用其subcontract的vendor invoices。[S2] 组合模式仍需验证映射与适用部署，不是本研究已经实现了现成连接器。

### Q2：SAP供应商把Characteristic标完成，Oracle报了80%工作进度，Agent能直接付钱吗？

不能。Fieldglass中供应商标完成后买方还要review/approve；auto-invoicing适用已完全批准的Characteristic、timesheet或expense sheet，之后发票可导出AP。是否自动生成由买方配置。[S3][S4]

Fieldglass还有可由UI/upload/AP集成更新的Mark as Paid记录，所以要保留状态来源和对应AP付款事实；不能把人工标记当新的付款指令或独立银行回执。[S4]

Oracle26D对应的是特定complex-work进度付款PO：工作确认经批准后自动生成receipt，支撑发票三方匹配；启用Pay on Receipt的supplier site还可触发self-billed invoice。[S5] 报进度、批准、收货、生成发票和实际付款分别成立，不能假定任何普通服务PO都有该功能。

### Q3：异步ERP同步缺了几行，先确认发票再补齐，会不会更快？

不应以吞吐换完整性。Microsoft12月14日文档针对Integrated with ERP的async dual-write提供scheduled auto-matching/confirmation：Finance10.0.51+、Project Operations4.175.X.X+；feature启用后每五分钟检查，需所需actuals/全部invoice lines齐备且匹配才确认。[S6]

**五分钟是调度间隔，不是p95/SLA或端到端付款承诺。** 缺行时应显示等待数据，不重复创建发票来“修好”。

另外既有vendor invoice文档对Dataverse subcontract流程规定PM验证参数及Finance/AP创建来源。[S2] 新异步feature说明的是其适用流程的数据齐全/确认时机；项目需核对部署、参数、授权与feature组合，不能据此取消所有PM/交付验收，或从聊天直接在Dataverse创建供应商发票。

## ③ 🧭 直观可视化图解

先问谁管理专业服务验收，而不是把商品到货套到所有服务。

```mermaid
flowchart TD
    A["采购CRM实施/客服服务"] --> B{"业务权威"}
    B -->|项目分包/成本| D["Project Operations + 适用Finance/AP"]
    B -->|外部服务SOW/人员| F["Fieldglass Services"]
    B -->|Oracle进度采购PO| O["适用Work Confirmation"]
    D --> G["范围/版本/工时或里程碑/授权验收"]
    F --> G
    O --> G
    G --> I["完整发票匹配/批准与AP"]
    I --> P["原始付款结果/对账"]
```

工时批准、交付验收与财务匹配各有责任人。

```mermaid
flowchart LR
    C["获批SOW/分包/PO及预算"] --> E["工时/交付证据/进度申报"]
    E --> A["授权PM/买方验收"]
    A --> R["项目actuals或service receipt"]
    R --> V["供应商发票与完整行/actuals匹配"]
    V --> AP["财务/AP与付款批准"]
    AP --> P["付款系统回执"]
    P --> S["供应商状态/项目成本/审计对账"]
    Agent["Agent准备材料/解释异常"] --> E
    Agent --> V
```

异步行未齐时不宣称整票已确认/已付。

```mermaid
sequenceDiagram
    participant Supplier as 服务商
    participant Buyer as 授权买方
    participant ERP
    participant Sync as 同步/匹配控制
    participant AP
    Supplier->>Buyer: 工时/交付或进度证据
    Buyer->>ERP: 按合同与角色批准适用工作项
    ERP-->>Sync: 发票/行/actuals异步到达
    Sync->>Sync: 检查所需数据齐全与实际匹配
    alt 缺行/缺actuals/有差异
        Sync-->>Buyer: 明确等待或需验证，不重复建票
    else 满足适用流程条件
        Sync->>ERP: 确认/Ready for Payment等原状态
        ERP->>AP: 经批准应付流程
        AP-->>ERP: 原付款状态
        ERP-->>Supplier: 如实状态，非模型推测
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 方案 | 最适用 | 接入成本/生态 | 风控与运行边界 | TCO |
|---|---|---|---|---|
| Project Operations + Finance | 项目资源/分包成本与财务集成 | 分包/项目/actuals、AP、dual-write及验证 | 部署与Fixed Price/work-based限制；成本actual≠付款 | 应用/集成、同步监测、PM/财务异常 |
| Fieldglass Services | 供应商SOW与外部人员服务采购 | SOW/Characteristics/worker/time/expense、AP导出 | 供应商完成非买方批准；自动开票依配置；paid来源可不同 | 平台/连接、供应商引导、验收/AP运营 |
| Oracle26D Work Confirmations | 已有适用进度付款采购 | 进度schedule、批准规则、receipt/Pay on Receipt | 特定PO/feature；进度申报不等invoice或cash | Procurement/AP、实施、批准与对账 |
| 多系统组合 | 采购、项目成本与财务已有分工 | 明确对象/版本/角色/事件/付款ID映射 | 不宣称开箱即用；同一工作项不重复invoice/付款 | 多系统许可与维护、数据完整性/恢复 |

许可/服务费需按客户合同核验；未给出统一公开单价或主观速度排名。内部PM工时批准不自动替代任何另有约定的客户交付验收。

## ⑤ 🧪 验收证据、成本与7-Card

```text
计划：固定价部署不支持/服务商完成未批/重复work item
      /async缺行/跨项目actuals/错币种/paid标记来源/重复AP传输
TCO = SOW/项目/采购/AP平台 + 供应商与身份接入 + 事件映射/完整性
    + PM/买方验收 + 财务匹配/付款恢复 + 支持
验收率、发票差异率、处理p95、付款耗时、节省：not_measured
```

可解释的合成例：批准100小时×采购单价50=5000成本单位，只说明示例project cost计算，不证明客户已验收、发票已付或利润5000。无真实金额/用量。

[H5三场景](../reports/2026-12-21-commerce-selection/service-procurement/workbench.html)覆盖部署不支持、供应商完成未批准、异步缺行；[七卡](../reports/2026-12-21-commerce-selection/service-procurement/index.html)为准备度，不画虚构时延柱。

**当日能力跟踪**：scheduled auto-matching文档更新于12月14日，明确版本、async模式与五分钟完整性检查。[S6] 这是值得落地核验的可靠性能力，不是本班当日新发布、已部署或付款加速实测。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 定义SOW/分包/PO、项目成本、验收与付款各自权威。
- [ ] 按实际部署验证Fixed Price、work-based/quantity-based适用性。
- [ ] 工时、交付/里程碑与进度使用真实工作项/版本。
- [ ] 供应商申报和买方批准分开；模型不替代验收人。
- [ ] 项目、分包行、角色、费率/单位、币种精确关联。
- [ ] 不将project cost actuals当发票付款。
- [ ] Auto-invoicing与AP导出按实际买方配置。
- [ ] Oracle进度PO/feature及Pay on Receipt先决条件验证。
- [ ] Fieldglass paid标记记录来源/原AP付款，不重复付。
- [ ] Async双写检查行/actuals完整性与幂等业务键。
- [ ] 新scheduled feature版本/参数/PM验证组合经测试。
- [ ] 调度等待不误报成功，也不重复建票/重复传AP。
- [ ] 成本反转/重记、应付与实际资金分别对账。
- [ ] 真实工时/验收/发票/付款与生产验证另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Project Operations分包/部署限制](https://learn.microsoft.com/dynamics365/project-operations/pro/subcontracting/managing-subcontracts-overview)
- [S2 Vendor invoice来源/验证/成本](https://learn.microsoft.com/dynamics365/project-operations/procurement/vendor-invoicing-concept-and-creation)
- [S3 Fieldglass服务流程](https://learning.sap.com/courses/procuring-services-using-sap-fieldglass/exploring-the-services-workflow_e82f0dd0-6342-4555-937f-70b2146f92c1)
- [S4 Fieldglass发票/AP/paid记录](https://learning.sap.com/courses/procuring-services-using-sap-fieldglass/managing-services-invoices_f910678a-57cc-4b81-809c-1625d23984ba)
- [S5 Oracle26D工作确认](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/how-you-create-work-confirmations-for-purchase-orders-with-progress-payments-schedule.html)
- [S6 Async完整性与scheduled确认](https://learn.microsoft.com/dynamics365/project-operations/pro/subcontracting/automatically-match-confirm-subcontract-vendor-invoices-schedule-async-dual-write-mode)

AI辅助方案研究，无真实员工/服务商数据或财务操作。
