# 应付控制变更 Agent：发布付款审批规则，不会重排所有在途审批链

[English](b2b-agent-payment-release-policy-cutover-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/study.html) · [SVG](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未修改policy、撤回审批、release或付款。KPI：`null / not_measured`。

## 1. 执行选型结论

**场景**：财务希望加强付款前复核，并覆盖已有待付款。Agent应先区分**policy definition、当前approval instance、bill approval、payment release及真实付款**；不能发布规则后宣布backlog全部受控。

- **Ramp Plus payment release**：Draft bill提交时用当时live policy；already awaiting release保留旧chain；对pending bill approval的部分未发起payment，保存时有**默认不勾选**的可选更新。[1]
- **Oracle Financials26D**：Withdraw取消pending workflow/notifications，Resubmit仅在文档所列状态或已批准票据的特定属性变更下可用；不是通用“重跑最新policy”API。[2][3]
- **D365 Finance & Operations**：activation conditions是workflow选择条件；无匹配用default，只有一种配置时不受这些条件限制。不能把“不匹配”当拒绝业务。[4]

选**按实例阶段制定cutover清单、获批处理、读回实际chain**。本专题不重复bill创建、funding/ERP export/到账，也不把审批名额当distinct-human验证。

**资格/日期**：Ramp为Plus且需实际tenant权限/功能；Oracle pin26D；D365为当前通用workflow properties文档，不将其扩大成所有running-instance版本迁移规则。未核验1月1日新发布或真实租户控制生效。

## 2. 业务与架构师问答

### Q1：打开Require additional approval，就覆盖所有付款吗？

不是。Ramp符合资格的ACH、check、wire、international、card仍需看分支；branch无release approval steps时，bill approval后可自动release。Off-Ramp付款、全额vendor credit及direct debit matches不走相同release approval；必需的bill approvals仍可能适用。[1]

因此Agent读取实际payment route、entity、source account、amount与current branch，不把全局toggle当每笔存在复核步骤。财务批准规则设计与exceptions；不得为“赶付款”让Agent创建无审批branch。

**中间release approval不发出付款**，final required approval才release；当前step approver才可操作。Release可指定今天或schedule date；这也不是vendor银行到账receipt。[1]

### Q2：如何分辨新规则到底影响哪些已有记录？

Ramp文档至少区分：[1]

| 当前cohort | 规则变更的已证实效果 |
|---|---|
| Draft bills | 提交时采用当时live release policy |
| Bill尚pending approval，相关payment eligible且uninitiated | 若保存时出现并选择“Also apply to bills pending approval”，可更新这些符合条件payment；默认未选 |
| Fully approved bill但payment awaiting release | 无论上述选项是否选择，仍保留existing approval chain |

启用“Require approval for policy changes”还要求至少两位active eligible policy editors；编辑者不能自批，另一个合资格人批准/拒绝后才生效，关闭该要求也需获批变更。[1]

所以分别保存proposal、policy-change approval/live确认、cohort清单、逐实例实际chain与例外。不可声称“Save完成=全部pending已更新”，也不因旧chain存在就删除原payment重建而造成重复。

### Q3：Oracle或D365能直接照搬Ramp的cutover逻辑吗？

不能。Oracle审批启动时按规则构建approver list。Withdraw取消pending工作流及open notifications，状态变为Withdrawn；不是取消invoice或银行付款。Hold是延迟approval，仍需日后Initiate，不是R34所讨论的supplier/site payment hold。[2][3]

Oracle Resubmit适用Rejected、Withdrawn、Held等所列状态；已Workflow/Manually approved的invoice，还需满足所列amount、distribution、tax或line变动条件。不能为了触发重审而虚改金额/税/行，也不以Force Approve当AI故障恢复。[3]

D365 activation/default规则仅证明选择语义，本次未证明其running实例自动切到新版本。[4] 每个平台选实际受支持操作与权限，既不编造统一`reapply_policy`，也不把一般工作流通知当实际商业状态。

Agent工具默认只读受授权entity/payment/instance，拟差异与cutover建议；policy管理员、业务审批人、财资执行身份分开。不能证明当前义务/资金状态时暂停自动化，人工核验后按原生流程处理。

## 3. 三张架构图

```mermaid
flowchart TD
 A[加强付款控制请求] --> B[核payment route及policy变更批准]
 B --> C{实例cohort}
 C -->|Draft| D[核提交时live policy]
 C -->|Pending bill approval| E[核eligible未发起与可选更新]
 C -->|Approved waiting release| F[保原chain并单独复核]
 D --> G[读回实际chain与例外]
 E --> G
 F --> G
 G --> H[独立release批准与付款receipt]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 R[财务控制目标与entity范围] --> A[Agent实例分类和差异]
 A --> P[Policy管理员与财务批准]
 end
 subgraph DP[数据面]
 M[Ramp release definitions与实例chains]
 O[Oracle26D原生approval actions]
 D[D365 activation与default选择]
 S[实际policy和实例readback]
 end
 P --> M --> S
 P --> O --> S
 P --> D --> S
 S --> T[财资独立付款监控]
```

```mermaid
sequenceDiagram
 participant A as 控制变更Agent
 participant P as Policy管理员
 participant N as Native平台
 participant F as 财务与财资
 A->>N: 读policy route和现有实例阶段
 A->>P: 拟新规则 影响cohorts及未知项
 P->>N: 获批后发布或提交policy review
 N-->>A: Live或pending-change receipt
 A->>N: 逐cohort读回实际chain
 A->>F: 未覆盖backlog与原生处理建议
 F->>N: 独立批准支持的instance或release动作
 N-->>F: 实际付款状态另行核验
```

## 4. 选型矩阵与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Ramp Plus release policy | 付款前步骤与部分pending cutover；中高 | 路由例外、默认未选、waiting chains保留；policy change review另核 | 具权限管理员/当前approver/财资 | 许可、policy cases、payment instances、readback与人工 |
| Oracle Financials26D | 已启用invoice approval的原生重审；中高 | Withdraw/Hold/Resubmit各异；不证明通用retrospective rule迁移 | 业务单元、invoice权限与原生workflow | 许可、invoice actions、exception review、audit |
| D365 F&O | workflow选择与default条件设计；中高 | 条件不是拒绝；running cutover本次unknown | Workflow owner与业务权限分开 | 许可、configuration tests、instances与人工 |
| 跨系统Agent rollout层 | inventory/cohort差异与handoff；高 | 不自造API，不把新definition当旧instance证明 | 企业拥有政策与readback映射 | 模型、每变更case、实例核验与复核 |

BILL候选Help只返回Loading，未用其搜索摘录作已证实比较。所有具体资格/地区、权限、可用API上线前另核。`official_list_price=null`；未核验统一价格或改规则节省。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/index.html) · [学习页](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/study.html) · [SVG](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/architecture.svg)

