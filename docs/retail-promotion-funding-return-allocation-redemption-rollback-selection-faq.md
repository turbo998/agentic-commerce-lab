# 退货后的促销资金：折扣分摊、核销回滚与现金退款分三本账

[English](retail-promotion-funding-return-allocation-redemption-rollback-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/promotion-funding-returns/index.html)

## ① 摘要：恢复活动预算，不代表退款给客户或结清出资方

**激励、客户支付与出资协议分别对账。** Talon.One 退货教程明确把实际退款留给电商应用；取消例子恢复折扣预算影响，但不撤销已创建优惠券。Voucherify rollback 恢复核销容量，并按类型恢复礼品卡余额/积分；项目政策可保留或撤销历史折扣。这些引擎效果本身都不建立银行退款或供应商报销责任。[S1–S4]

**合成场景**：零售活动组合商户折扣和供应商出资优惠，客户只退其中一件。Agent 应提出正确客户调整，同时商户独立判断哪些激励要回滚、哪些供应商claim符合合同。

供应商出资协议是**须另有真实合同的架构假设**，不是已核实的促销引擎原生资金结算功能。本主题研究售后分摊及出资责任，不重复已有优惠叠加资格主题。未操作活动、券、客户、退款或claim。

官方正文访问日 **2026-12-23 BJT**。Shopify allocation/refund 固定 **2026-10**；Talon.One 受活动/应用配置影响，Voucherify 依赖rollback政策与single/stacked API。文档不构成新GA、所有计划准入或法律报销保证。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为 `null`，不是模型实测 benchmark。

## ② Q1 / Q2 / Q3：保留原始分摊，识别谁欠谁什么

### Q1：部分退货金额应如何归属折扣？

保存原订单行/运费的实际分摊、币种、数量、激励引用和价格版本，不只存券码或名义折扣率。Shopify 区分 discount application 的意图/规则与 `DiscountAllocation` 的实际行/运费折扣，含shop及presentment币种。未经批准退货政策要求，不能平均分配购物车折扣，也不能用今天的活动重算旧销售。[S5]

Talon.One 退单项用 position/subposition 识别单位，可返回 `rollbackDiscount`，对应活动预算影响回退；实际退款仍由电商应用执行。若启用 **returns reevaluation**，引擎去掉退回商品，并使用**当前配置规则**重算。原效果与重算结果都要保留；当前规则变更不证明买家最初实付。[S1]

客户调整应考虑原净实付分摊、适用运费/税/关税、换货、先前退款及其他合法调整；恢复的活动预算或供应商出资比例本身都不能决定客户应收返款。

### Q2：回滚会撤销全部权益，还是保留订单历史？

没有通用行为。Talon.One 官方取消例子回滚折扣与已用券，但**新创建券仍可用**，创建券预算仍被占用。应明确保留的后续权益如何影响运营，不静默把所有创建容量也算恢复。[S2]

Voucherify single-redemption rollback 处理**非叠加**核销，父stackable redemption用另一个endpoint。Single接口说明**最多追溯三个月**，建立rollback历史并恢复一次核销容量；礼品卡余额/积分恢复不是回原银行卡。未另核合同，不把该single接口期限和行为套到所有其他API。[S3]

Voucherify 项目rollback政策可选 **Revert**：移除折扣、引擎订单状态变Canceled；或 **Keep**：保留折扣及订单历史/状态。这里是促销引擎记录，不证明OMS商业订单已取消或PSP已退款。集成前固定政策，核对真实效果，不假设回滚永远删分摊或永远保留。[S4]

### Q3：供应商出资与客户退款如何结清？

另建批准的出资记录：出资方/实体、活动及合格订单行、覆盖对价、税/币种、claim证据、退货/追回条款、上限和结算引用。这些是**建议应用/合同字段**，不是通用厂商API，也不宣称所引引擎裁决出资责任。

