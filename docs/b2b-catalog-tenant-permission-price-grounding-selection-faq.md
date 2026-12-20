# B2B 目录与合同价 Agent：客户权限接地选型 FAQ

**语言**：中文 | [English](b2b-catalog-tenant-permission-price-grounding-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 20  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/catalog-access/index.html)  
**口径**：官方能力与推荐架构；客户数据为 `synthetic`；泄露率、检索延迟、转化及 TCO `not_measured`。

## ① 📌 核心选型结论速览

**服务能查询索引，不代表每个客户都能读所有合同价。** 先以可信身份限定候选证据，再生成报价；最终购买仍回读 ERP 的当前客户价格与资格。

- **Foundry IQ（Azure AI Search）原生权限**：适合支持的 Entra delegated-user、ACL/RBAC 来源；当前 `2026-10-01` REST 的相关能力 GA，Purview labels 等仍有独立 preview 范围。[S1][S2]
- **应用管理的 security filters**：适合自定义客户身份。过滤字符串由可信后端构造，不由提示词决定；这不是原生 app-token 权限评估。[S1][S2]
- **Elastic DLS/FLS**：文档/字段级读权限可用，但多角色按授权并集组合；一个无限制角色可能放宽另一角色限制。[S3]
- **OpenSearch / Amazon OpenSearch**：版本、角色组合与托管前提独立核验；Dashboards tenant 不代替合同价数据权限。[S4][S5]

**当前能力追踪**：微软现有文档说明 GA REST 与 SDK readiness 分开，且宣布2027-03-08对特定旧 preview indexer 权限映射的保护；这是已公开未来变更，不是今夜实测。OpenSearch latest 文档的写入阻断配置也需核对实际引擎版本。[S1][S4]

## ② 🎯 业务方与架构师 Q&A

### Q1：在 prompt 里要求“只回答客户A的价格”不够吗？

不够。不能先把其他客户证据交给模型，再期望提示词撤销访问。可信身份服务将用户映射到商业客户/合同范围，检索前或引擎内实施权限；缓存、引用与历史会话同样保持范围。

**Entra `tid`/`oid` 不直接等于 SaaS 的业务客户权限**。原生 Azure 查询区分 Search caller 与被评估文档权限的 delegated user；应用/managed identity 可调用 Search，并不自动成为支持的文档权限主体。[S2] 自主 Agent 没有用户 token 时，选经过授权的应用管理范围或专用隔离路径，不伪造用户身份。

### Q2：原生 ACL、多个角色和“撤掉一个权限”怎样验收？

Azure 支持的 user/group/RBAC grants 可独立授权；移除一个 ACL 不一定撤掉独立 RBAC grant。[S2] 索引权限刷新、组传播和授权缓存不同，定时任务频率不是全域撤权 SLA。

Elastic 对同一索引的 DLS queries 用 OR，多角色字段权限取并集；不能以为另加一个限制角色会收紧已有广泛授权。[S3] OpenSearch 的 DLS + 无DLS角色组合还受 `dfm_empty_overrides_all` 配置影响，不能照搬 Elastic 默认规则。[S4]

验收直接查询、引用回读、缓存、角色变化与权限刷新。失败显式拒绝，不用删用户 token、elevated read 或全索引结果“救场”。[S2]

### Q3：读权限隔离是否也保护目录写入和下单？

不是。Elastic/OpenSearch DLS 首先限制读，写权限另控；不要给导购读身份附加索引写/删权限。[S3][S4] OpenSearch latest 有写阻断设置，但实际 OSS/托管版本必须验证，不能当所有 Amazon 引擎通用保证。

权限 metadata 的发布也要可信。供应商正文、任意自定义字段或 enrichment 输出不能仅凭字段名变成授权；权限须由受权 publisher/原生 connector 提供，并投射到每个受保护 chunk。[S1] 价格虽可读，依然可能过期；下单由交易服务重验客户合同、价格、库存与批准。

## ③ 🧭 可视化图解

以身份与来源选权限路径。

```mermaid
flowchart TD
    A["B2B目录/合同价"] --> B{"身份与权限来源"}
    B -->|支持的Entra用户/来源| C["原生ACL/RBAC查询"]
    B -->|自定义商业客户身份| D["可信应用security filters"]
    B -->|独立企业搜索栈| E["Elastic/OpenSearch DLS/FLS"]
    C --> F["候选证据与引用均受控"]
    D --> F
    E --> F
    F --> G["ERP当前客户报价/资格核验"]
```

把权限源、检索和交易控制分开。

```mermaid
flowchart LR
    M["受权商品/权限publisher"] --> I["索引与每个chunk"]
    U["已验证用户/客户"] --> P["可信客户/合同scope"]
    P --> R["引擎内或受控查询过滤"]
    I --> R
    R --> C["同scope缓存/引用"]
    C --> A["Agent商业提案"]
    A --> T["ERP当前价格/库存/购买批准"]
    T --> O["幂等交易服务"]
```

