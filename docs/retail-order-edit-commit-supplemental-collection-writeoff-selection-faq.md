# 零售订单编辑与补收款：改完订单何时才算真正收妥？

[English](retail-order-edit-commit-supplemental-collection-writeoff-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/order-edit-collection/index.html)

## ① 摘要：编辑已提交、余额归零，都不证明新增现金收妥

**订单变更、买家同意、收款与豁免余额分别取证。** Shopify `orderEditCommit` 应用暂存修改，可能留下补款或退款义务；发送 invoice 不等于收钱。write-off 指南明确说明：可以不新增支付交易而减少 outstanding，全部豁免后甚至显示财务状态 `PAID`。因此“编辑成功”或“PAID”都不能单独证明补款已收。[S1][S2][S7]

**合成场景**：零售买家结账后请助手加一件配件。商户应批准变更范围、计算真实待收金额并选择支持的收款路径，不能把原付款当成无限后续扣款权限。

本主题聚焦**编辑后的财务差额及证据**，不同于已有发货前 WMS 锁/地址修改主题。未操作店铺、invoice 邮件、mandate、付款或退款。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为 `null`，不是模型实测 benchmark。

官方正文访问日 **2026-12-23 BJT**。S2–S6 明确固定 **2026-10**；混合版本的 S1/S7 包含 **2027-01 及以后**功能，文档存在不证明其在 2026-10 已稳定或可生产使用。商户 Admin 能力与 API 可用性不能混同。不推断发布日期、所有套餐资格、费用或 SLA。

## ② Q1 / Q2 / Q3：提交、收款与对账使用不同权限

### Q1：编辑实际批准和通知了什么？

`orderEditBegin` 建立 calculated order，暂存后由 `orderEditCommit` 应用。检查 GraphQL errors 和 `userErrors`，再读取实际订单、金额、交易及 outstanding。订单编辑 webhook 描述变化，不是完整新快照，更不是支付证据；保存 edit 身份并关联原订单。[S1][S2]

`notifyCustomer=true` 时，指南描述有邮箱且余额超过 pending PayPal transactions 的条件下发送 invoice，否则发送编辑通知；店铺、订单、渠道、来源设置可能抑制通知，归档/取消条件也可能抑制 invoice。布尔值不等于已送达、买家批准或收款成功；`orderInvoiceSend` 本身只是 invoice 邮件操作，不是扣款 API。本研究未发送任何邮件。[S1][S3]

编辑含订阅订单不修改 subscription contract；币种、未履约行、受保护数据、历史订单和 app scope 限制仍有效。指南的暂存地址变更 mutation 标为 2027-01 及以后，不可因同页出现就放进 2026-10 实现。[S1]

### Q2：Agent 可以直接从原卡多扣差价吗？

不能仅凭订单编辑。Shopify capture 指南说不能收超过客户原先授权的金额；加购可以另发差额 invoice 或新下单。多次 capture 依赖提供商支持，仍受原授权总额限制；Shopify Payments 还有特定 Plus/卡种条件。不能假设存在通用 incremental authorization 能力。[S8]

若确有覆盖该动作的有效 **PaymentMandate**，`orderCreateMandatePayment` 是另一个异步动作。S4 要求 `write_payment_mandate`、用户 `pay_orders_by_vaulted_card` 权限，且**使用 amount 字段需 Shopify Plus**；不是说整个 mutation 一律 Plus-only，更不是任意已存支付引用都能批准加购。执行前核实 mandate 范围、订单/计划映射、买家同意和当前金额。

默认 `autoCapture=true`；`false` 仅请求授权而非 capture。返回 Job/payment reference 不是收款成功；应读 job-result 的 `done`、`status`、`errors`，以及最终订单/支付状态。`done` 仅说明任务运行过。相同支付重试复用幂等键，不同已批准支付使用不同身份；必须协调 invoice checkout 与 mandate 路径，避免并发收取同一义务。[S4][S5]

### Q3：人工记账和 write-off 如何改变 PAID 的解释？

不要把 `orderMarkAsPaid` 一概说成不扣款，也不能一概说成扣原卡。S6 说明：按当前支付状态，它会为**全部 outstanding**记录 sale，或 capture 已有授权；需要 `write_orders` 和员工权限。离线记账先核对真实外部收款；授权分支先核实 capture 权限和结果。不能用于伪造未收到的加购款。