客户返还遵从商户义务及批准退货政策；供应商报销遵从实际出资协议。退货可能减少合格claim、保留固定营销款或要求后续credit memo；本轮官方资料不决定哪种成立。使用合同证据和财务批准，不由模型发明赞助分摊；出资争议与客户退款状态分开。

引擎回滚、支付退款、出资调整各有唯一操作身份。回滚成功而付款待定/失败时保留客户义务，不重放整套效果或重复恢复权益。Shopify Refund 参考明确说对象不保证钱已退，要读关联交易；提供商退款结果同样不证明出资方credit已结算。[S6]

## ③ 三幅图：出资决策、架构与授权/订单顺序

使用文字逻辑角色，不用自造厂商图标。

### 部分退货分摊决策树

```mermaid
flowchart TD
    A["合成促销部分退货"] --> B["读原分摊、实付和已有调整"]
    B --> C{"退货获准且原证据齐备？"}
    C -->|否| D["暂停并交客服和财务"]
    C -->|是| E["按真实政策计算客户义务"]
    E --> F["选择配置的激励回滚或保留"]
    F --> G["读取引擎效果及保留权益"]
    E --> H["批准独立支付退款"]
    B --> I{"独立出资合同确认调整？"}
    I -->|是| J["凭证据批准claim或追回"]
    I -->|否或争议| K["出资金额保持未决"]
    G --> L["三本账独立核对"]
    H --> L
    J --> L
    K --> L
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["客服及财务"] --> A["Agent分摊提案"]
        C["批准退货政策及出资合同"] --> P["权限和资格校验"]
        A --> P
    end
    subgraph DP["商业数据平面"]
        O["原订单和分摊快照"] --> P
        P --> L["退货及调整台账"]
        L --> I["Talon.One或Voucherify适配器"]
        L --> R["商户支付退款适配器"]
        L --> S["独立出资claim及credit流程"]
        I --> E["真实回滚及保留权益证据"]
        R --> T["真实退款交易"]
        S --> F["批准claim与结算证据"]
        E --> Q["跨账核对"]
        T --> Q
        F --> Q
        Q --> L
    end
```

### 授权、退单与出资顺序

```mermaid
sequenceDiagram
    participant C as 客户
    participant A as Agent
    participant P as 政策及财务服务
    participant I as 促销引擎
    participant R as 退款适配器
    participant S as 出资台账
    C->>A: 退回原订单中一个合格单位
    A->>P: 原始分摊及调整建议
    P->>P: 验证买家义务及独立出资合同
    P->>I: 批准的激励回滚或保留
    I-->>P: 真实效果、预算影响和保留权益
    P->>R: 独立批准退款操作
    R-->>P: 当前及后续交易证据
    opt 出资合同要求调整
        P->>S: 批准claim减少或credit证据
        S-->>P: 真实claim与结算状态
    end
    P-->>C: 仅据支付证据说明客户退款
    P->>P: 出资及引擎未决例外分开
```

## ④ 比较矩阵：选择正确台账与回退合同

| 路径/台账 | 适配 | 集成 | 风险及前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| 原商务折扣分摊 | 确认各行/运费实际优惠 | 原数量、币种、application及allocated金额 | 意图/比例非真实分摊；规则变化和部分单位 | 价格/订单证据，不是出资责任或PSP转账 | 快照/存储、商务集成及对账 |
| Talon.One退货/取消效果 | 核对单位/session激励及预算 | 单位身份、原效果、reevaluation配置和回滚处理 | 当前规则影响重算；创建券可在取消后保留 | 促销效果；客户退款仍由电商应用执行 | 适用平台合同、效果处理及保留权益成本 |
| Voucherify核销回滚 | 恢复允许的核销/礼品卡/积分状态 | 正确single/stacked接口、原核销及项目政策 | Single三个月期限；Keep/Revert不同；引擎状态非OMS | 激励余额/历史，不是原路现金 | 适用计划/API、恢复及例外 |
| 客户支付退款 | 满足批准返还义务 | 原支付、真实净义务、唯一退款和交易证据 | 待定/失败、历史退款、税运费和币种；不盲重放 | 商户/客户金融义务 | 合同处理/保留费、财务及客服 |
| 出资claim/credit | 核对独立协议的商业贡献 | 签署条款、资格、上限、证据及结算引用 | 无已核实通用规则或引擎责任裁决；争议交财务 | 独立商业合同，不由活动名称推导 | 各方承担资金、claim审核、结算及已核实损失 |