不能在权限错误后切到广泛查询。

```mermaid
sequenceDiagram
    participant Caller
    participant Identity
    participant Search
    participant Agent
    participant ERP
    Caller->>Identity: 认证与业务客户映射
    Identity-->>Search: 支持的用户权限或可信过滤范围
    Search->>Search: 权限与候选证据筛选
    alt 权限/身份无法核验
        Search-->>Caller: 显式拒绝，不升权兜底
    else 查询成功
        Search-->>Agent: 可读证据与受控引用
        Agent->>ERP: 当前客户/合同/价格/库存重验
        ERP-->>Caller: 真实商业提案，不扩大权限
    end
```

## ④ 📊 搜索与客户隔离矩阵

| 路径 | 场景/生态 | 接入成本 | 权限与版本边界 | TCO/费用 |
|---|---|---|---|---|
| Azure原生ACL/RBAC | 支持的Entra用户与SharePoint/ADLS/Blob/受权push | Token flows、权限来源与chunk同步 | REST GA不保证SDK；call身份非document subject；独立grants | SKU/区域、检索、embedding、权限同步与人工；未测 |
| Azure应用security filters | 自定义SaaS客户/合同身份 | 可信认证、scope与全路径过滤 | 字符串匹配不是原生app权限；不由prompt构造 | 应用/索引/缓存/审核，未测 |
| Elastic DLS/FLS | 已有Elastic企业搜索 | 角色、字段与索引隔离 | 读权限；多角色OR/并集可能放宽 | 当前许可证/部署/compute/治理报价；未测 |
| OpenSearch Security plugin | 可管理OSS引擎 | 角色/映射/精确ID/版本设置 | 默认写权限不是DLS阻断；配置影响角色组合 | 运行、备份、更新与运维；未测 |
| Amazon OpenSearch FGAC | AWS托管域 | 网络/domain policy/角色mapping | IAM认证与plugin授权不同；TLS/加密等前提 | 实际引擎/SKU/区域、治理；未测 |
| 按客户索引/服务隔离 | 高敏合同或自定义授权 | 更多资源/管理与路由 | 仍需身份、路由、写权限；非银弹 | 额外存储/compute/运维，未测 |

公开价格须按具体 SKU/许可证另核验，不把 OSS license 当零运行成本，也不凭检索分数宣称权限正确。[S1]–[S5]

## ⑤ 🧪 商业验收与 7-Card

**合成场景**：同SKU有客户A合同价100、客户B合同价120，B会话只能获取B被授予的证据；价格差不是模型可自行选择的折扣。未执行真实用户查询或报价。

```text
计划验收：用户/商业scope、直接和引用查询、缓存、角色合并、撤权
完整TCO：搜索资源/许可证 + embedding + 权限同步/治理 + 应用与运维
泄露率/p95/转化与费用：not_measured
可读且相关 ≠ 当前可购买；交易端再次核验
```

[七卡](../reports/2026-12-20-commerce-selection/catalog-access/index.html)展示语义与计划矩阵，不声称已通过租户隔离或安全审计。

## ⑥ 🛠️ 上线 Checklist

- [ ] 认证身份与商业客户/合同scope有可信映射。
- [ ] 区分Search caller、delegated subject与indexer身份。
- [ ] 原生权限GA/preview、API/SDK与托管版本分别核验。
- [ ] 无用户token场景不伪造用户权限或升权兜底。
- [ ] 权限来源受权，正文/字段名不自动变授权。
- [ ] 每个chunk、引用与缓存保留客户范围。
- [ ] 审查所有角色与替代grants，不只移除一个ACL。
- [ ] 读与写/删/发布权限分开。
- [ ] 业务ID使用精确匹配，不能依赖文本分词。
- [ ] 失败拒绝且可审，不返回广泛结果。
- [ ] 刷新频率不宣称撤权SLA，价格/权限各有新鲜度。
- [ ] ERP当前价格、库存与下单授权再次核验。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Foundry IQ/Azure AI Search document access](https://learn.microsoft.com/azure/search/search-document-level-access-overview)。
- [S2 Query-time ACL/RBAC](https://learn.microsoft.com/azure/search/search-query-access-control-rbac-enforcement)。
- [S3 Elastic document/field permissions](https://www.elastic.co/docs/deploy-manage/users-roles/cluster-or-deployment-auth/controlling-access-at-document-field-level)。
- [S4 OpenSearch DLS](https://docs.opensearch.org/latest/security/access-control/document-level-security/)；latest并非部署版本。
- [S5 Amazon FGAC](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/fgac.html)。

**证据置信度中等**：多个官方来源，未部署验证权限/许可证。Azure最新价格与能力承诺前核对 [Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)。AI辅助架构研究，不含私有客户数据。
