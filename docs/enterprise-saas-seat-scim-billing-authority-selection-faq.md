# 企业 SaaS 席位 Agent：SCIM 开通、许可与账单权威选型 FAQ

**语言**：中文 | [English](enterprise-saas-seat-scim-billing-authority-selection-faq.en.md)  
**班次**：2026-12-21 · Round 4  
[H5](../reports/2026-12-21-commerce-selection/seat-provision/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/seat-provision/index.html)

## ① 📌 核心选型结论速览

**用户已创建、应用可访问、许可已分配、账单计费与现金退款是五件事。** IT采购Agent不能把SCIM成功当新增付费席位获准，也不能把停用账号当取消商业合同。

- **Entra outbound provisioning**：由scope/mapping与目标应用决定开通/停用，异步周期、失败和quarantine要回读。[S1]
- **Slack原生管理/计费**：SCIM有plan、owner/admin与token边界；self-serve Fair Billing按其规则产生账户credit，不普遍等于退银行卡现金。[S2][S3]
- **Atlassian Guard/应用**：目录、group app access和Guard Standard unique billable user不等价，Enterprise包含项不重复收费。[S4][S5][S6]
- **自建SaaS + Stripe**：quantity/proration是计费能力，不提供用户开通或企业采购批准；负proration不是自动退款。[S7]

没有真实用户、目录、授权或账单访问；商业指标 `not_measured`。

## ② 🎯 业务方与架构师 Q&A

### Q1：给应用分组增加12个用户，已采购10席，能直接开通吗？

先按真实合同和授权政策判断是否消耗预购席、是否自动增购、是否有免费/guest类型，不能用12个SCIM请求推导12个合法收费席。合成cap10、请求12仅说明至少要做容量/批准核验；不假定所有vendor按同一规则计费。

Entra先匹配/创建目标对象并记录target ID；app provisioning与许可证分配、采购付款不是同一服务。[S1] 跨系统记录采购批准/合同、分配结果、vendor使用/计费数和原invoice，失败不生成“已开通成功”。

### Q2：撤掉一个组就能立即断访问并省钱吗？

不保证。Entra target action、active映射、scope、应用支持和增量周期影响停用；服务失败/quarantine会延迟，周期频率不是撤权SLA。[S1]

Atlassian用户可由多个group获得app access，移除一个组不代表所有访问已移除。[S6] Slack不支持通过SCIM永久删除用户，只能deactivate；token生成者角色/组织安装范围也影响实际可操作对象。[S2] 财务按商业计费规则回读，不能以“API200”报告已经节省现金。

### Q3：停用/减quantity出现credit，能向财务报现金回款？

不能。Slack公开Fair Billing适用官网购买并信用卡或self-serve invoicing计划；unused-time credit用于以后费用，不直接外推到所有Enterprise合同。被邀请/SCIM用户开始计费的具体触发按路径核验，不把invite accepted和first sign-in强行统一。[S3]

Atlassian Guard Standard按组织unique billable users，不能把Jira与Confluence同一用户重复累加；Guard Premium又有独立规则。[S5] Stripe负proration不自动退款，正proration也未必立即收取；unpaid invoice下还可能产生尚未支付时间的credit，应使用实际billing mode/preview与财务策略。[S7]

## ③ 🧭 端到端图解

身份平台与商业应用/计费不是互相替代的竞争层。

```mermaid
flowchart TD
    A["SaaS席位请求"] --> B["采购/合同/可用席位核验"]
    B --> C{"目标应用"}
    C -->|Entra连接器支持| D["SCIM client与原目标开通"]
    C -->|Slack/Atlassian| E["原生权限/plan/计费规则"]
    C -->|自建SaaS| F["Entitlement服务 + Stripe等计费"]
    D --> G["账号/访问/许可/账单分别回读"]
    E --> G
    F --> G
```

用量与商业授权需要独立账。

```mermaid
flowchart LR
    R["受权用户/应用scope"] --> A["合同与采购批准"]
    A --> P["身份开通/停用任务"]
    P --> I["目标账号/访问事实"]
    I --> E["许可/权益分配与剩余席"]
    E --> B["原vendor计费数/账单"]
    B --> L["现金/credit/proration与ERP"]
```

移除访问和缩减合同分别执行，不用一键假成功。

```mermaid
sequenceDiagram
    participant Agent
    participant Approver
    participant Identity
    participant App
    participant Billing
    Agent->>Approver: 合同scope/席位/费用变化提案
    Approver-->>Identity: 对应身份操作批准
    Identity->>App: 有界开通或停用
    App-->>Identity: 真实target状态/失败
    Identity->>App: 回读其他访问来源与权益
    App-->>Billing: 实际billable口径，不由LLM计数
    Billing-->>Agent: invoice/credit/cash事实，非自动退款保证
```

