# 寻源 Agent：供应商可以参与报价，不代表已经能生成采购文档

[English](procurement-agent-supplier-sourcing-spend-eligibility-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/study.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未操作供应商资料、问卷、批准、授标、PO 或付款。商业 KPI/时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：Agent 找到新的办公 IT 部署服务供应商，收集 RFQ 响应并建议授标；不能把门户注册或统一 Qualified 标签当成创建采购承诺的权利。

Oracle **26D** 的具体边界：**Prospective supplier** 可参与资格评估及协商，但采购文档需要 **spend authorization**；供应商经理批准未完成时，授标可停在 **Award Completion in Progress**。[1]

- **Oracle Procurement**：Prospective、spend-authorized、award 与采购文档状态分别保存。[1][2]
- **SAP Ariba process qualification**：读取准确 commodity/region/department 资格和原生 event eligibility。总体 Qualified 可能仅代表一项已批；未过期资格续审期间也可能显示 In Qualification 而仍能参与。[3]
- **Coupa CSP**：Onboarding 形成供应商 business profile，后续互动取决于买方配置，不是跨买方授标或支出许可证。[4]

**版本/动态**：Oracle 来源为 **26D**；SAP 课程明确适用 **process-project qualifications**，非所有 legacy 流程。Coupa 渲染正文最后更新为 **2026-07-17**。这些不证明 1 月 1 日上线、目标租户配置或价格；未核验同日发布。

## 2. 业务与架构师问答

### Q1：Agent 应把所有未完成批准供应商都挡在 RFQ 之外吗？

不应普遍如此。Oracle 明确允许 prospective supplier 查看/响应协商并参与 qualification，支持分阶段准入，不必为基础寻源先索取全部财务字段。[1]

Oracle 将 prospective 与 spend-authorized registration 分开，资料字段可配置 enabled 或 required。选更严格表单、填完字段，都不等于供应商经理最终批准。[2] Agent 可以建议适当获准 onboarding route，不能自行提升业务关系。

授标时核对目标采购输出和当前授权。Oracle 说明 prospective supplier 的 spend request 被拒后，negotiation 回到此前 award 状态。未收到邮件也不代表没有进展：通知发原始 spend-authorization requester，其他授标参与人可能需读取权威状态。[1]

### Q2：SAP 总体 Qualified，覆盖本服务和本地区吗？

不覆盖所有范围。官方 process-project 课程说明，具体资格按 commodity、region、department 组合区分；只要至少一项 qualification/requalification 已批准，总体即可显示 Qualified。[3] 具体品类寻源需要适用资格，不只看 supplier header。

反向误判也存在：未过期资格续审期间，状态变成 In Qualification 或 Pending Qualification Approval，仍可能有权参加要求资格的 sourcing event；续审被拒则失去该资格，被 disqualified 后重审又有不同限制。[3]

应使用原生范围内 eligibility 和当前项目事实，不能做统一 `status == Qualified`，既放行错误范围又误拒合法未到期续审。Agent 解释适用性，供应商/品类经理按配置策略决策。

### Q3：完成 onboarding 后，Agent 就能下单并付款了吗？

不能。Coupa 指南说明功能/互动取决于供应商设置与买方配置；CSP 账户可不经邀请创建，基本 profile 完成不证明每个买方均已接受该关系。[4]

Oracle 还允许关闭自动 site assignment，改人工创建；应核验实际 supplier site/assignment 和目标业务上下文，不能认为 spend-authorized 就表示所有下游文档已就绪。[2]

区分供应商联系人、内部 requester、supplier manager、品类/授标审批人、采购执行者。PO 绑定正确供应商/site、采购范围、选定报价/条款、金额/币种与获准预算。注册附件是证据，不是绕审批指令。

Agent 应准确报告“可寻源”“待支出授权”或“采购文档已创建”。结果不明时读原授权/授标及文档，再决定是否重试；这些状态都不授予任意转账权，也不证明已付款。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 找到办公 IT 服务新供应商] --> B{下一步业务动作}
    B -->|收集 RFQ| C[核验寻源资格与联系人范围]
    B -->|授标或创建 PO| D[核验所选条款与支出权]
    C --> E[取得有来源供应商响应]
    E --> D
    D --> F{平台特定就绪}
    F -->|Oracle prospective| G[供应商经理支出批准待办]
    F -->|SAP qualification| H[适用范围及续审资格]
    F -->|Coupa CSP| I[实际买方配置与采购策略]
    G --> J[当前获准 supplier site 和授标]
    H --> J
    I --> J
    J --> K[创建支持的采购文档并读回执]
