# SaaS发票更正：改文本与定稿替代发票的商业效果不同

[English](saas-finalized-invoice-revision-chain-collection-race-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/invoice-revision-chain/index.html)

## ① 摘要：revision草稿未定稿前，不会替代原可收款发票

**Stripe替代发票路径先建关联draft，定稿时才void原票并更新revision链。** 支持的原地memo/footer/custom-field修改则保留ID、票号、应付额和到期日。两者都不单独证明收款或现金退款。[S1][S2]

**合成案例：**零售客户要求更正SaaS发票PO参考号；另一情况需改账单行。智能体应选正确更正类型，不总是void重开，也不静默改应收。未改任何发票、客户、付款、credit note或通知。

本题是**已定稿发票更正身份与收款竞态**，不是分期计划、订阅套餐变更或税额舍入。官方一手正文访问日期为**2026-12-23 BJT**。S1将**订阅发票revision列为Public preview**，要求flexible billing、`send_invoice`，live模式还需Billing计划支持。不能把预览标签套至全部一次性更正，也不假设自动扣订阅发票支持revision。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：分类更正，提交前重验原发票

### Q1：更正PO参考号，何时保留原发票？

S1允许合格`open`/`uncollectible`发票原地修改`description`（memo）、`footer`、`custom_fields`，不新建revision，不改变应付或到期日。`custom_fields`是**整份列表替换**，应保留每个所需字段，不能当单条patch而丢失其他字段。

仍有限制：部分付款、open dispute、processing/scheduled payment、draft revision、`paid`/`void`及Checkout创建且session仍活跃的订阅首票，均有S1所述原地编辑限制。“只改memo”不是无限权限；修改也不传播到后续续订票。

API值真改变时发`invoice.updated`，但**不会自动email客户**。S2的Dashboard区分save-only和支持的send。通知需单独授权；改footer不是已送达，法律文本也需复核。Connect账户还有S1所述rollout/Connect application enablement条件，不是platform有访问就都支持。

### Q2：替代链怎样改变应收与日期？

合格金额/客户资料更正可按S1/S3以`from_invoice`和`revision`创建draft。建草稿时不更新`latest_revision`，也不void原票；定稿才发生，后续已定稿revision还更新先前票的latest指针。跟踪原ID、revision ID、真实状态及链指针，不把历史每份票都算可收收入。

新draft不是不可变字节复制：当前客户资料可能影响税，新增customer balance可能改变应付，原`auto_advance=true`在revision变false；不会简单拉入pending invoice items。定稿批准前审查实际返回行、折扣、余额、税、到期日及收款行为。

S1前文说credit notes不复制，但明确constraints又说**有credit note的发票不可revision**。以明确限制作为安全文档边界，不根据前文设计“丢贷项再重开”流程。实际契约冲突先求厂商澄清，不假设可重放旧credits。

定稿产生新`finalized_at`；PDF/receipt invoice date可受`effective_at`控制，其继承因API版本而异，只能在draft改。显示日期不是法律服务期或license权益变化。保留原审计链，不倒签绕控制。

### Q3：复核revision期间客户把原票付了，怎么办？

S1每个source至多一份draft revision。原票仍可支付时，草稿可以存在；若原票变`paid`/`void`或PaymentIntent进入processing，revision无法定稿；processing还可能阻止创建revision。

定稿前立即重读原票及付款状态；把原生拒绝当状态竞态，而不是另开无关联发票、取消processing付款或重开已付债务的理由。过期更正批准不能变第二次收款。已付票调整必须走对应受支持路径并另行授权。

S2说明revision后旧email的Pay链接重定向最新hosted invoice，但旧PDF仍可下载。旧文档存在不证明原应收仍可收。改email也不会撤销旧收件人通过旧邮件访问，不应承诺换地址能撤销链接。

将collection method改为自动扣，是单独商业变更，不是格式更正。S2明确提醒客户须知情。核客户授权、可用方式、账户资格及结果；本研究未扣款或发邮件。

## ③ 三幅图：更正类型、revision身份与定稿批准

使用逻辑角色文本，不虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["已定稿发票更正"] --> B{"仅支持的memo/footer/custom fields？"}
    B -->|是| C["核原地编辑限制及法律内容"]
    C --> D["授权编辑，保留ID/应付及完整字段"]
    B -->|否| E{"可替代且无credit note/付款限制？"}
    E -->|否或未知| H["财务例外或支持的替代路径"]
    E -->|是| F["建关联draft，复核实际重算结果"]
    F --> G{"定稿时原票仍合格？"}
    G -->|否| H
    G -->|是| I["定稿，读原票void及latest链"]
    D --> J["通知及资金结果独立"]
    I --> J
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业更正控制面"]
        A["智能体分类请求"] --> P["财务法律权限及准确更正范围"]
        P --> R["复核实际修改条款和金额"]
    end
    subgraph DP["发票及支付数据面"]
        O["原发票及真实付款"] --> E["资格与竞态核验"]
        E --> M["支持的原地文本修改"]
        E --> D["关联draft revision"]
        D --> R
        R --> F["原生定稿门"]
        O --> F
        F --> C["原票void及最新revision链"]
        M --> L["对账及审计历史"]
        C --> L
        L --> N["独立授权发送或收款"]
    end
