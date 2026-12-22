# Shopify 买家/渠道上下文与全局发现、购物车权限选型

[English](shopify-buyer-channel-context-vs-global-cart-authority-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪度报告](../reports/2026-12-22-commerce-selection/shopify-context-authority/index.html)

## ① 摘要：上下文化商品价不能携带到任意商户结账

**发现范围、商户本地买家上下文、购买权限是三份独立契约。** Storefront GraphQL `@inContext` 改变对某个商户请求的解释；Global Catalog 跨商户发现，Storefront Catalog 限单一商户；Shop MCP 的购物车和 checkout 各属于一家商户。这些能力不会把公司价格、渠道权益或买家批准迁移给其他商户。[S1–S6]

**合成案例**：零售/B2B 买家先比较公开商品，随后登录拥有公司地点价格的商户；应用此前显示另一国家的公开价，且经营多个渠道。Agent 必须解释当前车价差异，不泄露其他公司价格，也不沿用旧上下文静默付款。

本专题研究**上下文优先级、缓存分区及文档更新语义**，不重复商户 feed 上线、ACP/UCP 渠道准入或通用目录访问控制。未查询生产店铺、私有价格或真实买家。

证据访问 **2026-12-23 BJT**。`channelId` 官方 changelog 发布于 **2026-07-15**，明确适用 Storefront API **2026-10**，不是 12 月新发布。本文 GraphQL 版本口径固定为 2026-10；上下文页面另将 subdivision 标成 **unstable**，不能推断稳定版本具备。Catalog、UCP auth、Shop MCP 是滚动文档，资格及客户端权限仍按账户/商户核验。仅为合成架构就绪度研究，非模型 benchmark：`independently_reproduced=false`，商业 KPI 均为 `null / not_measured`。

## ② Q1 / Q2 / Q3：解析有效上下文，不相信最后一句提示词

### Q1：购物车已有买家身份后，country/buyer 听谁的？

对 Storefront GraphQL 购物车查询/变更，官方说明：在 cartCreate 或 `cartBuyerIdentityUpdate` 设置身份前，`@inContext` 生效；设置后，**购物车 buyer identity 优先于冲突的上下文值，例如 country**。language、visitor consent、channel 等其他参数继续生效。不能简化为“登录后忽略全部上下文”。[S1]

买家上下文化可以含客户访问身份与公司地点。自由文本公司名不等于已验证身份；应走获准认证流程，从商户核验公司地点资格，不允许模型编造。Cart `cost` 是**估算**，国际定价依赖 buyer identity，结账时可能变化。合法改变身份/地点后重读车，在应付范围变化时重新批准。[S1][S5]

同时记录**请求值**与**实际有效值**。响应 `extensions.context` 报告已应用国家/语言，不证明所有渠道权益或公司合同；切语言不等于更换法律买家，公开 Global Catalog 结果也不能自称公司私价。

### Q2：channelId、全局商品 ID 或免 key 发现能选任意渠道吗？

**不能。** `channelId` 必须属于相同店铺与发请求的 app/API client。changelog 说明省略时使用该 client 拥有的第一个渠道；多渠道应用应显式选择并验证商户/渠道映射，省略不证明就是买家预期渠道。归属错误是错误，不是遍历任意 ID 的许可。[S1][S2]

Global / Storefront Catalog 实现 UCP Catalog，但范围不同；Catalog 身份与 GraphQL 销售渠道上下文不能互换。按发现结果原样保留商户域名与 variant ID，再建立**该商户**购物车；全局商品聚合/匹配不替代精确商户变体。使用 saved Catalog slug 时，保存配置的参数/过滤优先；不能假设提示词过滤能扩大已存配置。[S3][S6]

Catalog 使用规则允许价格/库存缓存**最多十分钟**，不是十分钟保价；结账前刷新。建议缓存按接口、商户、渠道、买家/公司资格、国家/币种、版本分区，私有 B2B 响应不能进入公共共享缓存。这是本文架构建议，不是 Shopify 保证。数据访问不授权建立常设商品索引、训练模型或批量转发。[S3]

### Q3：购物车工具能调用，为何还不等于可以付款或安全改车？

UCP auth tiers 将目录/购物车/checkout 与 `complete_checkout`、订单读取权限分开；Anonymous / Signed 不等于付款权限。Token-tier 对商户端点的每次 `tools/call`，包括只读，都要求**在场买家的实际 IP**；定时任务不能编造占位值或拿 Agent 服务器 IP 替代。Global Catalog 的 header 要求不同。免 key 不等于生产吞吐准入。[S4]

