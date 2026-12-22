# 企业差旅审批 Agent：保住座位是否等于锁价，拿到预订号是否等于已出票？

**语言**：中文 | [English](business-flight-hold-price-guarantee-ticketing-selection-faq.en.md)

**研究班次**：2026-12-22 · Round 3 · [七卡](../reports/2026-12-22-commerce-selection/flight-holds/index.html)

## ① 📌 核心选型结论速览

**保留座位、保证价格、企业批准、付款成功和出票是五种状态，不是一张“预订成功”卡片。** 最容易误判的字段是 Duffel `awaiting_payment=false`：既可能已付款，也可能未按时付款、座位已释放，不能单独显示“已出票”。[S1]

| 路径 | 优先使用条件 | 关键边界 |
|---|---|---|
| Duffel hold + later payment | 当前 offer 允许 hold，企业审批能在实际付款期限内完成 | 锁位不必锁价；重读价格/行程；付款后核 documents |
| Duffel instant | 预算与行程已经批准，当前 offer 必须即时支付或不需等待审批 | 不把先下单再问审批当合理补偿；付款和出票仍需回读 |
| Travelport booking + ticketing workbench | 已有代理/TMC/GDS/NDC 体系与票务运营能力 | Workbench、held reservation 和 ticketing 三种生命周期；FOP 不等于 payment |

本轮两家官方正文均已读。未证明任何当日功能首发，不用旧示例日期或抓取日期冒充新发布；不使用已重定向到首页的 Amadeus 旧路径作为能力证据。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：经理批完差旅后，还要重新核价吗？

需要按当前 offer/order 的实际条件判断。Duffel 要求逐 offer 核 `payment_requirements.requires_instant_payment`，不能按航空公司名称硬编码可 hold。`price_guarantee_expires_at` 非空时，创建 hold order 才按该截止时刻保价；为 null 时可能锁位但价格可变。保价期限可以早于 `payment_required_by`。[S1]

支付前重读原 order 的 `total_amount`、`total_currency`、行程和付款期限。保价过期后，重新获取的保价字段可能变成新时点或 null；它说明**当前这次报价**的保证，而不是最初价格永远有效。Duffel 文档也说明不提供订单价格历史；如需审批差额证据，要按数据最小化原则自行保存报价版本。[S1]

把经理批准绑定到行程、乘客范围、总价上限、币种、允许变化及有效期。涨价超出范围或行程改变，重新确认；不能仅把最新金额塞进 payment 请求，让旧批准自动扩大。Held order 在付款前还不一定收到改班通知，`schedule_changed` 不是可忽略的小告警。

### Q2：Duffel 返回 `awaiting_payment=false`，或者付款 API 500，怎么处理？

`false` 不是充分成功证明：付款截止未付也会释放座位并变为 false。官方指南要求付款后同时检查该状态和已签发的 `documents`。Payment 对象还分 `pending`、`succeeded`、`failed`、`cancelled`，不要把 pending 或 HTTP 请求结束当最终资金结果。[S1][S2]

尤其是 **create payment 的 500**：官方明确航空公司一侧可能已经创建付款，要求联系 Duffel support 后再尝试，不可把通用指数退避重试器直接套上。保留 request/order/payment 关联，在原账户/模式范围核实；无授权不公开乘客或付款凭证。[S2]

`price_changed` 应重新取价并重新执行必要审批；`past_payment_required_by_date` 不能靠多试几次续命；`schedule_changed` 按原供应商流程重新开始，先解释新行程。当前可选 fraud rejection 预览若返回 `high_fraud_risk`，文档要求不重试；不能切换账户或浏览器来完成原本被拒绝的交易。

### Q3：Travelport 有 reservation locator，为什么还不能承诺客户可以出行？

标准 booking workbench commit 通常创建 **held、尚未 ticketed** 的预订。确认响应里的 expiry/payment time limit 是具体约束；文档“通常 24 小时”不是每张票的统一 SLA。Workbench 本身 30 分钟有效，也不是航司付款期限。[S3]