```

### 授权与定稿时序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant I as 发票适配器
    participant F as 财务负责人
    participant P as 付款台账
    A->>I: 读原票、revision链、credit notes及资格
    A->>F: 分类文本修改或财务替代
    F->>I: 授权准确支持的draft替代
    I-->>A: 关联draft及当前税余额收款设置
    A->>F: 复核真实draft、日期与应付
    F->>I: 授权定稿
    I->>P: 读原票当前付款状态
    alt 原票仍合格
        I->>I: 定稿受支持revision
        I-->>A: 原票void、新票及latest指针
    else 原票已付、void或付款processing
        I-->>A: 原生拒绝，保留真实付款及更正例外
    end
    Note over A,F: Email、自动扣或退款需独立授权
```

## ④ 比较矩阵：保留正确的单据与财务身份

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 原地文本/custom fields | 支持的PO号或法律文本更正 | 合格原票、完整字段列表及实际update | 部分付款/争议/processing等限制；不自动email | 发票展示及审计 | 复核、适配器及支持 |
| 一次性关联revision | 合格账单行/客户资料更正 | from_invoice、实际draft、定稿与latest链 | 定稿前原票仍活跃；有贷项不可改 | 应收替代，不是退款 | Billing条款及对账 |
| 订阅revision | 支持的订阅发票更正 | Public preview、flexible、send_invoice及live计划 | 不支持pending update；不泛化自动扣 | 有门槛Billing能力 | 计划资格及预览集成 |
| Draft定稿 | 批准替代承诺 | 原票/付款当前资格与原生结果 | 并发付款可阻断；每source单draft | 权威发票转换 | 例外及审计 |
| 独立通知/收款 | 发更新单据或批准支付 | 实际send/charge及结果 | 编辑未送达，改收款方式非格式 | 客户沟通与资金权限 | 发送、支付及恢复 |

## ⑤ 成本收益：revision不是新增销售或退款

[七卡就绪报告](../reports/2026-12-22-commerce-selection/invoice-revision-chain/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有真实revision、错误减少或延迟实测。

- `可收单据 = 当前原生状态及已定稿revision链`，不是历史导出中的所有ID。
- `Revision草稿应付 = 当前数据和balance规则后的真实返回额`，不假设等于原票。
- `更正现金流 = 独立真实付款或退款事件`；draft/edit/finalize状态不是现金。
- `C_total = 适用Billing条款 + 更正分类 + 法律复核 + 草稿付款对账 + 通知控制 + 例外`。
- `B_net = 核实避免的工作及重复收款 - 增量成本 - 核实损失`；不虚构ROI。

**官方价目：**未验证数字化Billing/revision/支付费表。文档示例数量及发票金额不是价目或合成负载假设。数量、时长及收益未知，不归零。

## ⑥ 上线清单与官方来源

- [ ] 分类原地支持的文本编辑与财务替代。
- [ ] 核实际账户/Connect rollout及API版本。
- [ ] 核订阅Public preview/flexible/send_invoice/计划要求。
- [ ] 遵守pending subscription update限制。
- [ ] 读真实credit notes并拒绝不支持revision。
- [ ] 整列表更新时保留全部所需custom fields。
- [ ] 检查部分付款、争议、processing/scheduled限制。
- [ ] 跟踪原票、draft及最新定稿revision身份。
- [ ] 审当前客户/税/balance影响及auto_advance。
- [ ] 不擅自纳入pending items或重放credits。
- [ ] 核真实due/effective/finalized日期及法律要求。
- [ ] 定稿前重读原票付款状态。
- [ ] 原生拒绝后不造重复债务或不支持付款取消。
- [ ] 历史void版本不算新增收入。
- [ ] 保存、email及改收款权限分开。
- [ ] 改email不承诺旧链接撤销；本研究无操作。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [API已定稿发票编辑](https://docs.stripe.com/invoicing/invoice-edits.md?testing-method=with-code)：分类、Public preview、关联draft、税余额、竞态、限制及明确credit-note约束。
- **S2** [Dashboard发票编辑](https://docs.stripe.com/invoicing/invoice-edits.md?testing-method=without-code)：替代/保存/发送、收款知情、旧email访问与最新页面。
- **S3** [Create invoice API](https://docs.stripe.com/api/invoices/create)：draft、from_invoice及显式collection/advancement字段；示例版本不是GA公告。

AI辅助原创架构综合。财务、法务及客服负责人批准真实更正与资金动作；本研究未执行。