Shop MCP 规定只有买家要求时才建 cart/checkout，感兴趣不算请求；cart 和 `create_checkout` 都不下单，每家商户需独立 checkout。`update_cart` / `update_checkout` 是**整份文档替换**：省略的字段/行会删除。应读取最新文档，按行 ID 定位，保留无关/未知字段，检查返回的金额与消息。不能把此替换语义套给 Storefront GraphQL mutation input。[S6]

checkout 就绪后必须显示商户警告、链接及原样 checkout-summary 披露，不能模型重算重写。常规完成需要客户端许可与买家确认；文档中的 prior spend-permission / reviewer 例外有严格边界，不能从登录或以前建车推断。商户拒绝或 `requires_escalation` 应接管，不能另建 checkout 避免审核。只有 `completed` **且带 order** 才确认 Shop MCP 购买完成；带访问权限的 URL 和 payment instrument 不入日志。[S6]

## ③ 三幅图：上下文决策、端到端架构与授权时序

使用逻辑责任框而非厂商图标；所有决策有文字标注。

### 有效上下文决策树

将公开发现与商户本地的有效身份/车状态分开。

```mermaid
flowchart TD
    A["合成商品问题"] --> B{"发现还是商户本地购买？"}
    B -->|发现| C["Global Catalog，保留卖方与变体"]
    B -->|商户本地| D["验证店铺、app、渠道归属"]
    C --> D
    D --> E{"车上已有 buyer identity？"}
    E -->|是| F["车身份覆盖冲突 country/buyer 上下文"]
    E -->|否| G["应用支持的请求上下文"]
    F --> H["语言、同意和渠道继续生效"]
    G --> I["读取有效车与估算成本"]
    H --> I
    I --> J{"当前总额与权限已批准？"}
    J -->|否或变化| K["解释、刷新、重新审核"]
    J -->|是| L["获准完成或买家接管"]
```

### 端到端架构

确定性服务解析上下文，模型记忆不做真相源；GraphQL 与 Shop MCP 保持各自适配器和 schema。

```mermaid
flowchart LR
    subgraph CP["控制面"]
        U["买家"] --> A["Agent 解释与提案"]
        A --> P["身份、政策与购买批准"]
        C["店铺、渠道、买家资格登记"] --> P
    end
    subgraph DP["商业数据面"]
        G["Global / Storefront Catalog"] --> R["卖方和变体解析"]
        R --> X["上下文解析与分区缓存"]
        P --> X
        X --> S["Storefront GraphQL 适配器"]
        X --> M["Shop MCP 适配器"]
        S --> L["有效车、报价与尝试账本"]
        M --> L
        L --> V["当前总额和权限校验"]
        V --> Q["商户结账或买家接管"]
        Q --> E["订单证据与核对"]
    end
    E --> U
```

### 买家/渠道授权与订单时序

买家变化会使原假设失效；发现结果本身绝不是购买批准。

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant C as 上下文与政策服务
    participant S as 商户车适配器
    participant M as 商户结账
    participant L as 报价与订单账本
    A->>C: 选定卖方、变体及请求渠道/上下文
    C->>C: 验证店铺/app/渠道和买家资格
    C->>S: 按支持上下文读取当前车
    S-->>C: 有效身份、成本与警告
    C->>L: 记录请求/有效上下文和报价版本
    C-->>B: 解释更新价格和购买范围
    B->>C: 确认当前范围
    alt 客户端权限与结账就绪均确认
        C->>M: 通过正确接口提交一次
        M-->>L: 当前 checkout 状态及完成时订单
        L-->>B: 基于证据的订单状态
    else 买家审核或权限缺失
        C-->>B: 商户接管，不另建 checkout 绕开审核
    end
