# 购物清单 Agent：补全的心愿单价格，不一定是该顾客的购物车价格

[English](retail-agent-saved-shopping-list-cart-revalidation-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未修改 wishlist、顾客关联、购物车、分享邮件或购买。商业指标均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：顾客让 Agent 保存重复购买计划，之后再把选定商品放进购物车。保存兴趣、关联账号、分享清单、购买内容，是不同权限与商业结果。

commercetools 的具体边界：Shopping List 保存 product/variant 引用，不是完整 cart snapshot；expand variant 返回基础价格，**不自动按 customer group、currency、country 选择顾客价格**。[1][2] Agent 不能把补全清单总额当当前 checkout 应付。

- **commercetools**：按 owner/Store 保存列表、版本化更新，再做当前产品/购物车上下文计算。[1][2][3]
- **Adobe Commerce storefront drop-in**：Guest `wishlistId` 可以是本地保留 key，登录后才是 server list ID；`options.scope` 是 UI 事件频道，**不是授权 scope**。[4]
- **Adobe GraphQL**：把 wishlist 商品移到 cart 需 customer token，可能出现库存、可售性、产品不存在错误。[5]

**动态与资格**：Adobe wishlist 配置指南日期为 **2026-10-27**，multiple wishlists/public search 标为 Adobe Commerce-only。[6] Drop-in/GraphQL 路径需对实际店铺/edition/config 核验，函数 reference 不等于普遍可用。未核验到 1 月 1 日同日发布。

## 2. 业务与架构师问答

### Q1：Agent 究竟保存了什么？

commercetools 区分目录 `lineItems` 与 `textLineItems`，例如安装备注；不能把备注悄悄变成收费服务，也不能从文字猜 SKU/variant。保存准确选定规格/options、数量、owner 和 business/Store context。[1]

Lookup 指南强调按当前 customer 或 anonymous session 过滤，需要时加 Store。查询过滤不替代后端授权，应由认证/会话上下文绑定，不能信任模型随意填 owner ID。[2]

更新使用当前 `version`，其他流程修改后可能返回 conflict；应重读合并，不覆盖顾客最新改动。Guest 转账号且已有两张列表时需明确策略，指南给 merge/delete/让用户选择，不保证普遍自动合并。[3]

### Q2：Wishlist add 成功，表示库存锁住、指定列表到处都能看到吗？

这些 save APIs 不构成库存预留或购买回执。Adobe drop-in 区分 guest browser persistence 和账号服务器列表；local key 不是可转用的 authenticated ID，持久 guest list 也不证明跨设备归属。[4]

`options.scope` 决定哪个匹配 UI container 刷新。指定某 wishlist 后，不会以 active-list 更新相同方式发 active-list event。[4] 事件频道字符串或 UI 成功都不证明正确 owner/list 已改，应读真实目标列表。

Public visibility 也是另一个选择，不是“保存”的默认含义。Adobe 说明 public wishlist 可搜索，其他顾客买了其中商品，**不会**从原 public wishlist 移除。[6] 剩余条目不能当已付款或防重复购买账本。

### Q3：应如何把清单转成当前购买？

重验 product/variant/options、数量、库存与上下文价。commercetools enrichment 指南区分 base-price expansion 与可显式选价的 GraphQL/Product Projections；最终商业上下文仍在商户 cart/checkout。[2]

Adobe `addWishlistItemsToCart` 是 customer-token 动作，不是展示函数。读取 status/errors 和实际 cart；文档错误包括 `INSUFFICIENT_STOCK`、`NOT_SALABLE`、`PRODUCT_NOT_FOUND`。[5] 没有顾客允许的替代策略时，不自动换品或减数量。

解释当前 cart 与原清单差异、未知费用，在 checkout/payment 前取得当前顾客确认。清单编辑/分享同意不授权付款，add-to-cart 不证明订单；结果未知先读原 cart/list，不重复添加。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 处理保存的购物计划] --> B{用户意图}
    B -->|保存编辑| C[核验 owner 列表 准确规格和版本]
    B -->|分享| D[独立可见性与接收者同意]
    B -->|购买所选| E[读取当前目标列表与选择范围]
    C --> F[仅清单持久化回执]
    E --> G[当前产品价格库存与购物车核验]
    G --> H{差异或不可售}
    H -->|有| I[解释并取得允许选择]
    H -->|无或已确认| J[当前购物车确认和商户 checkout]
    I --> J
    J --> K[独立支付与订单回执]
