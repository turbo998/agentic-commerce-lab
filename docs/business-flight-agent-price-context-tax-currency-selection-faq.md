# 企业机票 Agent：只想统一显示币种，也可能改变报价上下文

[English](business-flight-agent-price-context-tax-currency-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/flight-price-context/study.html) · [SVG](../reports/2026-12-31-commerce-selection/flight-price-context/architecture.svg)

> 检索：2026-12-31 BJT。仅 `synthetic` 架构案例，未执行差旅、支付或税务操作。正确率、节省、支付成功率和时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：企业差旅 Agent 将已批准行程与替代行程换算为同一币种比较，必须保留**企业协议价/定价上下文**、选定行李座位、报价范围和实际支付币种。整齐的税费明细表不是权威含税总额。

关键厂商边界在 Travelport AirPrice reference 请求：不发送价格 modifiers 时，会沿用 Search 缓存；只要发送**任何** modifier，**全部**缓存 modifiers 都被丢弃，只用新请求里的字段。Agent 只新增一个币种 override，可能丢掉之前的 account-code/fare selection 等定价上下文。[1]

- **Travelport TripServices**：重定价时保留完整预期 modifier 集合，核验真实返回行程/brand 与 PCC/代理上下文。[1]
- **Duffel v2**：使用当前 priced offer/order 的总额、币种和已选服务范围；`tax_breakdown` 只解释费用，文档明确禁止用它计算或对账总额。[2][3]
- **Amadeus Self-Service**：区分 `total`、包含已选附加服务的 `grandTotal`，以及可能不同于请求币种的 `billingCurrency`。使用实际 priced offer，不能把 schema 例子当真实票价。[4][5]

**有日期的动态**：Duffel 于 **2026-09-28** 发布 `tax_breakdown`，用于单个已定价 offer/order，不在搜索结果返回；发布前创建订单返回空清单。[6] 未核验到 12 月 31 日当日发布。读取的 Amadeus schema 修订为 `d64e4c75f6f1a352824cddead504b3d582bc1b53`，提交于 2024-09-30，不冒充 2026 新 API。

## 2. 业务与架构师问答

### Q1：为什么“把两个选项都显示成美元”，可能破坏比较？

展示换算与供应商重定价是两种操作。Travelport currency override 改变 PCC 配置的默认结果币种；reference AirPrice 只要传入新 modifier，就替换整组 Search 缓存。[1] 应保留全部预期字段，例如企业 account codes、fare selection、售票地点和 validating carrier，并检查警告与实际返回 offer。

不能因为航班号一样，就认定协议价资格还在；也不能偷偷添加员工无权使用的企业协议代码。将已认证员工/受委托差旅助理映射到获准企业、差旅策略及 TMC 的 PCC/access group，提供方应用凭据本身不证明这种权利。

仅用于比较的 FX，应保留原金额/币种，并单列评估汇率、来源与时间。它不是供应商锁汇、付款批准或结算保证。若真实应付币种、服务范围或条款变化，购买/改签前应重新确认当前范围和成本。

### Q2：为什么不能用税费明细重建一个“更精确”的票价？

Duffel 明确说明税费明细可能为空、不完整，或各行币种不同于 `tax_currency`。缺少 code/currency/amount 的行会被丢弃，一些航司只给部分税。因此即使单币种，各行相加也可能小于 `tax_amount`；文档直接要求**不要用于总额对账或计算总额**。[2][3]

空数组表示“没有可用明细”，不是免税机票。`carrier_imposed` 为 null 是未知，不是 false；燃油附加费标签不证明政府税、可抵扣性或退款资格。Agent 可以解释已有证据，不能编造缺失税额或保证税额回收。

范围也不同：Duffel offer `total_amount` 包括全部乘客及税，但不含可能追加购买的服务；order `total_amount` 包括已订航班及服务的含税总额。`intended_payment_methods` 可能使返回总额采用航司实际收费币种，而非组织 billing currency。[2][3] 必须比较等价的已选行李/座位和实际范围，不能只匹配同名字段。