S7 的 write-off 记录商户不再收取余额的决定，**不是付款，也不是折扣**，订单总额不变，不新增支付交易；全额核销却可令财务状态变成 `PAID`。指南标注 API 为 **2027-01 及以后**，而 Admin 可能已有 waived balance；旧 API 的 sales agreements 可能显示 `UnknownSale` / `UNKNOWN`。所以旧集成可能先遭遇会计影响，却没有新 mutation 或类型化字段；必须按版本适配，不把 unknown sale 归零或当现金。

后续降额/退款可能与既有 write-off 联动。分别保存订单总值、真实支付交易、outstanding、当前 write-off 和 reversal，使用支持的当前预览及重读，不能直接把编辑差额全部退回。未决支付/退款仍是义务，不自动成为补偿成功。

## ③ 三幅图：金额决策、架构与授权/订单顺序

仅用有文字标签的逻辑角色，不用自造服务图标。

### 编辑后财务决策树

```mermaid
flowchart TD
    A["合成加购配件请求"] --> B["批准范围并暂存当前价格修改"]
    B --> C["提交并重读实际订单"]
    C --> D{"当前财务义务？"}
    D -->|待收余额| E{"mandate有效且能力满足？"}
    E -->|是| F["独立批准的异步付款"]
    E -->|否| G["支持的买家invoice或checkout"]
    D -->|商户豁免| H["批准且版本支持的核销，不是现金"]
    D -->|应退款| I["依真实支付台账批准退款"]
    D -->|无待收| J["解释真实付款及豁免"]
    F --> K["核对任务及支付结果"]
    G --> K
    K --> L["独立履约政策"]
    H --> L
    I --> L
    J --> L
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["买家"] --> A["Agent提案"]
        A --> P["范围、收款或豁免审批"]
    end
    subgraph DP["订单及财务数据平面"]
        P --> V["订单版本、金额和权限校验"]
        V --> E["Calculated edit及commit适配器"]
        E --> R["权威订单重读"]
        R --> L["编辑及财务义务台账"]
        L --> O["唯一收款协调器"]
        O --> I["Invoice或买家checkout"]
        O --> M["有效mandate支付适配器"]
        I --> Q["已核实交易对账"]
        M --> Q
        Q --> L
        L --> W["独立豁免及退款台账"]
        L --> F["批准的履约评估"]
    end
```

### 授权、编辑与收款顺序

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant P as 政策和订单服务
    participant S as Shopify适配器
    participant L as 财务义务台账
    B->>A: 请求加购配件
    A->>P: 当前范围及价格提案
    P-->>B: 确认变更购买和收款路径
    B->>P: 批准允许范围
    P->>S: 暂存并提交批准的编辑
    S-->>L: 编辑结果，重读余额及交易
    alt 需买家checkout
        P-->>B: 支持的支付交接
        B->>S: 完成支持的支付流程
    else 有效mandate及权限覆盖
        P->>S: 独立支付，稳定重试身份
        S-->>L: 异步引用及实际后续结果
    else 商户批准豁免
        P->>S: 版本支持的豁免流程
        S-->>L: Write-off证据，不是支付
    end
    L->>S: 核对当前义务及真实支付
    L-->>B: 按证据说明已付、豁免、待定或失败
