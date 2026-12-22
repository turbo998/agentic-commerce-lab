# 零售逆向物流收货与客户贷项：哪份证据关闭哪项义务？

[English](retail-return-receipt-disposition-credit-refund-evidence-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/return-receipt-ledgers/index.html)

## ① 摘要：包裹收到、商品回库、开贷项与退款是不同事件

**物流、库存、客户贷项和支付分别取证。** D365 Sales returns 区分退货授权、到货/检验、处置、实物过账和开票。Shopify `returnProcess` 确认数量/处置，也可选择发起退款；`returnClose` 改退货状态，不证明资金收到。其 `Refund` 参考明确警告：对象存在不保证钱已退回，应检查关联交易状态。[S1–S6]

**合成场景**：服饰零售商只收到部分获准退回的货品；检验后部分可再售，一件损坏。Agent 应分别解释到货、库存过账、批准贷项及未决支付，不能凭承运商扫描把所有义务关闭。

本主题研究**跨台账收货与处置证据**，不是退货欺诈分、退款去向比较或工业维保。未操作包裹、仓库、客户、退款或换货订单。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为 `null`，不是模型实测 benchmark。

官方正文访问日 **2026-12-23 BJT**。Shopify API 固定 **2026-10**；当前 exchange 指南里的 `returnCreate`/`returnProcess` `@idempotent` 示例明确限定 **2027-01**，不能推断 2026-10 支持，也不把未来文档当稳定发布证明。D365 受许可产品、库存模型、仓库设置和财务政策限制。

## ② Q1 / Q2 / Q3：实物流与财务迁移分别识别

### Q1：退货授权或包裹扫描何时才能变成库存？

RMA 批准退回；D365 明确说这本身不要求接受货品或给客户贷项。到货登记、必要隔离检验和处置决定商户接受什么。承运商送达证明运输事件，不证明商品身份、接受数量、品相或可售库存。证据应绑定原发票/履约行及真实收货地点。[S1]

D365 **Find sales order** 将退货行关联已开票销售行，带回价格、折扣、成本并校验不超过已开票数量。缺原引用时，item-master 默认值可能不同，导致过度贷记或退回估值错误；原单位成本和客户售价也是不同金额，不能以退款价格计库存回收价值。

Packing slip 过账执行实物库存更新和处置；invoice 过账更新财务交易。官方允许不单独做 packing slip，在 invoicing 中完成相关步骤，因此要求应是**实际过账效果的证据，而非自造固定两次 API 顺序**。账务分录受 posting 设置影响；部分收货或混合处置可能须先拆行，按行/地点追踪预期、收到、接受和过账数量。[S1]

### Q2：处置就一定触发退款或换货吗？

由选择且批准的处置与实际处理数量决定。D365 **Credit、Scrap、Replace and credit、Replace and scrap、Return to customer、Credit only** 对库存、贷项和替换有不同效果。收到不等于回可售库存；实物拒绝不等于给客户贷项；credit-only 可不收货而批准。费用及原折扣仍影响贷项。[S1]

Shopify Return 记录意图；exchange 指南说明创建时不确认换货，也不创建换货 fulfillment order，`returnProcess` 才会做。其 `financialTransfer` 是可选项，因此处理成功不能普遍推导为已发退款。分别查询 processed/unprocessed 数量、处置、换货履约单、金融转移和退款交易。[S2][S3][S6]

Shopify 只对**买家净应付余额**的换货自动设付款 hold；等价或应退差额换货不因此自动 hold。商户可另有收到/检验后才发换货的政策；没有 `AWAITING_PAYMENT` 不证明实物条件已满足，也不能付完一张 invoice 就释放其他 hold。[S6]

### Q3：如何处理关闭、重复事件和延迟退款？

`returnClose` 设置 `CLOSED`，参考建议在工作完成后关闭；并没有宣称这个动作独立验证所有仓库、ERP 或支付义务。Case 状态布尔值之外仍需对账视图。Refund 对象同样需读关联交易状态；提供商完成也不是客户银行入账日承诺。[S4][S5]

