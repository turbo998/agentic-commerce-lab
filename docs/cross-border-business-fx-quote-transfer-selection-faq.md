# 跨境企业付款 Agent：汇率报价、净收款与转账权威选型 FAQ

**语言**：中文 | [English](cross-border-business-fx-quote-transfer-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 28  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/fx-transfer/index.html)  
**口径**：官方能力 + `synthetic` 金额/汇率；真实quote/FX/到账/TCO `not_measured`。

## ① 📌 核心选型结论速览

**保证汇率不等于保证两个金额，更不等于收款银行已入账。** 企业采购/差旅付款要同时约束付款方总支出和供应商净收，费用责任与报价有效期不可隐藏。

- **Wise Platform**：display/unauthenticated quote不能创建真实transfer；authenticated quote、recipient、payin option与实际expiry为准。[S1]
- **Airwallex**：FX Quote保证所请求有效期内的rate，buy/sell amounts可能indicative；conversion/钱包结算与recipient transfer分开。[S2][S3]
- **Stripe Connect**：跨境connected账户payout有平台/接收方区域与服务协议条件，不是任意供应商全球汇款。[S4]
- **控制服务**：批准source总支出、target净收、币种/fee side与recipient version；不只拿“汇率更好”作决策。

**当前能力追踪**：Airwallex当前transfer文档区分amount_payer_pays/amount_beneficiary_receives；审批中的金额可能tentative直到SCHEDULED。Wise当前文档区分marketing quote与actual transfer路径，outgoing_payment_sent不是银行入账保证。[S1][S3][S5]

## ② 🎯 业务方与架构师 Q&A

### Q1：供应商要90EUR，客户预算100USD，汇率0.9够吗？

不一定。**合成定义**：费用2USD从100预算内先扣，98可兑换，合成rate0.9得88.20EUR，不是90。这里不是vendor通用计算公式，更不是真实报价。

实际流程取选定payin option/transfer返回的payer total和beneficiary net。Airwallex默认fee由payer承担，转给beneficiary时净收不同；`source_amount`与`transfer_amount`只选一种，另一项由平台计算。[S3] 同意90EUR不授权突破100USD预算，差额须重新quote与批准。

### Q2：拿到“锁汇quote”后可等财务批准再随意改金额？

不能单独据rate标签。Airwallex standalone FX quote的notional和fixed side可在conversion请求变化，rate guarantee不代表原两个金额都被锁定。[S2]

Wise当前guide讲authenticated quote有效期30分钟，但实际expirationTime/rateExpirationTime、selected payment option与funding要求各自核验，不把样例日期或固定TTL当通用保证。[S1] 调整recipient、amount或fee side要重验实际结果与购买范围，不把旧display quote拼成可执行transfer。

### Q3：Transfer sent / payout paid，都算完成对账吗？

按各provider语义处理。Wise outgoing_payment_sent是正常流程末态但不保证收款银行已credit；之后仍可能退回。[S5] Air FX wallet conversion也不是供应商transfer到账。[S2][S3]

Stripe connected payout的paid、pending、in_transit等是其自身资金生命周期，不能映射成其他provider相同保证。[S4][S6] 核验原transfer/payout、退回/退款、净金额和ERP供应商应付。未知结果不重复付款；FX重报价不等于补发第二笔钱。

## ③ 🧭 可视化图解

按资金模型与净收目标选方案。

```mermaid
flowchart TD
    A["跨境企业付款"] --> B{"主要模型"}
    B -->|固定send/receive| C["Wise authenticated quote/recipient"]
    B -->|FX与供应商transfer| D["Air FX/transfer金额与fee side"]
    B -->|Connected平台余额| E["Stripe合格跨境payout"]
    C --> F["Payer cap / beneficiary net / expiry"]
    D --> F
    E --> F
    F --> G["批准、幂等执行与ERP资金对账"]
```

报价、换汇、转账与收款分开。

```mermaid
flowchart LR
    C["企业合同/净收目标"] --> Q["受权quote/fee/payin"]
    R["核验recipient/账户版本"] --> Q
    Q --> A["Source支出/target净收批准"]
    A --> F["FX/conversion"]
    F --> T["Transfer/payout"]
    T --> B["银行/网络实际状态"]
    B --> E["退回/退款与ERP对账"]
```