```

## ④ 对比矩阵：明确接口与状态契约

| 接口/路径 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Storefront GraphQL 上下文请求 | 商户自有 storefront，明确国家/语言/渠道/B2B 身份 | 固定版本、自有店铺/app 渠道、身份和当前车 | 车身份优先；估算成本；unstable 字段非稳定保证 | 商户本地 GraphQL，非全局发现或通用付款权限 | Shopify/app 合同、身份和集成支持，实际条款待核 |
| Global Catalog | 买家跨商户商品发现 | UCP Catalog、Agent 身份/profile、保留归因 | 公司价格不随结果迁移；缓存/用途限制；生产限流资格独立 | 全局聚合不是多商户车，也不是卖方受理合同 | 访问/伙伴条款与合规查询，无已核验统一数值费率 |
| Storefront Catalog | 单一商户商品检索 | 商户 UCP 端点与身份层级 | 同名工具不等于 Global 范围/配额 | 本地发现，不等于 GraphQL channelId 归属或付款许可 | 商户/伙伴集成与请求处理 |
| Shop MCP cart/checkout | 买家主动购物准备，使用商户金额 | 商户域名、原 ID、最新文档更新、披露、获准完成 | 整份替换、接管、金额变化、URL 含访问权 | 每家商户一个 checkout；登录不授予所有客户端付款权 | 商业条款及查询/变更/批准/服务成本 |
| 商户结账接管 | 缺完成权限或需商户侧审核 | 原样 URL 私下交给该买家 | 不记录访问链接，不另建车避开审核 | 买家在商户页完成；目录权限不扩大交易权限 | 原结账条款，增量接管成本和结果未测 |

这些是互补接口，不是可互换封装。本研究未建立通用费率、GA 准入、吞吐保证或跨协议互通。

## ⑤ 成本收益：上下文正确性是未测控制，不是转化提升宣称

[七卡报告](../reports/2026-12-22-commerce-selection/shopify-context-authority/index.html)为架构审核：`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`；上下文扰动案例未执行。

- `C_ops = F_plan_and_access + Σ(N_interface_operation × p_operation) + C_identity + C_context_cache + C_review + C_reconciliation + C_support`。合成工作量需分搜索、刷新、改车和结账。
- `C_cache = C_partitioned_storage + C_invalidation + C_authorization_checks + C_refresh`。高命中率不能合理化破坏价格新鲜度、买家隔离或数据用途。
- `B_net = Verified_avoided_price_errors + Verified_avoided_manual_work + Verified_incremental_contribution - Incremental_cost - Verified_loss`。金额和归因须通过获准观测设计建立，不能把假想事故当已节约费用。
- 分测发现响应、上下文刷新、买家审核和接单确认。官方限流/缓存上限不等于时延 SLA 或锁价。

**官方价目**：未引用 Catalog、Shop MCP 或 Agentic Storefront 通用数值费率。相关法律条款指向商户 Admin 适用费用，应取得该商户/主体真实条款；官方标价、协商费率、合成调用量、真实账单分开。未取得费用是未知，不是零。[S7]

## ⑥ 上线清单与官方来源

- [ ] 固定 Storefront 版本，未经明确批准不使用 unstable 专属字段。
- [ ] 验证同店铺/同 app 渠道归属并显式选择渠道。
- [ ] 保存请求和有效上下文，不把响应 extension 当全部权益证明。
- [ ] 认证买家和公司地点，不用自由文本推断私有资格。
- [ ] 正确执行车身份优先级，同时保留语言/同意/渠道作用。
- [ ] 公私缓存分区，遵守缓存和数据用途限制。
- [ ] 保留发现结果商户域名、精确变体和归因。
- [ ] 身份、国家、公司、卖方或金额变化后重读车/checkout。
- [ ] GraphQL 与 Shop MCP 更新 schema 分开。
- [ ] Shop MCP 整份更新保留无关字段并匹配行 ID。
- [ ] 买家明确要求才建车，付款使用当前批准。
- [ ] 核验完成权限与买家在场，定时任务不编造 IP。
- [ ] 显示强制警告、法律链接和原样 checkout-summary。
- [ ] 尊重商户接管，不另建 checkout 避开审核。
- [ ] 带访问权限的 URL 和 payment instrument 不入日志。
- [ ] 规划渠道错误、身份/国家冲突、私价缓存泄漏、旧金额和未知付款测试；未执行不得写通过。

官方一手来源，访问 **2026-12-23 BJT**：

- **S1** [Storefront 上下文查询](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/in-context)：优先级、参数、渠道归属及 unstable subdivision 限定。
- **S2** [2026-07-15 channelId changelog，适用 2026-10](https://shopify.dev/changelog/posts/new-channelid-argument-for-incontext-directive-in-storefront-api-2026-10)：请求 client 归属与省略渠道行为。
- **S3** [Shopify Catalog 接口与用途规则](https://shopify.dev/docs/agents/catalog)：全局/本地范围、保存配置优先级、归因、缓存和复用限制。
- **S4** [UCP auth 与限流](https://shopify.dev/docs/agents/profiles/auth-and-rate-limiting)：身份层能力、完成权限、实际买家 IP。
- **S5** [Storefront Cart 2026-10](https://shopify.dev/docs/api/storefront/2026-10/objects/Cart)：估算金额、买家身份和网页结账。
- **S6** [Shop MCP 购物车与结账](https://shop.dev/docs/checkout)：单商户、替换更新、买家审核、spend-permission 例外和完成证据。
- **S7** [Agentic Storefronts 条款](https://www.shopify.com/legal/terms-agentic-storefronts)：卖方/商业责任，具体商户费用须核验。

AI 辅助原创综合。无批量目录采集、私有买家数据或真实交易；产品、隐私和合同承诺须人工审核。
