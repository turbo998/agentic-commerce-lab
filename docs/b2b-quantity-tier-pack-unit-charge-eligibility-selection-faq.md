# B2B 数量阶梯、包装单位与附加费：批准订单前的资格校验

[English](b2b-quantity-tier-pack-unit-charge-eligibility-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪度报告](../reports/2026-12-22-commerce-selection/quantity-pack-eligibility/index.html)

## ① 摘要：低单价仍可能对应无效或更贵的订单

**先验证可订数量、单位换算、阶梯范围和附加费，再优化价格。** Shopify B2B 数量规则与量价是不同控制；commercetools 将阶梯应用到合格订单行全部数量，不自动跨拆分行累计；D365 的单位附加费可能随下单单位改变。模型不能为取得低单价擅自向上取整、超买或合并行。[S1–S7]

**合成案例**：办公用品采购 Agent 比较包装耗材。需求用“包”，商业目录按变体报价，ERP 保存商品专用 each/box 换算和收费。建议数量只有在另一种汇总/单位假设下才满足优惠。买家需要可解释、可批准的完整总额，不是静默超买。

本专题研究**下单前的数量准入和单位/费用语义**，不重复旧批发专题的 quote-lock、促销互斥或部分退货追扣。未访问私有合同、真实目录或订单；案例与预算均为符号化合成输入。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`，商业指标为 `null`。

证据访问 **2026-12-23 BJT**；Shopify API 固定 **2026-10**，Help 与 commercetools 为滚动文档。当前 Shopify 计划文档将数量规则/量价列为 Basic、Grow、Advanced、Plus 可用，但**直接向公司/公司地点分配 catalog 为 Plus 专属**。不沿用旧“所有 B2B 仅 Plus”口径，也不编造扩展首发日期。D365 单位附加费要求 **10.0.38+**，相关功能自 **10.0.45** 强制启用；定价模块会影响配置入口。这些是文档前提，不是客户已启用证明。[S4][S6]

## ② Q1 / Q2 / Q3：先统一含义，再比较最低价

### Q1：最小数量、步长、包装数和阶梯门槛相同吗？

**不同。** Shopify 数量规则控制某变体允许购买的数量，volume pricing 决定合格数量的费率。Help 明确不同变体不能合并满足步长、最小量或量价门槛；将规则应用到产品所有变体不等于允许颜色/尺码混算。使用量价后价格固定，catalog 总体调整折扣不再应用；不能承诺两者叠加。[S1–S3]

包装数是独立的主数据事实。一个变体可能代表单件、一包或一箱；必须明确权威 SKU/variant、下单单位、计价单位、换算规则和有效版本。步长本身不证明一包里有几件；使用已批准的商品/变体专用换算，不从名称或图片猜因子。D365 支持标准/商品专用换算、精度与舍入。[S7]

**证据不一致**：固定版 `QuantityRule.maximum` 字段说明写 maximum 应“lower than or equal to” minimum，而 Help 将其定义为允许的最大数量，increment 说明也描述 minimum 到 maximum 的区间。本研究不静默采纳矛盾不等式，也不声称验证了运行行为。应读取商户返回规则、检查 mutation 错误，并在配置歧义时先沙盒/厂商澄清。正常业务校验建议是有最大值时 `minimum ≤ q ≤ maximum` 且满足步长；这不是对矛盾参考句的背书。[S1][S2]

### Q2：能汇总拆分行、按渐进阶梯收费，或只看产品最低价吗？

不能，必须按引擎契约。commercetools 说明为 **all-units**：达到门槛时，对该变体在**该 Line Item**中的全部数量采用该阶梯价。同变体因不同 custom field 等拆成多行时，各行独立满足门槛；不是逐区间渐进收费，也不自动按 SKU 全车合并。[S5]

同一文档说明 Product Discount 会使阶梯被忽略，而寻找最低候选价格的 price selection 不使用阶梯。因此对搜索结果自行计算“最优量价”不具权威性；数量、行属性或折扣变化后读实际 cart。External pricing 责任不同：应用须取得/设置正确价格，不自动继承原生选价全部规则。[S5][S8]

只有已确认 all-units 的路径用 `q × p_selected(q)`；渐进合同则是各价格区间合格数量乘价后求和，二者不能改名混用。记录报价/合同范围、客户资格和期限。若合并/增量影响地址、会计维度、定制或批准，重新提案并批准，不为阶梯价“修正”购物车。

### Q3：按 each 和 box 换算等量，为何附加费仍变化？

D365 **Specific unit** 在存在换算时按比例计费；**Specific unit match** 仅当订单行使用完全相同单位才计费。因此物理等量不代表收费等价。若缺换算因子，文档说明前者不应用；Agent 应把缺主数据列为审核问题，不能把未出现费用宣传成协商免费。[S6]

启用 Unified pricing management 后，所引文档说明销售单/报价使用该模块自己的 auto-charge 配置，而不是 Accounts receivable 的收费配置。必须读实际配置和返回总额；另一法人/模块的正确公式不能直接移用。

批准件包含下单数量/单位、归一化数量、选中价格/阶梯、单位附加费、税运假设及客户/合同上下文。即使调整后满足规则，若超需求或预算仍须买家决定。API 数量合法不等于采购授权，账期也不证明库存锁定或 PO 已发出。

## ③ 三幅图：资格决策、端到端架构与订单授权

以下均为逻辑框，不是厂商图标；文字说明全部分支。

### 数量与收费决策树

换算未核验或规则歧义时，先停提案，不先改订单。

```mermaid
flowchart TD
    A["合成采购需求"] --> B{"变体、下单单位和包装含义已核验？"}
    B -->|否| H["人工澄清，不编造数量"]
    B -->|是| C["读取客户规则、价格范围与换算"]
    C --> D{"数量合法且配置明确？"}
    D -->|否| H
    D -->|是| E["按引擎行阶梯与折扣优先级计价"]
    E --> F["计算适用单位附加费"]
    F --> G{"完整总额在当前批准范围内？"}
    G -->|否或变化| I["解释替代方案，重新批准"]
    G -->|是| J["提交一次，核对实际订单"]
