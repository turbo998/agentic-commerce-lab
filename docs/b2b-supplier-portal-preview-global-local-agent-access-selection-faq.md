# 企业采购供应商 Agent：Power Pages 门户登录成功，不等于跨法人投标获准

[English](b2b-supplier-portal-preview-global-local-agent-access-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2026-12-31 BJT。面向办公用品、软件服务与企业间接采购供应商协同。案例 `synthetic`，商业结果 `not_measured`；未邀请用户、修改权限或提交报价。本题研究 **Supplier Engagement 新门户的身份/法人边界与迁移选型**，不是重复买方 RFQ amendment 操作指南。

## 📌 核心选型结论速览

**新 Supplier Engagement 是 Power Platform/Power Pages + Dataverse + SCM 的多层身份与业务数据方案，不是旧 vendor collaboration 换一层皮。** Dataverse contact / web role 与 SCM external user / security role / XDS 共同控制访问；门户可见页面不等于任意法人或任意供应商数据可用。[S1][S2]

**当前官方明确标 preview，不适合生产使用；许可模型仍在审查。** 新门户不支持 sealed bidding 或 public RFQs，旧 vendor collaboration 支持；不要因为界面现代或跨法人聚合，就把生产投标入口整体替换。[S1][S3][S4]

给只做询报价的供应商助手，优先评估本地范围的 **Request for Quotation User** 事务角色，而不是直接给 Global Vendor Administrator。邀请主联系人会默认配置后者，且后端仍有用户请求审批；邀请邮件不证明访问已完成开通。[S2]

## 🎯 Q&A：投标 Agent 到底代表哪家公司、哪一个人？

### Q1：global vendor qualified 后，是否自动可以向所有法人报价？

不能把资格审查、供应商账户、用户权限和 RFQ 邀请混在一起。global vendor 从 prospect 进入 qualified 后，仍需 released 到选定法人，才创建对应 local vendor。各法人本地供应商关系与数据范围仍存在；global vendor 不是“全集团无限采购资格”。[S1]

用户还有独立边界：Global 角色跨该 vendor 关联的法人；Local 和事务角色限指定、且开启 vendor collaboration 的法人。RFQ 事务角色不等于发票、付款或用户管理权限。不要混配 Global 与 Local 角色以“修好看不见数据”；官方警告这样可导致访问不一致。[S2]

### Q2：同一个 Entra 账号或唯一 email，是否意味着可复用旧门户所有批准？

不意味着。新门户要求唯一 email 做 contact 映射，随后映射 SCM external user；SCM 执行交易数据角色和 XDS。既有身份可以被关联，但**身份匹配不是全局/本地范围批准，也不是新角色批准**。[S2]

本研究建议授权上下文至少绑定 `actor + global_vendor + legal_entity + local_vendor + transaction_role + rfq/reply + revision`。模型只能提出工具请求，服务端按真实映射和当下权限核验；不可把安装配置的高权限 service account 当成日常供应商 Agent 身份。[S2][S4]

### Q3：门户里“Done / Submitted / Awarded”为什么不能直接触发下单？

新 RFQ 页的 **Done** 是行完成标记；`Save as draft` 仍未提交；真正提交走 Submit。**Awarded** 仅表示至少一行获授，不是整单全量获授。`Recall` 可在截止前把已提交 bid 拉回编辑；`Decline` 则不能召回再投。[S5]

这些基本投标语义在旧门户也有对应能力，因此**不把它们包装成新发布能力**。[S6] 它们是迁移后必须重验的业务契约：Agent 读取旧缓存 Submitted 后，不得忽略供应商刚 Recall；也不得因汇总 tile 判断全部行可转采购。买方批准、PO 生成和付款是另外的执行边界。

## 🧭 图解：选入口、核范围与供应商提交

[交互式权限/业务状态推演](../reports/2026-12-31-commerce-peer/study.html#supplier-portal-access) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/supplier-portal-access/architecture.svg)

```mermaid
flowchart TD
    A["供应商协同入口选型"] --> B{"生产 / sealed / public RFQ需求？"}
    B -->|生产且依赖既有能力| C["保留受支持旧vendor collaboration；核本租户条件"]
    B -->|可隔离preview评估| D{"需要global vendor生命周期/跨法人聚合？"}
    D -->|是| E["Power Pages Supplier Engagement试点"]
    D -->|否| C
    E --> F["先qualified/released，再核contact与法人/事务角色"]
    C --> G["独立核供应商身份、RFQ与当前reply状态"]
    F --> G
```

```mermaid
flowchart LR
    U["供应商人员 / Agent提案"] --> P["Power Pages：认证会话"]
    P --> D["Dataverse：contact + web roles"]
    D --> S["SCM external user + security roles + XDS"]
    V["Global vendor → qualified → release到local vendor"] --> S
    S --> A["控制面：actor/vendor/legal entity/RFQ/revision"]
    A --> R["SCM报价数据：draft / submitted / recalled / lines"]
    R --> B["买方评估与独立授标/PO批准"]
```

```mermaid
sequenceDiagram
    participant V as 供应商代表
    participant A as Agent/权限服务
    participant P as 门户与SCM
    participant B as 买方
    V->>A: 为指定法人准备指定RFQ报价
    A->>P: 读取真实contact映射、事务角色、vendor/legal entity
    P-->>A: 当前RFQ邀请与reply/截止时间
    A-->>V: 展示准确行、价格条款与提交动作
    V->>A: 批准此版本提交
    A->>P: 重验身份/期限/版本，受控Submit
    P-->>A: 原生reply提交状态；未知则回读
    Note over A,P: Recall与Decline是不同动作；不自动替代
    B->>P: 按行评估授标，独立采购批准
    P-->>A: Awarded汇总不替代逐行结果
```

图中授权键与状态归一化是应用设计建议，不是未核实的厂商统一 API payload。

## 📊 三条实施路径决策矩阵

这是同一商业栈的实施选型，不冒充跨厂商功能排行榜。

| 路径 | 适用场景 / 生态 | 接入与运维 | 风控 / 功能边界 | 许可与成本 |
|---|---|---|---|---|
| 旧 SCM vendor collaboration | 已运行的供应商文档交换，含需支持的sealed/public RFQ | 逐法人供应商/联系人、SCM角色、既有流程 | 不因旧界面就授Agent买方权限；按本地vendor核访问 | 现有合同与维护成本，本轮数字未核 |
| Supplier Engagement + Power Pages preview | 隔离评估global vendor、生命周期、跨法人视图 | Dataverse/contact/web roles、SCM external user/XDS、云流及同步 | 官方preview不适合生产；不支持sealed/public RFQ；角色范围不能抹平 | 许可模型审查中，portal有30日trial；不是已知免费生产许可 |
| 双入口过渡 | 旧生产流程继续，新方案以小范围试点评估 | 映射同一party/global/local vendor，分别验身份和业务状态 | 双入口不能双提交；一笔商业动作一个执行权威 | 双轨运维、映射与例外成本额外计；无已测TCO |

来源 [S1]–[S4]。部署文档还要求特定 SCM/virtual-entity 版本及服务账号配置；不要只安装 Power Pages 页面就宣称 RFQ 后台已连通。

## 🧪 业务质量、成本与七卡报告

采购 KPI 应包括供应商从邀请到**有效提交**的周期、正确法人可见率、提交失败/过期率、按行授标准确性与人工代录次数。登录成功率、页面加载成功率不等于采购转化率，更不是付款成功率。

`C = 许可/容量条款 + Dataverse/SCM集成与同步 + 身份/角色运维 + Agent用量 + 双轨过渡 + 人工例外`。preview许可未定时保留“待供应商确认”；学习台空项保留未知，不能把trial期限折算成0元生产服务。

| 项目 | 结果 / 属性 |
|---|---|
| 有效提交率、采购周期改善、P95、单供应商TCO | `not_measured` / JSON `null` |
| Preview、角色映射、global/local vendor与入口差异 | 官方文档机制，非实测 |
| 30日portal trial | 官方期限说明，不是 `official_list_price` 数字 |
| 商业费用 | 本轮无已核实数字 `official_list_price`，不自造 |

[七卡](../reports/2026-12-31-commerce-peer/supplier-portal-access/index.html)列出法人切换、事务角色、邀请未批准、Recall/Decline与部分授标等**待测**情形。不真实创建任何身份、角色或投标。

**能力雷达**：本轮发现并核验 Supplier Engagement 的新架构/preview限制；读取页 metadata 为2026-09-01，不能据此推导12月31日首发或当日热度。RFQ旧有动作明确不计为新能力。

## 🛠️ 上线与试点评审 Checklist

- [ ] 将preview隔离于生产；确认许可、支持和sealed/public RFQ缺口。
- [ ] 区分prospect、qualified、released/local vendor、用户访问和RFQ邀请。
- [ ] contact/web role与SCM external user/security role/XDS映射一致。
- [ ] 只需RFQ的助手不默认用Global Admin或安装service account。
- [ ] 不混配global/local角色；逐actor、vendor、法人和事务核范围。
- [ ] 邀请邮件、用户请求审批与真实开通各有证据，不按“已发送”放权。
- [ ] 明确draft/Done/Submit、Recall/Decline及逐行award语义。
- [ ] 旧新双入口共享动作防重与回读；数据同步未知时显式拒绝执行。
- [ ] 不承诺生产收益，先在获准评估环境测量迁移和角色撤销效果。

### 官方来源

- [S1 · Supplier Engagement overview（preview）](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-overview)
- [S2 · Manage supplier portal users：web roles、SCM映射与法人范围](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-portal-users)
- [S3 · 新旧入口官方比较：不支持sealed/public RFQ](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-comparison)
- [S4 · 部署前提与preview许可](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/deploy-overview)
- [S5 · 新门户RFQ草稿、提交、Recall与Awarded](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-portal-request-quotation)
- [S6 · 旧vendor collaboration供应商视角](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/vendor-collaboration-work-customers-dynamics-365-operations)

原创 AI 辅助架构研究；不构成生产部署、身份变更或采购授权。