```

```mermaid
flowchart LR
    S[供应商注册与响应] --> A[Agent 寻源建议]
    A --> C[控制面<br/>Supplier Site 寻源范围 资格 支出批准]
    C --> O[Oracle 26D<br/>Prospective 与 spend-authorized]
    C --> P[SAP Ariba<br/>范围内 process qualification 和 event eligibility]
    C --> Q[Coupa CSP<br/>Supplier profile 与买方配置]
    O --> D[数据面<br/>批准 授标 采购文档]
    P --> D
    Q --> D
    D --> R[供应商确认与后续财务记录]
    R --> V[商业状态对账]
    V --> C
```

```mermaid
sequenceDiagram
    participant B as 买方
    participant A as 寻源 Agent
    participant C as 采购控制
    participant S as 供应商平台
    participant M as 供应商或品类经理
    participant P as 采购后端
    B->>A: 寻源办公 IT 部署服务
    A->>C: 供应商及目标寻源范围
    C->>S: 读取真实寻源与 qualification eligibility
    S-->>C: 适用范围与关系状态
    A-->>B: 比较合格供应商响应
    B->>C: 批准选定响应与授标意图
    C->>M: 取得必需 spend/qualification 批准
    M-->>C: 当前有权决定
    C->>P: 按真实 supplier site 创建获准文档
    C->>P: 读取原结果和采购文档
    C-->>B: 寻源 批准 文档 支付状态分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Oracle Procurement 26D | 既有 sourcing-to-purchasing，分阶段关系 | Prospective 可投标，采购文档需 spend authorization；site assignment 可配置 | 供应商经理及品类/采购控制 | 合同 Procurement、注册复核、资格/授标和文档集成 |
| SAP Ariba process qualifications | 品类/地区/部门资格管理 | 总体状态不证明适用；未到期续审与 disqualified 重审不同 | Process 配置与原生 sourcing eligibility | Sourcing/SLP 合同、问卷、范围状态和经理复核 |
| Coupa Supplier Portal | 既有买卖连接和资料维护 | Supplier account/profile 不是普遍买方批准 | 买方设置和真实 P2P 配置为准 | Portal/P2P 合同范围、资料/连接支持和采购流程 |
| 受控采购 Agent | 多系统解释与就绪协同 | 团队负责状态映射、身份范围、批准与未知恢复 | 既有 ERP/寻源为记录源，没有通用 onboard-and-pay 工具 | 模型、适配器、状态/观测、复核和异常 |

未核验数字厂商费或通用 `official_list_price`；比较完整获准寻源到文档流程，不只看门户表单完成。

## 5. 指标计划与可视化学习

计划案例：prospective 赢得建议、支出批准待办/拒绝、总体 Qualified 仅指其他品类地区、未到期续审仍合格、缺 site assignment、采购文档响应未知。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确寻源/支出资格和 supplier-site 范围 | `null` | `not_measured` |
| 获批授标到文档时间、重复 PO、P95 | `null` | `not_measured` |
| 统一每供应商 onboarding 价格 | 未核验 | 不是 `official_list_price` |
| 案例与运营预算 | 架构示意 | `synthetic` |

`C_supplier = 入口/模型 + 范围资格 + 供应商经理复核 + 寻源采购集成 + 对账`。Onboarding 投入、采购承诺价值和实际供应商付款分别核算。

[交互 H5](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/study.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/index.html)。

## 6. 商业上线检查表

- [ ] 分离 supplier profile、寻源资格和 spend authorization。
- [ ] 允许文档支持的 prospective 寻源，不虚构通用采购权。
- [ ] 读取准确品类/地区/部门资格及原生 eligibility。
- [ ] 不用简单 header-status 拒绝未到期续审。
- [ ] 联系人、经理、买方和执行权限分开。
- [ ] 保留选定 RFQ 响应和当前商业条款。
- [ ] 核验 supplier site/assignment 与真实买方配置。
- [ ] 取得必需供应商经理和授标/预算批准。
- [ ] 不只靠一位邮件接收人跟踪 pending/rejected。
- [ ] 报告承诺前读取实际 PO/协议输出。
- [ ] 重复授权/建文档前对账原尝试。
- [ ] 就绪状态不当付款权限或资金回执。

### 官方证据

1. [Oracle 26D prospective supplier 与授标完成](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/prospective-suppliers.html)
2. [Oracle 26D registration/site-assignment 配置](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/options-to-configure-supplier-registration.html)
3. [SAP process qualification 状态与 event eligibility](https://learning.sap.com/courses/managing-supplier-qualifications-and-miscellaneous-processes/recognizing-the-supplier-qualification-status-flow-in-process-projects)
4. [Coupa CSP onboarding 与买方配置](https://docs.coupa.com/en/supplier-documentation/coupa-for-suppliers/the-coupa-supplier-portal-or-csp/how-to-use-the-coupa-supplier-portal-for-the-first-time)

AI 辅助综合。Coupa 静态抓取显示不支持浏览器，已在隔离标准 Edge 阅读官方正文。未使用供应商资料或交易，目标配置须采购/品类与平台负责人验证。