按原履约/发票行、接受数量、收货/处置和财务操作建立业务唯一性。重复扫描不能重复回库、贷记、退款或创建换货。未知响应先查原资源和生成单据再重放；固定 Shopify 2026-10 时，不假设 **2027-01** 才支持的原生 directive 已保护动作。用应用串行和所固定版本支持的恢复机制，不声称跨系统原子性。

实物完成与财务例外独立可见。物流 case 关闭仍可能欠有效贷项/退款；credit-only 也可无需实物库存。若库存已过账而金融动作失败，保留义务，升级或重试原批准动作，不能再回库一次或无关转账补偿。

## ③ 三幅图：收货决策、跨台账架构与授权/订单顺序

有文字标签的逻辑角色，不用自造服务图标。

### 收货与处置决策树

```mermaid
flowchart TD
    A["合成退货到达"] --> B["匹配RMA和原发票或履约"]
    B --> C{"实收数量和检验证据齐备？"}
    C -->|否| D["记录部分或隔离，保留未决义务"]
    C -->|是| E{"批准的处置？"}
    E -->|回库| F["接受的库存过账到正确地点"]
    E -->|报废或退回客户| G["分别过账非可售处置"]
    E -->|无货credit only| H["不虚构收货或库存"]
    F --> I["独立计算批准的客户贷项"]
    G --> I
    H --> I
    I --> J{"需要金融动作？"}
    J -->|是| K["开贷项并核对真实退款或余额"]
    J -->|否| L["记录合理的无转移结果"]
    K --> M["仅关闭已解决工作，例外保持可见"]
    L --> M
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["客户及退货负责人"] --> A["Agent解释和提案"]
        A --> P["接受、处置、贷项及换货批准"]
    end
    subgraph DP["退货数据平面"]
        T["承运商和收货证据"] --> V["原订单行与数量校验"]
        P --> V
        V --> L["跨台账核对记录"]
        L --> W["仓库及库存过账"]
        L --> E["ERP贷项及成本适配器"]
        L --> S["Shopify退货与换货适配器"]
        S --> R["真实退款交易核对"]
        W --> L
        E --> L
        R --> L
        L --> O["独立换货发货评估"]
        L --> X["未决金融义务"]
    end
```

### 授权、收货与客户贷项顺序

```mermaid
sequenceDiagram
    participant C as 客户
    participant A as Agent
    participant P as 退货政策服务
    participant W as 仓库
    participant E as 商务与ERP适配器
    participant L as 义务台账
    C->>A: 申请退回原订单商品
    A->>P: 原行引用及退货提案
    P-->>C: 批准退货或credit only条件
    opt 要求实物退货
        W->>L: 实收数量及检验证据
        P->>W: 批准各行处置
        W-->>L: 实际实物过账引用
    end
    P->>E: 批准处理数量和财务方式
    E-->>L: 退货、贷项及可选退款引用
    L->>E: 读取真实单据和支付状态
    alt 实物和财务义务解决
        L-->>A: 符合条件的工作可关闭
    else 库存已过账但贷项或退款未决
        L-->>A: 财务例外保持可见
    end
    A-->>C: 分别说明收到、贷记和退款状态
```

## ④ 比较矩阵：为每个事实选择权威系统