### Q3：重定价后应如何批准，怎样取得资金回执？

建议记录原行程与替代行程引用、乘客、当前提供方报价、已选附加服务、拟用支付方式上下文、实际应付币种、未决费用与有效期。这是企业控制设计，不冒充通用 API 合同。

Amadeus 官方 Flight Offers Price schema v1.3.0 和 Create Orders schema v1.10.0 将 `grandTotal` 定义为含费用和**已选**附加服务的总额；`billingCurrency` 可以不同于请求币种。[4][5] 不应把列出的所有服务再加一次，也不能把未返回的可选字段当零。官方 FAQ 将向顾客收款与向 consolidator 结算分开，预订记录不证明其中任何一笔已支付。[7]

若改变已出票行程，应取得实际改签报价与服务资格，而非只拿一条新搜索价格。替代/服务结果不明确时保留原单，不把税费显示差异变成自动取消重买。供应商订单/票据、处理商扣款、员工/公司发票证据分别核验。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 比较已批行程与替代方案] --> B{比较换算或供应商重定价}
    B -->|仅展示| C[保留原金额与标明的评估 FX]
    B -->|Travelport AirPrice| D[发送完整预期 modifier 上下文]
    B -->|Duffel priced offer| E[读取总额币种与已选服务范围]
    B -->|Amadeus price| F[读取已选 grand total 与 billing currency]
    C --> G[同范围比较及明确应付证据]
    D --> G
    E --> G
    F --> G
    G --> H{当前商业与支付批准}
    H -->|缺失或变化| I[复核而非扣款]
    H -->|有效| J[支持的预订或改签及独立回执]
```

```mermaid
flowchart LR
    U[员工或受托差旅助理] --> A[Agent 比较建议]
    A --> C[控制面<br/>企业身份 协议价上下文 附加服务 币种 批准]
    C --> T[Travelport<br/>搜索 modifiers AirPrice 实际报价]
    C --> D[Duffel<br/>定价 offer 总额与服务范围]
    C --> M[Amadeus<br/>Grand total 支付币种]
    T --> Q[当前提供方应付报价]
    D --> Q
    M --> Q
    Q --> P[获准预订或服务]
    P --> R[数据面<br/>订单 机票 处理商支付 发票]
    X[部分税费明细<br/>只作解释] --> A
    R --> V[商业对账]
    V --> C
```

```mermaid
sequenceDiagram
    participant U as 差旅审批人
    participant A as Agent
    participant C as 商业控制
    participant P as 提供方或 TMC
    participant F as 财务记录
    A->>C: 原行程 替代行程与建议展示币种
    C->>P: 以获准完整企业上下文定价
    P-->>C: 当前 offer 应付币种 服务和条件
    C->>C: 保留总额并分类部分税费解释
    C-->>U: 可比范围 应付金额与未知项
    U->>C: 批准当前具体建议
    C->>P: 支持的预订或改签操作
    C->>P: 读取原操作结果及机票订单
    C->>F: 读取真实扣款与发票
    C-->>U: 分别报告差旅结果和资金结果
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Travelport TripServices AirPrice | 既有 TMC/代理；reference/full payload 与价格 modifiers | 任一新 modifier 替换缓存集合；协议价和返回 brand 需对应 | PCC/代理配置、协议代码与航司级 NDC 支持 | 合同搜索/定价/预订调用、TMC 费、已选服务与支持 |
| Duffel v2 priced offer/order | 自建差旅产品；对象范围与币种映射 | 税行不完整/多币种；offer 不含额外服务，order 含已订服务 | 航司为记录源；当前订单与支付上下文仍重要 | 平台/预订合同、实际服务/支付费、FX 与运维 |
| Amadeus Self-Service 加 consolidator | 搜索/定价/下单，出票与服务另签 | `grandTotal` 对应已选服务和支付币种；不能从样例/缺失推断 | 固定公开 schema；consolidator 合同/市场及出票后服务另核验 | API 请求、consolidator/服务、网关、状态与异常 |
| 企业 Agent 加既有 TMC API | 多后端统一员工入口 | 应用负责同范围比较、展示 FX 标签和批准重新绑定 | 不替代代理资格，不自建通用 LLM 票价引擎 | 模型、适配器、报价状态、对账和人工 |

