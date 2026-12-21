# 企业酒店预订Agent：现在付、到店付、押金和当地费用怎样分别授权？

**语言**：中文 | [English](business-hotel-prepaid-property-collect-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 22  
[交互H5](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/index.html)

## ① 📌 核心选型结论速览

**酒店“总价”“现在API扣款”“以后酒店收款”和“担保/预授权”不是一个金额。** 企业差旅Agent需保存每个付款事件的时间、收款方、付款方、币种、费用包含关系及凭据要求，不能只按pay now/pay at property标签二选一。

| 渠道 | 主要选型依据 | 关键门禁 |
|---|---|---|
| Booking.com Demand | partner收款模式、支付timing/method/schedule | pay at property也可能预付；0当前收费仍可method_required |
| Expedia Rapid Lodging | B2B/B2C接入、shopping→Price Check→booking | property_inclusive/本地收费与币种；展示总额不等当前扣款 |
| Duffel Stays | rate→quote→booking及适用支付方式 | quote再核可售/价格，deposit/到店费用null非0 |
| 企业TMC/人工 | 卡担保、VCC授权单或复杂例外 | 不因提供公司卡就承诺所有酒店费用/押金已覆盖 |

没有真实酒店报价/预订、旅客信息、VCC/担保或支付；转化、可售/支付成功率、时延和实际费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：pay_at_the_property是不是等于入住前绝不会扣钱，也不用提供支付方式？

不是。Booking.com当前schedule文档明确到店付可包含入住前预付款；`method_required=true`表示预订时需提供支付方式，即使当时金额为0。[S1][S2] timing、method、schedule独立，不能从其中一个词推出全部条件。

partner收款责任也不同：可能partner收旅客款再用VCC结算，Booking.com直接收旅客款，或企业伙伴/酒店处理公司VCC及授权单等。[S1] 这些不是同一个资金或卡授权流程。

企业UI应逐项显示现在、入住前、到店的付款，以及保证金/担保；若schedule缺失就明确时机/信息待核实，不估一个精确全包价。公司卡/VCC的可用性、覆盖项目和酒店接受方式须按实际合作及授权确认，不能把员工现场可能承担的费用隐藏掉。

### Q2：Expedia property_inclusive和Duffel total_amount，直接相加所有fee/deposit就安全了吗？

不是。Expedia `property_inclusive`包含整个住宿的基本价和平台/酒店收取的费用税款；Expedia Collect下它的billable_currency可能是供应商合同/酒店当地币种，而inclusive字段可能使用request_currency。[S3] 显示两种币值通常不是两笔需要再相加的付款。

应保留每笔原币、展示币、谁收取/何时收取及包含关系，再形成企业预算和支付指令。Booking.com也明确 `display`用于显示、`pay`用于扣款逻辑，某些额外费用不在API upfront总额中。[S2][S4]

Duffel quote的deposit_amount明示是total_amount中入住前应付的一部分，不应无条件加第二遍；null既可能是非deposit rate，也可能是押金信息不足。due_at_accommodation_amount为null则当地费用未知。[S5] 不明确字段包含关系时先核对rate/合同，不把null当“酒店不收费”。

### Q3：quote/Price Check通过后，能否按搜索时价格直接扣企业卡，再说已入住安排妥当？

不能。Duffel quote用于在收费前核对所选rate仍可买，再用quote_id建booking；搜索期间价格/可售可变。[S6] Expedia同样先用Price Check核selected rate，变化时返回新价及booking link，再建单并Retrieve实际行程/确认号/状态。[S7]

企业批准应绑定真实rate、入住范围、付款事件/币种、取消政策及费用承担；变化超出范围时重确认。预订Confirmed不证明每笔未来款、押金或酒店现场收费都已完成。

如果建单结果未知，按原业务键/检索渠道对账，不为恢复界面立刻重订另一个rate。单独保障卡担保、客人现场要求和客服接管，不能把quote视为无限期价格锁或所有特殊请求保证。

## ③ 🧭 直观可视化图解

选渠道前先问谁收费、何时收费、由谁承担。

```mermaid
flowchart TD
    A["企业酒店预订"] --> B{"现有渠道/结算模式"}
    B --> K["Demand timing/method/schedule/partner"]
    B --> E["Rapid shopping/Price Check/booking"]
    B --> D["Duffel rate/quote/booking"]
    K --> V["每项payer/collector/time/currency/inclusion"]
    E --> V
    D --> V
    V --> P["企业政策/旅客告知/担保授权"]
    P --> C["按实际批准执行对应付款/建单"]
    C --> R["预订/每笔资金/到店费用分别回执"]
```

不要用一个标量total丢掉付款时间与责任。

```mermaid
flowchart LR
    Search["公开/合同rate候选"] --> Preview["当前preview/quote/Price Check"]
    Preview --> Rules["房费/税费/预付/当地费用/担保分类"]
    Rules --> Budget["企业费用预算与流动性hold分开"]
    Budget --> Consent["批准付款方/范围/币种与告知"]
    Consent --> Book["供应商booking适配"]
    Book --> State["原预订/确认号/状态"]
    Book --> Pay["分时点原资金与担保"]
    State --> Reconcile["差旅/费用/供应商对账"]
    Pay --> Reconcile
```

没有现在收费，不等于无需担保或未来授权。

```mermaid
sequenceDiagram
    participant Traveler as 旅客/差旅批准方
    participant Agent
    participant Channel as 预订渠道
    participant Gate as 企业控制
    Traveler->>Agent: 酒店需求/预算/费用承担
    Agent->>Channel: 当前rate/preview/quote与付款条件
    Channel-->>Gate: 事件时间/金额/币种/担保与未知
    Gate-->>Traveler: 完整披露现在/以后/到店与hold
    Traveler->>Gate: 批准具体范围
    Gate->>Channel: 合法凭据/担保与幂等booking
    Channel-->>Gate: 原预订结果/检索信息
    Gate->>Channel: 按契约回读预订和资金
    Gate-->>Traveler: 确认与每项待支付/未知/人工要求
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 应用/生态 | 接入成本 | 关键风控与运维 | 费用/收益边界 |
|---|---|---|---|---|
| Booking.com Demand | 已有伙伴/企业差旅模式 | preview、timing/method/schedules及收款角色 | 一单多事件；property预付/保证；pay与display、版本范围 | partner合同、收款/跨境/VCC、当地费用与支持 |
| Expedia Rapid | B2B/B2C伙伴与酒店rate | Shop/Price Check/booking/Retrieve | property_inclusive币种/费用归属；相同schema非相同上线要求 | 合同/佣金、支付/FX、集成与售后 |
| Duffel Stays | 统一住宿search/quote/booking | Stays准入、rate/quote/booking映射 | 搜索rooms/rates阶段差异、nullable费用、报价非完成订单 | 官网页列completed stay profit share，未列统一比例 |
| TMC/人工组合 | 复杂担保/现场支付/企业例外 | 工单/批准/卡授权单和预订状态衔接 | 人工接管非API支付成功；安全处理凭据 | 服务费、操作/对账与现场异常 |

Duffel官网的Flights每单/ancillary等费用不应复制成Stays收费；Stays收益说明以客人checkout后的completed stay为条件。[S8] 未把平台收益或估算marketing_fee当实测利润。

## ⑤ 🧪 费用与担保示例、验证计划及7-Card

**合成同币种例**：确认应付在线300、酒店当地税20，另有临时担保hold50；假设该hold不是房费预付。

```text
已知强制费用 = 300 + 20 = 320
不代表当前API应扣320，更不是320+50都已成为费用
现在/未来在线收费按schedule；当地20按披露由酒店收
hold50单列流动性/释放条件，不承诺一定已扣或已释放
这不是实际酒店报价/税额/可退押金保证
```

```text
计划：pay_at_property含预付/0现在但需method/多币种
      /local费用未知/deposit包含关系/price变化/未知booking/重复事件
TCO = 渠道/合同/支付 + quote/booking/状态适配 + 税费/FX/担保
    + 差旅批准/对账 + 到店/取消/客服异常
真实费用、转化、时延、结算或现场收费争议：not_measured
```

[H5三场景](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/workbench.html)与[七卡](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/index.html)为准备度，非效果benchmark。

**当日能力跟踪**：现读Demand payment概念/v3.2 schedule、Rapid property-inclusive多币种与Duffel nullable quote字段。旧示例日期或“实时”描述不是本班当日新发布/酒店实际可售证明；未在生产查价或试订。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 酒店/room/rate/入住范围与真实旅客需求对应。
- [ ] 搜索、preview/quote/Price Check与booking状态分开。
- [ ] 每项payer/collector/time/currency与包含关系保存。
- [ ] pay_at_property不误当无预付/无需method。
- [ ] API在线收款、当地费用、deposit/guarantee明确披露。
- [ ] pay/display与request/billable币种不混扣或双加。
- [ ] null费用/押金条件保持未知，不写0。
- [ ] 作为总价部分的deposit不重复加费用。
- [ ] 企业预算、hold流动性与可报销费用分开。
- [ ] VCC/授权单与酒店接受/覆盖范围实际确认。
- [ ] 变化超批准范围时重新确认，不静默重订/超额扣款。
- [ ] 未知booking先检索/对账原业务，不创建重复行程。
- [ ] 未来收费/退款/hold释放与预订分别对账。
- [ ] 真实查价/旅客/卡/预订/支付与生产验证另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Demand payment概念/责任](https://developers.booking.com/demand/docs/payments/overview)
- [S2 Demand v3.2 schedule](https://developers.booking.com/demand/docs/payments/3.2/payments-schedules)
- [S3 Rapid Shopping/价格与币种](https://developers.expediagroup.com/rapid/lodging/shopping/about-shopping-api?locale=en_US)
- [S4 Demand显示/缺失数据](https://developers.booking.com/demand/docs/payments/payments-display)
- [S5 Duffel quote字段](https://duffel.com/docs/api/v2/quotes)
- [S6 Duffel Stays流程/准入](https://duffel.com/docs/guides/getting-started-with-stays)
- [S7 Rapid预订流程](https://developers.expediagroup.com/rapid/lodging)
- [S8 Duffel各产品定价](https://duffel.com/pricing)

AI辅助方案研究，无真实旅客/预订或资金；不拿Flights图标代替Stays产品。
