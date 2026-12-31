# 商旅 Agent：Flexible ride 邀请，不等于已有司机等候

[English](business-travel-agent-guest-ride-readiness-dispatch-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/study.html) · [SVG](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未交 guest 数据、发邀请/消息、派车、订 transfer 或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：会议可能拖延，企业 Agent 安排 guest 准备好后再叫车；要分**交通批准、邀请、dispatch、driver accepted、完成 trip、真实账款**。

- **Uber Guest** 分 on-demand/scheduled/flexible；缺 scheduling 就是**立即请求**，不是保存待定未来用车。[1]
- **Flexible dispatch** 在 rider ready/有效日窗开始准备派车；文档 200 不是司机分配或 trip completion 回执。[2][3]
- **Amadeus Transfers** 是预安排 search/offer→booking→cancel，带具体 pickup/quote/terms，不是同款 rider-ready invitation。[5]

选符合 readiness/company authority 的模式，不从短信承诺车在等，也不把 flexible 偷换成即时派车。

**范围/资格**：Uber **v1**、organization 与 guests.trips；Amadeus 官方 **v1 transfer-booking tutorial** 更新 **2025-10-23**，test examples 不证明生产 market/provider 资格。Lyft 官方页 403，API/window/fare 等价性保留 **unknown**，不据摘要补全。未核验 1 月 1 日新发布或真实用车。

## 2. 业务与架构师问答

### Q1：创建 flexible trip 时，到底安排好了什么？

Uber 让 guest 在 pickup day/支持 redemption window 内按准备情况请求；不同于 immediate 或 fixed timestamp。不能因 Agent 不知道结束时间就漏 mode/date，进而 on-demand。[1][4]

Native 对象创建会触发配置的 rider communications，是外发商业动作，需准确 guest/org/起止点/product/time/payerpolicy，不是无害 local draft。

Guest 不需 Uber account，但 coordinator/app 仍需真实 org 授权。[6] 通讯手机号不授权向另一个公司收费或通知任意第三人。

Rider ready 与 company budget/service approval 分开；获准 coordinator 可在准备好后代 dispatch，不凭空强制 guest 注册 app 或本人点链接。

### Q2：Dispatch 成功就有司机和最终价格吗？

没有。Uber 说开始准备 dispatch，建议再 GET current trip 取 price/ETA；guest 已 redeem、过期、错类型或未到窗口会报错。[2] 模糊结果先读原 request，不新建一趟修错误。

Trip reference 只在 accepted/arriving/in-progress/completed 等指定状态给 driver，dispatch 前无 vehicle；final fare/currency 只在 terminal 后。[3] 缺值不是免费，也不是司机已等。

适用时用真实 estimate、有效 fare_id/expiry 做 upfront pricing，不把 estimate ID 当永久锁价；estimate endpoint 也分 scheduling/window。[1][4]

Endpoint 需 guests.trips，3P app 还需真实 org header，必须来自可信 company context，不从 guest 文本取。Trip、取消/其他费用、公司 billing 分开对账。

### Q3：何时改选预安排 transfer？

当服务需要具体 pickup time/provider，且真实 offer 满足。Amadeus 教程明确 Search/Booking/Management，search result 不等于reservation。[5]

TAXI quote 是估计；教程带 provider terms/cancel rules，还有 **pickup-time-changed warning**。需读返回时间，不重复原请求；extras 有独立 inclusion/bookability，不承诺等待或附加服务免费。

Customer/company 批准后由获准 backend 订选定 offer，保留真实 reservation IDs。教程没建立 live driver-location capability，不能从 reservation confirmation 推定；test dates/card details/sample prices 不抄生产。

Lyft 当前官方正文未能获取，真实技术比较须当前 approved API/contract/region。不据 cached excerpt 推定窗口、锁价、取消费或语言保证。

## 3. 决策与交通架构

```mermaid
flowchart TD
    A[Agent 被要求不定会议结束后用车] --> B[绑定 guest company payer 起止点 readiness]
    B --> C{所需模式}
    C -->|现在准备好| D[获准 on-demand]
    C -->|固定 pickup time| E[Scheduled 或真实 transfer offer]
    C -->|Guest 准备好再决定| F[支持的 flexible invitation/window]
    F --> G[Guest ready 或获准 coordinator dispatch]
    D --> H[读真实 request/driver state]
    E --> H
    G --> H
    H --> I[真实 trip/reservation 结果]
    I --> J[Final fare/charges/company billing 分开]
```

```mermaid
flowchart LR
    U[Guest readiness] --> A[企业商旅 Agent]
    A --> C[控制面<br/>Company Guest Payer Mode Locations Time批准]
    C --> B[Uber Guest v1<br/>Flexible request 后有效 dispatch]
    C --> T[Amadeus Transfers<br/>真实 time/quote offer 后 booking]
    C --> X[Lyft alternative<br/>当前技术证据 unknown]
    B --> R[交通数据面<br/>Request Reservation Driver Trip state]
    T --> R
    R --> N[准确 rider/coordinator notifications]
    R --> F[真实 terminal fare/company billing]
    N --> V[商业结果对账]
    F --> V
```

```mermaid
sequenceDiagram
    participant U as Guest
    participant A as 商旅 Agent
    participant H as Company coordinator
    participant P as Transport platform
    U->>A: 会议结束准备好再走
    A->>H: 批准 payer mode 起止点有效窗
    H-->>A: 准确获准用车计划
    A->>P: 如选择，支持的 flexible request
    P-->>U: Native rider instructions
    U-->>H: Ready to travel
    H->>P: 适用时获准 dispatch
    P-->>H: 仅 dispatch acceptance
    A->>P: 读真实 driver/current request
    A->>P: 读 final trip/fare/billing
    A-->>U: 真实状态，不编司机已等保证
```

## 4. 平台与模式选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Uber Guest flexible | Guest 在支持日/窗内决定 readiness | Invitation/dispatch、已redeem竞态、终态字段较晚 | v1、真实 org/app/service资格 | Native fare/fees、通知、状态、例外 |
| Uber on-demand/scheduled | Ready-now 或 fixed-time | 漏 scheduling 就即时；estimate/driver实际态 | 同平台不同获批模式 | 实际价、schedule/cancel terms、监控 |
| Amadeus pre-arranged transfer | 已知 pickup/provider/offer | TAXI估价、time warning、reservation非live driver | v1教程，生产资格需核 | Supplier quote/extras/terms、booking/对账 |
| Lyft Concierge candidate | 待官方正文/合同核验 | 本轮详细 mode/window/fare/API **unknown** | 官方403，不作等价技术排名 | 费用资格 **unknown**，须真实条款 |

未核验同范围 `official_list_price`、driver SLA、误车减少或价差节省，不把营销百分比复制成本架构实验。

## 5. 指标计划与可视化学习

计划案例：漏 scheduling、flex未redeem、coordinator/guest竞态、过期窗、暂无driver/finalfare、provider改pickup、TAXIestimate、替代平台能力未知。

| 指标 | 值 | 证据类型 |
|---|---|---|
| Mode/readiness/org/trip 状态正确性 | `null` | `not_measured` |
| 完成 trip、重复请求、取消、P95 | `null` | `not_measured` |
| 通用企业用车价格 | 未核验 | 不是 `official_list_price` |
| 邀请/派车案例与预算 | 架构示意 | `synthetic` |

`C_ground = 模型计划 + 公司批准 + native invitation/request + dispatch/state监控 + 真实fare/异常对账`。Sent messages/created requests 不是 completed rides。

[交互 H5](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/study.html) · [SVG](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/index.html)。

## 6. 商业上线检查表

- [ ] Guest/coordinator/company/payer 分开绑定。
- [ ] 批准明确 on-demand/scheduled/flexible。
- [ ] 不漏 scheduling 把未来请求立即执行。
- [ ] Invitation/notification 当外发动作。
- [ ] 核 org/app 和实际 region/product资格。
- [ ] 尊重日窗及 rider readiness。
- [ ] 已redeem/模糊结果先读原 request。
- [ ] 不补不存在的 driver/fare。
- [ ] 核 estimate/fare validity 与最终账。
- [ ] 审 pickup warning/extras/cancel terms。
- [ ] 替代平台未证实项保持 unknown。
- [ ] 邀请、dispatch、trip、付款回执分开。

### 官方证据

1. [Uber Guest modes/rider/communications](https://developer.uber.com/docs/guest-rides/guest-ride-api-build-guide/requesting-a-trip)
2. [Uber flexible dispatch/current trip follow-up](https://developer.uber.com/docs/guest-rides/references/api/v1/guest-trips-request_id-dispatch-post)
3. [Uber trip/driver/terminal fare 字段](https://developer.uber.com/docs/guest-rides/references/api/v1/guest-trips-request_id-get)
4. [Uber estimates/fare/scheduling/window](https://developer.uber.com/docs/guest-rides/references/api/v1/guest-trips-estimates-post)
5. [Amadeus 官方 Transfers offer/booking 教程](https://amadeus4dev.github.io/developer-guides/resources/cars-transfers/)
6. [Uber Guest overview 与免 rider account](https://developer.uber.com/docs/guest-rides/introduction)

AI 辅助综合，未真实 guest/交通/付款测试；corporate travel 与 provider owners 须核生产资格及商业条款。