```

## ④ 比较矩阵：依据同意与会计含义选路径

| 路径 | 适配 | 集成 | 风险及前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| 编辑commit加invoice/买家checkout | 买家需要批准并付加购款 | Calculated order、commit、通知条件和真实支付结果 | Commit/邮件不是付款；通知可受抑制；并发路径风险 | 商户订单流，不是跨商户权限 | 适用处理费、集成、通知、客服和对账 |
| 现有授权capture | 金额已被有效授权覆盖 | 当前授权、金额、支持的capture及交易 | 不能因总价增加而突破原授权；提供商/计划/卡种限制 | 资金冻结/capture不同于新加购同意 | 合同动作费和授权到期敞口 |
| 有效mandate支付 | 获准延期付款场景确实覆盖动作 | Mandate范围、app/员工权限、异步结果和幂等 | amount字段需Plus；任务结束不等于成功；autoCapture有差别 | 独立支付动作，不是编辑必然副作用 | 适用支付合同、任务/事件和例外处理 |
| `orderMarkAsPaid` | 已核实离线收款或支持的已有授权分支 | 读取当前支付状态和结果交易 | 可能记全部待收或capture；不能掩盖未收款 | 状态相关的财务记账/控制动作 | 对账、适用capture成本和审计 |
| 批准write-off | 商户主动放弃收款 | 支持版本/scope、豁免批准和独立台账 | 新API为2027-01+；旧读模型可未知sale；PAID可含豁免 | 非现金、非折扣，不改变订单总额 | 批准放弃的对价、会计和集成 |

## ⑤ 成本与收益：收入、收款与豁免分别计分母

[七卡就绪报告](../reports/2026-12-22-commerce-selection/order-edit-collection/index.html)为合成研究；`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。收款竞争用例仅规划，未执行。

- `Commercial_delta = 当前有效订单总额 - 先前有效总额`，须同币种/上下文；**不自动等于应扣金额**。
- `Collection_instruction = 当前提供商outstanding`，还受 pending 交易、已有收款尝试、mandate/同意范围及支持的支付计划约束；执行前重读，不通过多个路径各收一遍。
- `Cash_collected = Σ(已确认真实支付收款)`，退款/reversal 另核对；豁免或虚构人工付款不计现金。
- `C_total = 集成 + 适用处理费 + 通知 + 异步对账 + 审核 + 例外 + 批准豁免`；`B_net = 已核实增量毛利 - 增量成本 - 已核实损失`。未实测收益。

**官方价目表单列**：未核实/引用任何数值 Shopify、PSP、invoice、mandate 或 write-off 费用；应取实际计划、提供商、国家和动作合同。官方价目、合成用量和真实结算成本分开，未知费不为零；任务耗时与邮件送达不是本轮实测 SLA。

## ⑥ 上线清单与官方来源

- [ ] 固定 API 版本，区分当前参考与 2027-01 前瞻章节。
- [ ] 验证编辑scope、受保护数据及订单/币种资格。
- [ ] 获得买家/商户对变更范围及收款路径批准。
- [ ] 检查commit错误并重查实际订单及金额上下文。
- [ ] 编辑webhook视为差量，而非完整状态或支付证据。
- [ ] 处理通知抑制、缺邮箱及pending PayPal条件。
- [ ] 不因订单总额增加而突破原授权。
- [ ] 核实mandate范围、员工/app权限及amount字段Plus资格。
- [ ] 检查异步status/errors及真实付款，不只看done。
- [ ] 仅同一重试复用支付身份，协调invoice和mandate路径。
- [ ] 使用前明确orderMarkAsPaid的状态相关效果。
- [ ] 分离真实收款、折扣、write-off及reversal报表。
- [ ] 处理旧版本UnknownSale，不发明现金或零值。
- [ ] 规划重复收款、过期编辑、失败支付及核销/退款联动；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [编辑已有订单](https://shopify.dev/docs/apps/build/orders-fulfillment/order-management-apps/edit-orders)：流程、限制、通知条件、webhook差量及地址变更版本限定。
- **S2** [2026-10 orderEditCommit](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderEditCommit)：提交、余额及既有write-off联动。
- **S3** [2026-10 orderInvoiceSend](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderInvoiceSend)：invoice邮件动作。
- **S4** [2026-10 orderCreateMandatePayment](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderCreateMandatePayment)：mandate、权限、amount字段、capture和重试合同。
- **S5** [2026-10 mandate支付job result](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/OrderCreateMandatePaymentJobResult)：done/status/errors区分。
- **S6** [2026-10 orderMarkAsPaid](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderMarkAsPaid)：记账与现有授权capture分支。
- **S7** [Write off order balances](https://shopify.dev/docs/apps/build/orders-fulfillment/order-management-apps/write-off-order-balances)：2027-01+ API限定、Admin/旧读模型及非现金PAID。
- **S8** [Capture payments](https://help.shopify.com/en/manual/fulfillment/managing-orders/payments/capturing-payments)：原授权上限和提供商/计划/卡种限制。

AI 辅助原创综合，无源文批量复制或真实交易。生产财务和客户通信动作需责任人复核。
