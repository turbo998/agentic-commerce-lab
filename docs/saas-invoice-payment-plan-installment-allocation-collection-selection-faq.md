# SaaS实施发票：分期计划、付款分配与真实收款是不同状态

[English](saas-invoice-payment-plan-installment-allocation-collection-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/invoice-plan-allocations/index.html)

## ① 结论：修改已付分期可使其重新未结，但不因此收款或退款

**Payment plan是可变分配计划，不是不可变现金历史。** Stripe指南说明，改分期金额会按FIFO重新分配已有付款；已paid分期增额后可变open/past_due。更新本身不新收款、不退旧款。InvoicePayment另行记录真实payment到invoice的分配。[S1][S3]

**合成场景：** B2B SaaS单独开具实施服务发票，收定金后分期；商业智能体在不改服务范围的时间安排协议下提出新日期/金额，不能把改schedule说成新扣款、退款或修改原发票总额。

本题是**发票分期分配与收款资格**，不是混合周期订阅、早付折扣或credit grant恢复。未报名、操作发票、计划、付款、提醒/邮件或退款。

官方正文访问于**2026-12-23 BJT**。S1描述**Public preview**，需Stripe Support启用账户，API示例用**`2026-08-26.preview`**，不是通用GA。Payment plan排除subscription invoice及`charge_automatically`，不支持Stripe Revenue Recognition或NetSuite Connector。S2对自动扣款订阅的partial payment另标**private preview**，不能混用可用性说明。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标为`null`。架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：不能把发票、分期和payment状态压为一个

### Q1：Payment plan、任意部分付款及默认invoice payment有何不同？

Plan为合格`send_invoice`定义各金额/到期日，**不自动扣已存卡**，客户需返回支付页付后续期款。它不自动成为recurring subscription、BNPL融资或智能体分期扣款授权。[S1]

普通partial payment是另一能力。S2支持active subscription的`send_invoice`发票，自动扣款订阅则为单独私有预览；这不代表subscription invoice支持payment plan。Hosted invoice page另有partial-payment设置，两种设计都需考虑NetSuite Connector限制。

定稿生成默认InvoicePayment/PaymentIntent并与剩余金额同步，不能直接改默认PI金额做部分扣款，也不能像普通自建intent那样编辑/取消。Partial指南描述另建同customer/币种PI再attach；除非真实成功，attach不等于收款。须查结果InvoicePayment与发票余额。[S2][S3]

### Q2：为何更新schedule不是修改分期付款历史？

S1区分预期**schedule**与解析出的**installments**；后者有稳定ID、真实到期金额/日期、已付/免除金额及状态。更新时带原ID才保留该分期，不带ID建新分期；旧ID未包含则移除。不能当成“省略仍保留”的局部patch。

定稿后invoice仍open时可改plan，不代表能随意改发票项目/总额/日期。Fixed各期须同币种且合计等于最终`amount_due`；百分比须合计100%，同计划不能混固定/百分比。定稿前改发票项目后要重核fixed合计。

可改已paid分期，不只未付项。Stripe按修订后的分期重新应用已有付款：降低前期金额可将分配移到后期，增额可令其重新未结。每次授权更新后读回解析后的`installments`，真实付款历史独立保留；不能因派生状态变了就补扣/补退一笔。

每期独立到期和逾期；即使全部分期past_due，invoice也可仍open。顶层due_date不是分期schedule；催收解释需看真实分期日期、余额、状态，不能承诺每漏一期invoice.status都会变。

### Q3：InvoicePayment和提醒配置如何避免虚报收款？

`amount_requested`为意图分配，`amount_paid`为真实分配，**paid前保持null**。PI可关联多张invoice，若received不足覆盖全部，实际分配可小于请求。不能给每张关联发票都记PI全额，也不能把未定分配归零。[S3][S4]

多个open payment可能导致超付。S2说明超额转为发票credit balance的`invoice_overpaid`交易并发`invoice.overpaid`；它不是自动银行退款或plan分期。任何恢复动作前核custom/default/open支付状态、发票分配和已有credit，不直接调用不支持的默认PI取消。

Invoice reminder邮件与`payment_plan.installment_will_be_due`为**独立配置**。S1说普通invoice reminder设置也作用于每期，关闭会同时影响两类提醒；预览的advance-due事件还需账户lead time，未设/零则不排该事件。邮件开关或事件缺失都不证明已付款、接受改期或收到消息。本研究未发送任何内容。

## ③ 三张图：能力决策、分配架构与授权顺序

文字为逻辑角色，不画虚构厂商图标。

### 收款与计划资格决策树

```mermaid
flowchart TD
    A["SaaS实施款请求"] --> B{"订阅发票或自动扣款？"}
    B -->|是| C["不假设plan合格，另评受支持路径"]
    B -->|否| D{"账户已启用preview且send_invoice支持？"}
    D -->|否或未知| H["审核或普通授权发票收款"]
    D -->|是| E["核schedule身份、合计、日期和权限"]
    E --> F{"只是重排既有义务？"}
    F -->|是| G["更新plan并读取解析分期重分配"]
    F -->|真实付款| I["受支持支付及真实InvoicePayment分配"]
    G --> J["分开核发票、分期和真实资金"]
    I --> J
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业控制平面"]
        O["授权服务与财务责任人"] --> A["智能体计划或收款提案"]
        A --> P["发票资格、合同、版本与动作范围"]
    end
    subgraph DP["发票分配数据平面"]
        P --> S["预期payment-plan schedule"]
        S --> R["解析分期与到期状态"]
        I["原发票及真实调整"] --> R
        M["PaymentIntent及真实资金生命周期"] --> V["InvoicePayment分配账本"]
        V --> I
        V --> R
        R --> E["到期逾期解释及已配置提醒"]
        I --> L["对账与财务报告"]
        V --> L
        E --> L
    end
```

