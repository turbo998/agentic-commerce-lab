# 企业 SaaS 客服 Agent：已续费却打不开高级功能，先查授权链，不要再收一次钱

[English](saas-paid-feature-recovery-entitlement-projection-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向企业分析/AI助手等付费功能恢复。案例 `synthetic`、业务结果 `not_measured`；未查真实客户、写权益、改flag、订阅或收费。

## 📌 核心选型结论速览

**先做只读证据诊断，再考虑获准的局部修复。** 发票/合同事实、原生功能权益、应用内投影、tenant/用户/seat权限和运行时发布开关是不同层。Invoice paid不能单独推出“这位用户现在可用全部高级功能”，更不该触发补收或全局改套餐。

以Stripe产品/订阅映射为主的SaaS，可用原生Entitlements作为商业功能授权来源，应用持久化并执行访问控制；LaunchDarkly可管理上下文/分群体验与运行开关，但它本身不替企业确认账单或买方授权。[S1]–[S4]

已有客服工作台可用Copilot Studio配受控只读工具；需复杂证据图、耐久审批与局部投影恢复时，可评估Foundry/LangGraph等专业代码路径。**模型负责诊断提案，不得到“为结单随意开功能、改产品或重收费”的通用权限。**[S5][S6]

## 🎯 Q&A：怎样把“已经付钱”转成正确而安全的恢复？

### Q1：Stripe webhook里没看到某个feature，是不是可以认定客户没买？

不能先下结论。`entitlements.active_entitlement_summary.updated`的summary最多10项，完整活跃权益要取分页列表；摘要/第一页没出现不等没有。[S1][S2] 还需确认正确付款客户、合同、feature映射、环境与应用租户，而非用email猜人。

原生Entitlement是产品功能访问事实，Invoice paid是财务事实；feature刚加到Product时，现有订阅的活跃权益在**下一计费期开始**生成。用户现在打不开可能是有效期/配置差异，不是扣款失败，也不是随便刷新缓存就能承诺修好。[S1]

### Q2：原生grant已活跃但应用缓存没更新，Agent能直接补一个永久管理员权限吗？

不能。恢复范围只应是“该客户/租户/指定feature的已证实权益投影”，保留原生关联、适用期、批准与审计；写前重读当前事实，避免把已经撤销的旧grant复活。不存在永久管理员或整组织所有功能的默认补偿。

若确需改变合同/计划或立即生效时间，那是另一笔商业变更，先preview费用/条件并取得准确批准，再核原生合同、财务和权益结果。不要为了修单个客户修改全局Product-feature映射、另建客户、重新订阅或再扣款。

### Q3：LaunchDarkly页面显示premium，为什么应用仍拿到基础体验？

SDK评估使用**本次传入的context**，不会自动从Contexts UI取全部属性，也不在SDK实例间同步属性；每次评估需提供相关、可信上下文。缺plan/tenant属性、错误flag key、初始化/评估错误或fallback都可能导致不同体验，不能全部解释成“没付款”。[S4]

运行时安全/发布开关关闭也不等于商业grant失效。客服Agent不应因已付款就强行开flag；按服务/发布责任方处理可用性和补救。付费API访问应在服务端验证权限，前端按钮显隐不是安全边界。离线/缓存/fallback行为按具体SDK与配置核验，不给所有付费用户统一放行。

## 🧭 图解：诊断分支、五层事实与受限修复

[交互式诊断与局部修复预检](../reports/2026-12-31-commerce-peer/study.html#paid-feature-recovery) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/paid-feature-recovery/architecture.svg)

```mermaid
flowchart TD
    A["已续费但功能不可用"] --> B["核actor/tenant与正确商业客户"]
    B --> C["读合同/财务和完整原生active entitlements"]
    C --> D{"当前明确有目标feature grant？"}
    D -->|未知| U["补证据，不重收费/补零"]
    D -->|无| P["核产品映射/有效期/合同；商业变更另批"]
    D -->|有| E["读本地投影、seat/RBAC、运行时flag与评估上下文"]
    E --> F{"仅投影缺失且其余允许？"}
    F -->|是，修复批准准确| R["幂等局部修复提案，执行前重验"]
    F -->|否/安全开关关闭| H["身份/运行/服务owner接管，不越权"]
```

```mermaid
flowchart LR
    C["Stripe合同/发票"] --> D["只读诊断服务"]
    E["Stripe完整active feature grants"] --> D
    I["业务tenant/seat/RBAC"] --> D
    F["LaunchDarkly context/flag/运行策略"] --> D
    D --> A["客服Agent：解释/证据与行动提案"]
    A --> G["业务控制面：局部修复scope/批准"]
    G --> P["本地权益投影修复"]
    P --> X["服务端功能访问执行"]
    E --> X
    I --> X
    F --> X
```

```mermaid
sequenceDiagram
    participant U as 用户/客服
    participant G as 诊断与批准服务
    participant B as Billing/Entitlements
    participant A as 应用权限与运行层
    U->>G: 指定租户与功能不可用工单
    G->>B: 只读正确合同/财务、完整分页权益
    B-->>G: 当前原生事实及生效范围
    G->>A: 本地投影/用户scope/flag上下文与错误
    A-->>G: 实际状态，不以UI标签代替
    G-->>U: 原因/缺口及最小范围行动
    U->>G: 获权者批准指定修复
    G->>B: 写前重核当前grant/合同
    G->>A: 仅修已批准的局部投影，幂等审计
    A-->>G: 修复回执与功能访问复核
    Note over G,A: 不改全局产品、不重收费、不绕安全flag
```

## 📊 构建路径与授权底座矩阵

| 组合路径 | 适用场景 | 接入/运行责任 | 风控与成本边界 |
|---|---|---|---|
| Copilot Studio客服入口 + 只读/受限业务工具 | 已有员工客服、工单与人审流程 | 连接治理、客户/tenant映射、原生权益与应用诊断工具 | 不假定有现成Entitlements恢复连接器；工具选择非业务批准；容量/连接/后端条款未测 [S5] |
| 专业代码Agent + 原生Entitlements + 审批/投影服务 | 多租户证据图、精细修复、耐久流程 | 自管inbox/分页、状态一致性、幂等与审计；工作流恢复不重复副作用 | LangGraph恢复node可能重跑前置代码；审批身份/范围仍由服务验证，部署/模型/存储/运维另计 [S6] |
| 自管商业权益账本 + LaunchDarkly运行控制 | 复杂企业合同、原生产品映射不足 | 自己定义合同有效期/分群/投影，与Billing同步；flag输入属性可信 | flag targeting不是付款账本；synced segments受计划范围限制；不可无证全局放行 [S3][S4] |
| 人工客服台 + 原生只读控制台 | 低量、高例外、未建立安全修复工具 | 人工交叉查合同、完整权益、应用/运行状态，受限操作 | 少自动化并不等于无审计；按解决工单/人工时间测，不预设更贵 |

Stripe原生Entitlements是商业功能映射底座，不是整套SaaS角色/seat/发布管理系统；上表比较的是组合方案，不把它与Agent平台或flag服务当同类替代。

## 🧪 恢复正确率、留存与成本

衡量有证据的正确诊断、获准最小修复、误重收费、越权开通、错误撤权、恢复后复发和客户体验。**工单关闭率不能代替正确恢复率。**

`C = 客服/Agent平台 + 原生事实读取/分页 + 权益投影与事件处理 + flag/身份诊断 + 审批审计 + 人工例外 + 错误补救`。账单付款方、租户、使用者和feature评估context是不同计量/授权单位。

| 项目 | 状态 / 属性 |
|---|---|
| 正确恢复率、留存提升、P95、单正确解决成本 | `not_measured` / JSON `null` |
| summary最多10项、现有订阅下期生效与SDK上下文 | 官方契约；非客户实验 |
| 本地修复预检 | 合成输入的离线学习逻辑，不能部署作真实授权 |
| 数字official_list_price | 本轮未核，未知不作免费或零成本 |

[七卡](../reports/2026-12-31-commerce-peer/paid-feature-recovery/index.html)列为待测：截断摘要、有效期差异、缓存落后、flag关闭、用户scope错误和重收费越界。只做声明场景，不真的更改客户。

**能力雷达**：本轮核验Stripe Entitlements与LaunchDarkly当前公开规则；LaunchDarkly检索metadata标12月14日，但本轮未核实首次发布日期或当日热度。例子时间与文档更新不能当产品首发。

## 🛠️ 商业上线评审 Checklist

- [ ] 确认actor、业务tenant、付款客户、合同与目标feature，先只读。
- [ ] 取完整分页权益，不拿summary前10项当全集或据此撤权。
- [ ] 明确产品feature变更的生效期，paid不直接推出当前所有功能。
- [ ] 本地投影修复限已证实grant/租户/feature，写前重验且幂等。
- [ ] 不全局改Product-feature、不创建新客户/订阅、不以重收费修功能。
- [ ] seat/RBAC、flag可用性与商业权益分别查，安全开关不由客服绕过。
- [ ] SDK每次评估的可信context、错误/fallback与缓存策略已核。
- [ ] 有获权者批准与审计；工作流恢复不重做副作用。
- [ ] 不把前端学习预检当服务端授权；模型不持有全局写凭据。
- [ ] 客户通知区分已诊断、待批准、已修投影与功能实际复核。

### 官方来源

- [S1 · Stripe Entitlements：原生权益、summary上限与生效期](https://docs.stripe.com/billing/entitlements?dashboard-or-api=api)
- [S2 · Active Entitlements分页列表](https://docs.stripe.com/api/entitlements/active-entitlement/list)
- [S3 · LaunchDarkly entitlement flags与计划范围](https://launchdarkly.com/docs/guides/flags/entitlements)
- [S4 · SDK评估上下文、错误与fallback](https://launchdarkly.com/docs/sdk/features/evaluating)
- [S5 · Copilot Studio standard-harness编排](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)
- [S6 · LangGraph interrupts与恢复副作用](https://docs.langchain.com/oss/python/langgraph/interrupts)

原创 AI 辅助研究，不构成真实权益修复、角色提升、套餐变更或收费批准。
