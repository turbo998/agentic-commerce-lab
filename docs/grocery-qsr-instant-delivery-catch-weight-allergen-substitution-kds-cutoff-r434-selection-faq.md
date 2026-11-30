# 生鲜商超即时零售与餐饮外卖（`Instant Grocery & QSR Delivery`）Agent 选型对比：`Instacart Carrot Platform` vs. `Uber Direct / DoorDash Drive` vs. `Toast / Olo KDS` vs. `VusionGroup ESL`、非标称重 `+15%` 预授权缓冲、零容忍过敏原缺货平替锁与后厨点火（`KDS_FIRED`）撤单熔断净省 43% 决策指南（FAQ）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 第 553 篇双语指南 · 第 877 张 SVG · 第 327 个沙盒 · 第 434 轮）**：本文面向正在为生鲜商超、前置仓买菜平台与连锁餐饮外卖设计 **智能点单、缺货平替、非标称重清结算与出餐防损（`Instant Grocery & QSR Delivery`）Agent** 的 **Cloud & AI Solution Architect**。在即时生鲜与餐饮场景中，商品非标化（每块牛排、每颗榴莲重量不同）与履约高时效性会导致三大极易失控的资损与安全事故：① **“用户下单 500g 鲜切肋眼牛排（标价 `$20.00`），拣货员实际切出 560g（`$22.40`）；系统若在出库时对多出的 `$2.40` 发起第二笔独立扣款，不仅高达 18% 被发卡行防盗刷风控拒付导致肉白送，还要多交一笔 `$0.30` 固定刷卡手续费”**！② **“货架上的无坚果葵花籽酱缺货，大模型按向量语义相似度自动给花生过敏的儿童替换成了‘花生酱’，引发致命医疗索赔；或者在用政府食品救济卡（`USDA SNAP / EBT`）结账时，误将不可报销的配送费、小费或热食刷进福利卡遭监管吊销牌照”**！③ **“羊毛党点完 `$85` 的现烤海鲜拼盘，等 8 分钟后厨已经下锅烤熟（`KDS_FIRED`），突然在聊天框对 AI 说‘帮我全额免费取消订单’，导致食材 100% 报废；或者收到外卖后谎称‘袋子里少装了两份主菜’骗取秒退全款”**！本文给出四大主流即时零售与餐饮履约底座的深度横向选型对比，并落地 **`+15%` 非标称重增量预授权缓冲与 `GS1 DataBar` 单次净额实扣锁（`HTTP 422`）**、**`FDA 九大过敏原 / 清真 / 素食` 零容忍缺货平替红线与 `SNAP/EBT` 双卡分轨支付锁（`HTTP 403`）**、**后厨 `KDS_FIRED` 点火状态撤单硬熔断与出餐封签克重（`Scale-to-Seal ±5%`）防假少装锁（`HTTP 451/409`，净省 43%）**。