## ⑤ 成本与收益：优惠面额、客户现金和出资回收不能混算

[七卡就绪报告](../reports/2026-12-22-commerce-selection/promotion-funding-returns/index.html)为合成研究；`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。分摊/rollback用例未执行。

- `Customer_return_obligation = 批准政策函数(原净分摊, 退回单位, 税运费规则, 历史退款, 换货)`，是决策函数，不是假造通用比例公式。
- `Net_campaign_consumption = 已应用引擎预算效果 - 已确认回退效果`，按预算类型分开；创建券数量不能与折扣金额直接相加。
- `Sponsor_receivable = 合同合格批准claim - 约定退货调整 - 已应用出资结算`；引擎回滚本身不是出资付款。
- `C_total = 平台集成 + 商户承担激励 + 退货支付操作 + 出资对账 + 保留后续权益 + 例外`，避免重复计供应商承担资金。
- `B_net = 已核实增量毛利 + 已核实出资回收 - 增量成本 - 已核实损失`；未测lift、ROI、采用率或成功率。

**官方价目表单列**：未核实/引用任何数值 Talon.One、Voucherify、Shopify、PSP或出资费率；按实际计划/API/支付/出资合同取价。官方价、合成用量和真实claim/账单分开；未知金额不为零。

## ⑥ 上线清单与官方来源

- [ ] 保存原行/运费折扣分摊和shop/presentment币种。
- [ ] 退回单位绑定原激励效果和历史调整。
- [ ] 区分application意图和实际分摊。
- [ ] 按真实税/运费/换货政策批准客户退货计算。
- [ ] 检查Talon.One reevaluation及所用规则版本。
- [ ] 同时保留原效果和重算效果，不改写销售历史。
- [ ] 创建券与保留后续权益独立于折扣预算追踪。
- [ ] 显式选择Voucherify single或stacked合同。
- [ ] 核实接口期限及礼品卡/积分恢复含义。
- [ ] 审阅Keep/Revert及引擎订单/OMS状态边界。
- [ ] 计算claim/追回前必须有真实出资条款。
- [ ] 引擎、支付和出资调整各用独立唯一身份。
- [ ] 核对真实退款交易，保留待定/失败义务。
- [ ] 规划部分单位、规则变更、保留券及单账成功；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [Talon.One退回单项](https://docs.talon.one/docs/dev/tutorials/partially-return-a-session)：单位回滚、活动预算、当前规则重算及独立电商退款。
- **S2** [Talon.One取消session与活动预算](https://docs.talon.one/docs/dev/tutorials/roll-back-effects)：折扣/核销回滚与保留创建券。
- **S3** [Voucherify rollback redemption](https://docs.voucherify.io/api-reference/redemptions/rollback-redemption)：single范围、三个月期限、核销容量及礼品卡/积分恢复。
- **S4** [Voucherify stacking rules的rollback政策](https://docs.voucherify.io/orchestrate/stacking-rules)：Keep/Revert；此处用于售后记录，不重复叠加比较。
- **S5** [Shopify 2026-10 DiscountAllocation](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/DiscountAllocation)：实际行/运费分摊及币种。
- **S6** [Shopify 2026-10 Refund](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/Refund)：财务记录与真实退款交易。

AI 辅助原创综合，无源文批量复制或金融操作。客户返还、出资合同和生产会计需责任人复核。
