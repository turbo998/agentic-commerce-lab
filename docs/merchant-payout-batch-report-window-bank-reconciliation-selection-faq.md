# 商家资金智能体：Payout批次归属、报表区间与银行入账是不同证据

[English](merchant-payout-batch-report-window-bank-reconciliation-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/payout-batch-reconciliation/index.html)

## ① 结论：Payout报表归属看Stripe余额影响时间，不看银行到达日

**根据真实payout路径选择对账模型。** Stripe支持对已完成reconciliation的**standard automatic payout**列出组成交易；手工和instant payout没有相同厂商原生归属。一个payout可含收费、退款、争议、费用及其他变动，不是一位客户付款，也不是收入总额。[S1][S2][S4]

**合成场景：** 零售/线上SaaS财务助理解释月末银行收款为何不同于checkout收据，并准备处理商余额、自动payout批次及银行流水的只读证据。资金移动和会计授权仍由财务负责。

本题是**商家处理商到银行的结算对账**，不是供应商应付扣款、企业费用卡清算或市场卖家准备金政策。未访问或操作真实账户、交易、报表、银行流水、payout或分录。

官方正文访问于**2026-12-23 BJT**。须核账户/法人、结算币种/balance type、payout方式/计划、API/报表版本、权限及银行连接。引用报表列出`payout_reconciliation.itemized.7`，字段/可用性受报表版本约束，不是新GA公告。不推定首发、数字费率、结算SLA或实测对账结果。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标为`null`。架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：选对交易集合和财务时钟

### Q1：为什么不能按到账日筛销售单就给每个payout拆明细？

Payout将Stripe可用余额转至银行/卡，可覆盖多类活动。取回Payout对象不会给出全部组成交易。合格自动payout应等reconciliation完成，再按payout ID分页列Balance Transactions；展开`source`可关联charge/refund与应用记录。List不能同时用`payout`和`source`过滤，核某对象是否在批次中应检查列出的sources。[S1][S4]

必须使用正确账户context。Connected account的payout要在该账户及相应读权限下查询；平台payout/报表不自动代表子账户。展开source权限缺失是访问错误，不证明交易或费用不存在。

手工/instant payout的金额和时点由调用方决定，Stripe说明调用方负责按交易历史对账。Balance report可像银行账本核处理商余额，但不会提供付款到payout的原生组成关系。财务批准的内部归属法可有用，但须标为内部政策，不能叫Stripe原生批次。[S1–S3]

### Q2：哪个时间决定payout reconciliation报表月份？

S2明确按**payout自身balance transaction的`available_on`**归组，即payout影响Stripe余额的时间，不是组成行`available_on`、payout创建、客户收费、预期`arrival_date`或银行实际记账日。

Reporting API资格为`interval_start <= payout_balance_transaction.available_on < interval_end`，还要满足其他条件。左闭右开可避免连续期间重复边界事件。支持timezone的版本仅格式化显示时间，不重解释传入API epoch边界。BJT/月末业务区间应先换成正确时间戳，不能只改显示时区就以为选择范围已变。[S2]

按`automatic_payout_id`关联，不只按日期/金额相似。Balance report定义的是另一交易集合，其字段说明不能覆盖S2对payout report的特定纳入规则。应保留报表类型/版本与源字段语义，而非只看同名列。

报表就绪又是独立时钟：payout可能先到银行、后有报表。`reporting.report_type.updated`说明数据可用，payout reconciliation另有状态/事件；两者都不是银行入账证明，也不能因报表暂空就再出一笔款。

### Q3：Reconciliation completed、paid和银行贷记有何不同？

`reconciliation_status=completed`表示可列合格组成Balance Transactions。`not_applicable`表示路径不支持该列表，不表示没动钱。Payout另有pending/in_transit/paid/failed/canceled状态，官方警告部分payout可先paid再failed；`arrival_date`是预期，不是收妥回执。[S4]

核银行证据须用真实账户/去向、币种、金额、reference和后续失败/冲回。`failure_balance_transaction`关联失败/取消后回到处理商余额的变动。不能把结算失败记成客户没付款、反转全部销售，或为凑银行金额直接发另一个payout；应交财务处理具体结算例外。

Balance Transaction API用整数**最小币种单位**，`net = amount - fee`；itemized report字段用**主币种单位**。按币种和来源schema确定性归一，不能统一除100或用LLM生成汇率。来源/结算币种保持分开。Reporting category辅助核算分类，但处理商gross/net变动本身不是收入确认政策。[S2][S3][S5]

## ③ 三张图：路径决策、架构与授权顺序

文字为逻辑角色，不画虚构厂商图标。

### 对账路径决策树

```mermaid
flowchart TD
    A["商家结算问题"] --> B["核账户、payout ID、方式与计划"]
    B --> C{"Standard automatic且支持reconciliation？"}
    C -->|是| D{"Reconciliation完成且报表就绪？"}
    D -->|否| E["明确pending，不推定丢钱"]
    D -->|是| F["分页原生批次及固定版本报表"]
    C -->|否| G["余额历史及财务标明的内部归属"]
    F --> H["归一单位并保留source"]
    G --> H
    H --> I["核独立银行入账或失败冲回"]
    I --> J["分开解释销售、处理商活动、payout和银行"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["财务控制平面"]
        T["资金及会计责任人"] --> P["范围、期间、归属和过账政策"]
        P --> A["智能体只读调查"]
    end
    subgraph DP["结算证据数据平面"]
        A --> S["账户范围payout与余额适配"]
        S --> B["原生自动批次或完整余额历史"]
        S --> R["区间边界明确的固定版本报表"]
        B --> L["币种/单位归一结算账本"]
        R --> L
        O["订单/payment/refund身份"] --> L
        K["独立银行流水及reference"] --> M["银行到payout匹配"]
        L --> M
        F["后续payout失败及冲回证据"] --> M
        M --> E["经审ERP分录及例外解释"]
    end
```

