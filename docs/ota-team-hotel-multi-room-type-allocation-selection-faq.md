# 企业小团队订酒店 Agent：三间房可以混房型，但不能混错人员、条款和收款条件

[English](ota-team-hotel-multi-room-type-allocation-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。合成“5名成人同事订3间房”，聚焦新预订/分房，不是MICE房块合同或单房Hard Change。`synthetic` / 业务 `not_measured`；未查真实旅客、房价或订房。

## 📌 核心选型结论速览

**先锁完整团队需求与逐房条款，再选平台的多房契约，不用一间房的报价乘三。** Rapid Multi Room Type（MRT）允许在同一itinerary混room/rate types，但共同shopping上下文必须一致，各房价格/餐食/取消/occupancy独立呈现；Expedia collect与property collect不能混在该MRT里。[S1]

实现边界是**总room occupancies最多8间**，不是“8种各任意间”或“最多8个href”。计数应来自已知请求/业务映射，不解码、修改或拼造provider token。按文档给所选room记录唯一`traveler_reference`并贯穿price check/create；相关性引用不是姓名或付款批准。[S1]

Demand当前指南链接3.3 API：static room limits、特定guest/date的availability、推荐组合与最终`orders/preview`各有角色。**Preview成功不自动证明全体员工都有房**，要检查准确products/allocation的`occupancy_mismatch`。[S3][S4]

## 🎯 Q&A：怎样一次服务好全队，而不是留下一个同事没房？

### Q1：同酒店一间含早餐可退，一间不含早餐不可退，Agent能统一显示“含早可退”吗？

不能。Rapid每房的rates、amenities、cancel penalties、occupancy pricing与totals都不同，必须逐房呈现。团队批准绑定分房、每房条件、整体预算与允许替代；一间的优点不能提升为全团承诺。[S1]

MRT要求property、入住退房日期、币种、country/language、sales/travel/payment/billing等shopping条件一致，并同merchant of record。多币种显示换算不等原始quote已兼容，不能只改请求字段/旅客事实来凑单。这里的country/language是查询上下文，不是要求同事国籍相同。

成功给一个itinerary ID，仍要保留原room/报价/入住意图映射并按native retrieve逐房核实。单ID不是每人入住、付款或整团免费回滚证明。

### Q2：Demand返回available与preview成功，为什么还可能少分一个人？

Availability只对原guest/date请求有效。`products`里任一个房型，不一定独自容纳整个团队；使用符合需求的`recommendation`组合，或为自选products重核静态限制并preview精确allocation。各房人数总和要与团队需求一致，但总数守恒也不能替代房型/产品校验。[S3][S4]

`occupancy_mismatch`报告allocated/unallocated；完整可容纳才是null。v3.2文档明确它是warning，不技术阻止所有创建，若仍继续，未存入的额外客人由partner/booker负责；当前指向3.3的指南建议解决后再建单。**本例企业政策不允许悄悄落下员工**，应重新选房/分配并preview，不能拿接口未阻断当业务批准。

本题只处理成人团队。儿童/加床等另按对应版本/endpoint规则核，不混v3.2与3.3 DTO，也不把details与availability的同名occupancy对象当同一模型。

### Q3：多房Create超时或第一次retrieve404，能换新reference重新订三间吗？

不能。Rapid明确网络/50x/非预期响应后仍可能已确认收费。按原`affiliate_reference_id`及原email，或返回的itinerary/retrieve link回读；新建itinerary可有可见性延迟，404并不一律证明失败。[S2]

S2建议无响应90秒时查进度；在其规定分支重发**同一请求细节、同一affiliate reference**，若already-exists再retrieve，并给出持续回读30分钟后联系支持的指导。这是供应商操作规则，不是本轮P95/成功率或保证30分钟自动退钱。

原生guide说明成功MRT返回单itinerary，但本轮未验证所有故障/跨房改取消的原子性。不要为了修一间而新ID全团重订或自动取消全部；如改成独立多次预订，部分成功风险和剩余预算/批准必须明确另管。

## 🧭 图解：人→房→条件→团队批准→原生回执

[交互式MRT结构预检](../reports/2026-12-31-commerce-peer/study.html#team-multi-room) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/team-multi-room/architecture.svg)

```mermaid
flowchart TD
    A["团队成人/日期/分房/预算需求"] --> B{"平台与采购方式？"}
    B -->|Rapid MRT| R["同shopping上下文/MoR、总房间≤8、逐房条件"]
    B -->|Demand3.3路径| D["完整guest请求、products组合与精确allocation preview"]
    B -->|独立预订/TMC| T["明确非原子风险/团队合同与人工owner"]
    R --> P["当前逐房quote + 团队批准"]
    D --> P
    T --> P
    P -->|缺人/条件不符/未知| H["重选/重preview/人审，不静默删需求"]
    P -->|真实契约满足| C["原native booking与逐房retrieve"]
    C --> F["实际房间/订单、付款与后续操作分别核"]
```

```mermaid
flowchart LR
    E["员工需求引用 / 成人分房"] --> I["团队采购意图与批准"]
    I --> Q["平台适配：MRT或Demand，不混DTO"]
    Q --> P["逐房price/meal/cancel/occupancy"]
    P --> C["当前price check / preview"]
    C --> B["原业务reference下单"]
    B --> R["Itinerary/order与逐房回执"]
    R --> L["人员/room/quote持久映射"]
    L --> F["ERP预算/支付/未决恢复"]
```

```mermaid
sequenceDiagram
    participant U as 差旅协调人
    participant A as 团队旅行Agent
    participant P as OTA原生API
    U->>A: 成人团队与准确分房/预算
    A->>P: 按支持路径查完整occupancy/共同上下文
    P-->>A: 每房不同价格、餐食、取消与候选
    A-->>U: 逐房条件 + 全队总额/未分配缺口
    U->>A: 批准准确组合与范围
    A->>P: 当前price check或精确products/allocation preview
    P-->>A: 每房/分配的真实状态
    A->>P: 原reference、原批准内容下单
    alt 结果未知
        A->>P: 原reference/native retrieve恢复，不新ID重订
    else 原生成功
        A->>P: 对照原分房逐房retrieve
    end
    A-->>U: 已确认房间与付款分别说明，未决有owner
```

## 📊 平台/执行路径矩阵

| 路径 | 应用/准入 | 批准/执行边界 | 接入/TCO |
|---|---|---|---|
| Rapid MRT | 同酒店/共同shopping条件，混房型/房价的小团 | 总8房约束、同MoR，逐房条件/ref贯穿；不能自动改付款事实凑单 | 多availability、MRT price check/session、booking/retrieve与逐房对账 [S1][S2] |
| Demand当前3.3指南 | 原生products/推荐组合与分房 | exact allocation preview；推荐之外产品也须核，warning不当全员已覆盖 | endpoint/version DTO、实时预览、人员/room映射 [S4] |
| 同渠道独立多次预订 | MRT不适用或业务明确接受分开 | 多事务可部分成功；不承诺一键全团原子撤销 | 各自报价/批准/refs、剩余预算与恢复 |
| TMC/人工团队采购 | 需真实团体合同、超适配范围或复杂组合 | 合同/服务owner负责，平台room cap不是酒店团体规则 | 合同、报价、人员名单治理/人工费另核，不套普通单房价 |

MRT token/link/body token按原生流程保管使用；不手工构造或把样例长token、guest/email、认证头归档到报告/模型。个别示例字段省略不等生产免费或无需支付资料。

## 🧪 完整团队、条款与成本

测全员正确分房、逐房条款展示/选择准确率、原请求恢复、误订/重复与真实成本。一个成功itinerary或preview响应不是所有人入住、付款与满意度的共同分母。

`C = 逐房原生价格/费用及付款条件 + 查询/价格检查/预览 + booking/servicing + 预算/ERP对账 + 未决恢复与人工`。不可只取一间价×房数，或将已含总额重复乘住宿夜数。

| 数据 | 状态 / 属性 |
|---|---|
| 真实入住/订房/付款、转化、P95、错误/重复与TCO | `not_measured` / JSON `null` |
| Rapid8房、共同上下文、回读指导 | 官方协议规则，不是性能测量 |
| Demand allocation/preview语义 | 已核版本化与当前指南，未实际订房 |
| numeric official_list_price / 平台便宜排名 | 商业协议未核 / 不输出 |

[七卡](../reports/2026-12-31-commerce-peer/team-multi-room/index.html)与预检仅核合成Rapid结构：8/9边界、共享上下文、MoR与逐房条款。它不解析token、不验证实际ref基数/原生occupancy，不能放行库存、支付或生产booking。

**能力雷达**：跟踪Rapid MRT与Demand3.3指向的当前分配指南；版本化v3.2的warning说明与当前建议不能被误报为新API已强制阻单。未证本商户已开通、当日首发或最热。

## 🛠️ 上线评审 Checklist

- [ ] 完整成人团队与分房意图明确，不用价格token数猜房间/人数。
- [ ] MRT核全部共同shopping上下文、同property/MoR与8总房限制。
- [ ] 不改实际旅客/支付事实或只换显示币种来修不兼容quote。
- [ ] 每房价格/餐食/取消与付款条件独立展示并入团队批准。
- [ ] 原生traveler reference正确关联，不当姓名、确认号或授权凭证。
- [ ] Demand products/recommendation/精确allocation按实际version/endpoint核。
- [ ] 本例全员政策拒未分配缺口；preview成功不自动满足需求。
- [ ] 当前price check/session或preview后再执行，不默默复用旧组合。
- [ ] 单itinerary不证明所有需求/付款或跨房免费原子回滚。
- [ ] 超时/50x/404按原请求原reference恢复，不新ID全团重订。
- [ ] 独立分单/取消/改订/补偿另核真实结果、剩余预算与批准。
- [ ] 故障日志安全提供必要引用/transaction-id，脱敏个人数据与认证/token。

### 官方来源

- [S1 · Rapid Multi Room Type、逐房条件与8总房校验](https://developers.expediagroup.com/rapid/lodging/booking/multi-room-type?locale=en_US)
- [S2 · Rapid原reference回读/重试与故障指导](https://developers.expediagroup.com/rapid/lodging/reference/handle-booking-reqs/)
- [S3 · Demand v3.2 allocation/preview与warning说明](https://developers.booking.com/demand/docs/accommodations/v3.2/occupancy-allocation)
- [S4 · 当前指向3.3的allocation指南](https://developers.booking.com/demand/docs/accommodations/occupancy-allocation)

原创 AI 辅助研究，非真实房价、库存、预订或付款。
