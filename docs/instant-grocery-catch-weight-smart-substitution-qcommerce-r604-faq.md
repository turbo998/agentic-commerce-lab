# 🏆 第三域第 255 篇里程碑：全渠道即时零售与商超生鲜拣配（`Instant Grocery & Dark-Store Q-Commerce`）、变重商品（`Catch-Weight Meat/Produce`）`+15%` 预授权缓冲与净重实扣、缺货无过敏原智能替代（`Allergen-Safe Smart Substitution`）与骑手等待费熔断 Agent 选型对比实战指南：`Instacart Enterprise (Carrot Platform)` vs. `DoorDash Drive / Wolt` vs. `Uber Direct` vs. `Ocado Smart Platform (OSP)` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`instant-grocery-catch-weight-smart-substitution-qcommerce-r604-faq.en.md`)](instant-grocery-catch-weight-smart-substitution-qcommerce-r604-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（723 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（497 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 第三域第 255 篇里程碑 · 第 604 轮研究 · 全库第 723 篇双语 SA 决策指南 · 全库第 1,047 张架构 SVG · 第 497 个交互式策略沙盒 · 第 1,601 项确定性单元测试**

![Instant Grocery Catch-Weight & Smart Substitution Control Plane](../assets/svg/1047-instant-grocery-catch-weight-smart-substitution-qcommerce-r604-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在生鲜商超、会员仓储店（如山姆/Costco 模式）、前置仓即时零售（`Dark-Store Q-Commerce`，30 分钟送达）与餐饮食材 B2B 配送中，AI 家庭采购助手（`AI Meal-Planner & Grocery Agent`）面临与标品电商截然不同的三大物理与金融挑战：**商品重量不固定（`Catch-Weight / Variable-Weight`）**、**生鲜货架高缺货率（`8%–15% OOS`）**以及**冷链时效与即时骑手调度耦合**。若直接套用普通标品电商的固定金额扣款与简单推荐替换逻辑，将引爆三大致命履约与法律事故：
1. **变重商品（鲜肉/海鲜/瓜果）称重溢出导致信用卡 `Capture` 失败或未扣皮重（`Tare Weight`）违法重罚**：买家下单 `1.0 磅` 眼肉牛排（标价 `$20.00/磅`），线上仅按 `$20.00` 做了精确信用卡预授权；门店理货员切下一块牛排实际过秤为 `1.12 磅`（应扣 `$22.40`）——由于未预留 **`+15%` 变重缓冲垫（`Catch-Weight Auth Cushion`）**，收单行拒绝超额 `Capture $22.40`，商家白送 `0.12 磅` 牛肉！反过来，如果实际只切了 `0.85 磅`（`$17.00`）却按预估价 `$20.00` 全额实扣、或未扣除塑料托盘皮重（`Tare Weight`），则直接违反各国《计量与公平交易法》（`Weights & Measures Act`），面临每单数千美元的行政罚款；
2. **缺货智能替代（`Smart Substitution`）跨过过敏原/宗教饮食红线或强行涨价扣款**：买家买的 `$4.00` 无糖杏仁奶（`Dairy-Free / Nut`）缺货，推荐模型盲目按向量相似度替换成了 `$4.00` 全脂纯牛奶（含乳糖！）或含花生蛋白饮品，引发严重食品安全与过敏医疗事故；或将缺货的 `$5` 普通鸡蛋自动替换成 `$14` 有机土鸡蛋并直接从买家卡里多扣 `$9`，引发拒付退单；
3. **下单即刻呼叫同城骑手导致平均 `18 分钟` 驻店空等（触发 `$8.50/单` 骑手等待罚金）与先拣冰淇淋导致化冻索赔**：订单刚生成尚未开始拣货就立刻通过 API 呼叫 `Uber Direct / DoorDash` 骑手，骑手 5 分钟到店后店员还在拣第 3 排货架，产生高昂的骑手滞留等待费（`Courier Detention Fee`）；或店员拣货路径未遵循 **`常温（Ambient）→ 冷藏（Chilled 2~4°C）→ 冷冻（Frozen -18°C 最后拣）`** 的温控顺序，导致冰淇淋在拣货车上融化。

| 业务场景与企业分层 | 首选即时零售与生鲜履约底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **北美与大型连锁商超全栈生鲜数字化（`GS1 DataBar` 称重条码 + AI 替代 + 驻店拣货）** | **`Instacart Enterprise (Carrot Platform / Caper)`** | `Shipt / Mercatus` | 商超生鲜行业绝对龙头：原生解析门店电子秤打印的 `GS1 DataBar Expanded` 变重条码，自动计算预授权缓冲垫与实称净重差额，并内置覆盖 10 亿次历史替换反馈的过敏原安全替代模型。 |
| **自有 App / 小程序免平台 25% 佣金白牌即时配送（`White-Label 30-Min Delivery`）** | **`DoorDash Drive` / `Wolt Drive`** | ` Stuart /美团闪购企客配送` | 彻底甩掉第三方外卖平台高达 `20%–30%` 的抽佣：在品牌自有商城结账，按固定单价（约 **`$5.50–$8.50 / 单`**，`official_list_price`）调用白牌运力池，支持按拣货进度 `>=80%` 精准触发派单。 |
| **全球 6,000+ 城市即时达与“代买+配送（`Shop & Deliver`）”弹性运力** | **`Uber Direct` + `Cornershop API`** | `Instabox / Glovo On-Demand` | 支持两种模式无缝切换：门店店员自拣后仅叫骑手取送（`Pick-Up & Drop-Off`），或高峰期店员忙不过来时直接派发 `Shop & Deliver` 由受训骑手进店按指定温控路径代拣。 |
| **高密度自动化中心仓/前置仓（`Automated CFC / Dark Store` 机器人拣选）** | **`Ocado Smart Platform (OSP)` / `Takeoff Technologies`** | `AutoStore + Fabric` | 蜂巢网格机器人 5 分钟内完成 50 件跨温区生鲜订单拣选，库存准确率高达 **`99.6%`**，从源头将生鲜缺货替代率压降至 `< 0.5%`。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：鲜肉、活鱼、散装水果永远不可能切得刚好等于 `1.000 kg`。如果切多了信用卡扣不出多余的钱，切少了又多收了客户的钱违法，支付状态机和门店电子秤条码怎么协同？
* **商业痛点与固定金额预授权死结**：
  在 Visa / Mastercard 规则下，普通电商交易的 `Capture`（实扣）金额一旦超过 `Authorize`（预授权）金额哪怕 `$0.01`，收单网关就会报错拒绝；但如果每单都让客户补刷一次 `$1.80` 差价，客户体验极差且多付一笔 `$0.30` 固定通道费。
* **架构师确定性解法（`+15% Catch-Weight Auth Cushion + GS1 DataBar Net-of-Tare Capture` · `HTTP 422`）**：
  1. **结账分类预授权：固定标品 `1.0x` + 变重生鲜 `1.15x` 增量预授权缓冲垫（`Incremental Auth Cushion`）**：当 `UCP Cart` 含 `is_catch_weight = true` 的生鲜商品时，结账控制面将预授权冻结总额设为：
     $$\text{Auth\_Hold\_Cents} = \sum_{i \in \text{Fixed}} P_i + \left\lceil 1.15 \times \sum_{j \in \text{CatchWeight}} (\text{Est\_Weight}_j \times \text{Unit\_Rate}_j) \right\rceil$$
     并在宿主 `A2UI` 明确提示：“含称重鲜肉，已临时预留 `+15%` 称重浮动额度，最终按实际净重多退少补”；
  2. **解析 `GS1 DataBar (AI 01 + AI 3103)` 扣除包装皮重（`Tare Weight`）精确 `Capture`**：店员在认证计价秤上放上商品，电子秤自动减去包装盒皮重（`Net_Weight = Gross_Weight - Packaging_Tare`）并生成含精确克数/盎司的 `GS1 DataBar` 条码；店员扫码瞬间，系统按**不高于 `1.15x` 预授权上限的实际净重金额**执行单次 `Capture` 并立即释放多余冻结额度（未预留缓冲垫或未扣皮重按毛重多扣款直接触发 `HTTP 422 UNBUFFERED_CATCH_WEIGHT_OVER_CAPTURE_OR_TARE_OVERCHARGE_VETO`）！

### Q2：生鲜订单经常有 1–2 件商品临时缺货。如果直接砍单退款，客单价和毛利跌 12%；如果 AI 自动选替代品，怎么保证绝对不引发花生/乳制品/麸质过敏，也不因为换了贵价货被客户投诉乱扣钱？
* **商业痛点与盲目语义相似替代**：
  在普通 Embedding 向量空间里，“花生酱”和“杏仁酱”、“含糖可乐”和“零度无糖可乐”、“清真牛肉”和“普通猪肉”余弦相似度极高，但对过敏体质、糖尿病或特定宗教饮食买家而言，这种自动替换是绝对不可接受的红线！
* **架构师确定性解法（`Hard Allergen/Dietary Lattice Filter + Price-Cap Subsidy & 10m A2UI Window` · `HTTP 403`）**：
  1. **过敏原与饮食禁忌单向子集硬约束（`Allergen & Dietary Lattice Gate`）**：在候选替代商品进入排序前，强制执行硬过滤：
     $$\text{Allow\_Substitute}(\text{Orig}, \text{Sub}) \iff (\text{Allergens}(\text{Sub}) \subseteq \text{Allergens}(\text{Orig})) \;\land\; (\text{Dietary\_Flags}(\text{Orig}) \subseteq \text{Dietary\_Flags}(\text{Sub}))$$
     （即：替代品绝不能引入原商品没有的新过敏原——八大类过敏原 `Peanut, TreeNut, Milk, Egg, Wheat, Soy, Fish, Shellfish` 零新增；且原商品若带有 `Gluten-Free / Sugar-Free / Vegan / Halal / Kosher / Organic` 标签，替代品必须 100% 具备相同标签！）；
  2. **替代差价封顶与“换贵不加价（`Free Upgrade Cap <= +10%`）”**：若推荐的合规替代品单价低于原商品，按替代品低价实扣；若替代品单价高于原商品（严格限制在 `+10%` 以内），且买家未在拣货完结前 `10 分钟` `A2UI` 弹窗内手动点击确认涨价，**商户自动按原商品较低价格结算（由商户吸收 `<=10%` 升级差价以保住整单履约）**！任何跨过敏原替换或未经批准加价扣款直接触发 `HTTP 403 ALLERGEN_CROSS_SUBSTITUTION_OR_UNAPPROVED_UPCHARGE_VETO`。

### Q3：为什么很多超市接入同城即时配送后，每单被运力平台倒扣 `$5–$8` 的“骑手驻店等待超时费”，而且夏天冷冻雪糕送到客户手里全化了？
* **商业痛点与拣配-运力时钟失步**：
  一笔 35 件商品的超市大单，店员拣货需要 `22 分钟`，而同城骑手接单到店只需 `6 分钟`。如果在买家下单第 `0 分钟` 就调 API 派骑手，骑手必然在店门口干等 `16 分钟`（超过 5 分钟免责期后每分钟罚 `$0.50`）！
* **架构师确定性解法（`Three-Temp Pick-Path Sequencing + Pick_Progress >= 80% Dynamic Courier Dispatch` · `HTTP 451`）**：
  1. **三温区强制拣货路径锁（`Ambient -> Chilled -> Frozen Last`）**：拣货终端 PDA 状态机按温区锁死扫描顺序：必须 100% 扫完常温干货区（`Ambient`），才解锁冷藏区（`Chilled 2~4°C`），**最后 5 分钟才解锁冷冻柜区（`Frozen -18°C`）**，且拣完后必须扫码入暂存冷柜（确保冷链脱离时间 `< 15 分钟`）；
  2. **按剩余拣货时长等于骑手到店 `ETA`（`Pick_Progress >= 80%`）精准招车**：只有在店员已完成 `>= 80%` 行项目拣选（预计剩余打包时间 `4–6 分钟` == 周边骑手实时到店 `ETA`）时，控制面才调用 `DoorDash Drive / Uber Direct API` 下发正式派单指令（过早派单或违反三温区顺序直接触发 `HTTP 451 PREMATURE_COURIER_DISPATCH_WAIT_FEE_OR_COLD_CHAIN_MELT_BREACH`）！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 即时零售、生鲜拣配与白牌同城运力平台选型决策树

```mermaid
flowchart TD
    A["🥬 商超与零售企业建设即时生鲜零售 (Instant Grocery & Q-Commerce)<br/>与同城履约控制面"] --> B{"当前业务形态与<br/>核心履约痛点?"}
    B -- "传统大中型连锁超市全栈数字化<br/>需现成 GS1 称重条码解析 + 智能替代 + 驻店拣货员" --> C["✅ 选型一: Instacart Enterprise (Carrot Platform)<br/>原生变重缓冲结算 + 过敏原安全替代模型 + 弹性拣货劳务"]
    B -- "已有自有商城 App / 小程序 & 门店自拣团队<br/>痛点: 外卖平台抽佣 25% 太贵，需一口价白牌骑手" --> D["✅ 选型二: DoorDash Drive / Wolt Drive<br/>零平台佣金! 按单固定费 ($5.50-$8.50) + 80% 进度精准叫车"]
    B -- "跨国多城市扩张 & 高峰期门店人手不足<br/>需随时切换“仅配送”与“骑手进店代拣 (Shop & Deliver)”" --> E["✅ 选型三: Uber Direct + Cornershop API<br/>全球 6,000+ 城运力池 + 支持骑手进店扫码称重代买"]
    B -- "日均万单级高密度大都市核心区<br/>追求极致拣货效率与 <0.5% 缺货率" --> F["✅ 选型四: Ocado Smart Platform (OSP) 自动化网格仓<br/>机器人 5分钟拣 50件跨温区商品 + 99.6% 库存准确率"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `+15%` 变重预授权、无过敏原替代与 `80%` 进度动态派单端到端架构图

```mermaid
flowchart LR
    subgraph Checkout ["1. 变重缓冲结账层 (Catch-Weight Auth)"]
        A1["标品 1.0x + 变重鲜肉 1.15x 预授权<br/>预留 +15% 称重浮动额度 (HTTP 422)"]
        A2["记录买家过敏原与饮食禁忌画像<br/>(无乳糖 / 无坚果 / 清真 / 有机)"]
    end

    subgraph Pick ["2. 门店三温区拣货与安全替代控制面"]
        P1["三温区顺序锁 (HTTP 451)<br/>常温 -> 冷藏 -> 冷冻 (-18°C 最后拣)"]
        P2["零新增过敏原替代引擎 (HTTP 403)<br/>Sub_Allergens ⊆ Orig_Allergens"]
        P3["GS1 DataBar 计价秤扫码<br/>扣除包装皮重 (Tare) 锁死实付净重"]
    end

    subgraph Dispatch ["3. 80% 进度叫车与精确实扣结算"]
        D1["Pick_Progress >= 80% 触发派单<br/>骑手到店 ETA == 剩余打包时长"]
        D2["按实称净重 + 替代保低价 Capture<br/>秒级释放剩余预授权冻结额"]
    end

    A1 & A2 --> P1 --> P2 --> P3
    P3 --> D1 --> D2

    style Pick fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 鲜肉称重净额扣款、无乳糖安全替代与 `80%` 拣货进度动态招车时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买家 (宿主 A2UI)
    participant OMS as 生鲜即时零售控制面
    participant Picker as 门店拣货员 PDA & 电子秤
    participant Rider as 白牌运力网 (DoorDash Drive / Uber Direct)
    participant PSP as 支付网关 (Stripe / Adyen)

    Buyer->>OMS: 1. 下单：1.0 lb 眼肉牛排 ($20/lb) + $4 无乳糖杏仁奶 + 冷冻冰淇淋
    OMS->>PSP: 2. 对变重牛排附加 +15% 缓冲执行预授权冻结 (Hold = $23.00 + 标品, HTTP 422)
    OMS->>Picker: 3. 下发三温区拣货单 (强制先拣常温、次拣冷藏、最后解锁冷冻柜, HTTP 451)
    Picker-->>OMS: 4. 上报无乳糖杏仁奶缺货 (OOS)
    OMS->>OMS: 5. 过滤含乳糖牛奶与花生奶，匹配 $4.30 同规格无乳糖燕麦奶并免除 $0.30 差价 (HTTP 403)
    Picker->>OMS: 6. 牛排去皮过秤扫描 GS1 条码：实称净重 1.08 lb ($21.60 <= $23.00 预授权上限)
    OMS->>Rider: 7. 检测到拣货进度达 82% (开始拣最后一件冷冻冰淇淋)：精准呼叫 5分钟外骑手
    Rider-->>Picker: 8. 骑手到店恰好完成保温袋封箱交接 (0分钟驻店等待罚金!)
    OMS->>PSP: 9. 按实称净重 $21.60 + 原价 $4.00 替代品执行精确 Capture 并释放 $1.40 余额 (HTTP 409)
```

---

## 📊 四、即时零售与商超生鲜履约四大平台横向选型决策矩阵

| 评估维度 | `Instacart Enterprise (Carrot)` | `DoorDash Drive` / `Wolt Drive` | `Uber Direct` (`+ Cornershop`) | `Ocado Smart Platform (OSP)` |
|---|---|---|---|---|
| **核心适用零售模式** | 北美大中型连锁超市全栈线上化 | 自有商城 App 零抽佣白牌 30分钟闪送 | 全球多国即时配送与骑手代买代送 | 高密度自动化网格中心仓/前置仓 |
| **`GS1` 变重条码与皮重扣减** | **行业标杆：原生解析门店肉档/熟食变重条码** | 依赖商家自有 OMS 完成称重后传包裹 | `Cornershop` 原生支持代买员扫码录入实重 | 自动化分拣线内嵌高精度动态称重台 |
| **缺货无过敏原智能替代** | **基于 10亿+ 订单训练的饮食图谱替代引擎** | 由商家自有导购 Agent 控制替代逻辑 | 支持应用内实时图文确认替代品 | 自动化仓 `99.6%` 准确率几乎无需替代 |
| **拣货进度联动动态叫车** | 拣货与配送同属一套调度内核，零等待协同 | **提供 `Quote -> Dispatch` API 供 `80%` 进度调用** | 实时返回周边运力密度与分钟级到店 `ETA` | 机器人出库口与配送班次秒级对齐 |
| **官方参考成本 (`official_list_price`)** | SaaS 技术费 + 可选拣货/配送履约费 | 按单固定费约 **`$5.50–$8.50 / 单`（0% 佣金！）** | 按公里阶梯固定配送费（0% 商品抽佣） | 大型自动化硬件与软件综合授权 |

---

## 🧪 五、防称重跑单/防化冻等待测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 白牌即时配送单价参考平台公开挂牌区间（`official_list_price`）；
> - 控制面拦截率与季度生鲜履约净节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_instant_grocery_catch_weight_round604_policy` 生成（默认季度变重鲜肉无缓冲垫超重部分无法扣款与未去皮重计量罚款、缺货盲目替换引发过敏医疗索赔与退单、以及提前派单导致的骑手驻店等待罚金与冷冻品化冻损耗池 `$460,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 固定金额预授权 + 无过敏原过滤替换 + 下单即叫骑手", "category": "季度变重跑单罚款、替代退单与骑手等待/化冻损耗 ($K)", "value": 460.0 },
      { "scenario": "2. 仅缺货直接退款砍项 (无 +15% 变重缓冲与 80% 进度叫车)", "category": "季度变重跑单罚款、替代退单与骑手等待/化冻损耗 ($K)", "value": 358.0 },
      { "scenario": "3. +15% 变重去皮实扣 + 零过敏原保低替代 + 80% 进度叫车 (HTTP 409)", "category": "季度变重跑单罚款、替代退单与骑手等待/化冻损耗 ($K)", "value": 262.2 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "+15% 变重去皮实扣 + 无过敏原替代 + 80% 进度派单每季净省 $197.8K (-43%)",
    "subtitle": "Quarterly Catch-Weight Loss, Substitution Churn & Courier Wait/Cold-Chain Bleed ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateInstantGroceryCatchWeightRound604`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · INSTANT GROCERY & CATCH-WEIGHT`)** | **+15% 变重预授权去皮实扣 + 零过敏原保低替代 + 80% 进度叫车将季度生鲜损耗压降 43%（净省 `$197,800`）** | 在 `$460,000` 季度损耗池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$262,200`（`mandate_token = "instant_grocery_r604_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: 1.08 LB STEAK & LACTOSE-FREE SUB`)** | **精准捕获 `1.08 lb` 牛排去皮净重 `$21.60`，并拦截把无乳糖杏仁奶替换成含乳糖牛奶的过敏事故** | 动作判定：`Confirm`（`HTTP 409`），同时在拣货进度达 `80%` 且进入冷冻区时才召唤骑手，实现 `0分钟` 驻店罚金。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、变重无缓冲/未去皮 `422`、跨过敏原/乱加价替代 `403`、过早叫车/化冻 `451`、最优 `409`** | 单元测试 `test_instant_grocery_catch_weight_round604_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `InstantGroceryCatchWeightRound604PolicyInput` 与算子 `evaluate_instant_grocery_catch_weight_round604_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高安全等级（`451 > 403 > 422`）抢占测试** | 任何违反“冷冻最后拣”温控顺序或过早派单空等的行为即便称重准确仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级 `GS1 DataBar` 净重解析与八大过敏原集合包含关系校验耗时 `< 0.14ms`** | 在店员 PDA 扫码瞬间毫秒级给出替代放行或拦截提示。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 生鲜商超、前置仓闪购、会员仓储店与餐饮食材配送；`⛔ Not for`: 纯固定规格非食品标品** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【变重商品 `+15%` 预授权缓冲与去皮净重实扣 (`HTTP 422`)】** 含鲜肉/蔬果/海鲜的购物车结账时是否自动对变重部分附加 `+15%` 增量预授权额度，并在拣货扫描 `GS1 DataBar` 时强制扣除包装盒皮重（`Tare Weight`）按真实净重执行 `Capture`？
