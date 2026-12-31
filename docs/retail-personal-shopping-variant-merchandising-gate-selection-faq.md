# 跨品类搭配导购：推荐款式之后，还要确认买家选中的那一款是否适用

[English](retail-personal-shopping-variant-merchandising-gate-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向服饰/配件/家居跨品类搭配与主题商品推荐。架构 `synthetic`、转化及成本 `not_measured`；未访问真实商店/买家、加购、下单或付款。

## 📌 核心选型结论速览

**让模型负责搭配解释，让商户系统负责精确商品资格、当前报价与交易。** 如果商家用Collection定义主题/活动商品范围，产品级“在集合中”不能证明买家选中的颜色/尺码variant在内。先验具体variant，再用当前cart/checkout确认价格和可购买条件；不要到付款页才暴露推荐不成立。[S1][S4]

Shopify 2027-01提供variant级直接检查与typed membership同步，适合把这道门禁放进导购服务；旧product级API仍工作，但有任一variant成员就可能返回true。[S1] 这是推荐/资格证据，不是Collection天然包含折扣、库存或付款授权。

**平台先按商业权威选，而非按聊天界面选。** 自有Shopify店可走受控Storefront cart/checkout；既有Dynamics 365 Commerce需接入其正式渠道交易策略；跨商户公开搜索只产生候选与交接，不凭空获得各店Admin权限。Sidekick是商家内部助手，不是可直接拿来面向买家聊天的导购Agent。[S4][S5][S6]

## 🎯 Q&A：怎样避免“推荐看着好，买起来不对”？

### Q1：导购已找到主题Collection里的商品，为何仍要问颜色/尺码？

买家买的是variant，不是抽象款式。Shopify旧Collection.products / Product.collections / product-level checks在只包含部分variants时也会认为product在内。若蓝色M码不在商户定义范围，不能因为同款红色S码在，就对蓝色M码承诺活动资格。[S1]

应用先完成精确variant确认，再查当前有效成员关系。Collection.hasVariant和ProductVariant.inCollection会把“整个product被包含”和“该variant单独被包含”都视为有效成员；false也可能来自不存在的目标ID，不能翻译成“卖光了”。[S1]

### Q2：怎样串起完整的推荐、购物车、确认、订单与支付回执？

建议链路：需求/预算/偏好 → 商户目录混合检索与搭配提案 → 买家选择精确variants → 商户服务校验范围及当前可购买条件 → 用正确buyer context更新cart → 展示最终结账条款 → 买家确认checkout → 独立回读订单与财务结果。

Storefront CartCost是估算，会随buyer identity/地址和结账改变；cart里有商品不代表锁库存或付款完成。[S4] 尺码、数量、配送或资格变动时重算并重新确认。不能为保住推荐转化偷偷换款、换价或重复建单；未知结果先回读原cart/order。

对于merchant-only Admin读接口，只能由有read_products权限的受控服务调用；没有商户授权的公开导购用来源证据+托管checkout交接，不拿浏览器自动化伪造后台资格。

### Q3：大目录同步和逐款实时检查，哪一种更适合上线？

少量最终候选可用variant级boolean即时确认；大目录召回可用membership connections/bulk构建索引，再对最终候选复核。同步必须保留__typename：whole-product成员不枚举variants；variant-scoped成员即使覆盖所有当前variants，也仍是variant-scoped，不能靠数量相等改造成whole-product。[S1][S2][S3]

同时处理外层memberships与内层variants分页，未读全不是“未入选”。membership ID在移除后重加仍稳定，createdAt才反映当前成员期；旧ID/缓存不能当资格永续证明。[S2][S3] 缓存版本与新鲜度是应用策略，不冒称平台锁价/锁资格承诺。

## 🧭 图解：业务选路与端到端导购交易

[交互式买家资格场景](../reports/2026-12-31-commerce-peer/study.html#variant-merchandising-gate) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/variant-merchandising-gate/architecture.svg)

```mermaid
flowchart TD
    A["跨品类导购方案"] --> B{"谁掌握商户与交易数据？"}
    B -->|自有Shopify且获准服务集成| C["目录召回 → 精确variant资格 → Storefront cart/checkout"]
    B -->|既有Dynamics 365 Commerce| D["渠道/法人/日期/正式交易策略 → 商户确认"]
    B -->|无商户后台权限的跨店发现| E["公开候选与证据 → 用户转商家checkout"]
    C --> F["买家批准准确商品/价格/配送"]
    D --> F
    E --> F
    F --> G["订单、支付与履约回执分开核实"]
```

```mermaid
flowchart LR
    U["买家需求与偏好"] --> M["模型：检索/搭配/解释提案"]
    M --> V["精确variant与商户范围门"]
    C["商户Collection/渠道策略"] --> V
    V --> Q["当前cart：buyer context/价格/数量/配送"]
    Q --> H["买家确认与托管checkout"]
    H --> O["订单事实"]
    H --> P["财务事实"]
    O --> R["履约/售后投影与异常队列"]
    P --> R
```

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as 导购Agent
    participant G as 商户服务
    participant C as 商户checkout
    B->>A: 风格/预算与搭配诉求
    A-->>B: 带来源的候选，不承诺所有variant适用
    B->>A: 选择具体尺码/颜色/数量
    A->>G: 当前variant资格与cart提案
    G-->>B: 实际商品、估算/最终条款与明确缺口
    B->>C: 复核并批准结账
    C-->>G: 商业事件
    G->>C: 按原生ID回读订单/财务，处理未知结果
    G-->>A: 已核实结果或需人工例外；不静默换款
```

## 📊 平台与构建路径矩阵

| 路径 | 场景 / 接入 | 资格与风控 | 成本 / 生态边界 |
|---|---|---|---|
| Shopify自有店Storefront + 受控商户服务 | 单商户个性化/搭配，复用现有checkout | 精确variant成员、buyer context与最终价格分开核；Admin权限留后端 | 目录/在线检查、会话与订单对账；无已测TCO [S1][S4] |
| Shopify大目录headless索引 | 多品类召回与可解释主题推荐 | typed memberships、两层分页、bulk同步与最终复核；不按旧ID永续放行 | 额外索引/同步/失效运维，少调用不等已降本 [S1]–[S3] |
| Dynamics 365 Commerce集成Agent | 已有门店/渠道/ERP体系，复用商业记录 | assortment有渠道/日期/法人release、排除/停售等规则；blocked仍可assorted但不可售 | 还需处理batch/渠道数据与正式交易策略；不是复制Collection boolean [S5] |
| 公开搜索导购 + 商家交接 | 跨店发现但无后台授权 | 不证明商家内部资格；由用户在商家当前checkout确认 | 搜索/抓页/模型与人类交接，不作自动扣款 |
| Sidekick商家内部辅助 | 商家维护运营/数据，不是买家会话入口 | 官方明确不能替商家与客户对话；商户变更需批准 | 不把商家工具许可当顾客导购部署许可 [S6] |

Dynamics 365还支持特定的assortment外销售/退货能力，因此应用应调用正式渠道交易策略，不把一个membership结果当所有销售规则的总开关。[S5]

## 🧪 转化、错荐与成本测量

建议分层评估：有效搭配提案 → 精确variant选择 → cart通过 → 买家checkout → 实际付款，并追踪“推荐资格错误、付款前改价、静默换款投诉、退换货”。每层分母和观察窗口明确；不能把产品级匹配率作为交易转化。

`C = 推荐模型/召回 + typed目录同步 + 最终资格/报价复核 + cart/checkout集成 + 订单/支付对账 + 人工售后`。缓存可降低部分在线工作，但有失效成本；本轮没有实测两种架构的速度/成本优劣。

| 项目 | 状态 / 属性 |
|---|---|
| 转化提升、误荐率、P95、单正确购买成本 | not_measured / JSON null |
| 具体variant成员与typed连接语义 | 官方契约；非真实店铺试验 |
| 价格/库存/折扣/顾客授权 | 独立商户事实与批准；不从Collection推出 |
| 数字official_list_price | 本轮未核，搜索费用另见本班接地预算专题 |

[七卡](../reports/2026-12-31-commerce-peer/variant-merchandising-gate/index.html)列为待测：product true但所选variant false、分页缺失、whole/variant scope、离开重加及临近结账的变化。不伪造转化图。

**能力雷达**：Shopify于2026-12-09公告2027-01新读取接口，并说明variant-scoped成员自2026-07已存在。新读取能力不是“集合从此才支持variants”，也不是本次跨年首发或当日热度冠军。

## 🛠️ 商业上线评审 Checklist

- [ ] 先确定商户数据/交易权威；模型只提案，不私有后台越权。
- [ ] 让买家确认精确variant/数量，product匹配不替代variant资格。
- [ ] 保留membership union与分页完整性，缺页不记false。
- [ ] 不将“所有当前variants列出”升级为whole-product语义。
- [ ] 用当前关系/状态复核，稳定ID不当永续资格。
- [ ] false不自动译为缺货，先确认商品/集合身份与事实。
- [ ] 集合/assortment不等折扣、库存、价格或付款批准。
- [ ] buyer context、cart估算与最终checkout条款分清，变更重确认。
- [ ] 订单/支付/履约分别回读，超时不重复建单或静默替换商品。
- [ ] 用获准商店做影子/测试验收；未测不报转化或降本收益。

### 官方来源

- [S1 · Variant-scoped membership公告与boolean语义](https://shopify.dev/changelog/posts/read-variant-scoped-collection-membership-with-memberships)
- [S2 · CollectionProductVariantMembership](https://shopify.dev/docs/api/admin-graphql/2027-01/objects/CollectionProductVariantMembership)
- [S3 · CollectionProductMembership](https://shopify.dev/docs/api/admin-graphql/2027-01/objects/CollectionProductMembership)
- [S4 · Storefront cart、buyer identity与估算成本](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/cart/manage)
- [S5 · Dynamics 365 Commerce assortment管理](https://learn.microsoft.com/en-us/dynamics365/commerce/assortments)
- [S6 · Sidekick官方限制（检索摘录）](https://help.shopify.com/en/manual/ai-powered-tools/sidekick/set-up)

原创 AI 辅助研究，不构成活动、库存或购买保证。