两个币种的约束均要满足。

```mermaid
sequenceDiagram
    participant Agent
    participant Quote
    participant Finance
    participant Pay
    participant ERP
    Agent->>Quote: Recipient、source cap、target net与fee side
    Quote-->>Agent: 可执行对象/实际金额/有效期
    Agent->>Finance: 完整支出与净收提案
    Finance-->>Pay: 对应有界批准
    Pay->>Pay: 期限、金额、recipient与原交易重验
    alt 不满足或未知
        Pay-->>Agent: 不执行，重新quote/人工
    else 条件满足
        Pay->>Quote: 有界conversion/transfer
        Quote-->>Pay: 实际provider状态
        Pay->>ERP: 原资金与净金额对账
    end
```

## ④ 📊 平台矩阵

| 路径 | 适用/生态 | 接入成本 | 金额/资金边界 | TCO |
|---|---|---|---|---|
| Wise | 支持币种sender/recipient | Auth quote、payin、recipient、状态 | Display不能transfer；实际option/expiry；sent非credit保证 | 按实际选项费用/税/FX/运行，未测 |
| Air FX Quotes | 平台/财务锁rate | Quote/conversion/fixed side/funding | Rate保证，notional indicative；钱包≠收款人到账 | Requested validity定价、conversion/运营，未测 |
| Air Transfers | 供应商跨境付款 | Dynamic schema、fee side、批准/状态 | Payer pays/net receives；审批金额可能tentative | 转账/FX/人工/退回，未测 |
| Stripe Connect | 合格connected平台结算 | 区域、service agreement、余额/payout | 非所有国家self-serve；payout语义独立 | Recipient地区payout/FX/运行，未测 |
| 自建控制层 | 多ERP/provider | 双币种预算/quote/recipient/对账 | 不用自算rate替代实际净金额或授权 | Model/tools/DB/人工/补偿，未测 |

这是商业金额与渠道比较，不给“最低汇率/最快到账”的未测排行榜；费用既不可漏，也不可在已包含的payer total中重复相加。

## ⑤ 🧪 合成净收与成本

声明的合成预算100USD、预算内费用2USD、rate0.9EUR/USD：净收88.20EUR，相对90目标缺1.80EUR。所有输入为`synthetic`，非市场rate或official_list_price。

```text
示例净收 = (100 - 2) × 0.9 = 88.20
真实执行取provider的payer total/beneficiary net与费用责任
source debit、target credit、FX费用与ERP负债分账
TCO = 平台/FX/转账/税 + 运行/人工 + 有依据的退回/补偿损失
```

[七卡](../reports/2026-12-20-commerce-selection/fx-transfer/index.html)不含真实锁汇、transfer或p95。客户实际receipt未知，不用delivery estimate替代。

## ⑥ 🛠️ 上线 Checklist

- [ ] Source总支出与target净收双约束明确。
- [ ] Quote为可执行auth对象，不是display。
- [ ] Recipient、账户版本与当前检查匹配。
- [ ] Fee side、税、payin option和实际净金额可审。
- [ ] 已含费用不重复相加。
- [ ] Rate guarantee与amount/funding/expiry分开。
- [ ] 变更或tentative金额恢复后重新批准。
- [ ] FX wallet conversion不当transfer receipt。
- [ ] 各provider sent/paid语义分别保留。
- [ ] 原transfer、退回/退款与ERP对账。
- [ ] 未知结果不重复付款/以新quote补发。
- [ ] Synthetic费率/金额与实际未测指标分开。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Wise quotes](https://docs.wise.com/guides/product/send-money/quotes)。
- [S2 Air FX Quotes](https://www.airwallex.com/docs/transactional-fx/get-started/choose-your-fx-solution/quotes)。
- [S3 Air Transfers](https://www.airwallex.com/docs/payouts/transfers/create-a-transfer)。
- [S4 Connect cross-border](https://docs.stripe.com/connect/connect-cross-border-payouts?locale=en-GB)。
- [S5 Wise transfer status](https://docs.wise.com/guides/product/send-money/tracking/transfer-statuses)，官方索引。
- [S6 Connect payout status](https://docs.stripe.com/connect/manage-connected-account-payouts?locale=en-GB)。

AI辅助商业架构研究，非真实汇率/金融建议/付款保证；条款与实际费用另核验。