```

### 端到端架构

商品含义、计价和采购权限分别保留真相源。

```mermaid
flowchart LR
    subgraph CP["控制面"]
        U["买家"] --> A["Agent 解释选项"]
        A --> P["政策、预算与批准"]
    end
    subgraph DP["商业数据面"]
        I["ERP/PIM 单位和包装主数据"] --> V["确定性资格服务"]
        C["客户目录与当前数量规则"] --> V
        T["商业阶梯与折扣引擎"] --> V
        D["ERP 收费与定价模块"] --> V
        V --> Q["版本化完整价格提案"]
        P --> Q
        Q --> L["批准与尝试账本"]
        L --> O["最小权限订单适配器"]
        O --> R["实际订单、错误与核对"]
    end
    R --> U
```

### 授权与订单时序

改变单位或数量会使原总额假设失效，Agent 不得批准自己超买。

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant V as 资格与计价服务
    participant E as 商业与ERP引擎
    participant P as 批准服务
    participant O as 订单适配器
    A->>V: 所需变体、数量、单位和客户范围
    V->>E: 读取规则、换算、阶梯、折扣与费用
    E-->>V: 当前配置、总额和缺口
    alt 缺换算或规则歧义
        V-->>B: 解释缺口，不下单
    else 完整提案可用
        V->>P: 版本化提案与完整总额
        P-->>B: 下单单位、物理量和取舍
        B->>P: 批准精确提案或拒绝调整
        P->>O: 唯一获准下单尝试
        O->>E: 提交并检查实际订单结果
        E-->>B: 基于证据的订单/例外状态
    end
```

## ④ 对比矩阵：数量控制、阶梯计算与收费语义

| 路径 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Shopify B2B 规则/量价 | 商户管理变体数量与 catalog 价格 | 合格计划/分配、认证买家上下文、固定 API 和当前车 | 每变体达标；固定量价/总体调整不叠；maximum 文案歧义待验证 | 规则不定义物理包装换算或 ERP 附加费 | 计划/app 条款与集成；直接公司 catalog 按官方计划要求 |
| commercetools 原生阶梯 | 组合式商业、限定价格与全量订单行阶梯 | 正确 price mode、客户/渠道/币种、当前行与折扣 | 拆行各自达标；Product Discount 影响；最低选价忽略阶梯 | 不等于渐进计费或外部合同总价 | 协商平台/运营费与定价治理 |
| D365 单位附加费 | ERP 权威销售/采购单位和收费 | 支持版本、换算、法人和实际定价模块配置 | 精确单位匹配不同于比例换算；缺因子可能不计费 | 补充商业计价，不是 storefront 结账或付款批准 | ERP 许可/集成、主数据维护与对账 |
| 外部合同/CPQ 计价 | 合同确需不同单位或渐进模型 | 获准服务，明确公式、范围、期限和订单映射 | 自负正确性与刷新，不继承原生引擎全部保证 | 独立权威，不是模型随意覆盖价格 | 服务合同、工程、审核与例外 |