| 路径/事实 | 适配 | 集成 | 风险与前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| 承运商送达/仓库到货 | 确认运输及收货证据 | RMA、包裹、地点、行和检验映射 | 扫描不是接受、身份或可售库存 | 物流证据，不是贷项/支付权限 | 逆向运费、收货、检验和例外 |
| D365处置与实物过账 | ERP库存/成本及各行结果 | 原发票、拆行、处置、packing slip或invoice效果 | 默认价格、部分数量与posting设置；并非收货都回库 | 实物更新不同于财务贷项；替换是独立sales order | ERP/WMS许可、操作、报废、估值和对账 |
| Shopify returnProcess | 确认退换数量和可选金融动作 | Return/line/reverse-line引用、处置、可选transfer和重读 | Process才创建换货履约；退款可选；幂等按版本 | 订单退货流，不是外部仓库检验真相 | App/平台条款、操作、转移和例外 |
| 客户贷项/付款退款 | 满足批准的金融义务 | 原销售、费用/折扣、贷项和真实交易 | Credit note/Refund不是银行到账；部分/历史退款要核对 | 财务台账不同于库存和承运商状态 | 真实处理/保留费、财务操作和未决义务 |
| 退货关闭/替换放行 | 业务完成及后续发货 | 已核对义务和独立替换批准 | CLOSED和缺付款hold不证明全局完成 | Case状态与发货政策，不是现金转移 | 审核、客服和批准的替换成本 |

## ⑤ 成本与收益：库存回收与客户贷项不能重复计量

[七卡就绪报告](../reports/2026-12-22-commerce-selection/return-receipt-ledgers/index.html)为合成研究；`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。重复/部分收货用例仅规划，未执行。

- `C_return = 逆向运费 + 收货 + 检验 + 处置 + 系统动作 + 财务对账 + 例外 + 适用支付成本`。
- `Recovered_inventory_value = Σ(接受的可售数量 × 有效退回单位成本)`，按库存模型，不用授权数量或客户退款价格。
- `Open_customer_obligation = 批准贷项或返还 - 已确认应用的满足 - 批准合法调整`。贷项应用与现金满足须追踪，但同一义务不重复扣减。
- `B_net = 已核实回收 + 已核实节省工作 - 增量成本 - 已核实损失`；未测回收率、节省或退款延迟。

**官方价目表单列**：未核实/引用任何数值 Shopify、ERP、仓库、承运商或退款费；取实际合同/实体/地点价格。官方价、合成数量和真实发票分开，未知费非零。退货期限与状态变化不是支付或仓库 SLA。

## ⑥ 上线清单与官方来源

- [ ] 每项退货绑定原已开票/履约行及法律实体。
- [ ] 分离运输送达、到货、接受和实物过账证据。
- [ ] 按行/地点追踪部分数量与混合处置。
- [ ] Credit-only获批时不虚构退回库存。
- [ ] 使用原价格/折扣/成本引用，不猜item-master。
- [ ] 核实D365 posting及允许的合并开票/实物流程。
- [ ] 保留回库、报废、拒绝及换货独立效果。
- [ ] 查询Shopify processed/unprocessed及可选financial transfer。
- [ ] 固定API版本，不假设2026-10有2027-01 directive。
- [ ] 防止重复库存、贷项、退款和换货动作。
- [ ] 读真实退款交易，不只看Refund或CLOSED。
- [ ] 检查换货付款hold及独立收货/检验政策。
- [ ] 物流关闭后仍显示未决金融义务。
- [ ] 规划重复扫描、部分收货、混合品相及未知支付；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [D365 Supply Chain Management Sales returns](https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/sales-returns)：RMA、到货、原发票、处置、实物过账和贷项开票。
- **S2** [Shopify 2026-10 returnProcess](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/returnProcess)：处理数量、处置、换货、可选退款及前瞻幂等限定。
- **S3** [Shopify 2026-10 ReturnProcessInput](https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/ReturnProcessInput)：退/换货及可选金融转移输入分开。
- **S4** [Shopify 2026-10 returnClose](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/returnClose)：业务CLOSED状态。
- **S5** [Shopify 2026-10 Refund](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/Refund)：对象存在与实际交易的明确警告。
- **S6** [Shopify exchanges指南](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps/manage-exchanges)：创建/处理、净应付hold及明确2027-01示例限定。

AI 辅助原创综合，无源文批量复制、真实交易或生产仓库动作。财务、库存和客户决定需责任人复核。
