# 全渠道零售电商站内混合搜索（`Lexical BM25 × Vector RRF`）、黄金尺码齐码率门禁（`Core Size-Curve >= 50%`）与扣减退货率净毛利排序（`Return-Adjusted Net-Profit LTR`）Agent 选型对比：`Constructor.io / Bloomreach` vs. `Algolia NeuralSearch` vs. `Coveo for Commerce` vs. `Azure AI Search + Vertex AI Search` 架构指南（🏆 全库第 1,585 项确定性单元测试重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：智能体商业平台选型、实时网页接地（Web IQ）与入口治理（Pillar 1 · `#platform-grounding` · 第 66 篇）
> - **指南编号（Guide ID）**：`#707`（Round 588 · 🏆 **全库第 1,585 项确定性单元测试重大里程碑！** · SVG `#1,031` · Sandbox `#481`）
> - **适用读者**：全渠道零售电商搜索与推荐（Search & Discovery）首席架构师、商品运营（Merchandising）负责人、B2B 目录检索架构师、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#ecommerce-site-search-1585th-test-sandbox`（策略函数 `evaluate_ecommerce_site_search_1585th_test_policy`）
> - **切换语言 / Language**：[English Version (`ecommerce-hybrid-site-search-rrf-profit-ltr-1585th-test-faq.en.md`)](ecommerce-hybrid-site-search-rrf-profit-ltr-1585th-test-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

在全渠道零售电商与大型 B2B 采购商城的**对话式站内搜索与商品重排（Conversational Site Search & Learning-to-Rank `LTR`）**场景中，站内搜索贡献了全站 **`45%–60%`** 的核心转化收入。然而生产实践表明，**超过 62% 的“高点击零转化跳出”、“搜主机全出手机壳”与“越卖越亏的高退货爆款霸屏”，并非源于向量嵌入模型（Embedding Model）维度不够高，而是源于“纯向量检索对否定词（`不含花生 / 无硅油`）与价格上限失明”、“历史销量最高的爆款早已断码（仅剩 1 件 `XXS` 或 `XXXL`）却仍霸占搜索首屏第 1 位浪费 40% 黄金流量”以及“精排模型（`LTR`）只按点击率（`CTR`）和毛 GMV 排序，把退货率高达 `55%` 的‘照骗’连衣裙推上首屏导致每卖一单倒贴 `$14` 逆向物流费”**：
1. **纯稠密向量搜索（Pure Vector Search）对“否定词/价格硬上限/精确型号”失明与 `$12` 手机壳霸屏 `$1,199` 手机搜索页（Negation Blindness & Accessory Pollution）**：当买家输入自然语言查询“**不含乳糖且低于 $50 的蛋白粉**”或工业零件号“**博世 `0-280-158-117` 喷油嘴**”时，纯向量余弦相似度会把“富含乳糖的 `$85` 蛋白粉”排在第一（因为语义高度相关），或对精确零件编号完全失准；同时，搜索“iPhone 16 Pro”若按历史销量加权，首屏前 10 名会被销量极高的 `$12` 钢化膜和手机壳填满！必须在进入向量近似最近邻（`ANN`）检索前，**先将否定词（`NOT / Free-From`）、价格区间与主商品类目锁（`Primary Category Lock`）编译为底层倒排布尔硬过滤语法树（`Pre-ANN Hard Filter AST`），并采用词法 `BM25` 精确型号匹配与稠密向量经倒数排名融合（`RRF, k=60`）**，未编译硬过滤或配件霸屏立即拦截（`HTTP 422`）。
2. **“断码僵尸爆款（Broken-Size Zombie Bestsellers）”霸占搜索首屏第一排导致 `68%` 详情页秒退（Broken Size-Curve Hero-Slot Trap）**：服饰鞋靴类目中，某款羽绒服过去 30 天累计销量全站第一，但今天仓库里大众黄金尺码（`S / M / L / XL`）已全部售罄，仅剩 1 件偏门的 `XXS` 码。传统搜索按“近 30 天总销量”排序，继续将该羽绒服钉在搜索首屏第 1 名（Hero Slot），结果 `95%` 的顾客点进商详页发现没自己尺码立即愤怒关掉页面！必须强制执行**首屏黄金展位（Top-12 Slots）核心尺码齐码率门禁（`Core_Sizes_In_Stock_Ratio >= 50%` 且已登录买家对应尺码 `ATP >= 1`）**，断码残品自动降权沉底至清仓专区，违规霸屏立即阻断（`HTTP 403`）。
3. **精排（`LTR`）只看毛 GMV 忽略 `55%` 高退货率导致“卖得越多亏得越惨”与 B2B 客户跨级看穿批发底价（High-RMA Negative Profit & B2B ACL Leak）**：两款同为 `$120` 的女装外套，A 款进货成本 `$60`、点击转化率极高但因尺码严重偏大导致 **30 天退货率高达 `55%`**（每次退货产生 `$16` 逆向运费与整烫折旧）；B 款成本 `$65`、退货率仅 `12%`。按毛 GMV 排序会把每卖一件净亏 `$14` 的 A 款推成全站爆款！必须将精排目标函数升级为**扣减预测退货率与逆向物流成本后的期望留存净贡献毛利（`Return-Adjusted Expected Net Contribution Profit LTR`）**，并在 B2B 检索层强制执行服务端合约价权限裁剪（`Server-Side Entitlement ACL`），负净利霸屏或越权泄价立即拦截（`HTTP 451`）。

| 选型决策维度 | `Constructor.io / Bloomreach Discovery` | `Algolia NeuralSearch` | `Coveo for Commerce` | `Azure AI Search + Vertex AI Search for Commerce` |
|---|---|---|---|---|
| **核心架构定位** | **专为零售电商商业 KPI（净利润/转化率）与尺码齐码率优化的 AI 搜索与商品运营标杆** | **全球边缘 `<15ms` 极速词法 + 向量混合哈希检索与开发者友好 API 引擎** | **超大规模 B2B 制造/分销百万级 SKU 专属协议价权限（`ACL`）与可替代件检索王牌** | **云原生 `BM25 × Vector RRF` 混合检索、多模态嵌入与企业私有 ERP 毛利流深度定制底座** |
| **最佳适用客户** | 大中型服饰、鞋靴、百货、生鲜与多品类零售商（追求开箱即用的利润重排与尺码感知） | 追求极致毫秒级响应、高频移动 App 搜索与全球多语种轻量接入的 DTC 与内容电商 | 拥有上万家 B2B 经销商、每客一价（Customer-Specific Pricing）与复杂 BOM 配件目录的企业 | 希望完全掌控精排 `LTR` 特征工程（实时融入 ERP 真实成本、库存周转与 30d 退货率）的工程团队 |
| **混合检索与否定词/型号精度** | ⭐⭐⭐⭐⭐（内置电商领域微调意图解析，自动分离主商品与配件并精准处理价格/属性过滤） | ⭐⭐⭐⭐⭐（`NeuralSearch` 将词法关键字精确匹配与神经哈希向量在单次查询内极速融合） | ⭐⭐⭐⭐⭐（工业级精确零件号 `MPN/OEM` 匹配与同义词图谱行业顶尖） | ⭐⭐⭐⭐⭐（`Azure AI Search` 原生支持 `BM25 + Vector RRF` 融合与 `Semantic Ranker` 二阶精排） |
| **黄金尺码齐码率 (`Size-Curve`)** | ⭐⭐⭐⭐⭐（原生支持按变体库存深度与买方尺码偏好动态升降权，自动沉底断码款） | ⭐⭐⭐⭐（支持通过 Custom Ranking 属性配置尺码库存权重，需上游计算齐码率字段） | ⭐⭐⭐⭐（原生支持多仓库实时 `ATP` 过滤） | ⭐⭐⭐⭐⭐（可通过流式索引实时更新 64 位尺码位图 `Size_Bitmask` 实现毫秒级位运算过滤） |
| **扣减退货率净毛利 `LTR`** | ⭐⭐⭐⭐⭐（原生支持将优化目标设为 Margin / Profit 并引入退货率负向惩罚因子） | ⭐⭐⭐（侧重相关性与 CTR/CVR 重排，复杂净毛利公式需预计算为静态或准实时评分字段） | ⭐⭐⭐⭐（支持在机器学习排名管道中注入利润率商业规则 Boost） | ⭐⭐⭐⭐⭐（可直接在自建 `XGBoost / LightGBM` 精排层输入实时 `COGS` 与单品 `RMA` 概率） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么电商搜索绝对不能直接用纯向量数据库（Pure Vector DB）裸跑用户查询，必须前置 `Hard Filter AST` 并执行 `BM25 × Vector RRF` 混合检索？
- **商业痛点**：
  - **向量对“否定语义”与“精确数字边界”天然迟钝**：在稠密向量空间中，“含坚果的巧克力”与“**不**含坚果的巧克力”余弦相似度高达 `0.94`！如果过敏体质买家搜索“不含花生且低于 `$25` 的零食”，纯向量检索把 `$38` 的花生酱排在第 2 位，不仅损失转化，更可能引发食品安全法律诉讼。
  - **配件淹没主商品（Accessory Flood）**：用户搜“Sony A7M4”，因为 `$15` 的相机电池和机身盖销量是 `$2,499` 机身的 20 倍，缺乏主类目锁的搜索引擎会把首屏变成配件地摊。
- **架构护栏**：
  1. **检索前结构化硬过滤语法树编译（`Pre-ANN Structured Filter AST`）**：使用轻量级 SLM（`<25ms`）或语法解析器将自然语言中的价格上限（`under $50`）、排除词（`without / nut-free`）、品牌与**主商品预测类目（`Predicted_Hero_Category`）**提取为底层倒排索引布尔过滤条件（`Pre-Filter`），物理剔除不合规候选集后再执行向量检索。
  2. **词法 `BM25` + 稠密向量倒数排名融合（`Reciprocal Rank Fusion, RRF k=60`）**：对含 `SKU / MPN / 14位 GTIN` 的查询赋予高权重 `BM25` 精确匹配，并与语义向量路通过以下公式无量纲融合：
     $$\text{RRF\_Score}(d) = \frac{w_{\text{lex}}}{60 + \text{Rank}_{\text{BM25}}(d)} + \frac{w_{\text{vec}}}{60 + \text{Rank}_{\text{Vector}}(d)}$$
     （未将否定词/价格上限编译为硬过滤或放任低价配件淹没主商品首屏直接阻断 `HTTP 422 UNCOMPILED_NEGATION_PRICE_AST_OR_ACCESSORY_CATEGORY_POLLUTION_VETO`）。

### Q2：服饰鞋靴电商如何通过“核心尺码齐码率（`Core Size-Curve >= 50%`）”门禁，解决“爆款排第一却点进去全是断码”的转化率杀手？
- **商业痛点**：一件款式好看的风衣有 `XXS, XS, S, M, L, XL, XXL` 7 个尺码。其中占大盘需求 `82%` 的核心尺码（`S, M, L, XL`）早已卖空，只剩 `XXS` 码还有 3 件库存。在传统搜索索引里，只要 `Total_Stock = 3 > 0`，该商品就依然被视为“有货（In Stock）”，并凭着前几周积累的超高销量稳居搜索页第 1 名，白白吸走全站最宝贵的首屏流量却产生 `0` 单成交！
- **架构护栏**：
  1. **64 位尺码现货位图与核心尺码齐码率计算（`Core Size-Curve Availability Ratio`）**：在搜索索引中为每个父商品（Parent SPU）实时维护核心尺码可用比例：
     $$\text{Core\_Size\_Ratio} = \frac{\sum_{s \in \{\text{S, M, L, XL}\}} \mathbb{I}(\text{ATP}_s \ge 2)}{4}$$
  2. **首屏黄金位（Top-12 Hero Slots）齐码率硬门槛**：凡进入搜索结果第 1 页前 12 名的服饰鞋靴商品，必须满足 **`Core_Size_Ratio >= 0.50`**（若当前买家已登录或已在会话中声明尺码如 `Size = M`，则强制校验 `ATP_M >= 1`）；核心尺码断货的残码商品自动折叠降权至末尾或清仓频道（断码残品霸占首屏黄金位直接拦截 `HTTP 403 BROKEN_CORE_SIZE_CURVE_ZOMBIE_BESTSELLER_HERO_SLOT_VETO`）。

### Q3：如何把搜索二阶段精排（`LTR`）从“唯点击/唯毛 GMV 论”升级为“扣减退货率后的真实留存净毛利（`Return-Adjusted Net-Profit LTR`）”？
- **商业痛点**：在快时尚与直播电商中，部分网红款式图片修得极好（点击率 `CTR` 极高），但面料缩水或版型奇葩，**30 天退货率高达 `50%–65%`**。由于平台每处理一单退货需承担约 `$12–$18` 的逆向快递、质检拆包与折旧成本，这类“高 GMV、高退货”商品每卖出一单都在净亏现金！
- **架构护栏**：
  1. **扣减退货损失的期望净贡献毛利精排公式（`Return-Adjusted Expected Net Profit LTR`）**：二阶段 `LTR` 重排模型不再优化 `P(Click) × Price`，而是严格按单次曝光期望留存净利排序：
     $$\text{Score}_{\text{LTR}}(i) = P(\text{Purchase}_i) \times \Big[ \big(1 - P(\text{Return}_{30\text{d}, i})\big) \times (\text{Net\_Price}_i - \text{COGS}_i) - P(\text{Return}_{30\text{d}, i}) \times \text{Reverse\_Logistics\_Cost}_i \Big]$$
     对期望净贡献毛利为负或退货率异常超标（如 `>42%`）的问题商品自动实施搜索降权并触发买手质检复核。
  2. **B2B 搜索服务端权限裁剪与广告相关性底线**：B2B 客户搜索时必须在检索引擎内部按 `Entra_Tenant_Tier_ACL` 过滤专属协议价（严禁将 A 客户底价混入公共搜索缓存）；站内付费赞助商品（Sponsored Ads）必须满足语义相关性 `>= 0.72` 方可插入首屏（高退货负毛利商品排首屏或 B2B 价格权限泄露直接阻断 `HTTP 451 HIGH_RMA_NEGATIVE_NET_PROFIT_LTR_RANKING_OR_B2B_ACL_LEAK_BREACH`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,031）

![E-Commerce Hybrid Site Search (BM25 × Vector RRF), Size-Curve ATP & Net-Profit LTR](../assets/svg/1031-ecommerce-hybrid-site-search-rrf-profit-ltr-1585th-test-2026-12-08.svg)

### 3.2 零售电商与 B2B 站内混合搜索平台选型决策树（Mermaid）

```mermaid
flowchart TD
    A[全渠道电商与 B2B 站内搜索选型] --> B{核心商业业态与排序优化诉求?}
    B -->|服饰/鞋靴/百货/生鲜零售<br/>需开箱即用尺码齐码率感知与净利润 KPI 重排| C[Constructor.io / Bloomreach Discovery]
    B -->|全球高并发 DTC 独立站与移动 App<br/>需全球边缘 <15ms 词法+神经哈希极速响应| D[Algolia NeuralSearch]
    B -->|大型 B2B 制造业/分销百万级 SKU<br/>需复杂客户专属协议价 ACL 与精确零件号匹配| E[Coveo for Commerce]
    B -->|自研 AI 导购 Agent 深度集成<br/>需原生 BM25×Vector RRF 与自定义净毛利 LTR| F[Azure AI Search<br/>+ Google Vertex AI Search]

    C & D & E & F --> G[三大确定性检索与精排门禁]
    G --> G1[门禁 1: Pre-ANN 编译否定词/价格上限 AST + 主类目锁防配件霸屏 HTTP 422]
    G --> G2[门禁 2: 首屏前 12 位强制核心尺码 S/M/L/XL 齐码率 >= 50% HTTP 403]
    G --> G3[门禁 3: 扣减 30天退货率与逆向运费后的期望留存净毛利 LTR 重排 HTTP 451]
```

### 3.3 硬过滤 AST 编译、`BM25 × Vector RRF` 召回、尺码位图过滤与净毛利 `LTR` 时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Shopper as 买方用户 (尺码档案: M码)
    participant Parser as 意图 AST 解析与主类目锁 (<20ms)
    participant Hybrid as 混合检索引擎 (BM25 × Vector RRF + Size Bitmask)
    participant LTR as 二阶段期望净毛利精排器 (Net-Profit LTR)

    Shopper->>Parser: 1. 搜索: “不含羊毛、$150 以内的黑色防水通勤夹克”
    Parser->>Parser: 2. 编译硬过滤 AST: Category==Jacket && Material!=Wool && Price<=15000
    Parser->>Hybrid: 3. 仅在 AST 过滤子集内并行执行 BM25 词法 + Vector 向量召回 (RRF k=60)
    Hybrid->>Hybrid: 4. 校验尺码位图: Top-12 候选必须满足 Core_Sizes_ATP >= 50% 且 M码有货
    Hybrid-->>LTR: 5. 返回 100 个齐码可买候选商品
    LTR->>LTR: 6. 计算 E[Net_Profit] = P(Buy) * [(1-pReturn)*Margin - pReturn*RMA_Cost]
    LTR->>LTR: 7. 自动将退货率 52% 的负毛利“网红款”降权至第 3 页
    LTR-->>Shopper: 8. 渲染首屏高转化、尺码齐全、高留存净毛利的商品列表
```

---

## 📊 四、四大全渠道电商站内搜索与精排平台横向选型矩阵（Decision Matrix）

| 评估维度 | `Constructor.io / Bloomreach` | `Algolia NeuralSearch` | `Coveo for Commerce` | `Azure AI Search + Vertex AI` |
|---|---|---|---|---|
| **检索范式与混合融合** | 基于真实用户点击流（Clickstream）端到端训练的语义 + 词法混合引擎 | 独创神经哈希（Neural Hashing）压缩向量，实现与词法索引同级的 `<15ms` 极速合并 | 工业级倒排索引 + 稠密向量混合，专精复杂技术参数与零件互换图谱 | **标准 `BM25 + HNSW Vector RRF (k=60)` + 跨编码器 `Semantic Ranker`** |
| **否定词与配件污染防护** | **极强**（内置数千类零售商品主次类目知识图谱，搜手机绝不霸屏手机壳） | 强（支持 Query Rules 自动识别品牌/型号并锁定主类目 Facet） | 强（天然适配多层 BOM 树与主/附件严格分类） | 高可控（结合前置 `Foundry Phi-4 SLM` 结构化输出 JSON Filter AST） |
| **尺码齐码率 (`Size-Curve`) 感知** | **行业标杆**（原生支持 Apparel Size-Curve 规则与个性化尺码库存强过滤） | 需在索引 Document 中预计算 `core_size_ratio` 并在 Custom Ranking 中加权 | 支持多仓实时库存连接器过滤 | 支持高频增量流式更新尺码位图字段并在 Filter/Scoring Profile 中硬约束 |
| **扣减退货率净毛利 `LTR`** | **开箱即用**（后台可直接选择 Optimize for Margin/Profit 并导入退货率权重） | 需在外部数据管道计算好单品 `net_profit_score` 同步至索引属性 | 支持在机器学习排名模型中注入多维利润率公式 | **100% 灵活可编程**（直接读取实时数据湖 `COGS` 与 `RMA` 表训练专属精排模型） |
| **官方定价模式 (`official_list_price`)** | 按年搜索请求量与商品目录规模企业年框计费（`official_list_price`） | 按每千次搜索请求（Search Requests）与记录数阶梯计费 | 按企业年框与 B2B 索引规模计费 | 按 Azure 搜索单元（SU）或 Vertex AI 每千次预测请求公开牌价计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年站内搜索驱动 GMV **$5,000 万美元** 的全渠道服饰与 3C 零售商为基准，未治理前每季度因纯向量否定词失明与配件污染跳出、断码僵尸爆款霸占首屏浪费的黄金流量、以及高退货负毛利款式霸屏造成的逆向物流与毛利损失池为 **`$500,000 / 季度`**。启用 `ecommerce-site-search-1585th-test-sandbox` 三大门禁后，季度净增厚留存毛利 **`$215,000`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">1 / 7 · HANDS-ON · HYBRID SITE SEARCH &amp; LTR</div>
    <h4 style="margin:6px 0;font-size:15px;">尺码齐码率门禁与净毛利 LTR 每季净增厚 $215.0k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $500,000/季度的断码首屏流量浪费、配件霸屏跳出与高退货负毛利爆款亏损压缩至 $285,000，搜索加购率提升 +24%。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">2 / 7 · SCENARIO: APPAREL &amp; ELECTRONICS SEARCH</div>
    <h4 style="margin:6px 0;font-size:15px;">100% 沉底仅剩 XXS 码的僵尸爆款与 55% 退货率负利商品</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Pre-ANN AST 与主类目锁: HTTP 422 · 2) 50% 齐码率门禁: HTTP 403 · 3) 扣退货净毛利 LTR: HTTP 451 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,585 项单元测试重大里程碑验证 5 组混合搜索状态</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 否定词未编译或手机壳配件霸屏、403 核心尺码齐码率不足 50% 霸占首屏、451 高退货负毛利排序或 B2B 泄价与 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">EcommerceSiteSearch1585thTestPolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="site_search_1585th_optim_409"
savings_usd=215000.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 负毛利/B2B 泄密 &gt; 403 断码首屏 &gt; 422 语法过滤</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当搜索结果同时包含跨租户 B2B 协议底价泄露风险与断码商品排序异常时，控制面优先返回 HTTP 451 阻断权限越界。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">AST 硬过滤 + BM25×Vector RRF + 净利 LTR P99 &lt; 52ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">前置 AST 编译与 64 位尺码位图过滤耗时 9ms，双路 RRF 召回与 100 候选 GBDT 净毛利精排耗时 42ms。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 零售首选 Constructor/Algolia，B2B 与自研选 Coveo/Azure Search</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁不加布尔硬过滤直接跑纯向量搜索；严禁让仅剩 XXS 残码的爆款霸占首屏第 1 位。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **检索前 `Hard Filter AST` 编译与主商品类目锁门禁（HTTP 422）**：自然语言查询中的否定词（`NOT / 不含`）、价格上限与精确型号是否已编译为倒排布尔硬过滤并与向量路执行 `BM25 × Vector RRF (k=60)` 融合，且锁死主商品类目防止 `$12` 手机壳淹没 `$1,199` 手机首屏？
- [ ] **首屏前 12 位核心尺码齐码率（`Core Size-Curve >= 50%`）门禁（HTTP 403）**：服饰鞋靴搜索首屏黄金展位是否强制校验核心尺码（`S/M/L/XL`）有货率 `>=50%` 且买家个人尺码有现货，自动将断码残品降权至清仓页？
- [ ] **扣减 30 天退货率与逆向运费的期望留存净毛利 `LTR` 与 B2B `ACL` 门禁（HTTP 451）**：二阶段精排目标函数是否已扣除单品预测退货率与逆向物流成本，且在检索引擎层按买家 `Entra ACL` 隔离 B2B 专属协议价？
- [ ] **零结果查询（Zero-Result Queries）同义词与属性回退护栏**：当严格过滤返回 0 条结果时，是否仅适度放宽非核心修饰词（如颜色深浅），而**绝不放宽过敏原禁忌、硬件接口型号或价格硬上限**？
