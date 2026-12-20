# 零售混合检索与推荐：商品发现不等于可买资格的选型 FAQ

**语言**：中文 | [English](retail-hybrid-catalog-recommendation-eligibility-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 15  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/hybrid-catalog/index.html)  
**口径**：官方资料 + `synthetic` 零售场景；相关性、转化、费用与时延 `not_measured`。

## ① 📌 核心选型结论速览

**检索和推荐解决“发现什么”，交易资格解决“这位买家此刻能买什么”。** 搜索分数、共购关系和 indexed inStock 不是兼容性、具体变体现货或付款授权。

- **精确 SKU + 自然语言意图**：评估 Azure AI Search 的 keyword/vector hybrid；semantic ranking 可选，不用其分数批准交易。[S1]
- **行为驱动推荐**：评估 Algolia Recommend，同时审查训练事件、inferred pairing 和可用商品过滤。[S2][S3]
- **既有 Shopify 单店**：优先原生搜索/Search & Discovery，核验 unavailable-products 与变体语义。[S4]
- **共同底线**：可信后端执行 tenant/market/variant 约束，最终价格库存从商户 API 复核，模型不能扩大目录权限。

**能力追踪**：Azure hybrid 文档更新 2026-11-17，描述 keyword 与 vector 并行后合并。Algolia 当前文档说明 Frequently bought together 默认 relaxed，可推断未直接共购的组合；strict 取决于选定 conversion events。[S1][S2] 未确认当日发布，不借用厂商 benchmark 结论当本次实测。

## ② 🎯 业务方与架构师 Q&A

### Q1：“经常一起买”为什么不能直接证明搭配正确？

行为相关不等于兼容。Algolia relaxed 可由 A–B、B–C 推断 A–C；strict 也可能默认包含加购而非纯购买事件。[S2] 买家把替代品同时加购，最后只买一件，不证明两件适合一起买。

独立维护兼容依据、变体和业务约束。缺少证据显示待确认，不让模型生成事实。推荐事件用于相关性与实验，不作为资金准入。

### Q2：inStock:true 或 unavailable=hide 为什么还可能推荐断码商品？

索引可能是 product-level 状态，买家需要的具体尺码/颜色已缺货；同步也可能滞后。Algolia 支持推荐过滤，Shopify 支持缺货结果展示策略，但最终资格仍需真实变体/市场复核。[S3][S4]

记录 product、variant、merchant、market、价格/库存版本；授权后端约束不能由 prompt 或用户任意 query 覆盖。目录查询超时与确实零结果分开，不把 unknown 当“无货”或“都可买”。

### Q3：Azure hybrid、Algolia、Shopify 和自建 Agent 怎样选？

Azure hybrid 适合自控索引、多语种意图和精确编号并用；关键词保留 SKU 精度，向量补语义。排序/过滤与 optional semantic rank 要按任务测试，分数不可跨系统直接比较。[S1]

Algolia 适合已有事件和商品推荐，冷启动需选择适用模型而非造假事件。Shopify 适合已在单店生态的快速集成。专业代码适合跨商户、权限与复杂资格服务，但仍需目录治理、实验与运维。

内部商品/合同目录与公共网页接地分开，不能把企业机密供应商数据送入公开搜索。检索正确不等于 checkout、支付挑战或下单成功。

## ③ 🧭 可视化图解

按目录控制权与业务数据选择检索路径。

```mermaid
flowchart TD
    A["零售导购发现"] --> B{"主要目录与现有生态?"}
    B -->|Shopify 单店| C["原生 Search / Discovery"]
    B -->|行为推荐与事件| D["Algolia Recommend + 事件审核"]
    B -->|自控多目录/精确SKU| E["Azure hybrid / 自建检索"]
    C --> F["可信 tenant/market/variant 资格服务"]
    D --> F
    E --> F
    F --> G["商户实时报价 → 买家确认 → checkout"]
```

相关性与交易控制分层。

```mermaid
flowchart LR
    U["买家意图"] --> R["关键词/向量/行为候选"]
    R --> E["目录身份、权限与事件语义"]
    E --> V["变体/兼容/市场资格"]
    V --> P["商户实时价格库存"]
    P --> H["当前报价确认"]
    H --> C["商户 checkout 与资金"]
    R --> X["曝光/点击/合格候选实验"]
    C --> X
```

