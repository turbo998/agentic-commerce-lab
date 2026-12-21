# 零售搭配导购Agent：一套推荐，如何变成不会漏件、重复计价的商品组合？

**语言**：中文 | [English](retail-outfit-bundle-components-availability-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 10  
[交互H5](../reports/2026-12-21-commerce-selection/retail-bundles/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/retail-bundles/index.html)

## ① 📌 核心选型结论速览

**“搭配得好”只是候选生成；可售组合必须固定组件SKU/规格/数量，并让购物车、库存、价格、履约和退款理解同一套组合。** 一张漂亮的套装图片不能替代组件模型。

| 需求 | 优先路径 | 核心代价 |
|---|---|---|
| Shopify生态固定套装/多件装 | 平台fixed bundle模型 | 店铺/渠道资格与parent/components映射 |
| 自选搭配、mix-and-match | Shopify customized bundle/Cart Transform等适用方案 | Functions版本、资格、组件呈现与定价 |
| Adobe既有目录，需要固定/动态组合价 | 原生Bundle Product | 价格/税类/一起或分开发货配置 |
| 自建组合控制逻辑 | commercetools静态bundle参考模型 | 中间层维护父行/组件行、库存模式和数量同步 |

本题以服装搭配套装为例，关注组合建模，不重复一般推荐排序或促销叠加问题。真实转化、库存预留成功率、时延和费用均 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：导购推荐“衬衫+腰带”，下单时只加套装父SKU，仓库会自动知道吗？

不能跨平台假设。Shopify的fixed与customized bundle扩展既有商品/variant模型，结账按组合行显示，订单返回组件并引用父组合。[S1] 自选搭配与固定套装不是同一种管理复杂度。

commercetools指南给出两条路线：每种组合一个bundle variant，适合按套装SKU管理价/库存；或一个父行加每个组件一行，由中间层同步。它明确只加入父行不会自动检查、预留或更新组件库存。[S3]

所以推荐契约至少包含 `bundle_version + component_variant_ids + quantities + selected_options`。前端可以折叠显示，但履约/退货服务不能丢组件。客户改单件尺码或数量时，要么按组合规则更新整组，要么明确拆组，不能留下“父行1套、组件2套”的漂移。

### Q2：父价100、子行0，是免费赠品吗？Together配送能跨仓凑库存吗？

不是。commercetools示例把组合价格放父行，组件外部价为0，并在组件设置库存模式/父行引用。[S3] 这是该参考模型的计价表达，不是“组件没有价值”的法律/退款结论。税、促销、部分退货分摊及ERP财务映射要另行设计，避免父子同时收费或按0元错误退款。

Adobe又有不同原生语义：Dynamic Price按所选组件派生价格，Fixed Price用组合价格；动态价按各组件确定税，固定价按整个bundle确定税。[S4] 不能把另一平台的父行计价方案原样复制进去。

Adobe `Ship Bundle Items=Together`要求所有组件分配到同一source。[S4] 全网有货不代表当前同仓可一起发。改变发货方式、替换组件或拆组会改变客户买的东西与总成本，需按现有授权范围重新核验，而不是Agent悄悄“修好”。

### Q3：把Shopify Admin API切到2027-01，就能直接卖订阅搭配套装吗？

不能。官方2027-01说明在本班日期仍为**release candidate，2027-01-01才stable**。[S5] selling plan/bundle更新还要求组显式 `preservesTransformations=true`；新组默认false，升级API不会自动opt-in现有组。[S6]

动态Cart Transform的**已部署Function本身**也必须目标2027-01或更高；只改Admin GraphQL请求版本不会升级Function，webhook版本也独立。资格、权限、运行时和独立rollout条件仍然适用。[S6]

因此不是一概说“bundle不能订阅”，也不是宣称所有店铺已GA。按实际店铺/应用/组/Function/渠道验证一次性与订阅两条路径，购物车还要正确显示parent或component的purchase option，避免隐瞒周期性购买。

## ③ 🧭 直观可视化图解

先决定商品组合语义，再选生成/推荐模型。

```mermaid
flowchart TD
    A["零售搭配套装"] --> B{"谁控制组件与价格?"}
    B -->|固定组合| C["Shopify fixed / 套装SKU"]
    B -->|客户自选| D["customized bundle / 适用Cart Transform"]
    B -->|Adobe原生配置| E["Bundle固定/动态价与发货"]
    B -->|自建中间层| F["commercetools父子行模型"]
    C --> G["组件SKU/规格/数量/版本固定"]
    D --> G
    E --> G
    F --> G
    G --> H["库存/总价/购买选项/履约核验"]
    H --> I["用户确认后范围内下单"]
```

LLM提供搭配候选，确定性业务层检查是否能买。

```mermaid
flowchart LR
    U["风格/预算/明确规格"] --> L["候选搭配，不发采购指令"]
    L --> B["组合规则与组件映射"]
    B --> C["目录/库存/来源/价格事实"]
    C --> V["购物车版本/税费/购买选项"]
    V --> A["客户确认与支付授权"]
    A --> O["订单父子关系/履约"]
    O --> R["组件级退货与财务分摊"]
    ERP["参考ERP库存/仓配"] --> C
```

不因一个组件缺货，悄悄换另一件或只买剩余件。

```mermaid
sequenceDiagram
    participant Buyer as 顾客
    participant Agent
    participant Cart as 组合控制层
    participant Commerce
    Buyer->>Agent: 套装目标/预算/规格
    Agent->>Cart: 组件候选及数量
    Cart->>Commerce: 原始variant/库存来源/价格校验
    alt 缺件或同仓条件不满足
        Cart-->>Buyer: 说明缺件/替代/分发货方案
        Buyer->>Cart: 接受新范围或取消
    else 可售组合
        Cart-->>Buyer: 明细/总价/购买选项
        Buyer->>Cart: 确认当前版本
        Cart->>Commerce: 幂等提交一致父子行
        Commerce-->>Cart: 原订单/组件/支付状态
        Cart-->>Buyer: 如实回执与售后入口
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 方案 | 适用业务 | 接入/生态成本 | 核心风控与运维 | 费用/API成本 |
|---|---|---|---|---|
| Shopify fixed bundles | 预设套装、多件装 | 复用平台商品/variant/订单组件 | 店铺/渠道资格、组件发布与库存 | 平台/应用/支付/运营合同；未实测 |
| Shopify customized | 尺码/风格自选、mix-and-match | Function/主题/购买选项联调 | API、Function、webhook版本独立；不要自动开订阅 | 开发/Function适用计划/应用与运行TCO |
| Adobe Bundle Product | 已有Adobe目录 | 原生选项、固定/动态价、配送 | 不同价模式的税；Together同source | 许可/托管/扩展/仓配与支持 |
| commercetools参考模型 | 需自控父子行/外部定价 | BFF/中间层同步和库存策略 | 父行不自动处理组件库存；限制直接改单件 | 平台合同+自建逻辑/数据/人工异常 |

这不是“哪个推荐模型更会搭衣服”的榜单，也不是所有组合类型都由所有套餐原生支持的保证。选择时同时核验退货、税、优惠、渠道与订阅语义，不只看Add to Cart成功。

## ⑤ 🧪 可售套数、成本与7-Card

**合成预算例**：每套2件同规格衬衫+1条腰带；可用量40件/12条，均跟踪库存且不允许超卖，不考虑其他限制。

```text
可组完整套数 = min(floor(40/2),floor(12/1)) = 12
不是40+12=52套，也不是父SKU展示库存就能替代组件
Together同源约束/已预留/渠道限制可能继续降低可售量
```

这是条件明确的算术，不是库存预留或真实履约承诺。Shopify官方索引也描述按组件数量约束计算；该帮助页正文403未读取，不能把索引当门店实测。[S2]

```text
TCO = 平台/应用 + 组合编排/库存与仓配适配 + 税/优惠/退款分摊 + 人工异常
评估分母 = 完整组合的曝光/购买/退货，不按父子行重复计算订单或转化
真实AOV uplift、转化、缺件率、p95、成本：not_measured
```

[H5三场景](../reports/2026-12-21-commerce-selection/retail-bundles/workbench.html)覆盖父行未处理组件库存、Together跨source、Admin已升级但Function未升级；[七卡](../reports/2026-12-21-commerce-selection/retail-bundles/index.html)为架构准备度，不画虚构收益柱。

**当日能力跟踪**：本班读取的Shopify2027-01 release notes与11月27日公告明确了bundle/selling plan的新路径，也明确仍是RC/分阶段资格，不能宣传为本班当日全量GA。[S5][S6] 这是可操作升级评估，不是生产可用性验收。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 套装版本、组件variant、规格、数量固定并可审计。
- [ ] 区分fixed/customized/multipack，不用自由文本替代组件模型。
- [ ] 库存按组件及选定模式核验，不依赖父行假设。
- [ ] 同仓/渠道/预留/不超卖条件独立检查。
- [ ] 父子行增删改数量一致，防止只改单个隐藏组件。
- [ ] 明确父价/子价表达，避免重复计价或错误0元退款。
- [ ] 税、优惠与部分退货分摊按当前平台/企业政策验收。
- [ ] 缺件不静默替换、拆组或只买剩余件。
- [ ] 变更后重新显示总价与履约方案，按范围重新确认。
- [ ] 显示一次性/订阅购买选项，不让组件购买周期隐藏。
- [ ] Shopify Admin/Function/webhook版本与组opt-in分别验证。
- [ ] RC、rollout、店铺资格与生产批准分别记录。
- [ ] 履约/售后/ERP保留父子关系与真实资金状态。
- [ ] A/B与付费生产测试另行批准；本研究未执行。

**官方来源，访问于2026-12-22 BJT**

- [S1 Shopify bundles开发概览](https://shopify.dev/docs/apps/build/product-merchandising/bundles)
- [S2 Shopify帮助页](https://help.shopify.com/en/manual/products/bundles/eligibility-and-considerations)，仅官方搜索索引，正文403。
- [S3 commercetools静态组合模型](https://docs.commercetools.com/guides/product-bundles)
- [S4 Adobe Bundle Product](https://experienceleague.adobe.com/en/docs/commerce-admin/catalog/products/types/product-create-bundle)
- [S5 Shopify2027-01 RC说明](https://shopify.dev/changelog/release-notes/2027-01)
- [S6 Selling plans/bundles公告](https://shopify.dev/changelog/posts/selling-plans-x-bundles)

H5 Microsoft官方图标仅标识参考ERP库存/仓配侧Supply Chain Management，不宣称现成连接器已完成。AI辅助架构研究，无真实购物或生产写入。