- [ ] **【八大过敏原与宗教饮食零越界替代锁 (`HTTP 403`)】** 缺货智能替代算法是否强制校验 `Allergens(Sub) ⊆ Allergens(Orig)` 且完整保留 `无乳糖 / 无麸质 / 无糖 / 清真 / 有机` 属性，同时对未获买家确认的高价替代品自动按原商品低价封顶结算？
- [ ] **【三温区拣货路径锁与 `Pick_Progress >= 80%` 动态派单 (`HTTP 451`)】** 店员 PDA 是否强制执行 `常温 -> 冷藏 -> 冷冻最后拣` 的解锁顺序，且仅当拣货进度达到 `80%`（剩余打包时间等于骑手到店 `ETA`）时才向 `Uber Direct / DoorDash Drive` 发起派单？
- [ ] **【临期效期底线（`Minimum Remaining Shelf-Life >= 5 Days`）核验】** 生鲜乳制品与短保烘焙拣货扫描批次条码时，系统是否强制阻断剩余保质期不足 `5 天`（或低于买家指定天数）的临期商品进入常规正价订单？
- [ ] **【骑手保温箱双温区隔离与电子封签核验】** 含冷冻冰淇淋与热食熟食的同单配送，是否强制校验物理分袋打标并核验骑手冷链保温袋铅封二维码？
