# 企业差旅附加服务Agent：选座、额外行李和差旅政策如何一起落地？

**语言**：中文 | [English](business-travel-seat-baggage-ancillary-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 9  
[交互H5](../reports/2026-12-21-commerce-selection/travel-ancillary/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/travel-ancillary/index.html)

## ① 📌 核心选型结论速览

**机票订到不代表每一航段的座位和额外行李都已买到。** 企业差旅Agent要把旅客、航段、已含权益、增购服务、政策预算和实际出票/服务回执逐项对应，不把选中UI当预订成功。

| 路径 | 优先考虑 | 必须先验的条件 |
|---|---|---|
| Duffel Flights + Ancillaries组件 | 需要托管内容/现代API、快速构建自有差旅体验 | 航司/offer是否支持座位和行李；组件事件不是下单指令 |
| Travelport JSON Air | 已有GDS/NDC及代理服务体系 | 内容源、航司、初订/已订、workbench提交与支付/EMD |
| Amadeus Enterprise | 已有企业合同/代理渠道或需要其企业能力 | 当前准入、覆盖和服务合同；不沿用旧Self-Service开通教程 |
| TMC/人工服务 | API不支持或复杂异常 | 明确接管人和未完成项目，不声称全程自动完成 |

未执行搜索、预订、选座或支付；覆盖、成功率和时延 `not_measured`。费用单位为访问日官方标价，不是实际发票。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：同一张座位图，为什么不能给所有旅客直接复制“12A”？

Duffel座位图在offer上下文读取，一个offer可含多个航段；可购买座位服务关联具体旅客。其指南明确并非所有航司/offer都支持选座，混合航司offer也可能受限。[S1] 座位偏好不是库存锁定，更不是可以跨航段/旅客复用的服务ID。

额外行李服务同样关联 `segment_ids`、`passenger_ids`。已含行李与增购行李在订单不同位置：增购在 `services`，不能只看机票附带的 `baggages`，也不能混加后又重复购买。[S2]

企业政策应核验本次旅客/航段的已含额度、增购数量、金额与币种。不得因“商务差旅”自动购买所有附加服务；涉及旅客敏感需求时交给明确授权的服务流程，不从聊天推断。

### Q2：Duffel onPayloadReady或Travelport Seat Book返回成功，能不能标“已出票含座位”？

Duffel组件每完成一类选择就可能发一次 `onPayloadReady`，先选行李再选座可触发两次。官方要求等用户明确准备预订后再创建订单。[S3] Agent应维护选择草稿，服务端核验授权与最终价格后，只执行一次对应业务命令；UI事件不直接买票。

Travelport Seat Book将选择加入workbench，支持范围随GDS/NDC、航司和流程位置变化；每一航段需单独book请求。部分GDS座位修改在workbench commit成功后才替换旧座位；加收差额需要同一workbench中的Add Payment，且不能泛化到NDC等不支持路径。[S4]

非座位附加服务另走Ancillary Book；官方写明先Shop，NDC还需Price，可能同一workbench补支付，座位则用Seat Book。[S5] 回执须分别呈现机票、座位、行李、支付/EMD；一项待处理不覆盖其他已成功项目，也不自动重买整张票。

### Q3：平台只收每单几美元，是否可忽略附加服务和搜索成本？

不能。Duffel公开价除了每个confirmed order **$3**，还有Managed Content **订单总值1%**、每个paid ancillary **$2**；月搜索订票比超过1500:1的部分 **$0.005/次**，有换汇时还列FX费。[S6]

这些是平台费用，不是航空公司座位/行李价格。UI markup只改变面向客户显示的价格，不改变向Duffel支付的基础服务价；官方要求商户自行正确收费。[S3] 旅客同意、企业预算和商户加价必须透明对齐。

Amadeus官网当前页面明确Self-Service入口已于7月17日关闭，现为Enterprise API Portal。[S7] 旧Seatmap/Flight Offers教程不能被当成今天可自助申请生产和旧价的证据；新项目先确认企业准入与合同，再比较所需内容覆盖。

## ③ 🧭 直观可视化图解

选型关注真实售后能力，不是“都有座位图”。

```mermaid
flowchart TD
    A["企业差旅选座/行李"] --> B{"现有出票/内容渠道"}
    B -->|托管内容与自有体验| D["Duffel offer/seat/service"]
    B -->|GDS/NDC代理体系| T["Travelport按内容源/流程验能力"]
    B -->|Amadeus企业合同| M["Enterprise能力与准入核验"]
    D --> G["旅客/航段/已含权益/最终报价"]
    T --> G
    M --> G
    G --> C{"API与政策均支持?"}
    C -->|是| E["确认范围内幂等执行"]
    C -->|否/未知| H["保留状态并转TMC/人工"]
```

偏好/政策属于控制面；航空库存和出票/附加服务属于供应商交易面。

```mermaid
flowchart LR
    U["旅客偏好与企业批准"] --> P["政策/每人每航段预算"]
    O["当前offer/座位图/可售服务"] --> D["选择草稿"]
    P --> D
    D --> V["重新核价/范围/服务ID映射"]
    V --> B["唯一预订或workbench命令"]
    B --> A["航空票证/服务/支付事实"]
    A --> R["机票/座位/行李逐项回执"]
    R --> X["差旅费用记录/异常人工闭环"]
```

选两次服务，不创建两张机票订单。

```mermaid
sequenceDiagram
    participant Traveler as 旅客
    participant UI
    participant Gate as 服务端控制
    participant Supplier as 供应商
    Traveler->>UI: 选择行李
    UI-->>Gate: 更新草稿，不订票
    Traveler->>UI: 选择座位
    UI-->>Gate: 再更新草稿，不订票
    Traveler->>Gate: 确认当前总价和交易范围
    Gate->>Supplier: 按契约重核offer/服务/价格
    alt 价格超授权或服务不可售
        Gate-->>Traveler: 重确认/换方案/人工
    else 支持且在授权内
        Gate->>Supplier: 幂等预订或提交workbench/支付
        Supplier-->>Gate: 原始订单/服务/票证状态
        Gate-->>Traveler: 逐项显示成功或明确待处理
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 方案 | 适用场景/生态 | 接入成本 | 风控与覆盖边界 | 费用/API成本 |
|---|---|---|---|---|
| Duffel API + 组件 | 自有差旅前端、托管内容 | offer/seatmaps/services、服务端下单和对账 | 非所有航司/offer；payload事件可多次；显示价非实际收费 | `official_list_price`：$3/order、Managed 1%、$2/paid ancillary及超额搜索 |
| Travelport JSON Air | 既有代理/GDS/NDC服务 | 工作台、内容源、Seat/Ancillary流程与票证 | GDS与NDC、初订/售后不一致；commit/支付/EMD需核实 | 实际企业/代理合同，`not_measured` |
| Amadeus Enterprise | 企业旅行平台/既有渠道 | 企业准入、所需API/内容/服务合同 | 旧Self-Service教程不是当前准入保证 | 合同报价，未核定公开统一费率 |
| TMC/人工接管 | API不支持/复杂异常 | 工单、状态与对账衔接 | 不把人工接管显示成API完成 | 服务费/人工/异常TCO |

选择时用本企业常见航司/航线/内容源/附加服务/售后动作做能力矩阵。未经实订不承诺覆盖率、出票成功率或附加服务转化提升。

## ⑤ 🧪 成本测算、验证计划与7-Card

**合成月度费用，不是实际调用**：100个confirmed orders、$50000 Managed Content订单总值、100个paid ancillaries、200000次搜索；假设适用上述公开费率、没有FX，均以USD计算。[S6]

```text
订单费：100 × $3 = $300
Managed Content：$50000 × 1% = $500
附加服务平台费：100 × $2 = $200
超额搜索：max(0,200000 - 100×1500) × $0.005 = $250
合计平台费：$1250
不含机票/航司座位行李本价、支付/税费、差旅平台/模型/人工/售后费用
工作量 synthetic；单位费率 official_list_price；实际TCO/转化/p95 not_measured
```

[H5三场景](../reports/2026-12-21-commerce-selection/travel-ancillary/workbench.html)覆盖重复选择事件、增购行李分栏、workbench待提交；[七卡](../reports/2026-12-21-commerce-selection/travel-ancillary/index.html)为架构准备度，不是benchmark。

**当日能力跟踪**：实际浏览器复核Amadeus当前Enterprise-only公告，而非仅依赖搜索索引。Travelport当前文档列明GDS座位修改的有条件支持，不能扩写为全NDC通用能力。[S4][S7] 未发现可证实的本班当日新发布，明确不制造热度或性能数字。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 内容源/航司/offer/初订或售后分别验证能力。
- [ ] 旅客、航段、服务ID和币种精确关联。
- [ ] 已含行李与增购services合并展示但不重复计数。
- [ ] 不支持/未知与可购买状态明确区分。
- [ ] UI选择事件仅更新草稿，不自动触发订单。
- [ ] 最终总价包含服务价、商户加价及适用费用。
- [ ] 企业政策与旅客确认涵盖当前范围，不扩大授权。
- [ ] 价格/服务变化超范围时重新确认。
- [ ] 工作台添加、提交、支付和票证分别回读。
- [ ] 按内容源处理Seat Book/Ancillary Shop/Price/Book差异。
- [ ] 只重试可安全恢复的操作，不因座位待定重买机票。
- [ ] 逐项成功/失败/待人工状态进入差旅费用和服务台。
- [ ] API费用、paid ancillary、超额搜索与FX单独预算。
- [ ] 旅客个人数据最小化，生产/付费预订另行授权。

**官方来源，访问于2026-12-22 BJT**

- [S1 Duffel选座](https://duffel.com/docs/guides/adding-seats)
- [S2 Duffel额外行李](https://duffel.com/docs/guides/adding-extra-bags)
- [S3 Duffel Ancillaries组件/事件/markup](https://duffel.com/docs/guides/ancillaries-component)
- [S4 Travelport Seat Book](https://support.travelport.com/webhelp/jsonapis/airv11/content/air11/Seats/APIRef_SeatBook.htm)
- [S5 Travelport Ancillary Book](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Ancillaries/APIRef_AncillaryBook.htm)
- [S6 Duffel定价](https://duffel.com/pricing)
- [S7 Amadeus当前官网公告](https://developers.amadeus.com/)，本班浏览器实读，非登录或生产API验收。

官方Duffel Flights SVG用于产品识别，保留原始字节与来源；不表示厂商背书。AI辅助架构研究，无真实旅客或预订。
