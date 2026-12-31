# 差旅费用导入 Agent：改默认归属规则，不会修复已有订票费用

[English](business-travel-agent-expense-import-assignment-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/study.html) · [SVG](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未导入、改派、审批费用或付款。KPI：`null / not_measured`。

## 1. 执行选型结论

**场景**：助理替同事订商务行程，导入后费用落在助理或共享处理人名下。Agent 负责辨识和提出修复，不把费用owner当旅客、付款人或有权改票者。

- **Perk native travel expenses** 区分 `Draft` 与 `Travel draft`：前者可供员工管理提交，后者仅 travel spend processors 可见/管理。[1][2]
- Perk booker-first/traveler-first 分配策略只影响**新bookings**；旧记录要经processor复核改派。Group booking 仍归booker，不能机械取第一位旅客作全组owner。[1]
- **Ramp expense policies** 对transaction review与reimbursement approval区分路由；修改策略只影响未来transactions，不改变existing/pending。[3] 这不是Perk import设置的同名API。

选“原生导入+Agent差异建议+获授权的逐记录修复”，而非改一次全局设置就宣布历史修好。本专题聚焦**导入粒度、记录归属、可见性与配置切换**，不重复一般的行程审批/报销到账阶段。

**证据时点**：Perk公开article JSON有2026-10-26/09-28更新元数据；这是文档维护，不是功能发布日期。HTML返回403后读官方公开article API正文，未访问账户或员工数据。未核验1月1日新发布或具体租户plan资格。

## 2. 业务与架构师问答

### Q1：一个booking总是一条属于traveler的expense吗？

不是。Perk 对即时card付款每booking单条expense；periodic billing按invoice **每line**建expense，booking fee也可能独立。因此booking、invoice、line、card transaction与expense不是一对一。[1]

默认先booker，找不到才traveler，再由公司travel spend processor兜底。替代策略适用于文档所列travel-provider/lodge-card情形，先traveler再booker；**group bookings不走该替代规则，仍归booker**。多人invoice还可能按first traveler found分配，这只是原生匹配规则，不是财务授权结论。[1]

Agent 应先保公司、booking/invoice/line reference、booker/traveler与付款类型，再提候选owner；不据相同邮件域或姓名自动跨公司合并。多候选/无法匹配交processor。

### Q2：把Employee改对，员工就能看到并提交？

还要看import status。`Travel draft` 只给processor；若让员工管理，应使用文档规定的Draft模式。Processor在本公司可查看全部travel expenses，并可改派、编辑、删除、代表员工提交；这不是任意Agent或所有员工的全局权限。[1][2]

Agent工具身份按公司与任务缩小读取，只生成差异和理由。改变record visibility或代提交需授权processor确认，不能为修一笔数据把所有记录或全局权限开放。

Perk更换assignment strategy只对新bookings；旧费用需另核。Ramp修改expense审批策略也只适用于未来transactions，现有/待处理不受影响。[1][3] 发布成功不等于backlog被重跑；先列清受影响记录，逐条保留修复receipt。

### Q3：编辑费用、匹配公司卡，等于改票或应给员工打款？

Perk明确：费用里的修改**不影响travel booking本身**。[2] 换expense Employee不是改旅客姓名、取消酒店或转移机票；这些商业动作另走原生booking渠道与批准。

支付/账单模型也要保留：即时集成公司卡可匹配交易，一笔交易多invoice可能要人工multi-match；periodic billing可按line导入且无集成card transaction。不要因无card-match就创建员工现金报销。[1]

VAT缺失可能是公司Enable tax未启用、无匹配税率或不适用country，不能默认为税额零或可抵扣。未出具的draft invoice可能尚无PDF附件。[1]

Ramp路由可区分transaction/reimbursement、out-of-pocket/mileage；部分entity/accounting等条件仅Plus，金额/用户角色条件不受同一限制。[3] Native separation-of-duties需由business owner启用并核fallback，Agent不能靠给自己加approver来取得批准；最终review/export与付款保持独立。

## 3. 三张架构图

```mermaid
flowchart TD
 A[订票费用归属异常] --> B{公司和booking invoice line可对应}
 B -->|未知或多候选| C[Travel spend processor复核]
 B -->|可对应| D{Draft还是Travel draft及native策略}
 D --> E[列owner 可见性和backlog差异]
 E --> F[授权processor批准逐记录修复]
 F --> G[读回expense和审批路由]
 G --> H[改票 退款 付款均另行批准]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 I[公司 员工与代理任务范围] --> A[Agent归属和粒度建议]
 A --> H[Processor与财务审批]
 end
 subgraph DP[数据面]
 B[Perk booking invoice与card数据]
 P[Perk native expense import与状态]
 R[Ramp原生transaction reimbursement路由]
 E[逐记录expense回执和review]
 end
 B --> P --> A
 H --> P --> E
 H --> R --> E
 E --> F[财务export和付款独立流程]
```

```mermaid
sequenceDiagram
 participant A as 费用归属Agent
 participant P as 授权Processor
 participant N as Native expense系统
 participant F as 财务
 A->>N: 读公司 booking invoice line与status
 A->>A: 按实际策略找owner并识别backlog
 A->>P: 建议改派或可见性修复
 P->>N: 批准后执行受支持记录操作
 N-->>A: Expense owner和状态receipt
 A->>N: 读回路由与原booking未被更改
 P->>F: 按原生流程提交review或export
 F-->>A: 财务结果而非新现金报销授权
```

## 4. 多平台路径与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Perk native import + processor | 已用Perk travel/spend的归属修复；中 | Draft可见性、line粒度、group例外、策略只管新单 | 公司processor控制；不推定有公开expense-write API | booking/expense line、匹配/改派、review分钟、许可 |
| Ramp native expense policy | 已在Ramp的transaction/reimbursement审核；中 | Future-only策略；Plus条件；职责分离配置 | 有资格管理员维护policy；审批人独立 | 卡/费用记录、workflow、Plus许可与运营 |
| 自建跨系统Agent | 多来源差异清单和受控handoff；高 | 不混淆owner、payer和traveler；未知保留 | 企业负责身份映射/适配器，原生记录作事实 | 模型/检索、每import case、readback、人工 |

不声称两产品有同构import/API或费用模块资格；部署前核实际功能、版本和地域。`official_list_price=null`，未验证统一单价。每booking多expense的真实fanout须测量，不能拿订票数直接当review量或推算节省。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/index.html) · [学习页](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/study.html) · [SVG](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/architecture.svg)

