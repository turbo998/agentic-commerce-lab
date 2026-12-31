# 采购审批 Agent：两个审批名额，不证明两个不同的人完成复核

[English](procurement-agent-approval-quorum-actual-human-actors-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/study.html) · [SVG](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未发审批、改策略、award、下PO或付款。指标：`null / not_measured`。

## 1. 执行选型结论

**场景**：采购Agent拟供应商award，企业要求“采购与财务两名不同人员复核”。不能只看流程显示两名approvers或Require multiple=2就执行商业动作。

- **Ramp Require multiple（Beta）** 对重复直接/组内同一个人只计一次，但**共享delegate可满足多个selected approvers**；文档明说计数不保证不同的人各自点击。[1]
- **Power Automate groups** 一位组员可代表整组。Everyone针对两个group需各组有代表同意，不等于每位组员审批，更未证明跨重叠组的实际不同人约束。[2]
- 若业务必须distinct humans/roles，应选可保留原生响应与可信actual-actor证据的路径；不能可靠核验则停在人工作业，不让LLM补票。

原生workflow决定其审批状态，企业额外控制面核对**批准的请求版本、角色、实际响应人和商业权限**。这不是改造厂商计数算法，也不是模型的“同意”可代替员工授权。

**资格/日期**：Ramp Require multiple、Randomly assign、Assign approver是Beta，approval matrix是Alpha，不能当全部租户GA；delegate为Plus能力。[1][3] Power Automate须核实际连接/许可与组织配置。未核验1月1日新发布或真实租户测试。

## 2. 业务与架构师问答

### Q1：Require multiple和Everyone must approve为什么不等于双人？

Ramp的阈值范围为2–99，最低数受实际可审批selected approvers数量约束；同一人直接加入又在group中不重复计。但共享delegate的语义不同，不能用名额数当独立响应人数量。[1]

Power Automate的Everyone在个人分配时等全部assigned同意，任一拒绝可结束为拒绝；group分配则一人代表group。First to respond与Custom responses又是不同终止条件。[2][4]

建议将企业“双人”写成：当前request revision下，取得足够的**不同可信actual actors**，且满足采购/财务角色和职责分离，全部在批准金额/币种/供应商范围内。此为企业控制要求示例，不宣称厂商原生自动实现；group成员重叠/同一delegate的具体运行需测试。

### Q2：Assigned to或随机owner，是否只有这个人能批？

Ramp Randomly assign给task一个owner，但其他eligible pool成员仍可审批。Assign approver先让指定的人选择后续审批人，**选择动作不等于批准**；其他所选destination groups的合格人员仍能完成后续approval。[1]

Ramp delegate覆盖该delegator的多种审批类型，不能只限制为expense而排除procurement；新增/移除delegate会影响existing/pending与future chains。[3] 这与普通expense policy只影响未来transactions的规则不同。[5]

Agent不能把“请A处理”当系统剥夺其他合格人的权限，也不能让requester/Admin自动代做只分配给指定人的assignment task。运行时读取实际状态和delegate关系，保留谁代表谁，而不是只存展示owner。

### Q3：怎样接到真正award/PO执行，且不把通知当批准？

控制面绑定company、request revision、供应商、金额/币种、审批规则版本、required roles、native approval ID与实际响应。Agent只读本任务批准上下文并拟建议，提交/修改政策需获授权人员独立批准；模型和工具身份不是human actor。

Ramp activity显示delegate代表original approver；本次文档未证明公开API返回了足够的不可混淆actor字段。若系统不能提供可信审计标识，就人工补核，不把同名姓名或模型生成的“approved”计票。[3]

Power Automate可保留原生Responses/Outcome，但group approval不支持Teams通知；支持mail-enabled M365/security groups，group需允许外部发件人邮件通知。[2][4] 缺Teams提醒既不是拒绝也不是同意；通知、原生approval、企业distinct-actor条件、最后业务工具执行receipt分开。

请求金额/供应商/版本改变时，重新核本次授权，不复用旧同意。审批通过也不自动赋予银行付款权；未知商业执行结果先读回，不重发award/PO。

## 3. 三张架构图

```mermaid
flowchart TD
 A[Agent拟供应商award] --> B{当前版本与原生审批已完成}
 B -->|未完成或拒绝| C[等待或人工处理]
 B -->|完成| D{实际actor与角色证据足够}
 D -->|未知或不满足双人| C
 D -->|满足企业政策| E{商业工具执行权限另核}
 E -->|无| C
 E -->|有| F[受支持执行并读回receipt]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 R[请求版本和采购财务政策] --> A[Agent拟审核任务]
 A --> G[可信actor角色与职责分离门禁]
 end
 subgraph DP[数据面]
 P[Ramp原生quorum delegate和activity]
 M[Power Automate原生个人或group审批]
 B[获授权的商业业务系统]
 O[执行回执]
 end
 A --> P --> G
 A --> M --> G
 G --> B --> O
 O --> H[批准与执行分别对账]
```

```mermaid
sequenceDiagram
 participant A as 采购Agent
 participant W as 原生审批系统
 participant H as 合资格人员
 participant C as 企业权限控制
 participant B as 商业系统
 A->>W: 获准提交当前request revision
 W->>H: 原生任务或delegate请求
 H->>W: 实际响应
 W-->>C: 原生状态与可用审计证据
 C->>C: 核actual actors角色版本及执行权限
 C-->>A: 未知则人工而非自动补票
 C->>B: 条件满足后受支持执行
 B-->>C: 独立业务receipt
```

## 4. 选型矩阵与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Ramp native approvals | 已用Ramp采购/费用的原生路由；中 | Multiple Beta与shared delegate；assignment非独占授权 | 原生policy管理员与eligible users；Plus delegation | 许可、request/steps、activity复核、人员分钟 |
| Power Automate individual assignments | 跨M365与业务工具的明确人员审批；中 | Everyone/First/custom条件不同；需原生响应与工具权限 | 有权maker/connection与审批人分开 | flow/connector许可、runs/actions、等待与运营 |
| Power Automate groups | 需要某团队代表，而非每位成员；中 | 一人代表组；重叠成员、通知与mail限制 | mail-enabled group管理员/成员 | flow、group维护与异常通知 |
| 企业actor校验层 | 明确distinct humans/roles要求；高 | 依赖可得可信audit；缺证据就不能自动执行 | 企业拥有政策与身份/业务映射，非LLM裁决 | audit/readback、每case校验、人工补核 |

不把“要求两名不同人员”与本地checkbox数量混为一谈，也不把审批等待视为模型时延。`official_list_price=null`；未核验统一金额、节省或办理SLA。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/index.html) · [学习页](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/study.html) · [SVG](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/architecture.svg)

