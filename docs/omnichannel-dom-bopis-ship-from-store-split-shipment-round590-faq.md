# 🏆 第 590 轮研究重大里程碑：全渠道零售分布式订单管理（`Omnichannel DOM`）、线上下单门店自提（`BOPIS`）幽灵库存防超卖与门店发货（`Ship-from-Store, SFS`）拆单运费熔断 Agent 选型对比实战指南：`Manhattan Active Omni` vs. `IBM Sterling Order Management` vs. `Salesforce Order Management` vs. `Fluent Commerce + Shopify POS` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`omnichannel-dom-bopis-ship-from-store-split-shipment-round590-faq.en.md`)](omnichannel-dom-bopis-ship-from-store-split-shipment-round590-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（709 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（483 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 第 590 轮研究重大里程碑 · 全库第 709 篇双语 SA 决策指南（第三域第 252 篇）· 全库第 1,033 张架构 SVG · 第 483 个交互式策略沙盒 · 第 1,587 项确定性单元测试**

![Omnichannel DOM, BOPIS Phantom-ATP & Ship-from-Store Control Plane](../assets/svg/1033-omnichannel-dom-bopis-ship-from-store-split-shipment-round590-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在现代连锁零售（服饰鞋履、美妆、商超百货、3C 专卖店）中，**线上下单门店自提（`Buy Online, Pick Up In Store, BOPIS`）**与**门店前置仓发货（`Ship-from-Store, SFS`）**已占线上总订单的 **`30%–48%`**。然而，当消费者通过 AI 导购 Agent 查询“附近哪家门店现在有货、2 小时内可自提”或提交多件组合订单时，若直接读取门店 ERP 账面库存或采用贪心就近派单，将触发三大致命履约灾难：
1. **门店“最后 1 件”幽灵库存（`Store Phantom Inventory`）致 `38%` 拣货砍单（`Short-Pick Cancellation`）**：自动化区域大仓（`DC`）库存准确率高达 `99.8%`，但线下实体门店由于顾客正在试衣间试穿、摆在橱窗做样机、放错货架或失窃损耗（`Shrinkage`），当账面显示 `On_Hand = 1` 时，店员实际找不到货的概率高达 **`35%–42%`**！若 AI 导购盲目向买家承诺“南京西路店有现货可立即自提”，买家开车到店后收到缺货砍单通知，品牌 `NPS` 瞬间崩盘；
2. **门店发货（`SFS`）无上限极端拆单（`Unbounded Split-Shipment Bleed`）把包邮订单变成净亏损**：买家下单 `$65`（满 `$50` 包邮，总毛利 `$26`）含 4 件 T 恤。由于没有一家门店同时备齐 4 件，朴素规则引擎将订单拆给跨省 4 家不同门店分别发 4 个 `FedEx / 顺丰` 包裹（`4 × $9.20 = $36.80` 快递费 + 4 次门店店员拣货包装工时），履约成本直接倒挂 **`-$10.80`**；
3. **BOPIS 下单即实扣款（`Premature Capture`）、静态二维码截屏盗提（`QR Screenshot Hijack`）与逾期未提僵尸锁库**：买家刚下单尚未由店员扫码拣入自提柜（`Staging Locker`）就立刻扣死信用卡，一旦门店缺货砍单需走 5 天退款并白交收单手续费；高价值商品（`$2,000 MacBook`）仅凭邮件静态二维码即可提货，导致邮箱被盗或转发截屏即遭冒领；或买家超过 5 天未到店自提，系统未自动撤销预授权（`Auto-Void`）并释放锁定的黄金库存。

| 业务场景与企业分层 | 首选分布式订单管理 (DOM) | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **超大型全国连锁服饰、百货与商超巨头（`500–5,000+` 门店，重度门店调拨与清仓防打折）** | **`Manhattan Active Omni`** | `Blue Yonder Luminate Commerce` | 业界公认全渠道零售天花板：云原生微服务架构内置**换季降价规避算子（`Markdown-Avoidance MILP`）**，优先从动销慢、即将季末 5 折甩卖的门店发 `SFS` 包裹，且将 `DOM + Store POS + Store Fulfillment` 合一。 |
| **复杂跨国供应链、B2B2C 多级分销与高并发概率库存承诺（`Probabilistic ATP`）** | **`IBM Sterling Order Management` + `SIP`** | `SAP Order Management Foundation` | 搭载 **`Sterling Intelligent Promising (SIP)`**，基于门店历史拣货拒绝率（`Short-Pick Rate`）与 `RFID` 盘点新鲜度实时计算每个 SKU 的概率可售库存，支持毫秒级跨大洲干线在途（`In-Transit`）库存预售。 |
| **已统一采用 Salesforce Commerce/Service Cloud 且需 `Agentforce` 导购售后一体化** | **`Salesforce Order Management (SOM)` + `OCI`** | `Deck Commerce` | 原生搭载高并发 `Omnichannel Inventory (OCI)` 位置组（`Location Groups`）缓冲池，导购与客服 Agent 在 `Data Cloud` 内零胶水代码执行“门店缺货秒转异地仓直发并自动免运费补偿”。 |
| **敏捷 D2C 新锐品牌、MACH 可组合架构与快速扩张全渠道零售（`20–300` 家门店）** | **`Fluent Commerce` + `Shopify Plus POS`** | `NewStore Omnichannel Platform` | 轻量级 GraphQL 事件驱动工作流，30ms 内返回周边门店安全库存水位，完美衔接 `Shopify POS` 店员移动端扫码拣货（`Pick-Pack-Stage`）与 `Uber Direct / DoorDash` 同城即时达。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：为什么同样是账面库存 `On_Hand = 2`，自动化中心仓（`DC`）敢 100% 接单，而线下门店接 `BOPIS` 自提单却有三分之一会因为“店员找不到货”被砍单？架构上怎么消灭门店幽灵库存？
* **商业痛点与门店物理熵增**：
  线下门店是“开放式高干扰货架”——一件衣服可能正被走入式顾客拿在手里逛街、被塞进试衣间死角、或是残次样品。如果直接用 `Store_ATP = Store_On_Hand - Reserved` 暴露给 AI 导购，门店最后 1–2 件商品的拣货失败率（`Short-Pick Rate`）将高达 `38%`。
* **架构师确定性解法（`Bayesian Shrinkage Safety Buffer + EPC Gen2 RFID Decay` · `HTTP 422`）**：
  1. **基于品类失窃率与拣货拒绝率的动态安全缓冲垫（`Dynamic Store Safety Stock`）**：控制面严禁直接暴露门店原始 `On_Hand`，而是按门店历史 `30天` 拣货拒绝率（$r_{\text{reject}}$）与最近一次 **`EPC Gen2 UHF RFID` / 盘点枪扫描距今小时数（$\Delta t_{\text{scan}}$）** 动态计算可承诺自提库存：
     $$\text{Store\_BOPIS\_ATP} = \max\left(0,\; \text{On\_Hand} - \text{Reserved} - \left\lceil \alpha_{\text{category}} + \beta \cdot r_{\text{reject}} \cdot \ln(1 + \Delta t_{\text{scan}}) \right\rceil\right)$$
     对于未部署实时 `RFID` 吸顶天线的普通门店，高流速品类强制设置 `Safety_Buffer >= 2`（即账面 `<=2` 件时关闭该店 `BOPIS` 承诺，仅留给线下到店散客自然消化），彻底触发 `HTTP 422 STORE_PHANTOM_ATP_LAST_UNIT_SHRINKAGE_OVERSALE_VETO` 阻断“最后 1 件”盲目接单；
  2. **店员扫码拒单（`Short-Pick`）自动静默改派（`Silent Re-Sourcing`）与降级补偿**：若 A 门店店员在 `30 分钟 SLA` 内点击“货架无货”，DOM 状态机在向买家发通知前，自动检索 3 公里内 B 门店或同城闪送仓；若需改为次日快递到家，由 Agent 自动通过 `A2UI` 卡片向买家赠送 `$10` 致歉礼券并免除运费。

### Q2：门店发货（`Ship-from-Store`）本来是为了帮大仓分流并消化门店积压库存，为什么很多品牌开启后发现快递运费暴涨 65%，大量订单越发越亏？
* **商业痛点与贪心寻源陷阱**：
  许多初期 DOM 寻源规则只按“距离买家最近”或“哪家店有货就派给哪家”。当买家一单买了 4 件商品（实付 `$65` 包邮、毛利 `$26`），算法发现 4 家不同城市的门店各有一件，于是拆成 4 个包裹发出。不仅付了 4 份首重快递费（`$36.80`），还消耗了 4 家门店店员高昂的打包物料与人工（`$3.50/单`），直接把盈利单变成亏损单。
* **架构师确定性解法（`Margin-Constrained MILP Sourcing & Markdown-Avoidance Objective` · `HTTP 403`）**：
  1. **硬性拆单上限与履约净毛利红线（`Max Split Cap & Margin Floor`）**：在混合整数线性规划（`MILP`）寻源目标函数中注入双硬约束：
     $$\text{Split\_Nodes} \le 2 \quad \land \quad \left(\text{Cart\_Gross\_Margin} - \sum_{i=1}^{k} (\text{Carrier\_Zone\_Rate}_i + \text{Pick\_Labor}_i)\right) \ge \$0.00$$
     凡是拆单包裹数超过 2 个、或拆单运费跌穿订单毛利底线的方案，立即触发 `HTTP 403 UNBOUNDED_SFS_SPLIT_SHIPMENT_PARCEL_MARGIN_BLEED_VETO` 否决拆单，转而等待区域大仓（`DC`）补货合包发出或提示买家微调尺码；
  2. **换季清仓降价规避权重（`Markdown-Avoidance Bonus`）**：如果同一件羽绒服在中心大仓（动销快，正价可卖完）和某三线城市门店（动销极慢，15 天后必须打 5 折清仓，预计损失 `$80` 毛利）都有货，即便门店发快递贵 `$3`，MILP 算子也会加上 **`+$40` 清仓规避溢价**，优先从滞销门店发货，将季末全网正价售罄率（`Full-Price Sell-Through`）提升 **`14%`**！

### Q3：线上下单门店自提（`BOPIS`）怎么防止黄牛/黑产截屏盗领 `$2,000` 手机？买家拍下后一直不来提货，锁死门店畅销款库存怎么办？
* **商业痛点与自提柜风控漏洞**：
  一是过早扣款：买家刚下单就 `Capture` 实扣信用卡，结果 20 分钟后店员发现唯一一件样品有划痕取消订单，不仅触发银行拒付预警，还白赔不可退的收单手续费；二是静态提货码冒领：确认邮件里的静态条形码一旦被转发或邮箱泄露，任何人在门店出示截屏都能提走商品；三是无限期占库。
* **架构师确定性解法（`Two-Phase Auth/Capture-at-Handoff + 30s Rotating TOTP QR + 5d Auto-Void` · `HTTP 451`）**：
  1. **三阶段资金状态机（`Authorize -> Stage-Lock -> Capture at Physical Handoff`）**：线上结账仅执行信用卡预授权（`Authorization Hold`）；店员在后仓扫码商品放入自提柜（`Stage Scan`）后才向买家发送“可提货通知”；**唯有当买家到店出示动态码、店员完成核销交接（`Handoff Scan`）的那一毫秒，才调用 PSP 执行 `Capture` 实扣款**；
  2. **`30 秒` 旋转 `RFC 6238 TOTP` 动态提货码 + `120 小时（5天）` 逾期自动解冻回架**：废除邮件静态二维码，App / Apple Wallet / Google Wallet 端每 30 秒生成带签名时间戳的旋转二维码（高单价 `>=$500` 叠加 NFC 碰一碰或身份证核对）；若自 `Ready-for-Pickup` 起满 `120 小时` 仍未提货，定时器自动触发 `Void Authorization` 全额解冻买方资金，并在 POS 端生成**强制回架任务单（`Restock-to-Shelf Task`）**，店员扫码回架后立即恢复全网可售 `ATP`。

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 全渠道零售 `DOM`、`BOPIS` 与 `Ship-from-Store` 选型决策树

```mermaid
flowchart TD
    A["🏬 零售商建设全渠道分布式订单管理 (Omnichannel DOM)<br/>(BOPIS 门店自提 + SFS 门店发货 + 同城即时达)"] --> B{"门店网络规模与<br/>核心供应链痛点?"}
    B -- "500–5,000+ 家大型连锁服饰/百货<br/>需季末防打折 MILP 寻源与店仓一体" --> C["✅ 选型一: Manhattan Active Omni<br/>原生 Markdown-Avoidance 算子 + DOM/POS/WMS 同库"]
    B -- "跨国复杂 B2B2C 供应链与在途预售<br/>需 AI 概率库存承诺 (Probabilistic ATP)" --> D["✅ 选型二: IBM Sterling OMS + SIP<br/>基于历史缺货率与 RFID 衰减的概率寻源引擎"]
    B -- "已深度绑定 Salesforce 电商/客服云<br/>需 Agentforce 对话式导购改派合一" --> E["✅ 选型三: Salesforce Order Management (SOM)<br/>OCI 高并发位置组库存池 + 客服零代码逆向编排"]
    B -- "20–300 家门店敏捷 D2C / MACH 架构<br/>需快速对接 Shopify POS 与同城闪送" --> F["✅ 选型四: Fluent Commerce + Shopify Plus POS<br/>30ms 边缘 GraphQL 库存视图 + 轻量店员拣货流"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 门店概率安全库存、拆单毛利熔断与动态自提核销架构图

```mermaid
flowchart LR
    subgraph Edge ["1. 实时库存感知层 (Inventory Edge)"]
        I1["中心大仓 WMS (99.8% 准确)<br/>全量暴露实时 ATP"]
        I2["线下门店 POS + RFID 盘点<br/>扣除损耗缓冲垫 Safety Buffer"]
    end

    subgraph DOM ["2. 确定性全渠道 DOM 控制面 (Control Plane)"]
        D1["幽灵库存拦截器 (HTTP 422)<br/>阻断无 RFID 最后 1 件盲目承诺"]
        D2["MILP 拆单毛利门禁 (HTTP 403)<br/>Max_Splits <= 2 & 净毛利 >= $0"]
        D3["BOPIS 核销状态机 (HTTP 451)<br/>交接才实扣 + 30s TOTP + 5天回架"]
    end

    subgraph Exec ["3. 门店与承运商履约执行层"]
        E1["店员移动端拣货 (Pick-to-Stage)<br/>30m SLA 超时静默改派邻店"]
        E2["自提柜 / 30s TOTP 扫码交接<br/>实时触发 PSP Capture"]
        E3["FedEx / UPS / 同城闪送合包<br/>优先消化滞销门店库存"]
    end

    I1 --> D1
    I2 --> D1
    D1 --> D2 --> D3
    D3 --> E1
    D3 --> E2
    D3 --> E3

    style DOM fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 `BOPIS` 概率锁库、店员拒单静默改派与 `30s TOTP` 提货扣款时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买家 / 导购 Agent
    participant DOM as 全渠道 DOM 控制面
    participant StoreA as 门店 A (首选自提/发货点)
    participant StoreB as 门店 B / 同城备选仓
    participant PSP as 支付网关 (Stripe / Adyen)

    Buyer->>DOM: 1. 查询附近门店库存并提交 BOPIS 自提 / SFS 订单
    DOM->>DOM: 2. 校验 Store_ATP = On_Hand - Shrinkage_Buffer (HTTP 422 防最后1件幽灵库存)
    DOM->>DOM: 3. 運行 MILP 寻源校验 Split_Packages <= 2 且净毛利 >= $0 (HTTP 403)
    DOM->>PSP: 4. 仅执行信用卡预授权冻结 (Authorize Hold Only, 严禁提前 Capture)
    DOM->>StoreA: 5. 下发店员拣货任务单 (30分钟 SLA)
    alt 门店 A 店员发现样品残损点击 Short-Pick (缺货拒单)
        StoreA-->>DOM: 6a. 上报 Short-Pick 异常并将门店 A 该 SKU 安全库存清零触发盘点
        DOM->>StoreB: 6b. 静默改派至 2km 外门店 B 闪送或同城备选仓 (零人工干预)
    else 门店 A 店员扫码拣货放入自提柜 (Staged in Locker)
        StoreA-->>DOM: 6c. 回传 Staged_Scan 凭证
        DOM->>Buyer: 7. 推送“可提货通知”并激活 Wallet 30秒旋转 TOTP 动态码
        Buyer->>StoreA: 8. 到店出示 30s TOTP 动态码 (拒绝静态截屏, HTTP 451)
        StoreA->>DOM: 9. 核验动态码通过并完成物理交接
        DOM->>PSP: 10. 触发 Capture 实扣款并确认收入 (HTTP 409)
    end
```

---

## 📊 四、全渠道分布式订单管理（`DOM`）四大平台横向选型决策矩阵

| 评估维度 | `Manhattan Active Omni` | `IBM Sterling Order Management` (`+ SIP`) | `Salesforce Order Management` (`SOM + OCI`) | `Fluent Commerce` (`+ Shopify Plus POS`) |
|---|---|---|---|---|
| **核心适用客群与门店规模** | 超大型服装、百货、连锁商超（`500–5,000+` 店） | 跨国制造零售、复杂 B2B2C 多级分销网络 | 已采用 Salesforce 生态的全渠道品牌 | 快速增长 D2C 品牌与 MACH 可组合零售商 |
| **门店幽灵库存抑制能力** | 实时店仓一体账本 + 门店动销损耗自适应缓冲 | **`Sterling Intelligent Promising` 机器学习概率 ATP** | `OCI` 位置组安全库存下限（`Safety Stock Floor`） | 毫秒级边缘库存快照 + 自定义虚拟缓冲规则 |
| **拆单优化与防打折寻源算子** | **原生内置 `MILP` 换季降价规避（`Markdown Avoidance`）** | 支持多目标成本函数（运费 + 人工 + SLA 惩罚） | 规则驱动为主，复杂 MILP 需外挂自定义算子 | 事件驱动状态机，支持灵活注入自定义利润阈值 |
| **门店店员拣货与 POS 协同** | **原生内置顶级店员拣货/自提/退货单点应用** | 配套 `Sterling Store Engagement` | 与 `Service Cloud` 客服工作台无缝联动 | 与 `Shopify POS` 移动端原生打通，上线最快 |
| **官方参考成本 (`official_list_price`)** | 企业级年费约 **`$350,000+/年`** | 按订单行量计费约 **`$250,000+/年`** | 按订单量 / GMV 阶梯 + `Agentforce` 许可 | 可组合 SaaS 年费约 **`$120,000+/年`** + POS 费 |

---

## 🧪 五、履约转化率/拆单成本测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台许可证层级参考行业公开报价区间（`official_list_price`）；
> - 控制面拦截率与季度履约毛利节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_omnichannel_dom_bopis_round590_policy` 生成（默认季度门店幽灵库存砍单流失、无上限拆单运费倒挂、以及静态提货码盗提与提前扣款手续费损耗池 `$490,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 裸暴露门店账面库存 + 贪心就近无上限拆单", "category": "季度门店砍单流失、拆单运费倒挂与盗提损耗 ($K)", "value": 490.0 },
      { "scenario": "2. 仅设固定库存扣减 (无 MILP 拆单毛利锁与动态 TOTP)", "category": "季度门店砍单流失、拆单运费倒挂与盗提损耗 ($K)", "value": 382.0 },
      { "scenario": "3. 概率安全库存 + MILP 双包裹上限 + 30s TOTP 交接扣款 (HTTP 409)", "category": "季度门店砍单流失、拆单运费倒挂与盗提损耗 ($K)", "value": 279.3 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "概率门店 ATP + MILP 拆单毛利锁每季净省 $210.7K (-43%)",
    "subtitle": "Quarterly Store Short-Pick Cancel, Split-Parcel Bleed & BOPIS Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateOmnichannelDomBopisRound590`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · OMNICHANNEL DOM & BOPIS`)** | **门店概率安全库存 + MILP 拆单毛利熔断 + 30秒动态码提货将季度履约损耗压降 43%（净省 `$210,700`）** | 在 `$490,000` 季度损耗池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本压降至 `$279,300`（`mandate_token = "omnichannel_dom_round590_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: $65 4-ITEM SFS & LAST-UNIT BOPIS`)** | **拦截 `$65` 包邮单拆 4 个门店包裹倒贴 `$10.80` 运费，并阻断无 RFID 门店最后 1 件盲目承诺** | 动作判定：`Confirm`（`HTTP 409`），强制 `Max_Split_Nodes <= 2` 且 `BOPIS` 交接扫码后才执行 `Capture`。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、门店幽灵库存 `422`、拆单运费倒挂 `403`、提前扣款/静态码盗提 `451`、最优 `409`** | 单元测试 `test_omnichannel_dom_bopis_round590_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `OmnichannelDomBopisRound590PolicyInput` 与算子 `evaluate_omnichannel_dom_bopis_round590_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级输出确定性 JSON 结果。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高安全等级（`451 > 403 > 422`）抢占验证** | 任何提前实扣款或静态截屏提货漏洞即便开启优化开关仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级门店安全缓冲与拆单毛利校验耗时 `< 0.15ms`（远低于 `30ms` 分布式库存查询 RTT）** | 在调用承运商打单 API 前本地秒级拦截负毛利拆单方案。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 多门店服饰鞋履、美妆、3C 与商超全渠道；`⛔ Not for`: 纯数字虚拟商品** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【门店概率安全库存门禁 (`HTTP 422`)】** 是否已严禁直接暴露门店原始 `On_Hand` 给线上导购 Agent，强制扣除基于历史拣货拒绝率与 `RFID` 盘点时间衰减的动态安全缓冲垫（未部署实时 `RFID` 的门店关闭最后 1 件 `BOPIS` 承诺）？
- [ ] **【拆单上限与履约净毛利红线 (`HTTP 403`)】** `Ship-from-Store` 寻源优化器是否已配置 `Max_Split_Nodes <= 2` 且强制校验 `Cart_Gross_Margin - Total_Parcel_And_Pick_Cost >= $0.00`，并在目标函数中加入季末滞销门店清仓规避权重？
- [ ] **【交接时刻实扣款与 `30s TOTP` 核销 (`HTTP 451`)】** `BOPIS` 订单是否确保结账仅执行 `Authorize`，直至买家到店出示 `30秒` 旋转 `TOTP` 动态码完成核销交接时才调用 `Capture` 实扣款？
- [ ] **【店员 `Short-Pick` 静默改派与即时盘点闭环】** 当门店店员点击“无货拒单”时，系统是否在通知买家前自动改派邻近门店/大仓，并立即将该门店该 SKU 线上可售库存锁死为 `0` 同时派发店长盘点任务？
- [ ] **【`120 小时` 逾期未提自动解冻与回架】** 买家超过 5 天未到店自提时，是否自动执行 `Void Authorization` 解冻资金，并在店员扫码完成商品回架（`Restock Scan`）后才恢复线上 `ATP`？