### 授权与只读对账顺序

```mermaid
sequenceDiagram
    participant F as 财务责任人
    participant A as 智能体
    participant S as 处理商适配器
    participant L as 结算台账
    participant B as 银行证据适配器
    F->>A: 授权只读账户、期间及报表范围
    A->>S: 读取真实payout路径及reconciliation状态
    S-->>L: Payout身份、余额交易及状态
    alt 合格原生自动批次
        L->>S: 分页批次交易及合格报表区间
        S-->>L: 组成行或明确数据未就绪
    else 手工或instant
        L->>S: 读取余额活动，不虚构原生归属
        S-->>L: 真实处理商账本
    end
    L->>B: 读取授权匹配银行证据
    B-->>L: 真实入账、不符、pending或冲回
    L-->>F: 已对账结算或限定例外
    Note over A,F: 调查不授权再出款或冲回销售
```

## ④ 对照矩阵：按报表集合和证据含义选型

| 路径/证据 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| Standard automatic原生批次 | 解释某合格payout组成 | 正确账户、完成reconciliation、payout过滤及分页 | Payout对象不足；含非销售活动 | 原生批次归属，不证明银行到达 | 读API、source关联与例外 |
| Payout reconciliation report | 结算批次与期末未结活动 | 固定版本、余额影响区间及身份 | 时区格式不改选取；报表可能晚于入账 | 自动路径报表，不含手工/instant原生归属 | 报表导出和经审核算 |
| Balance报表/历史 | 处理商滚动余额及手工/instant | 期间全部活动/payout、结算币种 | 不证明哪些销售给特定payout出资 | 处理商账，不是臆造原生FIFO批次 | 全量活动对账及内部政策 |
| Payout状态/失败关联 | 监测结算及冲回 | 状态、预期到达和failure交易 | Paid可后续失败；reconciliation独立 | 处理商生命周期，不是客户付款冲回 | 资金监控与调查 |
| 银行流水匹配 | 证明商家真实收款 | 去向、币种、reference、金额及记账 | 日期可不同；同金额不唯一 | 银行资金证据，不是销售/收入归属 | 银行feed/ERP及未匹配审核 |

## ⑤ 成本与收益：保留单位、符号与两套账

[七卡就绪报告](../reports/2026-12-22-commerce-selection/payout-batch-reconciliation/index.html)中`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有真实结算、报表或银行测试。

- `Stripe期末余额 = 期初余额 + 非payout活动净额 + 带符号payout及冲回变动`，限同账户/balance/币种/窗口。
- `API单交易net = amount - fee`，按最小币种单位；报表主单位另换，已net行不能再扣一次fee。
- 原生批次总额按实际返回组成核对，不重复计算payout转出行。银行入账是另一匹配账本，不是又一次销售。
- `C_total = 适用平台银行条款 + 报表API存储 + 单位币种归一 + 订单银行匹配 + 财务审核 + 例外`。
- `B_net = 已验证人工与错误节省 - 增量成本 - 已验证损失`；未实测关账缩短、对账成功、模型延迟或ROI。

**官方价目表单列：** 未验证此流程的payout、instant、FX、报表或银行数字费率。需另取真实路径/账户/地区合同。合成用量/费用未指定，未知费用和报表未就绪不为零。

## ⑥ 上线清单与官方来源

- [ ] 核法人/账户、模式、币种及实际payout路径。
- [ ] 承诺原生组成前确认standard automatic资格。
- [ ] 分开reconciliation、报表就绪与财务状态。
- [ ] 分页完整批次并保留source关联。
- [ ] 在适配合同保留payout/source过滤限制。
- [ ] 正确限定connected account及展开source权限。
- [ ] 手工/instant内部归属标为政策，不冒称厂商组成。
- [ ] 保留报表类型/版本及准确纳入时间字段。
- [ ] 按业务时区构造API左闭右开区间。
- [ ] 不把timezone格式化当边界转换。
- [ ] 按币种归一API最小单位及报表主单位。
- [ ] 区分费用、退款、争议、transfer与销售分类。
- [ ] 按身份/reference和财务context核真实银行入账。
- [ ] 处理paid转failed及处理商余额返还。
- [ ] 不为修报表不符再出款或反转销售。
- [ ] 运营余额对账不替代收入确认政策。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [Stripe payout对账](https://docs.stripe.com/payouts/reconciliation)：原生自动批次、source/payout限制、分页及账户context。
- **S2** [Payout reconciliation report](https://docs.stripe.com/reports/payout-reconciliation)：路径资格、余额影响区间、timezone、就绪与主单位字段。
- **S3** [Balance summary report](https://docs.stripe.com/reports/balance)：期间账本集合与原生批次不同、结算币种。
- **S4** [Payout对象](https://docs.stripe.com/api/payouts/object)：automatic/method、reconciliation、预期到达和失败返还。
- **S5** [Balance Transaction对象](https://docs.stripe.com/api/balance_transactions/object)：最小单位、net/fee、balance类型及source/reporting category。

AI辅助原创架构综合。实际过账、归属、银行访问及出款动作由资金/会计责任人批准。
