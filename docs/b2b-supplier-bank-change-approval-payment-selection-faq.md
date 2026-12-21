# 供应商通知更换收款账户：Agent怎样提案、审批，避免把“保存成功”当成可付款？

**语言**：中文 | [English](b2b-supplier-bank-change-approval-payment-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 25  
[交互H5](../reports/2026-12-21-commerce-selection/supplier-bank-change/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/supplier-bank-change/index.html)

## ① 📌 核心选型结论速览

**银行资料已保存、已提交、已批准、已生效/复制，以及已授权付款，是不同状态。** Agent可整理变更证据，不应把邮件/发票上的新账号自动变成付款目标；主数据批准也不等于验证了银行户主或已获放款授权。

| 路径 | 优先考虑 | 核心门禁 |
|---|---|---|
| Dynamics365 Finance | 已有AP与vendor bank workflow | create/update/受保护字段/data entity通道分别配置；proposal不自动submit |
| Oracle Fusion Procurement 26D | 供应商profile/change request | opt-in及approval rules；UI与import/REST的change-request覆盖不同 |
| SAP S/4HANA MDG | 集中治理、多下游ERP | staging→批准/active→复制分别核验，不把治理中心状态当下游资金状态 |

资料与账号仅作合成业务字段，无真实银行数据、配置变更、开户核验或付款。错误付款、审核节省、p95、费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：供应商邮件看起来真实，Agent能把新账号写到ERP，接着支付已批准发票吗？

不能仅凭来件。设计上把“请求方/原供应商/实体与site”“变更附件/原值与建议值”“可信独立渠道确认”“原系统审批”和“付款批次收款版本”分开。确认渠道不取自同一封变更邮件；日志只留受控引用与必要脱敏信息。

这是本方案的业务控制设计，不声称三个产品都自动核验户主。合法保理/factor收款也可能与原供应商名称不同，必须有相应合同/委托与批准，不能靠字符串相似度认定合法或欺诈。

待审新值不能偷偷替换当前获批值；是否继续向原已核准账户支付合法款项，按组织明确的风险/付款政策决定，不由模型擅自全量冻结或自动切换。

### Q2：已有ERP审批开关，为什么还要分别看网页、导入、API和Save/Submit？

Finance文档明确：create approval可覆盖web/data entity新记录；update网页针对选定的受保护字段，data entity update另有行为配置。导入采用Create change proposals时，非保护字段更新、保护字段成为建议值，**不会自动启动workflow，仍需提交**。[S1]

Oracle26D要启用相应feature choices并设至少一条approval rule，没有默认rules。其实现文档明确supplier import/REST不会产生这些change requests；不能从UI审批存在推出每个集成端点都有相同控制。[S2]

Oracle用户指南又区分Save保存银行变更但不提交，Submit才送change request；其他不受控profile字段可立即生效。primary/factor账户、相关附件和配置DFF也在列出的银行变更范围中。[S3] Agent连接必须逐字段/通道/权限验收，不能故意走不受控路径。

### Q3：SAP治理批准或Finance显示Approved，是否说明付款批次可以直接跑？

不说明。SAP当前实读版本为S/4HANA MDG **2025 FPS02 (Oct2026)**，change request先在staging，批准后进入active；checks由Customizing决定，validity/required-fields报错不能activate。[S4] 这不是所有银行归属/下游复制/付款规则都自动完成。

Finance还有“Approved, changes not submitted”“Approved, pending changes”，对应老记录与新提案并存；只读含Approved的文字会混淆版本。[S1]

因此付款前核对适用的供应商/实体/site、已批准银行记录及版本、实际目标账户/币种/金额与付款批准。若版本或复制状态不明，明确按政策暂停该动作/转人工，不用重试或重建记录绕开审批。银行接受/实际资金结果再另行回读。

## ③ 🧭 直观可视化图解

选现有主数据权威，并核通道覆盖。

```mermaid
flowchart TD
    A["供应商收款资料变更"] --> B{"主数据权威"}
    B --> F["Finance vendor bank workflow"]
    B --> O["Oracle profile change request"]
    B --> S["SAP MDG staging/active"]
    F --> C["字段/通道/角色与原建议值"]
    O --> C
    S --> C
    C --> V["独立核实与配置审批"]
    V --> R["实际生效/复制版本"]
    R --> P["单独付款批准与执行"]
```

请求证据、主数据治理和资金控制分层。

```mermaid
flowchart LR
    Request["邮件/附件/门户请求，非授权"] --> Agent["提取候选与受控证据引用"]
    Agent --> Verify["已知独立渠道/业务与收款委托核实"]
    Verify --> Proposal["原ERP/MDG建议值/变更单"]
    Proposal --> Approval["适当角色审批"]
    Approval --> Active["已生效银行记录/版本"]
    Active --> Replication["实际下游实体/site/复制确认"]
    Replication --> Pay["付款批次目标/范围/批准"]
    Pay --> Bank["原银行/支付结果"]
    Bank --> Audit["对账与异常，不泄露完整银行数据"]
```

审核建议值，不让未知版本进入新付款。

```mermaid
sequenceDiagram
    participant Agent
    participant Master
    participant Reviewer
    participant Pay
    Agent->>Master: 原供应商/范围/建议值与证据引用
    Master-->>Agent: 变更单/建议值状态
    Agent->>Reviewer: 独立核实与原建议值差异
    Reviewer->>Master: 按配置批准正确版本
    Pay->>Master: 读实际生效/复制的银行版本
    alt 版本/目标/批准不符或未知
        Pay->>Reviewer: 明确原因，按批准风险政策处理
    else 匹配且付款另获批准
        Pay->>Pay: 原付款执行/幂等与结果回读
    end
```

## ④ 📊 平台横向选型决策矩阵

| 平台/路径 | 场景/生态 | 接入成本 | 边界与适用范围 | TCO |
|---|---|---|---|---|
| Finance | 原有Dynamics AP | Feature/workflow、字段与data entity配置、角色 | 提案不自动submit；批准旧记录与pending新值分开 | ERP/集成/审核/付款对账，报价与实测未得 |
| Oracle26D | 原有Fusion供应商治理 | Opt-in、rules、supplier/address/site与集成通道 | UI Save/Submit不同；supplier import/REST不产生该CR | 模块/规则/通道治理/证据与运营，未测 |
| SAP MDG 2025 FPS02 | 中心治理/多下游 | 数据模型/checks/steward/active与复制 | 本页是供应商治理流程，不是银行户主验证或通用云API承诺 | MDG/ERP/复制/检查与运营，未测 |
| 多ERP业务控制层 | 统一入口与付款门禁 | 身份/事件/版本映射、证据与策略 | 不替代各ERP审批；未知状态显式处理 | 开发/事件/审计/异常与人工，未测 |

这些是治理/集成方式，不是按“AI识别率”排列的银行验证服务。文档未证明的API覆盖、许可证或账户核验能力不能当默认支持。

## ⑤ 🧪 成本与风险验收、7-Card

```text
计划：新账户/旧账户字段更新/primary或factor/附件变化
      /导入建议未提交/并发变更/批准后撤回/下游复制滞后/付款目标旧版本
业务绑定 = 供应商 + legal entity/site + 变更版本 + 生效银行记录 + 付款范围
TCO = 主数据治理/集成 + 独立核实 + 审批/证据 + 下游复制/版本
    + 付款与对账 + 客服/异常恢复
错误付款率/反欺诈效果/审核时长与成本/p95：not_measured
```

不能把“阻断一条模拟提案”算成真实避免损失，也不能把format/IBAN有效当户主归属。原账户是否继续付款须保留组织政策与批准理由，禁止模型用所谓安全默认掩盖合法业务中断。

[H5三场景](../reports/2026-12-21-commerce-selection/supplier-bank-change/workbench.html)演示proposal未submit、Oracle集成覆盖及银行版本/付款范围；[七卡](../reports/2026-12-21-commerce-selection/supplier-bank-change/index.html)为准备度，非银行/付款实测。

**当前能力跟踪**：实读Finance当前行为、Oracle26D的UI/集成边界，以及SAP当前2025 FPS02页面。它们是本班核实的当前契约，不伪称12/21新发布；同日发布专题另见Round24。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 来件/发票字段只作候选，不直接覆盖收款主数据。
- [ ] 核正确供应商、实体、site与合法受托收款关系。
- [ ] 独立确认渠道不来自本次变更邮件。
- [ ] 配置原值/建议值、maker/checker与实际审批权限。
- [ ] Finance create/update/保护字段/import行为分别验收。
- [ ] Create change proposals后的提交另行确认。
- [ ] Oracle opt-in/rules与UI/import/REST覆盖分别验收。
- [ ] Save/Submit/approved/active不混成一种成功。
- [ ] primary/factor/附件/适用DFF纳入范围审查。
- [ ] MDG staging/active/checks与下游复制分开。
- [ ] 付款前核实际银行版本/目标/金额/币种及付款批准。
- [ ] 撤回、拒绝、并发与复制未知都显式处理。
- [ ] 不绕开控制重试、拆写或重建记录。
- [ ] 原已核准账户可否继续付款按明确组织政策，不擅自切换/冻结。
- [ ] 日志脱敏、证据受控；真实银行/ERP/付款测试另行批准。

**官方来源，访问于2026-12-22 BJT**

- [S1 Finance vendor bank workflow](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/vendor-bank-account-workflow)
- [S2 Oracle26D内部变更配置](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/how-you-configure-internal-changes-on-supplier-profile-approvals.html)
- [S3 Oracle26D银行变更操作](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/internal-supplier-profile-bank-account-change.html)
- [S4 SAP MDG change processing](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/6d52de87aa0d4fb6a90924720a5b0549/103bc6366e8b43a2af4a18cc6cbbca40.html?locale=en-US)，浏览器实读，显示2025 FPS02 (Oct2026)。

AI辅助架构研究，无真实账号、银行数据或财务操作；不是法律/账户归属保证，不绘制替代服务图标。