### 授权、改计划与分配顺序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant F as 财务责任人
    participant L as 义务台账
    participant S as 开票适配器
    A->>S: 读取发票、当前schedule、分期ID和支付分配
    S-->>L: 真实剩余额、到期状态及付款历史
    A->>F: 完整schedule及不改服务范围的改期提案
    F->>L: 批准准确ID、金额及到期日
    L->>S: Invoice open时按支持preview更新
    S->>S: 将已有付款重新应用到新分期
    S-->>L: 解析后的分期及变化状态
    L->>L: 真实payment与分配变化分开保留
    opt 后续另行授权真实付款
        S-->>L: InvoicePayment paid及真实分配额
        L->>S: 读当前invoice与installment余额
    end
    L-->>A: 真实解释计划、分配、逾期和现金
```

## ④ 对照矩阵：选择真实收款能力，不是通用“分期”标签

| 机制 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| Invoice payment plan | 已启用账户的一次服务分期发票 | Public-preview、send_invoice、全schedule/ID及解析分期 | 不支持订阅/自动扣；连接器/报表有限制 | 分配及提醒，不是融资或扣款mandate | Preview集成、审核及收款支持 |
| 普通partial payment | 合格发票接受小额多笔 | 合格独立PI/attach、真实分配及余款 | Attach/请求额不是paid；收款方式有限制 | 支付执行，不是完整分期合同 | 支付条款、处理和对账 |
| 默认InvoicePayment | 平台同步的发票收款 | Default身份与发票余款 | 不按自建intent直接改额/取消 | 发票管理路径，不是任意分期扣款 | 原生收款与例外 |
| 解析分期账本 | 跟踪真实到期/逾期 | 返回due/paid/forgiven、稳定ID | 已paid改计划可重开；漏ID会移除 | 当前分配，不是不可变现金历史 | 到期监测及客户解释 |
| Reminder/提前到期事件 | 支持的催收沟通 | 邮件设置和preview lead time分别配置 | 邮件启用不配置事件；无事件不代表paid | 通知，不是同意或资金证据 | 配置治理、交付审核与支持 |

## ⑤ 成本与收益：分期重分配不是新收入或资金移动

[七卡就绪报告](../reports/2026-12-22-commerce-selection/invoice-plan-allocations/index.html)保持`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。规划改期/超付用例未执行。

- Fixed的`Schedule_total = 最终invoice amount_due`；百分比合计100%，币种舍入用原生解析值。
- `发票真实现金应用 = 已paid InvoicePayment实际分配额之和`，限定范围并去重，不用请求额/null或每个PI全额替代。
- `Schedule更新现金流 = 更新本身不新增收款/退款`；后续真实支付/退款另取证。
- `C_total = 适用Invoicing支付条款 + Preview集成 + Schedule审核 + 分配对账 + 提醒配置 + 例外`。
- `B_net = 已验证人工与错误节省 - 增量成本 - 已验证损失`；未实测收回增益、违约减少、模型延迟或ROI。

**官方价目表单列：** 未验证plan/Invoicing/支付/连接器数字费率。教程发票和分期金额不是厂商价格或客户报价。合成数量、金额与耗时未指定，缺失成本不为零。

## ⑥ 上线清单与官方来源

- [ ] 核账户启用及public-preview API/SDK。
- [ ] Plan准入不同于自动扣订阅partial payment私有预览。
- [ ] 核一次send_invoice资格及连接器/报表限制。
- [ ] 不承诺已存卡自动收每期款。
- [ ] 区分原invoice due date与分期日期。
- [ ] 核fixed币种合计或百分比，不混类型。
- [ ] 全schedule更新保留所有有意保留的原ID。
- [ ] 修改已付金额后重读解析installments。
- [ ] 实际付款历史独立于可变分配/状态。
- [ ] 用InvoicePayment实际分配，paid前保留null。
- [ ] 遵守默认PI编辑/取消限制。
- [ ] 对账并发open payment与超付credit。
- [ ] 不把超额credit当银行自动退款。
- [ ] 提醒邮件及advance-due事件独立配置。
- [ ] 如实解释invoice open而分期past_due。
- [ ] 付款、退款、客户沟通另需授权，本次均未执行。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [Stripe payment-plan API指南](https://docs.stripe.com/invoicing/payment-plans.md?testing-method=with-code)：启用/preview、排除项、完整schedule身份、重分配、分期及提醒配置。
- **S2** [部分发票付款](https://docs.stripe.com/invoicing/partial-payments)：自建/默认路径、收款方式可用性、超付与连接器限制。
- **S3** [InvoicePayment对象](https://docs.stripe.com/api/invoice-payment/object)：真实/请求分配、paid前null及默认约束。
- **S4** [Invoice Payments API](https://docs.stripe.com/api/invoice-payment)：付款与发票映射及真实分配事件。

AI辅助原创架构综合。真实收款、计划变化及客户沟通由财务、商业与隐私责任人批准。
