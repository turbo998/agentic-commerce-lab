# 企业办公采购 Agent：审批要买五套，不代表商城已接受五套，更不能整单再买一次

[English](enterprise-office-procurement-ordering-api-partial-receipts-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向新员工办公用品/日常间接采购，从员工需求到ERP审批、商城执行和财务对账。案例 `synthetic`、业务结果 `not_measured`；未注册应用、使用TrialMode或创建真实订单。

## 📌 核心选型结论速览

**已有成熟采购审批平台，优先保留PunchOut/Punch-in回到ERP的控制链；确需对话式无头采购，再选获准的Ordering API，并承担逐行执行、替代卖家、部分接受及恢复责任。** Amazon Business API伙伴/客户onboarding和Order Placement角色是前提，不是公开文档一读就能替企业买东西。[S1][S2][S4]

企业批准的是具体主体、商品/单位/数量、价格允许范围、供应商和预算；商城接受/拒绝的是本次处理时的实际offer与可满足数量。**HTTP200可含拒绝，批准PO不等于已接受订单，accepted quantity不等于已付款/到货。**[S1][S2][S3]

请求5、接受3、拒绝2时，接受的3形成独立待核商业事实；只对剩余未满足量提出后续采购。不能为了恢复“5套完成”界面，换externalId整单重下5套，也不能把不允许部分履行的批准自动改成允许。

## 🎯 Q&A：员工、采购、商城和财务各自确认什么？

### Q1：员工说“帮新同事买五套”，Agent获得公司付款方式就能提交吗？

不能。先用企业身份与角色核谁申请、谁承担成本、哪个BuyingGroup、配送地址、商品/单位和采购政策，再取得ERP/业务审批与预算证据。Amazon请求中BuyerReference、BuyingGroupReference、StoredPaymentMethod与PO号是执行上下文，不是应用可省略内部授权的理由。[S1]

没有合法API准入或不能表达关键企业约束时，走已有PunchOut/Punch-in或受控人工流程，不让浏览器自动化绕过采购审批。Punch-in从Amazon Business开始选品，再把购物车送回采购系统批准/创建PO；PunchOut从采购系统出发，两者都不应把“购物车转回”当已成交。[S4]

### Q2：发了ExpectedUnitPrice或Offer ID，是否保证绝对预算和原卖家？

不能仅看字段存在。Expectations与**管理员为BuyingGroup配置的safeguards/tolerance**共同决定处理；允许浮动不等于买方批准只接受原价。若公司要求严格上限，应先确认配置和接口能够表达该上限；不足就不开放自动执行，不伪造更低基价去套规则。[S2][S3]

有效SelectedBuyingOptionReference会优先用于满足数量；开启Seller Substitutions时，剩余数量可来自其他offer，产生不同单价。替代约束不自动构成首选offer的全部合规验证；应用仍须核原offer/卖家是否符合公司授权。Low stock/Item unavailable配置可决定拒剩余量、整行或整单，不能想当然全有或全无。[S2]

### Q3：返回部分成功、超时或未知artifact时怎样恢复？

按request externalId与line externalId关联原请求，累加该行所有acceptedItems和rejectedItems数量；请求数量应与两者之和对齐。还需读取对应原生订单ID、实际价格/费用、交付等artifacts。多个acceptedItems不是同一行只能有一份价格/一条商城订单的保证。[S1][S2]

未知结果先用原externalId的orderDetails核实；不要新ID整单重试。API可能新增discriminator值，解码器可保留未知字段，但不能把未知财务/业务含义自动当通过。数量不守恒、缺关键证据或未授权部分履行，进入人工/对账；不假装已接受数量自动回滚，更不自动撤单/退款。

## 🧭 图解：选采购入口、分审批与执行、对账剩余需求

[交互式部分数量核对](../reports/2026-12-31-commerce-peer/study.html#office-procurement-partial) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/office-procurement-partial/architecture.svg)

```mermaid
flowchart TD
    A["员工办公采购诉求"] --> B{"现有系统与执行约束"}
    B -->|成熟采购平台/需原生选品体验| P["PunchOut或Punch-in → ERP申请/批准/PO"]
    B -->|获准无头API且可表达全部关键政策| H["Agent提案 → 企业审批 → Ordering API"]
    B -->|未准入/约束不可表达| M["受控人工，不绕审批"]
    P --> C["商城实际接受/拒绝与原生订单"]
    H --> C
    C --> R["按行/数量/offer/费用对账"]
    R --> N["剩余需求另提案与批准；不整单再买"]
```

```mermaid
flowchart LR
    E["员工意图"] --> A["Agent：目录/单位/候选提案"]
    A --> G["控制面：身份/预算/ERP审批/供应商政策"]
    G --> S["Amazon group safeguards + expectations"]
    S --> O["placeOrder：原externalId/逐行ID"]
    O --> Q["accepted / rejected数量与artifacts"]
    Q --> L["ERP PO执行账本"]
    Q --> D["orderDetails / 商城订单 / 后续交付"]
    L --> F["发票/支付/收货核实"]
    D --> F
```

```mermaid
sequenceDiagram
    participant U as 员工
    participant G as 企业控制面
    participant A as Amazon Business
    participant E as ERP/采购人
    U->>G: 具体办公采购需求
    G->>E: 买方/成本主体/商品/数量/价格/替代与部分履行政策
    E-->>G: 版本化批准或拒绝
    G->>A: 已批准上下文 + safeguards expectations + 原请求ID
    A-->>G: 原生接受/拒绝数量及artifacts，HTTP200也可能拒绝
    G->>G: 多项数量守恒、原订单与费用核对
    G->>A: 原externalId orderDetails处理未知
    G-->>E: 已接受义务与剩余需求分开
    E-->>G: 剩余量另批；未授权部分履行则人工处置
    Note over G,A: 不换ID整单再下，不把accepted当已付/已到货
```

## 📊 企业采购构建路径矩阵

| 路径 | 适合场景 / 生态 | 接入与运维 | 风控责任 | 成本 |
|---|---|---|---|---|
| ERP/采购平台 + Amazon PunchOut | 已有SAP Ariba/Coupa等采购流程，员工从采购平台选品 | 单点/购物车交接、申请、审批、PO与后续对账；按双方支持核准 | 购物车返回不是下单；批准PO与商城接受仍分开 | 平台/集成/维护合同，无本轮数字价目 |
| Amazon Punch-in + 采购平台 | 员工喜欢从Amazon站点开始，但采购控制保留在ERP | 站点购物车回传申请、状态与PO流程 | 不能把站点Submit-for-approval当最终购买；企业政策仍生效 [S4] | 双系统身份/状态与异常运维未测 |
| Agent + Amazon Ordering API | 获准伙伴/客户，需要定制对话式无头采购 | LWA授权、角色/组映射、safeguards、逐行artifacts、原ID恢复 | 企业控制面承担提案/批准/部分数量/替代及预算表达；不把API调用权当花钱权 [S1]–[S3] | 开发、用量、审批、订单财务对账与人工例外，无实测TCO |
| 受控采购人工 | 低量、高例外、未获API准入或严格约束不匹配 | 人工选品与审批，回填真实商城证据 | 不代替自动系统假报成功；仍分原订单/剩余需求 | 人工/平台/错误处理成本需测 |

上表比较控制链与集成方式，不声称任何ERP连接器免配置、任意企业可直接获得API，或所有partial行为都相同。

## 🧪 有效采购完成率、成本与七卡报告

分母应是获准且需求明确的采购行/数量；分别测合规接受量、未满足量、重复采购、正确供应商、ERP对账和真实收货/付款。拿HTTP成功率或“PO已批准”计满额采购完成会虚高效果。

`C = 采购平台/渠道条款 + 商品提案/检索 + 审批与预算服务 + 原生订单适配 + 分项财务/交付对账 + 部分/异常人工处理`。已接受数量的资金义务与未满足数量的预算预留分别管理。

| 项目 | 状态 / 属性 |
|---|---|
| 合规完成率、节省工时、重复采购率、P95、实际费用 | `not_measured` / JSON `null` |
| 5请求=3接受+2拒绝 | `synthetic` 学习数据，不是真实商城响应 |
| Safeguards与部分执行 | 官方契约；本轮未配置或调用 |
| 数字official_list_price | 无已核实价目，不杜撰 |

[七卡](../reports/2026-12-31-commerce-peer/office-procurement-partial/index.html)与学习台只演示数量/授权解释。离线数量算术不验证商城身份、offer、价格、原生订单、支付或交付，也不构成可执行采购批准。

**能力雷达**：当前官方Ordering/Punch-in文档已核验；API路径中的2022-10-30与示例日期不等首次发布日期，更不证明本次1月1日当日突破或热度第一。

## 🛠️ 企业采购上线 Checklist

- [ ] 已完成伙伴/客户onboarding并具备适用Order Placement角色。
- [ ] 企业身份、成本主体、BuyingGroup、买方、配送与付款上下文真实获准。
- [ ] 审批绑定商品/单位/数量/供应商、浮动、替代和部分履行政策。
- [ ] 管理员safeguards实际配置已核；不关闭规则或造基价强求下单。
- [ ] 订单和行externalId分别维护；超时先查原请求。
- [ ] 接受/拒绝数量及多项artifacts完整解释；未知不补零。
- [ ] 未授权partial时人工处置真实已接受义务，不假装自动回滚。
- [ ] 剩余需求新提案/批准，不整单重购；取消/退款另验权限与实际可行性。
- [ ] PO、商城订单、发票、支付与收货分别对账。
- [ ] TrialMode/沙盒也须另获准；本研究无商城或资金操作。

### 官方来源

- [S1 · Amazon Business placing an order：准入、属性、ID与结果](https://docs.business.amazon.com/docs/placing-an-order)
- [S2 · Ordering overview：外部ID查询、部分数量与替代卖家](https://docs.business.amazon.com/docs/ordering-api-overview)
- [S3 · Safeguards：管理员配置、容差与HTTP200业务拒绝](https://docs.business.amazon.com/docs/using-order-safeguards)
- [S4 · Punch-in与PunchOut的ERP审批/PO控制链](https://docs.business.amazon.com/docs/punch-in-integration-guide)

原创 AI 辅助架构研究，不构成真实采购、下单、付款或自动退款权限。
