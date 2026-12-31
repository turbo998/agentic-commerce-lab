# 礼物售后 Agent：收礼人能退，不代表能退到送礼人的卡，也不代表全单都归他

[English](retail-gift-recipient-return-benefit-authority-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向节后服饰/配件/家居礼物退换货。案例 `synthetic`、业务结果 `not_measured`；未查真实订单、发退货单、礼品卡或退款。

## 📌 核心选型结论速览

**先选商家真正支持的gift return流程，再让Agent做多语解释、材料整理和获准代办。** 原付款买家、礼物收件人、退货发起人和权益受益人不是同一身份。Gift receipt/审核只授予对应商品/数量与支持结果的流程范围，不转让原买家资料或付款凭据。

Loop Gift Returns支持收件人选择store credit或exchange，不能要求退回原支付方式；缺原订单资料的gift inquiry进入商家手动处理，不是即时退款。Gift Receipts还可把一份订单的不同商品分给多个收件人，不能把某张收据扩成全单权限。[S1]

**同名“store credit”也不是同种账本。** Loop文档的自动化使用Shopify Gift Card API发礼品卡，可不新建商品订单；Amazon.com收礼人路径则按其站点政策给对应账户Amazon.com Gift Card，且不提供收礼人即时退款或直接exchange。后者本轮仅核官方索引摘录，完整帮助页503，生产须重核当前站点/例外。[S2][S3]

## 🎯 Q&A：怎样既方便收礼人，又不越权退款或泄露送礼人信息？

### Q1：收礼人不知道原订单，聊天里补个买家email就能操作整单吗？

不能。让用户走商家gift receipt/claim入口或受控人工核验，不让模型猜买家私人资料、任意搜索其订单或重写customer profile。Loop无原订单资料的表单会通知商家，收件人需等进一步沟通；确认页只表示收到inquiry。[S1]

控制面绑定商家、原订单行/数量、gift claim、当前actor、收件人联系/交换地址与允许的结果。商家知道收件人偏好并获准后可按程序代办，但不能因为后端有Admin token，就把“帮助收礼人”变成“替原买家操作所有资金”。

### Q2：客户说“退款”，Agent应该理解成现金、账户余额还是礼品卡？

必须澄清。Loop gift recipient只能选其支持的credit/exchange；不能把它翻译成对原买家卡退款，更不能改成向收礼人银行账户新发款来凑结果。真正原支付退款需走原交易/买方和商家政策授权；独立补偿属于另一个获准资金动作。

Loop credit自动化的原生资产是gift card，创建后发邮件；“没收到邮件”不证明没发卡，先查原return/asset与通知，重发已有权益不等于再创建一笔。原单备注也不单独证明卡的当前金额/状态与受益人正确，需原生资源对账。[S2]

### Q3：收礼人选exchange后缺货，能自动换成credit，还保证送礼人不知道吗？

不能做跨平台保证。Loop开启Automated Out of Stock时gift flow可默认store credit，否则进入Needs Review。应用要提前披露允许的备选结果，保留收件人准确选择，不能为“自动解决”静默改变其条件。[S1]

Loop当前文档还明确使用Shopify native exchange时不支持gift returns，因为无法阻止原买家收到退货通知。不能假设关一个邮件开关就绕过兼容限制，或承诺送礼人绝不知情。若隐私/通知要求与选定路径冲突，换获准流程或人工处理，不偷偷改商户全局设置。[S1]

## 🧭 图解：角色核验、结果选路与权益回执

[交互式收礼人售后场景](../reports/2026-12-31-commerce-peer/study.html#gift-recipient-return) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/gift-recipient-return/architecture.svg)

```mermaid
flowchart TD
    A["礼物退换诉求"] --> B["核商家/渠道、gift claim与对应行数量"]
    B --> C{"适用平台程序？"}
    C -->|Loop合格gift flow| L["收件人选credit/exchange；缺资料走商家审核"]
    C -->|Amazon.com consumer gift return| M["按当前站点自助流程/政策；不假装有公开代办API"]
    C -->|不支持/兼容或通知冲突| H["商家CX人工，明确owner"]
    L --> D["澄清结果、收件人/地址与通知条件"]
    M --> D
    D --> R["按政策退回/审核/处理 → 原生权益与后续订单分别核实"]
```

```mermaid
flowchart LR
    P["原付款买家/原交易"] --> O["订单行与可退数量/政策"]
    G["收礼人/当前actor"] --> C["控制面：gift claim范围与支持结果"]
    O --> C
    C --> R["原生gift return流程"]
    R --> I["物流/商家处理事实"]
    I --> B["gift-card/credit或exchange权益"]
    B --> N["正确受益人与通知/兑换状态"]
    R --> L["单一退货/权益账本，防重复发放"]
    N --> L
```

```mermaid
sequenceDiagram
    participant G as 收礼人
    participant A as 售后Agent/控制面
    participant M as 商家/原生退货程序
    G->>A: 礼物/对应商品与期望结果
    A->>M: 合法gift claim/审核，仅读必要行与政策
    M-->>A: 支持结果、条件、兼容/通知要求
    A-->>G: 明确credit资产类型或exchange，不泛称现金退款
    G->>A: 确认具体结果与允许的备选
    A->>M: 受权提交或交人工，不更改原买家身份
    M-->>A: 退货/处理与原生权益引用
    A->>M: 核资产/换货单、金额/受益人和通知
    A-->>G: 真实状态；未收到通知先查原权益，不重复发卡
```

流程中的退回/审核先后以商户政策为准；不是声称所有渠道都即时发放或都等同一物流节点。

## 📊 平台/执行路径矩阵

| 路径 | 应用/准入 | 收件人结果与权限 | 接入/TCO与限制 |
|---|---|---|---|
| Loop Gift Returns/Receipts + 受控Agent | 自有商户已配置gift flow，可做多语解释/获准代办 | 对应收据商品范围；credit/exchange，不允许recipient原支付退款 | 退货程序、商家审核、通知/库存、gift-card对账；不把有feature当零成本 [S1][S2] |
| Amazon.com consumer gift returns | 平台自助/客服交接，按当前站点/商品例外 | 官方索引描述收件人收到return后gift-card退款，不即时/不直接exchange；不全局套到其他locale | 本轮无公开Gift Return执行API验证，不能拿Business Ordering API代替；政策全文获取失败 [S3] |
| 原付款买家退款流程 | 真正由买方/商户批准的原交易退款 | 依原支付/财务权限，不由gift claim自动继承 | 原退款、已发gift权益和同一数量须核对，避免双付 |
| 人工CX/受限代办 | 无资料、未兼容、通知隐私或差价复杂 | 只按已核claim/政策/结果授权，不提升为订单owner | 人工成本/服务时间需测；工单收到不是权益发放 |

若同时使用Loop通知与Klaviyo flow，两者启用可发重复inquiry邮件；重复邮件不等于两笔return/credit，需按原业务身份去重。[S1]

## 🧪 收件人体验、留存与成本

衡量正确角色/结果完成率、错误现金退款、重复credit、通知误发、缺货改选投诉与人工处理。把credit面额计为“留住的收入”会忽略后续兑换、负债、退货/运费与服务成本。

`C = 退货平台/合同 + claim核验 + 物流/处理 + 交换库存与差价 + credit负债/资产对账 + 通知 + 人工例外`。可退金额由原生政策计算，优惠/税费/运费与goodwill分别记录，不用原单total简单分配一切。

| 项目 | 状态 / 属性 |
|---|---|
| 退换完成率、留存提升、P95、错误/重复发放与真实成本 | `not_measured` / JSON `null` |
| Loop角色、兼容与credit表示 | 官方全文核验；未实际配置 |
| Amazon.com政策范围 | 官方索引摘录；完整页503，例外/当前locale需核 |
| 数字official_list_price | 本轮未核，credit面额不是API费用 |

[七卡](../reports/2026-12-31-commerce-peer/gift-recipient-return/index.html)列为待测：收据子集、缺资料inquiry、credit/exchange、缺货备选、native exchange通知限制与重复邮件。无真实礼物、账户或资金操作。

**能力雷达**：本轮核现行gift program与跨系统兼容性；Loop正文仅显示Edited，检索日期不作为首发日。未证明当日新发布/热度第一，也不把消费者帮助政策当开发者API公告。

## 🛠️ 上线评审 Checklist

- [ ] actor、原买家、gift claim、收件人/受益人与原行/数量分别记录。
- [ ] 只用获准gift入口/审核；不猜买家资料或扩成全单访问。
- [ ] 准确确认credit/exchange/原退款，不把“退款”笼统解释成任意现金路径。
- [ ] 保留收据子集，多个收件人/claim不重复占用同一可退数量。
- [ ] 差价、缺货备选与新付款授权明确，不复用原买家卡替收件人购物。
- [ ] 核native exchange/gift兼容与通知限制，不承诺全平台隐私行为一致。
- [ ] Inquiry/label/物流/商家处理/权益创建/通知/兑换分别取证。
- [ ] 邮件重复或丢失先查原return/asset，不重复发卡/退款。
- [ ] gift-card code/链接按资金凭据保护，不进入模型上下文或公开日志。
- [ ] 原退款与已发权益对账；任何取消/回收/补偿另验授权。
- [ ] 政策按站点/商品/时间核验，缺证据交人工而不是成功形回退。

### 官方来源

- [S1 · Loop Gift Returns、Receipts、OOS与通知/兼容限制](https://help.loopreturns.com/en/articles/1911041)
- [S2 · Loop Store Credit Automation与Shopify Gift Card API](https://help.loopreturns.com/en/articles/1910081)
- [S3 · Amazon.com Gift Returns官方索引；本轮全文503](https://www.amazon.com/gp/help/customer/display.html?nodeId=T2Rh6odB3yl9wtTRnf)

原创 AI 辅助研究，不构成真实退货、礼品卡发放、退款或隐私保证。
