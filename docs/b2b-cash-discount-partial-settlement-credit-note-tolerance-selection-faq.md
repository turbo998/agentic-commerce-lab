# B2B财务智能体：早付折扣、未结余额与容差过账不是同一种结算

[English](b2b-cash-discount-partial-settlement-credit-note-tolerance-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/cash-discount-settlement/index.html)

## ① 结论：发票可少收现金而结清，差额不因此成为付款

**应用差额前先分类。** D365 Finance区分保留未结余额的普通部分付款、合格早付cash discount、已配置小额over/underpayment科目过账，以及另行启用的客户**Full settlement**。它们能减少发票余额，却不会创造额外银行现金。部分付款和credit note的现金折扣各有AR/AP参数。[S1][S2]

**合成场景：** 办公用品分销商分批收B2B客户款，也按早付条款付供应商。财务智能体解释实际付了什么、各期适用哪个折扣、还欠多少，不能把每次少付都当双方同意的折扣。

本题是**现金折扣资格与结算核算**，不是营销券、通用cash application、供应商贷项识别或商家payout。未操作发票、付款、结算、参数、核销、贷项或银行交易。

官方正文访问于**2026-12-23 BJT**，所示更新元数据为**2026-09-01**，不是首发。核真实Finance部署、法人/客户/供应商条款、AR/AP参数、日期、币种、舍入/税、科目及权限。客户Full settlement需configuration key，不能假设所有界面同能力/权限。不虚构GA、SLA、协商折扣率或厂商费。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标为`null`。架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：不能从净现金反推合同折扣

### Q1：部分付款与多折扣窗口如何交互？

普通客户部分付款会保留未结发票。对部分付款计算折扣，须启用对应AR/AP的**Calculate cash discounts for partial payments**。读取真实发票条款、合格结算日期及适用窗口，不能对每一期都扣最初宣传的折扣率。[S1][S2]

S3示例先按第一窗口处理首笔，再按另一窗口处理后续剩余额。历史折扣/结算改变剩余基础，不能把后期比例再套完整原发票、叠加各窗口比例，或把header名义折扣字段当本次新增折扣。

两份指南都提醒：Amount to settle若仍填全额，预览折扣可能不同；过账时按真实部分结算重算**Cash discount amount to take**。智能体应提出准确分配，并读过账settlement/voucher，不能保证截图字段就是最终分录。

供应商AP指南允许payment proposal按cash-discount日期筛选并创建净额付款。但提案日期/资格检查不证明银行已付，也不证明供应商接受无依据的迟付折扣；实际时点、方式和合同处理需资金责任人批准。

### Q2：小额尾差或Full settlement是否等于客户付足原总额？

不是。尾差符合已配置over/underpayment限制时，Finance可记对应科目，并不一定是cash discount。超过政策的余额仍是义务，或需授权解决；模型不能为凑结清扩大容差。[S1][S2]

客户指南另述**Full settlement**：对双方同意不再收取的余款，经启用动作结清并把差额记为额外cash discount。这是减债/核算动作，不是追回付款，也不是智能体自动拥有的权限。其Full settlement段引用了AP参数，而前面AR段明确用AR参数；须核真实AR配置/界面，不将不一致交叉引用变成跨模块控制规则。[S2]

应分开实际银行额、发票已结金额、已取折扣、容差/核销分录、贷项应用和剩余余额。Fully settled是会计结果，不是原gross现金到账证明。不能让用户批准一个看似“匹配付款”的工具，却暗中包含债务减免。

### Q3：退货/贷项如何避免把原折扣再送一次？

原发票享受cash discount时，文档中的credit note计算可反向调整相应折扣，使返还/credit符合原净额经济关系。AR/AP各有独立**Calculate cash discounts for credit notes**参数，启用部分付款折扣不代表它也开启。[S1][S2][S4]

须绑定真实原发票、折扣/结算历史、金额、币种和退货范围。贷项负折扣不是新增银行付款，也不是促销核销。读两张文档的过账和剩余余额；贷项结算、未来credit及真实客户/供应商现金返还仍需独立证据。

混合税、币种、舍入、credit note及已结分期要用ERP真实计算。教程比例/金额只是行为说明，不是当前供应商价目、通用会计公式或本研究实测节省。例外交财务，不改条款，也不绕应用直接写数据库。

## ③ 三张图：差额分类、架构与授权顺序

文字为逻辑财务角色，不虚构厂商图标。

### 差额与资格决策树

```mermaid
flowchart TD
    A["部分B2B付款或贷项"] --> B["读取原发票、条款、日期及历史结算"]
    B --> C{"本次分配适用文档折扣？"}
    C -->|是且正确参数启用| D["原生cash discount计算"]
    C -->|否| E["普通付款及剩余余额"]
    D --> F["读取真实已过账折扣和尾差"]
    E --> F
    F --> G{"剩余差额如何处理？"}
    G -->|在真实配置容差内| H["原生over-underpayment科目"]
    G -->|明确授权客户减免| I["受支持Full settlement及折扣分录"]
    G -->|其他| J["保留义务或财务审核"]
    H --> K["分开报告现金、结算及非现金分量"]
    I --> K
    J --> K
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["财务控制平面"]
        F["AR/AP及资金责任人"] --> P["条款、日期、参数和减免政策"]
        P --> A["智能体解释及准确分配提案"]
    end
    subgraph DP["结算数据平面"]
        I["原发票、贷项及历史结算"] --> V["法人、对象、币种与范围核验"]
        A --> V
        B["真实银行/支付证据"] --> V
        V --> E["原生ERP结算流程"]
        E --> C["真实现金应用"]
        E --> D["折扣及容差科目"]
        E --> R["剩余发票与贷项余额"]
        C --> L["对账及客户/供应商解释"]
        D --> L
        R --> L
    end
```