合成例覆盖：同人直接+group、共享delegate、两个group重叠、随机owner外另一eligible approver、Assign approver仅选人、pending后delegate变更、request revision变化、无Teams通知。只核证据路由，不触发真实审批。

未来授权试点才测actor/角色证据缺失、错误放行、人工时间、native状态与执行receipt差异；当前全部分子分母、率、时延和节省为 `null / not_measured`。预算 `volume * (primary + operations)` 仅规划；勾选学习步骤不产生任何真实批准。

## 6. 上线清单与官方证据

- [ ] 定义要“组代表、名额数”还是“不同actual humans+roles”，不混用。
- [ ] 核Beta/Alpha/Plus、许可、group类型、native步骤兼容性与通知限制。
- [ ] 绑定请求版本、金额/币种、供应商和政策；修改后重核授权。
- [ ] 记录actual actor、代表谁及trusted audit来源，不以姓名/消息/LLM结果计票。
- [ ] 测试shared delegates、重复/重叠组、pending变化与职责分离。
- [ ] Agent不能自行改policy、填充approve或取得付款权；缺证据转人工。
- [ ] 原生审批、企业政策满足与业务执行receipt独立保留；未知结果先读回。

官方正文检索日期：2027-01-01 BJT。

1. [Ramp approver assignment与Require multiple counting](https://support.ramp.com/assign-approvers-in-workflows/)
2. [Power Automate group approvals](https://learn.microsoft.com/en-us/power-automate/group-approvals)
3. [Ramp Plus delegates：范围、pending与activity](https://support.ramp.com/delegate-approvers/)
4. [Power Automate all-assigned approval行为](https://learn.microsoft.com/en-us/power-automate/all-assigned-must-approve)
5. [Ramp expense policy与职责分离、future-only规则](https://support.ramp.com/setting-up-expense-review-policies-for-transactions-and-reimbursements/)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非真实授权/双人控制有效性证明或法律合规结论。