这些路径不是税额回收权或“最低全包价”的等价来源；需核对目标环境产品版本及合同中的航司/市场准入。

## 5. 指标计划与可视化学习

计划案例：企业代码搜索后仅传 currency modifier；空/部分税明细；税行不同币种；已含与可选行李；支付币种改变；预订/改签结果未知。

| 指标或输入 | 值 | 证据类型 |
|---|---|---|
| 错误比较/批准率 | `null` | `not_measured` |
| 已实现节省、转化、P95 | `null` | `not_measured` |
| 统一 USD/trip 平台价 | 未核验 | 不是 `official_list_price` |
| 税费/FX/批准案例 | 架构示意 | `synthetic` |

`C_case = 模型 + 搜索/定价调用 + 平台/TMC 范围 + 状态/对账 + 人工异常`。票款本金、已选服务、支付/FX 与软件运维分别核算，不把税费明细差额当节省或可抵扣 VAT。

[交互 H5](../reports/2026-12-31-commerce-selection/flight-price-context/study.html) · [SVG](../reports/2026-12-31-commerce-selection/flight-price-context/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/flight-price-context/index.html)。输入默认空白；勾选合成证据不批准预订、扣卡或报税。

## 6. 商业上线检查表

- [ ] 保留员工/助理委托、企业与真实代理/PCC 范围。
- [ ] 分离仅比较 FX、供应商重定价与支付币种。
- [ ] 修改任一 Travelport modifier 时发送完整预期集合。
- [ ] 重验协议价资格、行程、brand 和警告。
- [ ] 对比相同已选服务和乘客范围。
- [ ] 不汇总 Duffel 税行来计算或对账应付总额。
- [ ] 明细空和分类 null 为未知，不是零/false。
- [ ] 区分 Duffel offer 总额与已订 order 总额。
- [ ] 实际返回时读取 Amadeus 已选服务 grand total 和 billing currency。
- [ ] 应付范围/币种改变需重新批准，报价不自动授权付款。
- [ ] 服务未知时保留原预订，不自动重复购买。
- [ ] 订单/机票、处理商扣款和发票独立对账。

### 官方证据

1. [Travelport 当前 Flights Pricing Guide](https://developer.travelport.com/docs/flights/guides/flights-pricing-guide)
2. [Duffel v2 Offer：税费、服务与币种范围](https://duffel.com/docs/api/v2/offers/schema)
3. [Duffel v2 Order：已订总额与税费证据](https://duffel.com/docs/api/v2/orders/update-order-by-id)
4. [Amadeus Flight Offers Price v1.3.0，固定修订](https://github.com/amadeus4dev/amadeus-open-api-specification/blob/d64e4c75f6f1a352824cddead504b3d582bc1b53/spec/json/FlightOffersPrice_v1_swagger_specification.json)
5. [Amadeus Flight Create Orders v1.10.0，固定修订](https://github.com/amadeus4dev/amadeus-open-api-specification/blob/d64e4c75f6f1a352824cddead504b3d582bc1b53/spec/json/FlightCreateOrders_v1_swagger_specification.json)
6. [Duffel 2026-09-28 税费明细公告](https://changelog.duffel.com/announcements/tax-breakdown-on-offers-and-orders)
7. [Amadeus 官方 FAQ：支付与 consolidator 边界](https://amadeus4dev.github.io/developer-guides/faq/)

AI 辅助综合实时官方证据。未运行模型评估或商业 API。上线由航司/TMC、支付与财务负责人复核；税费标签不构成税务意见或回收权。