确认具体可买变体，不直接购买“相似商品”。

```mermaid
sequenceDiagram
    actor Buyer
    participant Agent
    participant Search
    participant Eligibility as 资格服务
    participant Merchant
    Buyer->>Agent: 指定规格/尺码与购买意图
    Agent->>Search: 已授权目录范围的检索
    Search-->>Agent: 候选、分数与索引版本
    Agent->>Eligibility: 验证具体变体与兼容依据
    Eligibility->>Merchant: 当前价格/库存/市场复核
    alt 缺证据或不可买
        Eligibility-->>Buyer: 明确待确认或替代方案
    else 可买条件已核验
        Merchant-->>Buyer: 完整当前报价
        Buyer->>Merchant: 确认并走支持的 checkout
    end
```

## ④ 📊 平台选型矩阵

| 路径 | 适用场景 | 接入成本 | 资格与权限边界 | 生态覆盖 | 费用 / API 成本 |
|---|---|---|---|---|---|
| Azure AI Search hybrid | 自控多目录、编号+语义 | 索引、embedding、同步与运维 | 可信过滤与业务资格；分数非付款概率 | Azure/自建服务与 Agent | 服务、embedding、查询/optional rank，未核验金额 |
| Algolia Recommend | 既有商品/行为推荐 | 事件、模型和前端集成 | Relaxed/strict 事件语义；indexed filter 非最终现货 | Algolia 索引/事件/SDK | 商务、推荐/查询/运营，`not_measured` |
| Shopify Search & Discovery | 单店快速导购 | 相对较低 | 缺货策略/变体/市场与原生 checkout | Shopify 商户生态 | 商户/应用合同，未测 |
| 专业代码 + 资格服务 | 跨目录/跨商户与复杂规则 | 最高；权限、状态与实验 | 明确 tenant/market/variant、证据与实时报价 | 受支持目录/商户/ERP API | 模型/检索/工具/人工，未测 |
| 公共 Web Grounding | 外部发现与市场情报 | 检索/提取/引用治理 | 不承载机密目录或最终交易资格 | 已选网页接地 API | API+模型+提取，按调用组合核验 |

这里没有以召回率或点击率替代下单正确性，也不假设排名分数可横向校准。

## ⑤ 🧪 转化与成本、7-Card

```text
合格推荐率 = 满足变体/兼容/市场条件的候选 / 已展示候选
订单转化、退货后贡献、资格错误与人工升级分别记录
完整成本 = 索引/同步/embedding + 查询/推荐/rank + 模型
         + 资格/商户 API + 人工与运维
无完整实验或分母：not_measured，不把相关性分数当成功概率
```

按买家或账户分组，固定商品/活动/市场，包含冷启动、缺货、索引滞后、无结果与超时。对结果顺序、语言、相似变体和事件类别做扰动，不伪造点击/购买来满足模型训练量。

[七卡](../reports/2026-12-20-commerce-selection/hybrid-catalog/index.html)提供发现、资格与交易的计划验收，未调用实际商户/检索账户。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 精确 SKU 和语义意图有独立验收。
- [ ] 共购/相关性与兼容事实分开。
- [ ] 事件明确区分点击、加购与真实购买。
- [ ] Product 与具体 variant/market 资格分开。
- [ ] 可信后端执行目录/租户权限，不由模型扩权。
- [ ] 索引状态与商户实时库存/报价分别记录。
- [ ] 超时、unknown 和确实零结果明确区分。
- [ ] 冷启动不制造事件或兼容证据。
- [ ] 公共网页与机密内部目录分离。
- [ ] 完整实验记录错误/失败/人工与退货后贡献。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Azure hybrid overview](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview)，更新 2026-11-17。
- [S2 Algolia Recommend](https://www.algolia.com/doc/guides/algolia-recommend/overview)。
- [S3 Algolia setup and filtering](https://www.algolia.com/doc/guides/algolia-recommend/how-to/set-up)。
- [S4 Shopify storefront search](https://shopify.dev/docs/storefronts/themes/navigation-search/search.md)。

AI 辅助研究；账户资格、权限、索引配置、价格和实验结果需实际环境验证。