## ④ 📊 平台/集成矩阵

| 层/路径 | 适用场景 | 接入成本 | 权限/财务边界 | 费率/TCO |
|---|---|---|---|---|
| Entra outbound SCIM | 多SaaS集中身份生命周期 | App mapping/scope、target匹配、logs/失败处理 | Client provisioning非所有许可证/商业合同；app-specific支持 | Entra许可、连接器/运行/运维，未测 |
| Slack SCIM + native billing | 既有Business+/Enterprise | Org/workspace与admin/owner权限、幂等 | Deactivate非permanent delete；self-serve credit不普遍等于Enterprise退款 | 实际plan/合同、credit、人工，未测 |
| Atlassian provisioning/Guard | 已有Jira/Confluence等 | Org/目录/group app access/Guard资格 | Unique Guard数不是各app席位总和；撤单组不全撤权 | Guard与app合同/周期、运行，未测 |
| 自建entitlements + Stripe | 自有SaaS按席收费 | 身份/权益/quantity与事件/账单一致 | 计费quantity非SCIM；proration非现金 | Model/tools/hosting/Stripe及人工，未测 |
| 低代码采购前端 + 上述后端 | 申请/审批体验 | Connector、scope、审计与异常 | 前端批准不替代vendor结果，工具身份不扩管理范围 | Flow/平台/审批/集成，未测 |

这不是把IdP和SaaS计费直接比较谁更便宜；它们处在互补的架构层。公开plan名称不代表本租户已获相应API权限。

## ⑤ 🧪 席位与成本验收

**合成**：同一批100用户有Jira访问，其中50也有Confluence访问；若均符合声明的Guard Standard收费条件，unique数仍100，不是150。实际合同/include/免计费规则未知时不填100账单。

```text
计划：超批准席、匹配已有账号、部分失败、其他访问group、停用与账单延迟
TCO = 身份/应用/安全附加许可 + 运行/集成 + 审批/异常 + 真正未用席位成本
账户credit、proration、现金refund分账，不把预计节省作已回款
真实开通率/撤权时间/金额/延迟：not_measured
```

[H5](../reports/2026-12-21-commerce-selection/seat-provision/workbench.html)切换超席、单group移除、credit三种场景；[七卡](../reports/2026-12-21-commerce-selection/seat-provision/index.html)不是用户身份或账单基准测试。

**当日追踪**：已读微软12月3日官方月报，App Gallery self-service onboarding等为当月能力线索，不是12月21日发布或所有连接器已认证。本轮仍用具体目标app文档和实际日志；不把Entra作为SCIM server的独立API计费与outbound SCIM client混淆。[S8]

## ⑥ 🛠️ 上线 Checklist

- [ ] 身份/访问/许可/付费数/现金分别有权威。
- [ ] 合同/采购批准与scope、plan、席位变化一致。
- [ ] 目标匹配ID与重试幂等，不能重复创建。
- [ ] App-specific group/guest/组织范围核验。
- [ ] 管理token不自动授权采购或超角色操作。
- [ ] 全部访问来源检查，不只移除一个group。
- [ ] 增量失败/quarantine/撤权未知显式处理。
- [ ] Deactivate、delete、subscription cancel不混淆。
- [ ] Guard unique数不重复累加应用用户。
- [ ] Self-serve与Enterprise合同/计费周期分开。
- [ ] Proration preview、未付invoice与credit/cash分别验收。
- [ ] 不将真实用户资料写入公开研究或LLM日志。

**官方来源，检索于2026-12-22 BJT**

- [S1 Entra outbound provisioning](https://learn.microsoft.com/entra/identity/app-provisioning/how-provisioning-works)
- [S2 Slack SCIM](https://docs.slack.dev/admins/scim-api/)
- [S3 Slack Fair Billing](https://slack.com/help/articles/218915077-Slacks-Fair-Billing-Policy)，官方索引；本次正文重定向失败。
- [S4 Atlassian provisioning](https://support.atlassian.com/provisioning-users/docs/understand-user-provisioning/)
- [S5 Guard Standard billing](https://support.atlassian.com/subscriptions-and-billing/docs/manage-your-bill-for-atlassian-guard-standard/)
- [S6 App-access removal](https://support.atlassian.com/user-management/docs/remove-product-access-for-users/)
- [S7 Stripe prorations](https://docs.stripe.com/billing/subscriptions/prorations?locale=en-GB)
- [S8 December Entra roundup](https://techcommunity.microsoft.com/blog/microsoft-entra-blog/whats-new-in-microsoft-entra-december-2026/4556459)，2026-12-03。

AI辅助商业架构研究，非实际访问、许可或退款验收。