```

```mermaid
flowchart LR
    U[购物意图] --> A[Agent 保存或购买建议]
    A --> C[控制面<br/>Customer 或 guest Store List Variant Consent]
    C --> T[commercetools<br/>引用 Version Price selection]
    C --> D[Adobe drop-in<br/>Guest storage 或 authenticated list]
    T --> L[数据面<br/>保存清单状态]
    D --> L
    L --> V[当前产品与购物车计算]
    V --> B[顾客确认真实购物车]
    B --> M[商户 checkout]
    M --> R[独立订单和支付证据]
    R --> C
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as 购物 Agent
    participant C as 商户控制
    participant L as 清单服务
    participant P as 产品与购物车
    participant O as Checkout
    U->>A: 购买已保存的所选商品
    A->>C: 准确列表与选择
    C->>L: 核验当前 owner Store 和清单
    L-->>C: Variant 引用 options 数量与备注
    C->>P: 重验真实产品与上下文 cart
    P-->>C: 当前价格 库存或逐项错误
    C-->>U: 当前购物车及差异
    U->>C: 确认当前允许范围
    C->>O: 商户 checkout 交接
    O-->>C: 独立支付订单结果
    C-->>U: 清单与购买结果分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| commercetools Shopping Lists | Headless 保存/复购计划，产品引用和备注 | Owner/Store、version 和清理；expanded base price 无上下文选价 | Project/store/business context 与既有 product/cart | 合同 commerce 范围、清单产品购物车请求、状态与复核 |
| Adobe storefront Wishlist drop-in | 已有 drop-in，guest/local 与账号体验 | 本地 key 与 server ID 不同，UI scope 不授权 | 店铺配置、edition 和多清单开启 | Storefront 集成、浏览器服务器状态、产品查询和支持 |
| Adobe GraphQL wishlist-to-cart | 登录用户的清单购买路径 | Customer token、库存/可售/产品错误及 cart readback | Cloud Service 和 on-prem/cloud reference 有别 | Commerce 合同、cart 操作、错误处理和 checkout |
| Agent 加商户 list/cart 适配器 | 多渠道保存意图连续性 | 团队负责身份绑定、merge、替代及未知恢复 | 不让 LLM 自建价格/库存引擎 | 模型、适配器、状态/观测、异常和人工 |

未核验数字厂商费或通用 `official_list_price`。清单活动、准备购物车、已付订单是不同分母。

## 5. 指标计划与可视化学习

计划案例：base price 不同于顾客组价、登录后误用 guest/local key、并发编辑、备注当商品、库存/可售失败、目标列表 UI event 不匹配、public 清单被买但原项未删。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确 owner/list/variant 与上下文 cart | `null` | `not_measured` |
| 付款转化、重复添加、P95 | `null` | `not_measured` |
| 统一每清单购买成本 | 未核验 | 不是 `official_list_price` |
| 案例与运营预算 | 架构示意 | `synthetic` |

`C_plan = 模型/清单操作 + 产品补全 + 当前购物车计算 + 状态/merge + checkout 异常`。Wishlist add 不是库存预留，也不是实测购买转化。

[交互 H5](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/index.html)。

## 6. 商业上线检查表

- [ ] 区分保存编辑、ownership/merge、分享和购买权限。
- [ ] 从可信上下文绑定 customer/guest、Store 和目标列表。
- [ ] 保留准确 variant/options，备注另存。
- [ ] 版本冲突不以旧数据覆盖。
- [ ] 验证 guest/local 与 authenticated/server 语义。
- [ ] UI 事件频道或显示成功不当授权。
- [ ] Public sharing 为明确动作，保护无关档案。
- [ ] 计算上下文产品/cart 价，不汇总 base expansion。
- [ ] 读取实际库存可售错误及当前 cart。
- [ ] 替代/数量变化需允许选择，不猜测。
- [ ] 确认当前 checkout，清单同意不当付款权。
- [ ] 未知先对账原 list/cart，独立核验订单和支付。

### 官方证据

1. [commercetools Shopping List 结构与引用](https://docs.commercetools.com/learning-implement-carts-and-shopping-lists/implement-shopping-lists/understand-the-shopping-list-api)
2. [commercetools lookup/enrichment 与上下文价格边界](https://docs.commercetools.com/learning-implement-carts-and-shopping-lists/implement-shopping-lists/find-and-manage-existing-shopping-lists)
3. [commercetools 版本更新和 guest 转换](https://docs.commercetools.com/learning-implement-carts-and-shopping-lists/implement-shopping-lists/update-shopping-lists)
4. [Adobe drop-in Wishlist Functions](https://experienceleague.adobe.com/en/tools/commerce-storefront/dropins/wishlist/functions/)
5. [Adobe customer-token wishlist-to-cart 和逐项错误](https://developer.adobe.com/commerce/webapi/graphql/schema/wishlist/mutations/add-items-to-cart)
6. [Adobe wishlist edition/config 与 public 行为](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/shopper-tools/wish-lists/wishlist-configuration)

AI 辅助综合，未使用真实 list/customer/cart API，未验证实际库存预留或价格。须商户身份、目录和 checkout 负责人复核目标行为。