Ticketing 要在适用流程中加入 **form of payment 和 payment**，然后 commit。只加 FOP 不等于已付；NDC 若未在同一个 workbench 加 payment，FOP 不一定保留。应核对真实 ticket/document numbers，而不是看到 locator 或 workbench 成功就宣称出票。[S4]

不能把标准多步规则生搬给所有内容：Travelport 有 NDC-only Instant Pay，也有 ticketless carrier 无独立出票步骤。普通 booking commit 未配置相应 two-step change handling 时，价格或时刻变化可能只在成交后返回 warning；warning 不是预先的人类确认。[S3][S5] 本轮不提供跨 booking/exchange 通用旗标，因为各流程语义不同。

## ③ 🧭 直观可视化图解

**决策树：审批等待时间必须适配实际 offer。**

```mermaid
flowchart TD
    A["企业航旅Agent选定行程"] --> B{"预算/乘客/行程已获当前批准?"}
    B -->|否| C{"当前offer允许hold且期限足够?"}
    C -->|否| D["先审批或重新搜索，不先扣款"]
    C -->|是| E["Hold：锁位与保价时钟分别记录"]
    E --> F["经理审批后重读价格/行程/期限"]
    B -->|是| F
    F --> G{"仍在批准范围与供应商期限内?"}
    G -->|否| H["重新报价/审批或终止"]
    G -->|是| I["获准支付/出票流程"]
    I --> J["原付款终态与适用documents核验"]
```

**端到端架构：客户收款与供应商付款分开。**

```mermaid
flowchart LR
    Search["实时航班offer/政策筛选"] --> Quote["行程/乘客/金额币种/版本"]
    Quote --> Approval["企业预算与人工批准"]
    Quote --> Hold["适用hold/booking + 原ID与时钟"]
    Hold --> Recheck["支付前原order/reservation核验"]
    Approval --> Recheck
    Recheck --> Gate["确定性批准与期限检查"]
    Gate --> Supplier["Duffel payment 或 Travelport ticketing"]
    Customer["获准买家收款/企业付款安排"] --> Ledger["买家与供应商双边台账"]
    Supplier --> Ledger
    Supplier --> Ticket["适用票证/行程/乘客覆盖核验"]
    Ledger --> Reconcile["未知结果先对账/支持，不重复扣款"]
    Ticket --> Notice["对客户报告真实已订/已付/已出状态"]
```

**授权与下单时序：持有期限未到，也可能已经不保原价。**

```mermaid
sequenceDiagram
    participant Agent
    participant Provider as 航旅供应商
    participant Manager as 企业审批人
    participant Gate as 交易控制面
    Agent->>Provider: 检查当前offer可hold及各期限
    Agent->>Provider: 获准创建hold/held booking
    Provider-->>Agent: 原ID、当前金额、保价/付款期限
    Agent->>Manager: 明示未出票、报价版本及审批时限
    Manager-->>Gate: 批准特定范围
    Gate->>Provider: 重读原价格、行程、状态和期限
    alt 发生实质变化或过期
        Gate-->>Agent: 重新确认/搜索，不扩大旧授权
    else 仍然适用
        Gate->>Provider: 获准付款/出票
        alt 供应商结果不明
            Gate->>Provider: 查证原结果或按文档联系支持，禁止盲重试
        else 已确认
            Provider-->>Gate: 原付款终态和适用票证
            Gate-->>Agent: 分别显示预订/付款/出票
        end
    end
```

## ④ 📊 平台/流程横向选型矩阵

| 路径 | 适用/生态 | 接入成本 | 风控与履约边界 | 费用/API 成本 |
|---|---|---|---|---|
| Duffel hold | 当前 offer 支持延迟支付的企业差旅审批 | Offer eligibility、两个时钟、报价版本、付款及票证回读 | 保价不保证覆盖整个 hold；500 可能已支付，先联系支持 | 当前公开 Flights：每 confirmed order USD 3；managed content 等另计 |
| Duffel instant | 已批行程/预算、即时出票路径 | 同样需要报价与乘客确认、资金对账 | 不为等审批擅自先支付；test balance unlimited 非生产资金证据 | 同页价目适用条件须核合同；不假定所有航司/付款方式相同 |
| Travelport hold/ticket | 已有 TMC/代理与 GDS/NDC 票务链路 | Workbench、FOP/payment、content-specific ticketing 与售后运营 | Workbench 30 分钟不等于票务期限；locator 非 ticket；ticketless 例外 | 本轮未核实同范围公开统一价目，合同报价 `not_measured` |
| Travelport NDC Instant Pay | 支持的 NDC 内容、一次 workbench 订票/出票 | Carrier/content support 与真正付款配置 | 不外推到 GDS；原生 warning 不代替企业事先批准 | 需供应商商业合同确认 |

