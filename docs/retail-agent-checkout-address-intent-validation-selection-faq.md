# Checkout Agent：邮政地址完整，也可能不是顾客想送的地方

[English](retail-agent-checkout-address-intent-validation-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未提交真实地址、改 profile/order、选 carrier 或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：购物 Agent 从对话取得公寓地址准备 checkout，不能将顾客本意城市/单元静默换成“看起来合理”的标准化结果，再当顾客批准。

- **Google Address Validation** 可 addressComplete=true，同时 Confirm、有 replaced/unconfirmed components；完整、granularity、真实意图不同。[1][2]
- **Smarty US** 区分 primary 已确认与 apartment missing/unconfirmed；building/lobby 可以合法，而 unit 数据不全。[4]
- **Loqate Capture Find** 返回 candidate IDs，不是最终格式地址，必须以 **Retrieve** 收尾；不能把 Agent server 所在地当顾客所在地。[5][6]

选对应 capture/validation 与国家数据，再独立处理顾客确认、商户 shipping/tax/order。

**范围/资格**：Google 为 v1 和 **US** DPV；全球质量/metadata 不同，不推全球可用或相同字段。[7] Loqate Find **v1.20**、Retrieve **v1.30**，字段/license 随 dataset；Smarty 此证据为 **US Street**，非所有国家。[3][4][5][6] 未核验 1 月 1 日新发布或送达准确率。

## 2. 业务与架构师问答

### Q1：addressComplete/ACCEPT，就能写进订单吗？

不能。Google confirm 示例按输入城市替换 postcode，但顾客本意是另一城市；结果仍 complete，却 granularity 下降、有 unconfirmed。可能是有效标准地址，却非顾客想去地方。[2]

possibleNextAction 是 Fix/Add subpremises/Confirm/Accept 建议，不是 guarantee 或商业授权；Google 明确按 risk tolerance 配逻辑，也讨论新建房等数据库没有的原地址可按政策接受。[1]

保留原输入、返回组件/变化和实际确认地址；格式美化与重大终点变化不必同样追问，按已评审商户政策，不编“模型置信百分比”。

批准还应指明记录：此 cart delivery-address 变更不授权改账户 default、billing address 或已付履约记录。

### Q2：Street/building 已确认，公寓就正确吗？

不普遍。Google dedicated US table：**D** primary confirmed/secondary missing，**S** supplied secondary 未证实，**Y** primary/适用secondary确认；USPS 数据不保证全有，DPV 不反映所有 input correction。[3]

本文按 dedicated US table，一般 workflow 的 S 段措辞较不精确；实际实现要核 contract，不混拷片段做不可逆订单规则。[1][3]

Smarty 专门指南同样区分 D/S，需看 footnotes，并解释 unit 数据可能未更新；缺 unit 是 potentially incomplete，不是 building 自动无效。[4]

需时询问/确认真实单元，不捏造、不静默丢弃，也不因不全就黑名单顾客。邮政确认不认证买家身份，更不证明包裹已收。

### Q3：首个 autocomplete 匹配能直接当完整地址吗？

不能。Loqate Find 可返回需继续 drill-down 的 container，不返回最终formatted address；须把 Address-type ID 给 Retrieve，postcode/container ID 不是成品。[5][6]

Find 文档不消耗 credit，Retrieve 消耗；额外字段随国家 dataset/license，免费搜候选不等于免费完整集成或可送达证明。

Middleware/Agent 调用需处理 IP bias，不把云端 server IP 充当终端用户；Country/market 限制来自合法 checkout context，不是任意最近匹配。[5]

顾客批准建议地址后，商户仍要核支持的 shipping/service/tax 和当前 quote，实质变化后再批准 checkout。真实地址证据最小化/控权限；本轮未核生产 retention terms 或通用费用。

## 3. 决策与 checkout 架构

```mermaid
flowchart TD
    A[Agent 收到顾客配送地址] --> B[绑定 cart customer country 原输入]
    B --> C{Evidence path}
    C -->|Google validation| D[Complete granularity changed components verdict]
    C -->|Smarty US| E[Primary/secondary DPV 和 footnotes]
    C -->|Loqate capture| F[Find drill-down 后 Address Retrieve]
    D --> G{意图终点或 unit 未决}
    E --> G
    F --> G
    G -->|是| H[顾客澄清或获准例外]
    G -->|否| I[按已评审 address policy]
    H --> I
    I --> J[商户 shipping/tax/order quote]
    J --> K[批准真实 checkout，再核 order/delivery]
```

```mermaid
flowchart LR
    U[顾客地址意图] --> A[购物 Agent]
    A --> C[控制面<br/>Customer Cart Country Address-change scope]
    C --> G[Google<br/>Verdict 与 component changes]
    C --> S[Smarty US<br/>Secondary-unit data coverage]
    C --> L[Loqate<br/>Candidate capture 与 formatted Retrieve]
    G --> B[原始 返回 顾客确认地址]
    S --> B
    L --> B
    B --> O[商户数据面<br/>Shipping Tax Current order quote]
    O --> P[获准 checkout/payment]
    P --> R[真实 shipment/delivery receipts]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as 购物 Agent
    participant V as 地址服务
    participant M as Merchant checkout
    U->>A: 送到我说的公寓
    A->>V: 获准范围 validation/capture
    V-->>A: Candidate 或 formatted address/质量信号
    A->>V: 必需 Retrieve 或 revalidation
    A-->>U: 确认重大替换或缺 unit
    U-->>A: 真实意图或获准原输入
    A->>M: 仅此 cart 获准地址提案
    M-->>A: 当前 shipping/tax/order 影响
    U-->>A: 批准真实购买条件
    M-->>A: 真订单付款及后续交付
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Google Address Validation | Component/verdict-driven checkout | Complete/Accept 非意图证明，国家 metadata 有别 | v1、真实 country coverage/terms | 请求、确认 UX、retention、例外 |
| Smarty US Street secondary | US building/apartment | Primary 合法但 secondary缺失/未证实 | US product/license、DPV 解释 | 请求、unit 澄清、异常 |
| Loqate Find/Retrieve | Interactive capture 后完整record | ID/container非成品、server IP、dataset license | Find1.20/Retrieve1.30、真实国家数据 | Retrieve credits、optional data、集成确认 |
| Merchant checkout/order adapter | 真终点/service/cost 批准 | 质量信号不授权 global profile/paid order 修改 | Native commerce 管 shipping/tax/order | 模型状态、quote、批准、交付客服 |

相关但不同的 capture/validation/transaction 层；未核验同范围 `official_list_price`、误拒率或送达保证。

## 5. 指标计划与可视化学习

计划案例：complete但改city/postal、missing/unconfirmed unit、USPS缺字段、首Find为container、server IP bias、新建筑、顾客拒normalized、改址影响shipping。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 真实意图地址/unit 处理正确性 | `null` | `not_measured` |
| Checkout完成、误投、P95 | `null` | `not_measured` |
| 通用完整地址查询费 | 未核验 | 不是 `official_list_price` |
| 地址/确认案例与预算 | 架构示意 | `synthetic` |

`C_address = 模型澄清 + capture/retrieve/validation + merchant quote + 获准更新 + 交付异常`。API quality labels 不是实测模型 confidence。

[交互 H5](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/index.html)。

## 6. 商业上线检查表

- [ ] 绑定 customer/cart/country 与准确改址范围。
- [ ] 保留原始、返回、实际确认值。
- [ ] 不只 complete，核 granularity/component changes。
- [ ] Verdict 按政策，不当 guarantee。
- [ ] 用 dedicated US DPV 和真实字段可用性。
- [ ] 缺 unit 不捏造 apartment。
- [ ] Primary/secondary 证据不全不同于无效身份。
- [ ] Loqate capture 以 Address Retrieve 收尾。
- [ ] 有意配置 middleware/IP/country。
- [ ] 上线前核 dataset/region/license/retention。
- [ ] 购买前重核 shipping/tax/order。
- [ ] 邮政校验、买方批准、交付付款分别回执。

### 官方证据

1. [Google validation handling 与风险政策](https://developers.google.com/maps/documentation/address-validation/build-validation-logic)
2. [Google complete/replaced/unconfirmed 示例](https://developers.google.com/maps/documentation/address-validation/confirm-address-example)
3. [Google dedicated US DPV/USPS 缺数据](https://developers.google.com/maps/documentation/address-validation/handle-us-address)
4. [Smarty apartment/unit 与数据库限制](https://www.smarty.com/docs/how-do-i-determine-if-a-suite-or-apartment-number-is-valid)
5. [Loqate Find/container/middleware](https://docs.loqate.com/api-reference/address-capture/find)
6. [Loqate Retrieve/dataset/credit](https://docs.loqate.com/api-reference/address-capture/retrieve)
7. [Google country coverage、metadata/preview 资格](https://developers.google.com/maps/documentation/address-validation/coverage)

AI 辅助综合，未真实地址/API 测试；商户运营/privacy owners 须核 coverage、policy 与合法数据处理。