合成例覆盖：助理booker、外公司traveler、group booking、多人invoice、periodic fee line、Travel draft员工不可见、改策略后的旧记录、无card data、VAT未映射。仅验证差异与handoff，不提交/删除真实费用。

未来授权试点才测owner误派、越权可见、line漏/重复、card匹配与review时间。当前分子分母、成功率、时延与节省为 `null / not_measured`。学习页预算 `volume * (primary + operations)` 只规划，不是报销金额；未知不变零，勾选不授权改派、提交或付款。

## 6. 上线清单与官方证据

- [ ] 保公司、booking/invoice/line/expense与支付类型的真实映射。
- [ ] 检查booker/traveler/processor策略与group例外，不以owner代替payer。
- [ ] 核Draft/Travel draft可见性；不为修单扩大全公司数据访问。
- [ ] 新策略与历史backlog分开执行，获准逐条修复并读回receipt。
- [ ] 不将expense编辑当改票；无card data、PDF或VAT时保留未知。
- [ ] 区分transaction审核、员工reimbursement与原生财务export/付款。
- [ ] 核plan/地区/真实API与职责分离；本次研究不执行任何业务写入。

官方正文检索日期：2027-01-01 BJT。

1. [Perk Travel booking expenses：官方公开article API正文](https://support.perk.com/api/v2/help_center/en-us/articles/22004055638172.json)
2. [Perk Travel spend processor：官方公开article API正文](https://support.perk.com/api/v2/help_center/en-us/articles/22004060444444.json)
3. [Ramp expense review policies：类型、条件、future-only与职责分离](https://support.ramp.com/setting-up-expense-review-policies-for-transactions-and-reimbursements/)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非真实expense导入、税务判断或付款验证。