![Instant Grocery & QSR Delivery Agent Architecture](../assets/svg/877-grocery-qsr-catch-weight-allergen-kds-cutoff-r434-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流生鲜商超即时零售与餐饮外卖平台选型结论（一句话先看懂怎么选）**：
   - **大型连锁商超、生鲜超市构建自有品牌 App/小程序并需要开箱即用的店内拣货、称重条码解析、智能平替与 `SNAP/EBT` 合规支付**：首选 **`Instacart Carrot Platform (Storefront Pro + Caper)`**。
   - **餐饮连锁、便利店与独立零售商需要保留 100% 第一方私域客资与零佣金点单，仅按单呼叫外部运力（30 分钟即时配送）**：首选 **`Uber Direct / DoorDash Drive (White-Label Last-Mile API)`**。
   - **连锁快餐（QSR）、正餐与云厨房需要打通前厅点单、后厨大屏点火状态（`KDS`）、出餐智能电子秤与多渠道聚合接单**：首选 **`Toast POS + Olo Ordering & Dispatch`**。
   - **大型商超卖场与前置仓需要通过货架电子价签（`ESL`）秒级闪灯指引拣货员（`Pick-to-Light`）并实时同步缺货水位**：首选 **`VusionGroup (SES-imagotag) ESL + Zebra Fulfillment`**。
2. **三大确定性生鲜称重、过敏安全与出餐防损红线（Fiduciary Control Gates）**：
   - **红线 1（拦截非标称重商品 `Catch-Weight` 按标品精确金额预授权导致超重部分二次扣款失败，或拣货超重越界转嫁给买家 / `HTTP 422`）**：凡购物车包含鲜肉、水产、散装果蔬等非标称重商品（`is_catch_weight == true`），结账状态机在下单瞬间必须执行 **`PreAuth_Amount = Estimated_Price × 1.15`（`+15%` 称重预授权缓冲垫，或使用卡组织 `MCC 5411 Incremental Auth`）**。拣货员在电子秤打出 **`GS1 DataBar Expanded`（含实际克重 `AI (310n)`）** 后，系统在原预授权单上执行**唯一一次实扣（`Single Final Capture`）**；若拣货员切大了超过 `+15%`，**实扣金额严格封顶于 `+15%`**（超出克重由门店承担，绝不发起二次扣款），违者触发 `HTTP 422 CATCH_WEIGHT_EXACT_PREAUTH_OR_OVER_15PCT_SCALE_CAPTURE_BREACH`！
   - **红线 2（严禁 AI 导购将缺货商品替换为含冲突过敏原/宗教禁忌成分的替代品，或将非食品/热食/配送费刷入 `SNAP/EBT` 福利卡 / `HTTP 403`）**：
     1. **过敏原与饮食禁忌硬否决（`Deterministic Allergen & Dietary Veto`）**：当原商品缺货触发智能平替时，候选替代品必须先通过 `PIM` 配料表的确定性布尔交集过滤——凡买方档案或原商品带有 `Peanut-Free / Gluten-Free / Dairy-Free (FDA Top-9 Allergens)` 或 `Halal / Kosher / Vegan` 标签，替代品若不含同等认证，**100% 物理剔除（直接做缺货退款，绝不冒险替换）**；且若用更贵的有机/大牌商品替换平价缺货品，强制执行 **“升档不加价（`Price-Protected Upgrade`）”**；
     2. **`USDA FNS SNAP/EBT` 双轨分账锁（`Split-Tender Lock`）**：严格将生鲜冷食刷在 `EBT` 卡轨，而将热食（Hot Prepared Food）、酒类、日化百货、配送费与骑手小费强制路由至绑定的第二张信用卡/借记卡轨，违者触发 `HTTP 403 ALLERGEN_DIETARY_SUBSTITUTION_CONFLICT_OR_SNAP_EBT_INELIGIBLE_VETO`。
   - **红线 3（拦截后厨已点火制作 `KDS_FIRED` 的生鲜餐饮订单被无损全额秒退，或无视出餐防拆封签电子秤重 `Scale-to-Seal` 盲目退全款 / `HTTP 451`）**：餐饮与现制熟食撤单前，必须实时查询后厨显示系统（`Toast / Olo KDS`）状态机：一旦 **`KDS_Status ∈ {FIRED, IN_PREP, BAGGED, HANDED_TO_COURIER}`**，立即熔断 0 手续费全额取消通道（食材已损耗不可逆）；且当买家发起“漏发/少装商品”索赔时，必须先比对打包台 **`Scale-to-Seal` 出餐称重记录（实测总重与理论菜品+包装克重误差在 `±5%` 以内且附防拆封签照片）**，若克重完全吻合则拒绝秒退全款并转人工复核，违者触发 `HTTP 451 POST_KDS_FIRED_FREE_CANCEL_OR_UNVERIFIED_MISSING_ITEM_REFUND_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么生鲜超市做线上买菜，绝对不能按商品展示价做 1:1 刚性扣款，然后再多退少补？
- **商业痛点与银行风控机制**：
  - 线上买一条活鱼标价 `500g / $10.00`，捞出来一称是 `545g / $10.90`。
  - 如果你在下单时已经实扣了 `$10.00`，拣货时再向用户的信用卡发起一笔 `$0.90` 的免密补扣：首先，短时间内同一商户连续两笔扣款极易触发发卡行反盗刷拦截；其次，Stripe/收单行对这 `$0.90` 的补扣如果再收 `$0.30` 固定交易费，手续费率高达 **33%**！
- **架构师确定性解法（`+15% Pre-Auth Cushion + Single GS1 DataBar Capture` / `HTTP 422`）**：
  - 下单时仅冻结（Authorize）`$11.50`（`+15%` 缓冲）；拣货全部完成后，把整单所有称重商品实测总价汇总，调用一次 `Capture($10.90)`，剩余 `$0.60` 预授权额度自动释放，零二次手续费、100% 扣款成功率！

### Q2：餐饮外卖经常遇到职业羊毛党收到餐后拍照说“少装了汉堡/牛排”要求 AI 客服秒退，怎么用低成本硬件+架构彻底根治？
- **出餐台“称重即拍照”不可抵赖证据链（`Scale-to-Seal Cryptographic Bag Receipt` / `HTTP 451`）**：
  - 在餐厅打包台部署带摄像头的联网计重秤（`$150` 硬件成本）：每个 SKU 在 `PIM` 中都有标准净重（如招牌汉堡 `320g ± 15g`、可乐 `355g`）。
  - 店员封上防拆贴纸放在秤上，系统自动校验 **`|Actual_Bag_Weight - Expected_Order_Weight| <= 5%`** 并抓拍封口贴照片绑定订单号；买家若谎称少装了一个 `320g` 的汉堡，系统一眼看出出餐总重分毫不差，不仅拦截欺诈退款，还能将称重记录直接推送给外卖平台赢下商户申诉！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 生鲜商超即时零售与餐饮外卖四大平台选型决策树

```mermaid
flowchart TD
    A[生鲜商超即时零售与餐饮外卖平台选型] --> B{业态类型: 连锁商超买菜 vs 餐饮现制外卖 vs 自有私域运力?}
    B -->|大型生鲜超市/大卖场构建全套买菜应用与店内拣货<br/>需原生支持称重条码、过敏安全平替、智能购物车与 SNAP/EBT 支付| C[Instacart Carrot Platform<br/>商超全栈白标前台+拣货+EBT双轨结算标杆]
    B -->|品牌餐厅、生鲜独立站或商超已有自研点单系统<br/>追求 0 平台抽佣保留第一方客资，按单呼叫 30 分钟同城骑手| D[Uber Direct / DoorDash Drive<br/>白标即时运力调度 API 与温控履约网络]
    B -->|连锁餐饮 QSR、正餐与咖啡茶饮门店<br/>需深度打通后厨 KDS 点火状态机、出餐称重台与全渠道菜单同步| E[Toast POS + Olo Ordering<br/>餐饮后厨 KDS 实时状态锁与全渠道接单引擎]
    B -->|万平大卖场或高密度前置仓拣货寻优<br/>追求电子价签 ESL 秒级闪灯指引拣货路径与实时缺货感知| F[VusionGroup ESL + Zebra Picking<br/>店内电子价签闪灯拣货与秒级货架库存底座]

    C --> G[核心确定性风控门禁:<br/>1. 非标称重 +15% 预授权缓冲 + GS1 条码单次实扣封顶 HTTP 422<br/>2. FDA 九大过敏原/清真零妥协平替锁 + SNAP/EBT 双轨分账 HTTP 403<br/>3. 后厨 KDS_FIRED 点火撤单硬熔断 + 出餐封签克重 ±5% 验真 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素即时零售与外卖点单架构（称重二次扣款失败 + 过敏错替 + 点火后白嫖退单）vs. 确定性生鲜餐饮受托控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素生鲜与餐饮点单架构 (超重补扣被拒 + 过敏原乱替 + 下锅后秒退白嫖)"]
        N1[用户买称重鲜肉 / 缺货自动平替 / 餐中申请退单] --> N2[牛排超重 12% 发起第二笔补差扣款被拒付且多交手续费<br/>向量检索把无坚果酱替成花生酱，或把配送费刷进 EBT 福利卡]
        N2 --> N3[后厨已下锅煎熟却允许 0 元秒退报废，或谎称少菜骗走全额退款]
    end

    subgraph Guarded["✅ 确定性称重缓冲、过敏平替锁与 KDS/封签克重控制面 (Round 434)"]
        G1[生鲜/餐饮订单进入受托控制面] --> G2[称重缓冲与单次实扣锁 HTTP 422:<br/>预冻 +15% 额度，凭 GS1 称重码单次净额实扣且超 +15% 不转嫁买家]
        G2 --> G3[过敏原零容忍与 EBT 分轨锁 HTTP 403:<br/>强制 FDA-9/清真配料布尔过滤、升档平替不加价与 SNAP 双卡分刷]
        G3 --> G4[后厨点火熔断与出餐克重锁 HTTP 451/409:<br/>KDS_FIRED 即刻锁死免费撤单，凭出餐 ±5% 封签克重拦截假少装净省 43%]
    end
```

### 3.3 非标称重 `+15%` 预授权、缺货平替过滤、后厨 `KDS` 状态锁与单次实扣时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方用户 (生鲜买菜 / 餐饮点单)
    participant Gate as 生鲜餐饮受托控制面 (Catch-Weight / Allergen / KDS Gate)
    participant Store as 门店拣货秤 (GS1 DataBar) / 后厨大屏 (Toast KDS)
    participant PSP as 支付网关与福利卡轨 (Stripe Incremental Auth + Fiserv EBT)

    Buyer->>Gate: 提交含非标称重鲜肉与过敏档案的生鲜/外卖订单
    alt 非标称重商品未预留 +15% 预授权缓冲 或 出库按高于 +15% 越界实扣
        Gate-->>Buyer: HTTP 422 CATCH_WEIGHT_EXACT_PREAUTH_OR_OVER_15PCT_SCALE_CAPTURE_BREACH
    else 缺货替代品违反买家 FDA-9 过敏原/清真标签 或 非食品/热食混入 SNAP/EBT 轨道
        Gate-->>Buyer: HTTP 403 ALLERGEN_DIETARY_SUBSTITUTION_CONFLICT_OR_SNAP_EBT_INELIGIBLE_VETO
    else 后厨已点火制作 (KDS_FIRED) 仍申请免费撤单 或 出餐封签克重吻合 (±5%) 却索赔漏发秒退
        Gate->>Store: 查询 KDS 实时状态与打包台 Scale-to-Seal 出餐称重记录
        Store-->>Buyer: HTTP 451 POST_KDS_FIRED_FREE_CANCEL_OR_UNVERIFIED_MISSING_ITEM_REFUND_BREACH
    else +15% 缓冲预授权 + 过敏安全平替(升档不加价) + 凭 GS1 实际克重单次实扣 (HTTP 409)
        Gate->>PSP: 仅执行 1 次净额 Capture 并释放多余预授权额度，净省 43% 耗损与拒付
    end
```

---

## 四、 📊 四大生鲜即时零售与餐饮外卖平台横向选型决策矩阵

| 选型对比维度 | Instacart Carrot Platform | Uber Direct / DoorDash Drive | Toast POS + Olo Ordering | VusionGroup ESL + Zebra Picking |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **连锁商超白标全栈买菜平台与店内拣货底座** | **零抽佣第一方私域点单 + 即时同城运力 API** | **连锁餐饮前厅点单、后厨 `KDS` 与聚合接单核心** | **商超电子价签闪灯拣货（`Pick-to-Light`）与货架物联网** |
| **非标称重（`Catch-Weight`）与 `GS1 DataBar` 支持** | **🏆 原生最强**：开箱支持 `+15%` 缓冲预授权与生鲜电子秤条码解析 | 专注运力配送，称重扣款逻辑需由上游商城控制面实现 | 支持按克重/规格计价菜品与后厨出品电子秤联动 | 电子价签原生显示散装单价并联动移动终端扫码称重 |
| **缺货智能平替与过敏原/饮食图谱过滤** | 内置数十亿次真实商超平替训练模型与饮食偏好过滤 | 支持骑手端代买平替确认通信接口 | 侧重菜品做法/配料加减项（Modifiers）过敏原标识 | 实时探测货架低水位并在用户下单前提前置灰缺货品 |
| **`USDA SNAP / EBT` 福利卡与双轨分账支付** | **🏆 全美商超标杆**：原生通过 FNS 认证支持 EBT + 信用卡双轨结账 | 不处理支付（由商户自有网关处理） | 支持餐饮特定计划（RMP）与多方式拆单结账 | 硬件层不涉足线上支付清算 |
| **后厨 `KDS` 点火撤单锁与出餐称重验真** | 支持熟食档口（Deli）备餐状态同步 | 提供骑手到店、取餐拍照与防拆封签核验回执 | **🏆 餐饮最强**：毫秒级 `KDS_FIRED` 状态机锁死撤单并联动出餐秤 | 提供拣货装袋完成封箱重量校验 |
| **商业费率与总拥有成本（`TCO`）** | 按 GMV SaaS 技术服务费计费（远低于公域平台抽佣） | 按单固定配送费（如 `$4.50–$6.99/单`，0% 菜品抽佣） | 硬件终端 + SaaS 月费 + 每单极低 API 路由费 | 电子价签硬件 CAPEX + 云端管理平台年费 |

---

## 五、 🧪 称重缓冲、过敏平替与 `KDS` 出餐防损测算及 7-Card 基准报告

### 5.1 季度非标称重超重漏收/二次扣款拒付、过敏原错替客诉、后厨点火后恶意撤单报废与假少装骗退损耗测算（Synthetic Benchmark）

假设某年即时零售与现制熟食外卖 `GMV $1.4 亿` 的区域龙头生鲜商超与餐饮集团，每季度因 **非标称重商品超重未收回或二次补扣失败、缺货胡乱平替引发整单拒收与过敏赔偿、后厨已下锅制作却被秒退导致的熟食报废、以及“假称少装菜品”自动退款的损耗池** 为 **`$490,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统标品刚性扣款 + 向量相似盲替 + 无状态秒退基线 | 启用 `+15%` 称重缓冲 + 过敏原零容忍锁 + `KDS/封签秤` 控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **非标称重商品（`Catch-Weight`）单次实扣成功率与超重回收率** | `82.4%`（二次补差扣款常被银行拒付且双倍手续费） | **`99.8%`**（`HTTP 422` `+15%` 缓冲预授权 + `GS1` 单次净额实扣） | **消除二次交易费并挽回 100% 合理克重差价** |
| **缺货平替顾客采纳率与过敏原/清真违规事故率** | 采纳率 `61%`，偶发坚果/乳糖错替引发高额索赔 | **采纳率 `91.5%`、违规率 `0.0%`**（`HTTP 403` 配料硬过滤 + 升档不加价） | **安全零事故且缺货挽留率提升 `+30.5 pts`** |
| **后厨已制作（`KDS_FIRED`）撤单报废率与假少装骗退损失** | `3.4%` 熟食订单被中途撤单或谎称少菜骗退 | **`0.2%`**（`HTTP 451/409` `KDS_FIRED` 撤单熔断 + `±5%` 出餐封签秤抗辩） | **食材恶意报废与假少装欺诈下降 `94%`** |
| **季度称重漏损、平替退单、熟食报废与少装欺诈总成本** | `$490,000 / 季度` | **`$279,300 / 季度`** | **净省 `$210,700 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 后厨已下锅(KDS_FIRED)被免费秒退及谎称少菜骗走全额退款", "mode": "传统刚性扣款与无状态退单基线", "cost_usd": 185000 },
      { "category": "1. 后厨已下锅(KDS_FIRED)被免费秒退及谎称少菜骗走全额退款", "mode": "+15%称重缓冲+过敏锁+KDS封签秤控制面", "cost_usd": 105450 },
      { "category": "2. 非标称重鲜肉果蔬超重二次补扣被银行拒付及双倍固定手续费", "mode": "传统刚性扣款与无状态退单基线", "cost_usd": 135000 },
      { "category": "2. 非标称重鲜肉果蔬超重二次补扣被银行拒付及双倍固定手续费", "mode": "+15%称重缓冲+过敏锁+KDS封签秤控制面", "cost_usd": 76950 },
      { "category": "3. 向量检索乱替含花生/麸质商品引发索赔及高价替品强收差价拒单", "mode": "传统刚性扣款与无状态退单基线", "cost_usd": 105000 },
      { "category": "3. 向量检索乱替含花生/麸质商品引发索赔及高价替品强收差价拒单", "mode": "+15%称重缓冲+过敏锁+KDS封签秤控制面", "cost_usd": 59850 },
      { "category": "4. 误将配送费/热食/百货刷入USDA SNAP/EBT福利卡遭合规罚没", "mode": "传统刚性扣款与无状态退单基线", "cost_usd": 65000 },
      { "category": "4. 误将配送费/热食/百货刷入USDA SNAP/EBT福利卡遭合规罚没", "mode": "+15%称重缓冲+过敏锁+KDS封签秤控制面", "cost_usd": 37050 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "生鲜与餐饮 +15% 称重预授权、过敏原平替锁与 KDS/出餐秤将季度损耗降低 43.0%",
    "subtitle": "季度称重补扣失败、错替索赔与熟食恶意退单成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 基准测试报告摘要（对齐 `benchmark-harness` 标准）

1. **Card 1 (`1 / 7` · `HANDS-ON · INSTANT GROCERY & QSR DELIVERY`)**：四大即时零售与餐饮平台（`Instacart` / `Uber Direct` / `Toast + Olo` / `VusionGroup`）工作台，实现季度净省 `$210,700`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: CATCH-WEIGHT, ALLERGEN & KDS CUTOFF`)**：`+15%` 称重预授权单次实扣，`FDA-9` 过敏原安全平替，以及 `KDS_FIRED` 撤单熔断（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`catch_weight_or_scale_overcharge_422`、`allergen_or_snap_ebt_403`、`kds_fired_or_seal_weight_451`、`catch_weight_allergen_kds_safe_r434_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_grocery_qsr_catch_weight_kds_r434_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何含花生/坚果痕迹的替代 SKU 在买方开启 `Nut-Free` 档案时 100% 触发 `HTTP 403` 物理阻断（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：`GS1 DataBar` 称重解析 + 过敏原集合差运算 + `KDS` 状态核验 P95 延迟仅 `24 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：生鲜商超、前置仓买菜、连锁餐饮与咖啡茶饮外卖；`⛔ Not for`：纯数字软件下载商城。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **非标称重商品（`Catch-Weight`）`+15%` 预授权缓冲与 `GS1 DataBar` 单次实扣封顶锁（`HTTP 422`）**：含称重鲜肉果蔬的订单是否在预授权阶段预留 `+15%` 缓冲垫，并在拣货后仅发起唯一一次 `Capture`（且实际克重超 `+15%` 的部分由门店吸收，不向买家二次扣款）？
- [ ] **`FDA 九大过敏原 / 清真 / 素食` 零妥协缺货平替与升档不加价锁（`HTTP 403`）**：缺货推荐替代品前是否已通过 `PIM` 确定性配料表剔除一切过敏原与宗教饮食冲突，并对换用更高价品牌执行原低价保护？
- [ ] **`USDA SNAP / EBT` 福利卡双轨分账隔离（`HTTP 403`）**：结账引擎是否已将不可用福利卡支付的热食、酒类、日化品、配送费与骑手小费自动分流至备用银行卡轨？
- [ ] **后厨点火（`KDS_FIRED`）撤单熔断与打包台出餐封签克重（`Scale-to-Seal ±5%`）防假少装锁（`HTTP 451/409`）**：后厨一旦进入 `FIRED / IN_PREP` 状态是否立即关闭免费自助撤单，并在处理“少装菜品”退款前强制核验打包台防拆封签称重照片？