没有全平台最低成本结论；必须保留各引擎语义，不能用共同“tier”名称掩盖契约差异。

## ⑤ 成本收益：符号总额、官方条款与未测结果

[七卡报告](../reports/2026-12-22-commerce-selection/quantity-pack-eligibility/index.html)不是 benchmark。`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`；单位/阶梯扰动均未执行。

- 简单因子已核验时，`Q_normalized = Q_order × f_item_variant_unit`；复杂情况按配置公式和舍入。缺因子为未知，不当作一。
- all-units 路径才用 `Goods_all_units = Q_price_unit × p_selected_tier(Q_eligible_line)`；另行确认渐进合同才用 `Goods_progressive = Σ(Q_in_band_j × p_band_j)`。
- `Total_proposal = Goods_after_valid_discounts + Applicable_unit_charges + Freight + Tax + Other_contract_charges`。已含价费用不重计，未知税运是待解决项，不写零。
- `C_agent = F_platform + N_queries × p_query + N_quotes × p_quote + C_master_data + C_approval + C_reconciliation + C_exceptions`。未取得实际输入前，次数/单价只是合成预算变量。
- `B_net = Verified_avoided_overbuy + Verified_avoided_price_errors + Verified_avoided_work - Incremental_cost - Verified_loss`。需求更少或总费用变高时，低单价不等于节省。

**官方价目**：未核验或引用厂商数值订阅/API 价格；上文计划和版本是官方产品事实，不是报价。取得主体/地区/用量合同，将其与合成调用量、商品量价例子分列。

## ⑥ 上线清单与官方来源

- [ ] 明确精确商品/变体、下单单位、计价单位和包装含义。
- [ ] 获取获准商品/变体换算、精度、舍入与有效版本。
- [ ] 核验客户/catalog 资格和当前 Shopify 计划的分配能力。
- [ ] 校验最小量、可选最大量和步长，不静默修正文档歧义。
- [ ] 每变体分别达标；无引擎依据不混颜色/尺码。
- [ ] 确认全量价/渐进价、每行/汇总资格。
- [ ] 保留拆分行定制、地址和会计维度。
- [ ] 核验 Product Discount、catalog 调整及优先级后再谈叠加节省。
- [ ] 核验 D365 版本/功能与实际定价模块配置。
- [ ] 缺换算和费用异常需审核，不承诺免费。
- [ ] 数量/单位变化后重读实际车/订单总额和错误。
- [ ] 超买、合并行、费用变化或总额上升重新批准。
- [ ] 规划门槛、非法步长、拆行、促销优先级、单位变化、缺换算沙盒案例。
- [ ] 计划与执行测试分开，商业指标未测则保持 null。

官方一手来源，访问 **2026-12-23 BJT**：

- **S1** [Shopify 数量规则与量价](https://help.shopify.com/en/manual/b2b/catalogs/quantity-pricing.md)：变体范围与固定量价/调整关系。
- **S2** [QuantityRule 2026-10](https://shopify.dev/docs/api/storefront/2026-10/objects/QuantityRule)：字段及本文明示的最大/最小文案矛盾。
- **S3** [QuantityPriceBreak 2026-10](https://shopify.dev/docs/api/storefront/2026-10/objects/QuantityPriceBreak)：门槛与变体价格。
- **S4** [Shopify B2B 各计划能力](https://help.shopify.com/en/manual/b2b/getting-started/plan-features.md)：当前数量功能及直接公司 catalog 限制，不推断首发日。
- **S5** [commercetools 定价与折扣](https://docs.commercetools.com/commerce/pricing-and-discounts-overview)：全量/每行阶梯、折扣与最低选价语义。
- **S6** [D365 行级费用单位](https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/line-charges-specific-unit)：版本、功能、类别和定价模块限定。
- **S7** [D365 计量单位管理](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/tasks/manage-unit-measure)：商品专用换算、精度和舍入。
- **S8** [commercetools 定价 API](https://docs.commercetools.com/api/pricing-and-discounts-apis-overview)：原生阶梯与外部价格责任。

AI 辅助原创综合。未复制来源价格表、私有合同或执行真实采购；业务承诺和歧义运行行为须人工/厂商审核。