### 授权与过账结果顺序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant F as 财务责任人
    participant E as ERP
    participant L as 结算证据台账
    A->>E: 读取条款、历史结算及真实AR/AP参数
    E-->>A: 合格窗口、文档余额及政策
    A->>F: 提议现金分配、预期折扣及尾差处理
    F->>L: 授权准确结算及任何单独减免
    L->>E: 对原文档执行受支持操作
    E->>E: 重算折扣并应用配置尾差规则
    E-->>L: 过账payment、discount/tolerance凭证及余额
    L->>L: 独立核银行现金，不混同减债
    L-->>A: 真实现金、非现金结算及未结/结清
    Note over A,F: 未知或争议尾差不自动授予折扣
```

## ④ 对照矩阵：差额分类决定动作

| 路径 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| 普通部分结算 | 后续仍需分期付款 | 真实payment及原未结发票 | 余额保留，不编折扣 | AR/AP应用，不是减债 | Cash application及催收/支持 |
| 部分cash discount | 合同合格早付分期 | 正确模块参数、窗口、分配及过账 | 比例不叠加；过账可重算预览 | 支付条款，不是营销券 | 真实折扣经济成本、资金及处理 |
| 小额over/underpayment | 尾差符合批准容差 | 原生限额及科目映射 | 差额不是现金；不扩大容差 | 配置核算，不是自动对方同意 | 实际差异及审核 |
| 客户Full settlement | 获准不再收取余款 | 已启用能力及明确减免范围 | 额外折扣分录，不是追回gross现金 | 独立AR动作，不是普通匹配 | 批准减免及审计 |
| 折扣感知credit note | 原折扣发票退货/credit | 独立参数及原折扣历史 | 防原gross重复利益；credit非现金 | 原生反向调整，不自动退款 | 真实credit经济、税审和对账 |

## ⑤ 成本与收益：折扣价值与资金/运营成本分开

[七卡就绪报告](../reports/2026-12-22-commerce-selection/cash-discount-settlement/index.html)保持`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。规划部分付款/credit用例未执行。

- `已结发票份额 = 已应用真实现金 + 原生折扣 + 其他授权非现金结算`，符号/范围看真实账，不是通用税务公式。
- `剩余义务 = 原义务 - 已核实应用结算`，冲回和币种分别保留。
- 买方评估`早付净收益 = 实际保留折扣 - 增量融资成本 - 增量支付运营成本`；卖方让出的折扣是经济减让，不是同一收益。
- `C_total = 适用ERP银行条款 + 条款参数集成 + 分配审核 + 结算对账 + 例外减免治理`。

**官方价目表单列：** 未验证ERP/银行/服务数字价目或当前贸易折扣。官方教程比例仅标为行为示例，不是本合成企业获得的费率。数量、实际融资率、ROI及处理时间均未测或未提供；未知不为零。

## ⑥ 上线清单与官方来源

- [ ] 核正确法人、AR/AP、客户/供应商及原文档。
- [ ] 读取实际贸易条款、窗口及适用日期。
- [ ] 分别核部分付款与贷项折扣参数。
- [ ] 算剩余额前保留历史分期与折扣。
- [ ] 不叠加先后折扣窗口比例。
- [ ] 区分名义字段、本次amount taken和真实过账。
- [ ] 审准确分配并读原生凭证。
- [ ] 银行实际现金不混同发票减债。
- [ ] 容差分录与cash discount独立分类。
- [ ] Full settlement/减债需要单独权限。
- [ ] 文档交叉引用不一致时核真实配置。
- [ ] 不为完成匹配扩大容差或改条款。
- [ ] 适用贷项按原折扣正确反向处理。
- [ ] 分开credit应用与真实现金退款。
- [ ] 税/币种/舍入按实际ERP合同处理。
- [ ] 诚实标教程示例、未知成本及未执行测试。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [供应商部分付款](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/vendor-payments-partial-amount)：AP提案、部分/贷项折扣和小额尾差。
- **S2** [客户部分付款](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/customer-payments-partial-amount)：普通余额、AR参数、容差及独立Full settlement。
- **S3** [多个折扣期间](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/settle-partial-customer-payment-multiple-discount-periods)：分期窗口、实际amount taken及过账余额。
- **S4** [贷项折扣](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/settle-partial-customer-payment-discounts-credit-notes)：原折扣经济关系和credit结算。

AI辅助原创架构综合，不是会计建议。真实条款、过账、减免与付款授权由财务/资金责任人负责。