合成例覆盖三种cohort、默认未选、policy-change pending、无release-step分支、direct-debit例外、Oracle Withdraw/Resubmit不满足、D365 default路径。只核分类与readback设计，不改policy或付款。

未来授权试点才测未覆盖实例、错误重复创建、policy/live差异、review时间。当前所有率、分子分母、时延和节省为 `null / not_measured`。预算 `volume * (primary + operations)` 不计算应付款，不授予任何policy/release权限。

## 6. 上线清单与官方证据

- [ ] 定义需要覆盖的entity、payment methods、branch和已有实例，不能只看toggle。
- [ ] Policy改动获独立批准，核live而不是仅save/pending。
- [ ] 分Draft、pending bill approval、approved waiting release并记录可选更新选择。
- [ ] 读回每类实际chain，未覆盖backlog经财务单独处理，不删除重建付款。
- [ ] 按原生状态处理Withdraw/Hold/Resubmit，不虚改财务字段或Force Approve清障。
- [ ] 条件无匹配与default路径测试；未证实版本cutover保留unknown。
- [ ] 批准、release、funding与vendor receipt分开；Agent不自批或获得财资权限。

官方正文检索日期：2027-01-01 BJT。

1. [Ramp Plus Bill Pay payment release与policy cutover](https://support.ramp.com/bill-pay-payment-release/)
2. [Oracle26D How Invoices Are Approved](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/how-invoices-are-approved.html)
3. [Oracle26D Considerations for Approval Actions](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/considerations-for-approval-actions.html)
4. [D365 F&O workflow activation/default properties](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/organization-administration/configure-workflow-properties)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非真实控制覆盖、workflow迁移、付款或会计验证。
