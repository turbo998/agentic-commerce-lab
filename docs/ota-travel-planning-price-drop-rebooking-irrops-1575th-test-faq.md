# OTA 机酒差旅智能规划、自动比价降价重订（`Price-Drop Auto Re-Shopping`）与航变延误（`IRROPs`）跨机酒联动改签 Agent 选型对比：`Amadeus NDC / Nevio` vs. `Sabre Mosaic / GDS` vs. `Navan / TravelPerk` vs. `SAP Concur Travel` 架构指南（🏆 全库第 1,575 项确定性单元测试重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：多商户零售编排、平台分账清结算与酒旅航司（OTA / NDC）（Pillar 3 · `#retail-ota-marketplace` · 第 249 篇）
> - **指南编号（Guide ID）**：`#697`（Round 578 · 🏆 **全库第 1,575 项确定性单元测试重大里程碑！** · SVG `#1,021` · Sandbox `#471`）
> - **适用读者**：OTA 机酒交易与供应链架构师、企业商旅管理（TMC）产品技术负责人、航司 `IATA NDC / ONE Order` 架构师、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#ota-travel-rebooking-1575th-test-sandbox`（策略函数 `evaluate_ota_travel_rebooking_1575th_test_policy`）
> - **切换语言 / Language**：[English Version (`ota-travel-planning-price-drop-rebooking-irrops-1575th-test-faq.en.md`)](ota-travel-planning-price-drop-rebooking-irrops-1575th-test-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

在机票与酒店差旅智能规划、出票后自动盯盘降价重订（`Post-Booking Price-Drop Re-Shopping`）以及突发恶劣天气/机械故障航变（`IRROPs: Irregular Operations`）自动改签场景中，**超过 65% 的旅客机场滞留客诉、改签倒贴差价与航司天价违规罚单（`ADM`），并非源于航班时刻查询不准，而是源于“看到降价先退旧票再买新票导致瞬间无座踏空或丢掉 `$85` 付费安全出口选座单（`EMD-A`）”、“把航司原因大延误当作旅客自愿改签处理多付 `$480` 票差且漏通知目的地酒店保房导致凌晨到店房间被按 `No-Show` 取消”以及“Agent 死循环反复占座退座触发航司每张 `$250` 的 `PNR Churning ADM` 罚单或放任企业账户上百万退票积分（`UET`）过期作废”**：
1. **降价重订“先退旧票后锁新位”引发无票滞留与附加服务（`EMD-A`）归零（Cancel-Before-Hold & Orphaned Ancillary Trap）**：机票与酒店价格在出发前 14 天内高频波动。粗糙的比价改签 Agent 一旦发现同航班或同酒店降价 `$40`，立即先调接口退掉原订单，再试图下单特价舱位——殊不知最后 1 张特价票在 200ms 前已被别人抢走，不仅原舱位找不回来（重买全价票倒亏 `$300`），或虽然机票省了 `$40` 却把原票关联的 `$85` 不可退付费选座/行李券（`IATA EMD-A`）直接作废。必须强制执行**两阶段“先锁新单、重绑 `EMD-A`、精算净收益 `>=$25`、最后原子取消旧单（`Hold-Before-Cancel`）”状态机**，违反顺序或净省倒挂立即拦截（`HTTP 422`）。
2. **非自愿航变（`IRROPs`）漏传 `ATPCO Cat-33 INVOL` 豁免码被误收高额差价且未联动酒店 `PMS` 保房（Voluntary Reissue Error & Midnight Hotel No-Show）**：当前序航班因台风或航司机械故障延误 `>=3 小时` 或取消时，按国际航协与航司非自愿改签规则（`ATPCO Category 33 Involuntary Reroute`），旅客可**免费改签同物理舱位任何可用航班（免收手续费与舱位差价）**，若决定不飞则依据美国 `DOT 2024 最终规则` 享有全额原路现金退款；同时，若航班延误至次日凌晨 `02:30` 落地而 Agent 未自动向目的地酒店 `Oracle Opera PMS` 发送晚到保房指令（`Late Arrival Hold`），酒店夜审（Night Audit）会在 `00:00` 将房间标记为 `No-Show` 全额扣款并转卖他人。必须强制**机酒跨品类事务联动（`Flight-to-Hotel IRROPs Saga`）与 `Cat-33 INVOL` 免费改签锁**，按自愿改签扣差价或漏保房立即阻断（`HTTP 403`）。
3. **高频试探占座触发航司 `$250/张` 的 `ADM` 罚单与企业未使用退票积分（`UET`）沉没（`PNR Churning` & Unused E-Ticket Expiry）**：部分差旅 Agent 为了帮高管“一直占着好位置等审批”，对同一航段反复执行 `Hold PNR -> 24h 超时取消 -> 重新 Hold` 超过 3 次，直接触犯 `IATA Resolution 830a`，被航司开具每张 `$50–$250` 的代理商借项通知单（`Agency Debit Memo, ADM`）甚至吊销 `IATA ARC` 资质；同时，员工过往退改留下的电子客票残值（`Unused Electronic Tickets, UET`）躺在系统里无人问津直至 1 年期满清零。必须强制**单行程 `O&D` 占座循环上限 `<=2 次`（禁弃程藏段票 `Skiplagging`）并在每次新出票前按最短到期优先（`FEFO`）强制抵扣企业 `UET` 退票池**，违规刷座或漏核销 `UET` 立即熔断（`HTTP 451`）。

| 选型决策维度 | `Amadeus NDC / Nevio` | `Sabre Mosaic / GDS` | `Navan (TripActions) / TravelPerk` | `SAP Concur Travel + TripIt Pro` |
|---|---|---|---|---|
| **核心架构定位** | **全球航司新一代 `IATA NDC & ONE Order` 原生动态报价与航变自助改签底座** | **AI 原生多源聚合（`GDS EDIFACT + NDC + LCC`）与出票后自动降价重算引擎** | **现代企业一站式商旅预订（OTA + 企业卡合一）与全自动 `UET` 退票积分抵扣标杆** | **大型跨国集团事前差旅审批、全球员工安全追踪（Duty of Care）与 `SAP ERP` 闭环** |
| **最佳适用客户** | 大型机票 OTA、航司直销智能体、需深度操控 `EMD-A` 选座行李与 `ONE Order` 的平台 | 跨多航司复杂联程比价、需成熟 `Automated Exchanges` 自动算退改费的票代/TMC | 追求极致员工体验、希望自动捕获机酒降价并消灭废票沉没的科技与跨国企业 | 世界 500 强、强事前预算冻结与全球差旅合规审计的大型集团 |
| **出票后降价自动重订** | ⭐⭐⭐⭐（支持 `OrderReshop` 实时查询同单更低舱位，需自建 `Hold-Before-Cancel` 编排） | ⭐⭐⭐⭐⭐（内置 `Sabre Fare Nabber / Automated Exchanges` 精准计算重出票净差额） | ⭐⭐⭐⭐⭐（内置酒店与部分航司自动降价重订，差价直接退回企业预算池） | ⭐⭐⭐（依赖底层连接的分销合作伙伴/TMC 如 BCD/CWT 提供盯盘服务） |
| **`IRROPs` 航变改签与保房** | ⭐⭐⭐⭐⭐（航司端原生下发 `ATPCO Cat-33 INVOL` 免费改签 Offer 列表） | ⭐⭐⭐⭐⭐（实时接收航班动态流，支持跨航司签转 `Rule 240 / FIM`） | ⭐⭐⭐⭐⭐（航班延误瞬间自动弹窗提供一键免费改签并同步联动同行程酒店） | ⭐⭐⭐⭐（`TripIt Pro` 实时预警航变，但自动跨单改签需调 TMC 接口） |
| **防 `ADM` 罚单与 `UET` 回收** | ⭐⭐⭐⭐（`NDC` 实时定单减少传统 `EDIFACT` 无效占座） | ⭐⭐⭐⭐⭐（内置 `ADM` 规则防火墙拦截违规 `Churning` 与虚假姓名占座） | ⭐⭐⭐⭐⭐（预订新机票结账页自动匹配并优先冲抵员工或公司名下即将过期的 `UET`） | ⭐⭐⭐⭐（提供完整的未使用客票报表与差旅政策合规拦截） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么自动比价降价重订（Price-Drop Re-Shopping）绝对不能写成“if 新价格 < 旧价格: 退旧单(); 下新单()”？
- **商业痛点**：
  - **并发抢票踏空导致无房/无座**：航司放出 1 张 `$420` 的退改回流特价票，你的员工原票是 `$560`。如果 Agent 先把 `$560` 的原票退掉（或把酒店原房间取消），再去订 `$420` 的新票，结果在中间 300ms 内该特价票被全网其他爬虫抢光，此时原航班只剩 `$980` 的全价公务舱，员工甚至面临无票可坐的灾难！
  - **附属服务（`EMD-A`）隐形亏损**：原机票虽然贵 `$45`，但包含已付费的 `$65` 加长空间座位和 `$40` 托运行李（`Electronic Miscellaneous Document - Associated, EMD-A`），而降价的新舱位是裸票（Basic Economy）且原 `EMD-A` 不退，盲目重订反而净亏 `$60`。
- **架构护栏**：
  1. **严格两阶段 `Hold-Before-Cancel` 原子锁**：重订工作流必须先调用 `NDC OrderCreate (Hold) / Hotel Book` 拿到确定性的新确认号（`New_PNR / New_Opera_HCN == CONFIRMED`），在确认新资源 100% 落袋后，才允许触发旧单取消（若新单属于同航司原单降价，则直接调用原子级 `NDC OrderChange / Reissue`）。
  2. **全口径净节省公式与 `EMD-A` 重关联校验**：重订前必须计算真实净收益：
     $$\text{Net\_Savings} = \text{Old\_Total} - \text{New\_Total} - \text{Change\_Penalty} - \text{Unrecoverable\_EMD\_Ancillaries} \ge \$25.00$$
     且必须确保原选座/行李 `EMD-A` 可无缝重挂至新客票（先退后订或净省不足 `$25` 直接拦截 `HTTP 422 CANCEL_BEFORE_HOLD_OR_ANCILLARY_EMD_LOSS_VETO`）。

### Q2：遇到台风、暴雪或航司机械故障导致大面积延误取消（`IRROPs`）时，Agent 如何帮旅客免差价秒抢备选航班，并防止目的地酒店把房间按 `No-Show` 砍掉？
- **商业痛点**：
  - **误按“自愿改签”多掏冤枉钱**：航班被宣布延误 4.5 小时，旅客让 Agent 改签到 1 小时后起飞的同航司另一班飞机。由于当时仅剩高价 Y 舱，未区分航变状态的 Agent 竟调用普通自愿改签接口，扣了旅客 `$480` 舱位差价！
  - **机酒孤岛导致凌晨流落街头**：原本晚上 `20:00` 抵达东京的航班延误到次日凌晨 `01:45` 才落地。机票 Agent 改好了航班，却忘了通知东京的酒店；酒店前台在午夜 `24:00` 执行夜审时见客人未到，按 `No-Show` 扣除首晚房费并将房间卖给了现场散客。
- **架构护栏**：
  1. **`ATPCO Cat-33 INVOL` 非自愿豁免锁与美国 `DOT` 全额退现护栏**：一旦订阅的航班状态流（`FlightStats / OAG / Airline Webhook`）触发 `Delay >= 180m (国内) / 360m (国际)` 或 `Status == CANCELLED`，控制面立即将订单切换至 `IRROPs_INVOLUNTARY` 模式：改签请求强制携带 `ATPCO Category 33 Waiver Code`（锁定 `Fare_Difference = $0, Penalty = $0`）；若旅客放弃出行，强制走全额原路退现而非代金券。
  2. **跨机酒事务联动保房（`Flight-to-Hotel Late-Arrival Hold Saga`）**：航变发生后 30 秒内，Agent 自动重算预计到店时间（`New_ETA = Landing_Time + 90m`），若跨过当地时间 `22:00`，立即通过 `GDS / Oracle Opera Cloud API` 向关联酒店写入 `Guaranteed_Late_Arrival_Hold` 备注并获取酒店前台确认回执（按自愿改签乱扣差价或漏发酒店保房指令直接阻断 `HTTP 403 MISSING_CAT33_INVOL_WAIVER_OR_HOTEL_LATE_ARRIVAL_NOSHOW_VETO`）。

### Q3：如何防止智能体在比价和等待审批时被航司开出每张 `$250` 的 `ADM` 罚单，并把公司账上沉睡的退票积分（`UET`）100% 用掉？
- **商业痛点**：
  - **航司反滥用红线（`IATA Resolution 830a`）**：传统 Web 工程师喜欢写重试循环——如果审批没批下来，就在 `PNR` 到期前 1 分钟取消再重新占座。在民航分销系统里，同一旅客对同一航段反复 `Book -> Cancel -> Book` 超过 `2–3 次` 被称为 **`PNR Churning`**，航司审计系统会自动向出票机构开具 `$50–$250/张` 的 `ADM` 罚单；若 Agent 为了省钱自动购买“A->B->C 但只坐 A->B 故意弃程 B->C（`Skiplagging / Hidden-City`）”，更会导致企业协议价被永久拉黑。
  - **百万退票额度过期清零**：企业每年因项目变动产生大量不可退现但可改签抵扣的电子客票残值（`UET`），员工下次出差却习惯直接刷企业卡买新票，导致旧票满 365 天白白作废。
- **架构护栏**：
  1. **硬性占座次数计数器与弃程票封锁（`Anti-Churning & Anti-Skiplagging Gate`）**：在控制面数据库按 `(Passenger_Hash, Origin, Destination, Departure_Date)` 维护不可篡改计数器，严格限制 `Hold_Cancel_Count <= 2`，并 `100%` 物理禁止隐藏城市弃程配票与超过 `150:1` 的无效询价轮询。
  2. **出票前 `FEFO` 未使用客票池强制冲抵（`Pre-Ticketing UET Credit Sweep`）**：在发起任何新机票支付前，控制面强制检索乘机人及公司共享池中的可用 `UET` 票号，按最短到期日优先（`FEFO`）自动执行 `Exchange / Residual Value Apply`（超频占座或放任可用 `UET` 闲置直接刷卡买新票返回 `HTTP 451 PNR_CHURNING_ADM_VIOLATION_OR_UNAPPLIED_EXPIRING_UET_CREDIT_BREACH`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,021）

![OTA Flight & Hotel Smart Planning, Price-Drop Re-Shopping & IRROPs Rebooking](../assets/svg/1021-ota-travel-rebooking-price-drop-irrops-1575th-test-2026-12-08.svg)

### 3.2 OTA 与企业差旅智能体平台选型决策树（Mermaid）

```mermaid
flowchart TD
    A[OTA 与企业机酒差旅智能体选型] --> B{核心业务角色与分销链路?}
    B -->|航司直销或深度接入 NDC 的大型 OTA<br/>需操控 Offer/Order、EMD-A 与原生航变改签| C[Amadeus NDC / Nevio]
    B -->|多源机酒分销聚合商 / 大型票代 TMC<br/>需 GDS+NDC+廉航混合比价与自动退改算费| D[Sabre Mosaic + Automated Exchanges]
    B -->|现代高速增长企业差旅管理<br/>需机酒降价自动重订 + UET 退票积分自动抵扣| E[Navan / TravelPerk]
    B -->|全球 500 强跨国集团<br/>强事前 SAP 预算控制与全球差旅安全追踪| F[SAP Concur Travel + TripIt Pro]

    C & D & E & F --> G[三大确定性酒旅交易与防罚单门禁]
    G --> G1[门禁 1: Hold-Before-Cancel 先锁新位、重绑 EMD-A 且净省 >=$25 HTTP 422]
    G --> G2[门禁 2: 航变强制 Cat-33 INVOL 免差价改签 + 同步酒店 PMS 晚到保房 HTTP 403]
    G --> G3[门禁 3: 单航段占座 <=2 次防 $250 ADM 罚单 + FEFO 优先核销 UET 退票池 HTTP 451]
```

### 3.3 降价重订 `Hold-Before-Cancel` 与航变跨机酒保房时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Traveler as 出差员工 / 旅客
    participant Agent as 差旅规划与盯盘 Agent
    participant Air as 航司 NDC / GDS (Amadeus / Sabre)
    participant Hotel as 目的地酒店 PMS (Oracle Opera)

    Note over Traveler,Air: 阶段 A：出票后自动降价重订 (Hold-Before-Cancel)
    Agent->>Air: 1. 巡检发现同航班/同酒店降价 $95 (扣除手续费与 EMD 损耗后净省 $65 >= $25)
    Agent->>Air: 2. Step 1: 先锁定新订单 New_PNR / New_HCN (状态 == CONFIRMED)
    Agent->>Air: 3. Step 2: 将原 $45 安全出口选座 EMD-A 原子迁移绑定至 New_PNR
    Agent->>Air: 4. Step 3: 确认新单稳固后取消旧单 Old_PNR，差额退回企业预算池

    Note over Traveler,Hotel: 阶段 B：突发台风航班延误 4 小时 (IRROPs Cross-Domain Saga)
    Air-->>Agent: 5. 推送航变事件: 航班延误 4.5h，预计次日凌晨 01:50 落地
    Agent->>Air: 6. 自动挂载 ATPCO Cat-33 INVOL 豁免码检索备选航班 ($0 差价/$0 手续费)
    Agent->>Hotel: 7. 自动向目的地酒店 Opera PMS 发送 Guaranteed Late-Arrival Hold (保房至 04:00)
    Hotel-->>Traveler: 8. 推送合并确认卡: 航班免费改签就绪 + 酒店午夜免 No-Show 保房已锁定
```

---

## 📊 四、四大 OTA 与企业差旅平台横向选型矩阵（Decision Matrix）

| 评估维度 | `Amadeus NDC / Nevio` | `Sabre Mosaic / GDS` | `Navan / TravelPerk` | `SAP Concur Travel` |
|---|---|---|---|---|
| **协议现代性与动态附加服务** | **行业标杆**（原生支持 `IATA NDC v21.3+` 与 `ONE Order`，精细控制选座/行李/Wi-Fi `EMD`） | **极强多源融合**（将传统 `EDIFACT`、航司 `NDC` 与廉航 API 封装为统一 JSON 微服务） | 原生聚合 `GDS + 多国 NDC 直连 + Booking/Expedia` 酒店库存 | 新一代 `Concur Travel (Evolution)` 加速补齐 `NDC` 直连与现代 UI |
| **降价自动重订（Price-Drop）** | 提供底层 `OrderReshop / OrderChange` 原语，需上层应用编排状态机 | **极强**（内置自动盯盘与复杂多航段历史票规重算引擎） | **开箱即用**（自动监控已订酒店与合规机票降价并在后台无感置换省钱） | 依赖所绑定的企业差旅管理公司（TMC）插件能力 |
| **`IRROPs` 航变跨机酒协同** | 航司级原生非自愿改签权限与实时席位重分配 | 强跨航司签转与机场候补列表处理能力 | **用户体验最佳**（App 内 30 秒自助免差价换航班并自动通知关联酒店/租车） | 结合 `TripIt Pro` 提供秒级登机口与延误提醒 |
| **`UET` 退票积分自动回收** | 支持标准电子客票换开接口 | 支持自动化退票残值计算与换开抵扣 | **行业最高回收率**（预订流自动识别并一键抵扣公司沉淀的 `UET` 额度） | 提供企业级未用客票追踪仪表盘与 TMC 协同核销 |
| **官方定价模式 (`official_list_price`)** | 按航段预订/出票交易量（Per-Segment / Order）阶梯计费（`official_list_price`） | 按 API 调用与出票航段分级收费 | 按单次行程预订费或企业月活订阅分级计费 | 按月度活跃预订用户或报销单捆绑企业年框计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年差旅机酒支出 **$1,800 万美元** 的跨国企业或中型 OTA 为基准，未治理前每季度因先退后订踏空重买高价票/丢选座费、航变误按自愿改签付费及凌晨到店酒店 `No-Show` 罚没、以及高频占座 `ADM` 罚单与 `UET` 退票积分过期作废造成的综合损失池为 **`$490,000 / 季度`**。启用 `ota-travel-rebooking-1575th-test-sandbox` 三大门禁后，季度净节省 **`$210,700`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">1 / 7 · HANDS-ON · OTA &amp; TRAVEL REBOOKING</div>
    <h4 style="margin:6px 0;font-size:15px;">先锁新单重订与航变跨机酒保房每季净省 $210.7k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $490,000/季度的重订踏空、酒店午夜 No-Show 罚金、航司 ADM 罚单与过期退票积分压缩至 $279,300。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">2 / 7 · SCENARIO: FARE DROP &amp; TYPHOON DELAY</div>
    <h4 style="margin:6px 0;font-size:15px;">0 次退票踏空，100% 豁免航变差价并锁住凌晨 2 点酒店客房</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Hold-Before-Cancel: HTTP 422 · 2) Cat-33 与酒店保房: HTTP 403 · 3) 防 ADM 与 UET 核销: HTTP 451 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,575 项单元测试重大里程碑验证 5 组酒旅状态机</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 先退后订或丢弃 EMD-A 选座、403 漏传 Cat-33 豁免或酒店未保房、451 反复占座 ADM 或 UET 过期与 409 协同。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">OtaTravelRebooking1575thTestPolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="ota_rebook_1575th_optim_409"
savings_usd=210700.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 航司 ADM/UET 合规 &gt; 403 航变保房 &gt; 422 降价重订</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当请求同时触发超过 2 次 PNR 恶意占座循环与小额降价重订时，控制面优先返回 HTTP 451 保护 IATA 出票资质。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">NDC OrderReshop + Opera PMS 晚到保房联动 P95 &lt; 640ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">UET 退票积分池 FEFO 匹配与 ADM 占座计数核验耗时 9ms，双阶段新票锁定与酒店备注同步耗时 630ms。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 现代企业选 Navan/TravelPerk，OTA 底座选 Amadeus NDC + Sabre</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁未拿到新票确认号前先退旧票；严禁航变延误不通知关联酒店晚到保房。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **`Hold-Before-Cancel` 原子重订与 `EMD-A` 附加服务重绑门禁（HTTP 422）**：降价重订是否强制先拿到新机票/新酒店 `CONFIRMED` 确认号并完成付费选座/行李 `EMD-A` 重关联，且校验扣减退改费后净节省 `>=$25` 才取消原单？
- [ ] **`IRROPs` 航变 `ATPCO Cat-33 INVOL` 豁免与酒店 `PMS` 晚到保房联动门禁（HTTP 403）**：航班延误 `>=3h` 或取消时，改签请求是否自动注入 `Cat-33 INVOL` 免差价豁免码，并在预计落地跨过 `22:00` 时自动向目的地酒店 `PMS` 写入晚到保房指令？
- [ ] **防航司 `$250 ADM` 罚单（`PNR Churning <= 2`）与 `FEFO UET` 退票池冲抵门禁（HTTP 451）**：是否已硬性限制同一旅客同一航段占座取消循环 `<=2 次`、屏蔽弃程藏段票（`Skiplagging`），并在每次新购票前优先核销即将过期的 `UET` 退票积分？
- [ ] **酒店真实前台确认号（`Oracle Opera PMS HCN`）到店前 `T-48h` 二次核验**：通过批发商/床位银行（Bedbank）预订的酒店订单，是否在入住前 48 小时强制回填并校验酒店前台真实 `HCN` 确认号以彻底杜绝到店无房？