Duffel 当前公开价目还列：managed content 为 confirmed order 金额 1%；每 paid ancillary USD 2；搜索/预订比超 1500:1 的部分每 search USD 0.005；发生货币兑换时页面列 exchange rate 上 2% FX fee。**这些是 `official_list_price`，不是本研究真实账单，也不代表全包票价。**[S6]

## ⑤ 🧪 审批/成本测算与 7-Card

**合成预算 `synthetic`**：假设当月 100 confirmed orders、全部采用该 managed-content 条件，订单总额 USD 50,000，150 paid ancillaries、200,000 个按供应商口径计费的 searches；不发生 FX。不把数字当真实客户用量。

```text
订单费        = 100 × 3.00                         = USD 300
Managed fee   = 50,000 × 1%                        = USD 500
Ancillary费   = 150 × 2.00                         = USD 300
Excess search = max(0, 200,000 - 100×1500) × 0.005 = USD 250
上述限定费用小计                                    = USD 1,350
未计：机票本金/税费、实际支付费、FX、退款改签、人工与合同例外
真实成本/转化/出票成功率/端到端p95 = not_measured
```

公示条件按 2026-12-22 访问页面记录，搜索计量定义、取消订单计费和企业折扣上线前再核。Flight hold 不能保证降低票价：分别测 hold 获取、审批耗时、过期率、重报价、合法支付和真实出票；缺测数值为 null，不画假延迟柱。

[双语七卡](../reports/2026-12-22-commerce-selection/flight-holds/index.html)列出“false 但已过期”“保价先到期”“500 结果不明”“只有 FOP”计划案例；没有真实旅客/预订/扣款测试。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] 每个 offer 核 hold eligibility，不按航司硬编码。
- [ ] 报价有效、保价、付款、workbench、企业批准有效期分别保存。
- [ ] 所有时间按明确 UTC/时区处理，不把示例日期或“通常24h”当 SLA。
- [ ] Hold 不一律宣称锁价/已出票；null 保价明确显示。
- [ ] 批准绑定乘客范围、行程、币种、总价上限和允许变化。
- [ ] 支付前重读原 order/reservation，不自动扩大旧批准。
- [ ] Held order 改班通知限制和 schedule_changed 处理明确。
- [ ] `awaiting_payment=false` 配合原付款与适用 documents 核验。
- [ ] Payment pending、succeeded、failed、cancelled 分开。
- [ ] Duffel create-payment 500 按官方先联系支持，不盲重试。
- [ ] 最终 fraud rejection 不重试或换路规避。
- [ ] Travelport FOP、payment、commit 与票证分开。
- [ ] NDC/GDS/ticketless/booking/exchange 不混用流程或标志。
- [ ] 客户侧收款和供应商侧支付不视为跨系统原子交易。
- [ ] 退款/取消/人工处理按实际合同与原订单执行。
- [ ] 价目适用范围、搜索计量、折扣与真实账单另核。

**官方来源，访问于 2026-12-22 BJT**

- [S1 Duffel hold guide](https://duffel.com/docs/guides/holding-orders-and-paying-later)
- [S2 Duffel payments](https://duffel.com/docs/api/payments/create-payment)
- [S3 Travelport booking guide](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Book/BookingGuide.htm)
- [S4 Travelport ticketing guide](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Ticketing/TicketingGuide.htm)
- [S5 Travelport workbench commit](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Workbench/APIRef_WorkbenchCommit.htm)
- [S6 Duffel pricing](https://duffel.com/pricing)

原创合成架构和预算，不构成票务、运价或供应商 SLA 保证，无真实旅客或资金操作。
