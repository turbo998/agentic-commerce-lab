# ERP 到电商下单：外部商品号不是通用 SKU，先锁定 variant 与命名空间

[English](erp-commerce-custom-variant-identifier-order-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向办公用品/服饰/跨境目录Agent与ERP/CRM渠道订单集成。案例 `synthetic`，商业结果 `not_measured`；未写商品、创建订单或付款。

## 📌 核心选型结论速览

**外部标识必须带来源、资源类型与作用域；不能让模型把相似名称、SKU或product ID当成确定variant。** Shopify 2027-01 的orderCreate可在行上用variantIdentifier，通过variant GID或custom ID查找；custom ID要求variant上的id型metafield definition及应用可读权限。[S1][S2]

这是把标识解析放进建单请求的能力，不是新的买方支付授权。未知identifier返回VARIANT_IDENTIFIER_NOT_FOUND且不创建订单；缺definition或与variantId/productId混用返回INVALID。不要为“完成任务”降级成无variant自定义行，或新建商品来绕过错误。[S1]

2027-01公告明确是release-candidate增量；具体商店/API版本与准入需核验，不因本地跨年就默认稳定。匹配到variant也不继承整个checkout：orderCreate的折扣与行字段仍有独立契约。[S1][S3]

## 🎯 Q&A：同一个外部商品号，为什么仍可能买错或写错目录？

### Q1：只传value或只建Product级别metafield可以吗？

不可以省掉语义。customId由namespace、key、value构成，省略namespace会使用app-reserved namespace；换应用身份可能改变解析上下文。orderCreate查的是**ProductVariant**的id型definition，不是Product级别的“同名字段”。id型值自动配置唯一性，但不证明跨shop、跨资源类型或业务映射自动正确。[S1][S2]

例如企业采购的是一盒而非一件，或服饰需指定颜色/尺码，必须在权威目录映射确认variant及单位/数量。Dynamics 365的item number本身也不能唯一识别variant，需结合所有产品维度，或使用唯一product number；对外item description还具有法人及客户/供应商上下文。[S4]

### Q2：查不到外部ID，Agent能否用productSet“补齐”再下单？

不应。Shopify的productSet通过custom ID可在未匹配时**创建新Product**；productUpdate只更新，不创建。商品主数据写入是另一种权限和审批，不是订单查找失败的透明重试。[S2]

Salesforce external-ID upsert同样是写操作，不是只读lookup；多匹配时返回300并且不创建/更新。External ID与Unique是不同配置，不能把任意ProductCode或CRM字段想象成已建立唯一索引。[S5] 此处仅比较标识/写入语义，不声称已配置Salesforce Product2或Pricebook。

### Q3：原生identifier查找少一步请求，是否就能直接宣称少错单、同价且已付款？

不能。ID解析只解决“哪一个variant”。orderCreate面向标准checkout之外的导入/批发等建单，需要write_orders与offline token；自动折扣不会自动套用，不能把导购展示价当实际结算价。[S3]

行输入requiresShipping默认false，而且不从variant继承；实物配送/到店自提都要按文档明确设置true。[S6] 建单前还须核合法商业范围、价格、数量、税费、库存策略与批准；建单后读取实际variant/line/order身份。外部商品ID也不是订单请求幂等键，一种商品可以买多次，不能用它合并独立订单。

## 🧭 图解：选解析路线、隔离目录写入、确认真实行

[交互式标识场景](../reports/2026-12-31-commerce-peer/study.html#custom-variant-identity) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/custom-variant-identity/architecture.svg)

```mermaid
flowchart TD
    A["ERP/CRM外部商品引用"] --> B["核来源/法人/单位/维度/目标shop"]
    B --> C{"已选商店/API支持哪条路径？"}
    C -->|当前已维护native GID| D["带版本的本地映射 + 回读"]
    C -->|支持variantByIdentifier| E["预查variant → 展示确认 → 建单"]
    C -->|2027-01合格orderCreate| F["行内variantIdentifier解析"]
    D --> G["精确variant/价格/数量/履约/授权门禁"]
    E --> G
    F --> G
    G --> H["真实order/line/variant回执；未知不自建商品"]
```

```mermaid
flowchart LR
    ERP["Dynamics 365：product/item/维度/外部party映射"] --> M["跨系统标识表：来源与目标作用域"]
    CRM["Salesforce：已配置的External ID/Unique规则"] --> M
    M --> R["Shopify只读解析或原生custom ID解析"]
    R --> P["业务控制面：报价/数量/履约/批准"]
    P --> O["Shopify orderCreate / 受支持商业流程"]
    O --> L["真实订单行与ERP/CRM回执映射"]
    M -.独立审批，不是失败回退.-> W["目录主数据写入：productSet/productUpdate等"]
```

```mermaid
sequenceDiagram
    participant U as 买方/业务系统
    participant G as 业务控制面
    participant S as Shopify
    U->>G: 带来源/单位/维度的外部商品引用
    G->>G: 固定shop、资源类型、namespace/key、应用身份
    G->>S: 受支持的预查或已批准建单内解析
    alt 未找到或配置/权限错误
        S-->>G: userErrors；不以相似商品兜底
        G-->>U: 明确缺口，交主数据/人工复核
    else 成功解析且商业动作获准
        S-->>G: 真实order/line/variant引用
        G->>S: 按需要回读价格/行/财务状态
        G-->>U: 经核实结果，不把匹配成功当付款成功
    end
```

## 📊 标识与接入策略矩阵

| 平台/路径 | 核心标识语义 | 接入/运维成本 | 风控与生态边界 | 费用 |
|---|---|---|---|---|
| Shopify行内variantIdentifier | variant ID或id型customId；namespace/key/value与read范围 | definition与外部映射治理；省去独立预查步骤但仍要回读 | 未找到不建单；与旧ID字段混用非法；不是checkout/支付授权 | API/应用合同未核数字价目 |
| Shopify预查/本地GID表 | 已支持的variant查询或受维护映射 | 多一次预查/缓存失效/变体和shop生命周期管理 | mapping不代表价格/库存锁；不拿商品号作请求幂等键 | 额外调用与维护成本未测 |
| Dynamics 365 product identifiers | product number；item+维度；外部party/法人关联 | ERP/PIM数据责任人与单位/维度同步 | 名称/搜索名不要求唯一；同item不自动同variant | 集成/治理成本，无已测TCO [S4] |
| Salesforce External ID/upsert | 配置字段索引；Unique需明确，多匹配300 | CRM字段/索引/权限与写流程治理 | upsert可创建记录，不能当只读查询；不是电商下单API | CRM/集成合同与维护未测 [S5] |

最后两行是上游数据语义比较，不是把不同平台API当可互换订货服务。

## 🧪 错单率、映射成本与七卡报告

先定义“正确variant+正确单位/数量+正确shop”的人工核验集，再测错单率、未匹配率、主数据工单与端到端时延。少一次HTTP请求不等于转化提高或交易更安全。

`C = 标识definition/映射治理 + 查询/回读 + PIM/ERP/CRM同步 + 订单适配 + 未匹配人工处理 + 错单退换成本`。身份解析成功率、实际订单付款率、售后误购率分别计。

| 指标 | 状态 / 属性 |
|---|---|
| 错单下降、转化提升、P95、单正确订单成本 | `not_measured` / JSON `null` |
| 未找到/混用字段/definition与namespace规则 | 官方契约；未创建测试订单 |
| 数字official_list_price | 本轮未核验，少一步请求不套虚构单价 |
| Salesforce来源完整性 | 官方检索摘录核实；正文抓取为动态shell，不冒称完整通读 |

[七卡](../reports/2026-12-31-commerce-peer/custom-variant-identity/index.html)列出Product/Variant混淆、namespace省略、未知值、混用ID、requiresShipping未继承等待测情形，不造准确率。

**能力雷达**：Shopify行内custom ID公告为2026-11-06，说明从unstable进入2027-01 RC；不是本次跨年首发。其他平台资料用于语义对照，未证明当日热度。

## 🛠️ 商业上线评审 Checklist

- [ ] 来源系统/法人/party/单位/维度与目标shop和variant明确对应。
- [ ] Product与ProductVariant definition不混用，id类型与read权限核实。
- [ ] namespace/key/value与应用身份版本化，不依赖不同app的隐式默认。
- [ ] variantIdentifier不同时带variantId/productId；按原生userErrors阻断。
- [ ] 未匹配不自建商品、不用相似SKU或无variant行凑成功。
- [ ] productSet/CRM upsert属主数据写入，独立权限与审批。
- [ ] 匹配之外另核价格折扣、库存/税费、requiresShipping与买方批准。
- [ ] 商品标识与订单业务幂等身份分开，未知结果先回读。
- [ ] 订单回执包含实际variant/line身份，并与ERP/CRM准确对账。
- [ ] 获准开发店验证，遵守其请求/建单限制；本轮无真实操作。

### 官方来源

- [S1 · orderCreate custom IDs公告](https://shopify.dev/changelog/posts/ordercreate-line-items-support-custom-ids)
- [S2 · Custom IDs类型、查找与productSet/productUpdate](https://shopify.dev/docs/apps/build/metafields/working-with-custom-ids)
- [S3 · orderCreate，固定2027-01](https://shopify.dev/docs/api/admin-graphql/2027-01/mutations/orderCreate)
- [S4 · Dynamics 365 Product identifiers](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/product-identifiers)
- [S5 · Salesforce External ID upsert官方摘录](https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/apexcode/resources_sobject_upsert_patch.htm)
- [S6 · OrderCreateLineItemInput与requiresShipping](https://shopify.dev/docs/api/admin-graphql/2027-01/input-objects/OrderCreateLineItemInput)

原创 AI 辅助架构研究；不是主数据更改、下单或扣款批准。
