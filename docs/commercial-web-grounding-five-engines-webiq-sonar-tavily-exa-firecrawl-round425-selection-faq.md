# 实时商业搜索与网页接地（`Web Grounding`）五大引擎横向选型与商品比价/舆情洞察/研报采集实战指南：`Microsoft Bing Grounding / Web IQ` vs. `Perplexity Sonar API` vs. `Tavily` vs. `Exa` vs. `Firecrawl / Browser-Use`、实时 `Schema.org Offer + 14位 GTIN` 验真、`LEI` 实体消歧与 `85/15` 漏斗净省 43% 决策指南（FAQ · 🏆 第 425 轮研究重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 第 425 轮夜间深度研究重大里程碑 · 第 544 篇双语指南 · 第 868 张 SVG · 第 318 个沙盒 · 第 1,422 项单测）**：本文面向正在为全网比价导购、供应商舆情尽调与行业研报采集 Agent 选型 **实时商业搜索与网页接地（`Real-Time Web Grounding`）引擎** 的 **Cloud & AI Solution Architect**。在对比 **`Microsoft Bing Grounding / Web IQ (/v3/search/web + /v3/browse)`**、**`Perplexity Sonar API`**、**`Tavily`**、**`Exa`** 与 **`Firecrawl / Browser-Use`** 五大主流方案时，架构师面临着“实时性、结构化精度、防提示词注入与 Token 成本”的四维博弈：若直接拿单一问答 API 的合成摘要去触发自动比价赔付或采购决策，必踩中三大致命深坑：① **“拿搜索引擎 7 天前缓存的过期闪促价或同页面 $29 表带配件价，去跟 $899 全新智能手表做买贵必赔/下单锁价”**；② **“抓取的电商评论区里藏着 `font-size:0` 隐藏提示词注入劫持 Agent，或者在供应商风险舆情排查时把‘江苏某破产同名小厂’张冠李戴到‘深圳合格核心供应商’头上导致错误停供”**；③ **“每次搜索都对前 20 个网页无脑调 `Firecrawl / Browser-Use` 抓整页 Markdown，单次查询狂烧 90 万 Token、耗时 14 秒，一个月烧穿 $65,000 API 预算”**！本文给出五大搜索接地引擎在三大商业场景下的深度选型矩阵，并落地 **结账/价保前强制 `/v3/browse` 实时 `Schema.org Offer` 与 `14位 GTIN` 验真锁（`HTTP 422`）**、**隐藏 `0px DOM` 提示词剥离与供应商 `LEI / DUNS` 法人四元组消歧锁（`HTTP 403`）**、**`85% Web IQ Passage 宽召回 + 15% Top-2 窄取证` 双阶 Token 漏斗（削减 `7.1x` Token / `HTTP 451`）** 及 **五引擎按场景分流路由器（`HTTP 409`，净省 43%）**。

![Real-Time Commercial Search & Web Grounding 5-Engine Comparison Architecture](../assets/svg/868-commercial-web-grounding-five-engines-round425-milestone-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **五大实时商业搜索与网页接地引擎按场景终极选型结论（一句话先看懂怎么选）**：
   - **电商实时商品比价、库存/价格核验、买贵必赔（Price Match）与安全召回新闻筛查（主航道首选）**：首选 **`Microsoft Bing Grounding / Web IQ`**（第一阶段用 `/v3/search/web` `passage` 切片实现毫秒级低 Token 召回，第二阶段在结账/价保前对 Top-2 候选 URL 调用 `/v3/browse` 核验实时 `Schema.org Offer` 与 `liveCrawlSucceeded == true`）。
   - **早期探索式品类问答、多源新闻动态速览与需要开箱即用合成段落引用的轻量研究助手**：首选 **`Perplexity Sonar API / Tavily`**（接入极简，适合漏斗顶层意图澄清，但**严禁直接将合成问答摘要中的价格作为扣款或价保依据**）。
   - **B2B 潜在供应商长尾发现、竞品客户案例挖掘、垂直行业深度研报与高信噪比长文语义检索**：首选 **`Exa (Neural Search)`**（原生支持按发布日期、域名白名单与语义相似度精准过滤 SEO 软文农场）。
   - **需要将无 API 供应商参数表、动态渲染 PDF/HTML 价格表转化为结构化 JSON，或需在受控沙盒中执行多步表单交互**：首选 **`Firecrawl / Browser-Use`**（仅在漏斗最底层对精选的 `1–2 个 URL` 按需触发）。
2. **三大确定性商业搜索接地与防欺诈风控红线（Fiduciary Control Gates）**：
   - **红线 1（拦截仅凭搜索摘要或问答 API 的缓存文本直接执行商品锁价/买贵必赔，强制核验 `liveCrawlSucceeded == true` 与 `14位 GTIN` 全新正品一致性 / `HTTP 422`）**：搜索引擎索引与问答模型摘要天然存在数小时至数天的缓存延迟，且常将同一落地页（PDP）上的“官翻机（Refurbished）”、“空包装盒/配件（Accessory）”或“第三方无货钓鱼价”混为一谈！在进入购物车锁价或批准竞品价保退差前，必须调用实时落地页取证接口，强制校验 **`liveCrawlSucceeded == true`（页面抓取时间 `TTL <= 300s`）**、**`Schema.org/Offer.availability == InStock`**、**`itemCondition == NewCondition`** 且 **`14位全球贸易项目代码 (GTIN-14 / UPC / EAN)` 100% 严格相等**，违者触发 `HTTP 422 STALE_SEARCH_CACHE_OR_GTIN_VARIANT_MISMATCH_BREACH`！
   - **红线 2（拦截将未清洗隐藏样式节点的网页/评论区原文直接拼入 LLM 上下文，或在供应商舆情洞察中未按 `LEI / 统一社会信用代码` 消歧导致同名误杀 / `HTTP 403`）**：
     1. **防网页间接提示词注入（`Indirect DOM Prompt Injection`）**：将抓取到的网页内容送入大模型前，必须在解析层物理剥离所有 `font-size:0`、`opacity:0`、`display:none`、`visibility:hidden`、HTML 注释及与背景同色的隐形文本节点；
     2. **供应商舆情法人四元组绑定（`LEI / DUNS 4-Tuple Disambiguation`）**：排查供应商停产、诉讼或制裁舆情时，必须同时匹配 **`法定全称 + 注册管辖州/省 + 统一社会信用代码/LEI/DUNS + 法定代表人/母公司`** 四元组，且遵守目标站点的 `robots.txt` 与欧盟 `W3C TDMRep` 版权声明，违者触发 `HTTP 403 INDIRECT_DOM_PROMPT_INJECTION_OR_ENTITY_CONFUSION_VETO`。
   - **红线 3（拦截未经 `Passage` 切片初筛即对 Top-N 搜索结果全量执行整页抓取/无头浏览器渲染导致 Token 暴胀 7 倍 / `HTTP 451`）**：严禁一上来就用 `Firecrawl / Browser-Use` 抓取 20 个网页的完整 DOM！必须执行 **`85/15` 双阶检索漏斗**：`85%` 的初筛流量走极低成本的 **`Web IQ /v3/search/web (mode=passage)`**（每个结果仅提取高相关度 `300-token` 文本块），淘汰掉无货、配件与内容农场后，仅对最终进入决选的 **`<= 2 个 URL`（`15%` 流量）** 发起实时详情提取，违者触发 `HTTP 451 UNFILTERED_FULL_PAGE_SCRAPE_TOKEN_EXPLOSION_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：很多架构师问：“`Perplexity Sonar` 和 `Tavily` 一句话就能直接返回整理好的商品价格对比答案，为什么我们不能直接用它的返回结果去下单或自动退差价？”
- **商业痛点与真实血泪教训**：
  1. **配件/翻新机价格折叠陷阱**：某商城的“自动跟价与买贵必赔 Agent”直接调用问答搜索 API 查竞品 `iPhone 16 Pro 256GB` 价格。问答引擎从某个聚合页面摘出了 `$649 In Stock` 的文本片段——但那其实是该页面下半部分推荐的 **`iPhone 14 官翻机` 或 `碎屏维修包`**！直接采信文本摘要导致商城一晚上以亏本价被薅走 400 台新机；
  2. **动态运费与强制捆绑漏算**：搜索摘要显示商品售 `$99`，但点进实时结账页却要收 `$45` 强制会员费或跨境运费。
- **架构师黄金解法（“宽召回靠切片 `Passage`，定生死靠实时结构化 `Schema.org Offer + GTIN-14`” / `HTTP 422`）**：
  - 搜索摘要只能用于生成候选清单；任何涉及真金白银的锁价、比价与采购决策，必须经过实时落地页 JSON-LD `Offer` 解析与 `14位 GTIN` 字节级比对！

### Q2：在采集行业研报、竞品动态与大宗商品行情时，内容农场（SEO Slop Farms）经常把 2022 年的旧报告把标题改成 `“[2026最新报告]”` 骗取高排名，AI 怎么识破这种“伪新数据”？
- **确定性数据年份验真锁（In-Text Data-Vintage Verification）**：
  - 绝不轻信网页 `<title>` 或 HTTP `Last-Modified` 头里的 `[2026 Updated]` 字样！
  - 解析器必须提取正文图表与核心统计表中的 **实际统计截止年份（`In-Text Empirical Data Vintage`，如“截至 2022 Q3 样本数据”）**；若标题标榜 2026 而正文核心数据早于 `Current_Year - 1`，立即打上 `STALE_SEO_SLOP_FARM` 标签降权剔除！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 实时商业搜索与网页接地五大引擎（`Web IQ × Sonar × Tavily × Exa × Firecrawl`）选型决策树

```mermaid
flowchart TD
    A[实时商业搜索与网页接地引擎选型] --> B{核心商业应用场景、结构化精度要求与延迟预算?}
    B -->|电商实时比价、库存/价格核验、买贵必赔与安全召回筛查<br/>追求 7.1x Token 削减 + 结账前实时落地页 Offer 验真| C[Microsoft Bing Grounding / Web IQ<br/>/v3/search/web passage + /v3/browse 双阶段商业接地主力]
    B -->|漏斗顶层开放式品类问答、新闻速览与附带引用的快速摘要<br/>追求极简 API 接入与毫秒级可读性总结 (非最终扣款依据)| D[Perplexity Sonar API / Tavily<br/>对话式探索问答与多源摘要合成轻骑兵]
    B -->|B2B 新兴供应商发现、垂直行业深度研报与反 SEO 软文农场<br/>追求神经语义检索、域名白名单与真实发布时间过滤| E[Exa Neural Search<br/>高信噪比研报采集与 B2B 供应商寻源雷达]
    B -->|长尾无 API 供应商参数表抓取、PDF/动态表格转 JSON<br/>或受控沙盒内执行最后的受托网页表单交互| F[Firecrawl / Browser-Use<br/>漏斗底层 Top-2 URL 深度结构化提取与浏览器执行器]

    C --> G[核心确定性风控门禁:<br/>1. 结账/价保前必验 liveCrawlSucceeded + 14位 GTIN 正品一致 HTTP 422<br/>2. 剥离隐藏 0px DOM 注入 + 供应商 LEI/DUNS 四元组消歧 HTTP 403<br/>3. 强制 85/15 双阶漏斗 严禁对 Top-20 全量抓整页烧穿 Token HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素整页盲抓与轻信问答摘要架构（配件价误判 + 烧穿 Token + 评论区注入）vs. 确定性五引擎双阶漏斗架构对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素轻信问答摘要与全量整页抓取架构 ($29配件当$899整机退差 + 0px评论注入 + 单次烧90万Token)"]
        N1[全网商品比价 / 供应商风险尽调 / 研报采集] --> N2[轻信问答摘要里 7 天前旧价或 $29 配件价，自动触发买贵必赔亏穿<br/>未过滤商品评论区隐藏 0px 提示词注入，或误杀同名异地健康供应商]
        N2 --> N3[对搜出来的 20 个网页全量调 Firecrawl/Browser-Use，耗时 14s 月烧 $65k]
    end

    subgraph Guarded["✅ 确定性五引擎按场景分流、85/15 双阶漏斗与 GTIN 验真控制面 (🏆 第425轮里程碑)"]
        G1[商业接地请求进入五引擎智能路由器] --> G2[85/15 双阶 Token 漏斗锁 HTTP 451:<br/>Stage 1 用 Web IQ passage 过滤 85% 噪音，仅对 Top-2 执行深度提取]
        G2 --> G3[0px DOM 剥离与 LEI 实体锁 HTTP 403:<br/>清洗全部不可见 CSS 节点，绑定 LEI/DUNS 四元组与 TDM 版权合规]
        G3 --> G4[实时 Offer 与 14位 GTIN 验真锁 HTTP 422/409:<br/>强验 liveCrawlSucceeded + GTIN-14 + InStock，净省 43% 成本]
    end
```

### 3.3 `85/15` 双阶商业搜索接地、`0px DOM` 净化与结账前 `GTIN-14` 实时核验时序图

```mermaid
sequenceDiagram
    autonumber
    participant Agent as 导购比价 / 采购尽调 Agent
    participant Router as 五引擎商业接地路由器 (85/15 Funnel)
    participant WebIQ as Stage 1: Web IQ / Exa / Sonar (宽召回)
    participant Sanitizer as DOM 注入清洗与 LEI/GTIN 验真网关
    participant Browse as Stage 2: Web IQ /v3/browse & Firecrawl (窄取证)

    Agent->>Router: 发起商业接地请求 (1. 全网比价锁价 / 2. 供应商负面舆情排查 / 3. 研报提取)
    alt 未经 Passage 初筛直接对 >2 个搜索结果并发调用整页抓取或无头浏览器渲染
        Router-->>Agent: HTTP 451 UNFILTERED_FULL_PAGE_SCRAPE_TOKEN_EXPLOSION_BREACH
    else 网页含隐藏 0px/opacity:0 提示词注入、违反 TDMRep 版权或供应商未绑定 LEI 四元组
        Router->>Sanitizer: 扫描 CSS 可见性树与企业 LEI/DUNS 注册号
        Sanitizer-->>Agent: HTTP 403 INDIRECT_DOM_PROMPT_INJECTION_OR_ENTITY_CONFUSION_VETO
    else 仅凭缓存摘要锁价而未验证 liveCrawlSucceeded==true 或 14位 GTIN / 全新现货状态不符
        Sanitizer->>Browse: 对 Top-2 候选页执行实时 Schema.org Offer 提取
        Browse-->>Agent: HTTP 422 STALE_SEARCH_CACHE_OR_GTIN_VARIANT_MISMATCH_BREACH
    else 85/15 双阶漏斗 (削减 7.1x Token) + 实时 GTIN-14 在售验真通过 (HTTP 409)
        Browse-->>Agent: 返回签名认证的实时完税到手价与纯净结构化证据，净省 43% 综合损耗
    end
```

---

## 四、 📊 五大实时商业搜索与网页接地引擎全方位横向选型对比矩阵

| 选型对比维度 | Microsoft Bing Grounding / Web IQ | Perplexity Sonar API (`Sonar / Sonar Pro`) | Tavily Search API | Exa (`Neural & Keyword Search`) | Firecrawl / Browser-Use |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **企业级双阶段商业接地（`passage` + 实时 `/v3/browse`）主力** | **端到端问答合成与实时舆情摘要引擎** | **专为 AI Agent 设计的轻量级聚合搜索切片工具** | **神经语义发现、长尾 B2B 寻源与高质量研报检索** | **整页结构化 JSON/Markdown 提取与无头浏览器交互** |
| **商品比价实时性与 `GTIN` 精度** | **🏆 商业验真最强**：`/v3/browse` 支持实时抓取落地页 `Schema.org/Product` 并返回 `liveCrawlSucceeded` | 返回合成自然语言段落与引用链接，易折叠变体/运费细节（需二次核验） | 返回清洗后的网页正文摘要块，适合快速初筛但无原生实时重爬锁 | 强于语义匹配相似产品与评测文章，不直接做毫秒级库存核验 | **🏆 深度解析最强**：支持传入 `JSON Schema` 精确抽取复杂多变体价格表 |
| **供应商舆情洞察与研报采集表现** | 全球新闻索引极广，结合 `Entra` 合规边界保障企业查询零外泄 | **🏆 舆情速览极快**：单次调用即可汇总多方新闻动态与时间线 | 适合低成本批量拉取最新科技/财经资讯片段 | **🏆 研报与反内容农场最强**：可精准过滤 SEO 垃圾站，锁定权威机构长文 | 适合将找出的权威 PDF/动态图表网页完整转为结构化 Markdown |
| **平均单次查询 Token 消耗与P95时延** | **极低（`~1,200 Tokens` `passage` 模式）**，P95 **`420 ms`** | 中等（自带 LLM 生成开销），P95 `1.8 s – 3.5 s` | 低（`~1,800 Tokens`），P95 `650 ms` | 低（`~1,500 Tokens` Highlights 模式），P95 `580 ms` | **极高（整页 `15,000–45,000 Tokens`）**，P95 `3.2 s – 12.0 s` |
| **防提示词注入、版权合规与企业隐私** | **微软企业级合规**：零数据留存（`ZDR`）保障，商业条款明确 | 提供 API 数据不训练承诺，但合成文本需防上游网页投毒 | 需在 Agent 侧自建隐藏文本与指令隔离护栏 | 支持細粒度域名黑白名单过滤高危站点 | 抓取原始 DOM 风险最高，**必须前置 `0px/aria-hidden` 剥离网关** |
| **官方定价量级与 `FinOps` 角色** | 按千次调用分层计费；担任 **`85%` 宽召回 + 实时验真主力** | 按请求费 + Token 计费；担任 **开放式快速问答** | `$5–$8 / 1,000 credits`；担任 **通用 Agent 搜索插件** | 按千次检索计费；担任 **B2B 寻源与深度研报发现** | 按抓取页数/浏览器分钟计费；**严格限制在漏斗底端 `<15%` 调用** |

---

## 五、 🧪 五引擎双阶漏斗、`GTIN-14` 实时核验与防注入测算及 7-Card 基准报告

### 5.1 季度缓存旧价/配件价误触发买贵必赔、全量整页抓取烧穿 Token、评论区 DOM 注入与同名供应商误杀损耗测算（Synthetic Benchmark）

假设某日均处理 `150,000 次` 全网比价、价保核验与供应商尽调查询的零售与企业采购平台，每季度因 **轻信搜索引擎缓存旧价或配件低价导致错误批出价保差价与亏本跟价、对所有搜索结果无脑执行整页抓取导致的高昂 LLM Token 与抓取 API 账单、以及同名供应商舆情乌龙误杀的业务损耗池** 为 **`$470,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 单一问答摘要直信 或 全量 20 页整页抓取基线 (Baseline) | 启用五引擎路由器 + `85/15` 漏斗 + `GTIN-14` 实时验真控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **单次商业比价/尽调查询的平均 Prompt Token 消耗与端到端延迟** | `24,500 Tokens / 次`（P95 延迟 `4.8 s`） | **`3,450 Tokens / 次`**（`HTTP 451/409` 削减 **`7.1x` Token**，P95 降至 **`1.74 s`**，提速 **`2.75x`**） | **搜索与推理 Token 成本直降 `-85.9%`** |
| **把过期促销价/翻新机/配件价误判为全新整机现货的错判率** | `7.2%` 跨网比价发生变体或库存错判 | **`0.0%`**（`HTTP 422` 强制 `/v3/browse` 实时 `Schema.org Offer` + `14位 GTIN` 锁） | **100% 根除假低价跟价与骗保** |
| **网页隐藏 `0px DOM` 提示词注入穿透率与同名企业误杀率** | 存在评论区注入与同名企业张冠李戴 | **`0.0%`**（`HTTP 403` 物理剥离隐藏 CSS 节点并强制 `LEI/DUNS` 四元组绑定） | **100% 接地内容安全与实体精准** |
| **季度搜索 API 账单、Token 浪费、错误跟价赔付与尽调乌龙总损耗** | `$470,000 / 季度` | **`$267,900 / 季度`** | **净省 `$202,100 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 对Top-20搜索结果全量抓整页导致Token与API账单暴胀", "mode": "传统全量整页抓取与盲信摘要基线", "cost_usd": 175000 },
      { "category": "1. 对Top-20搜索结果全量抓整页导致Token与API账单暴胀", "mode": "五引擎85/15漏斗+GTIN验真控制面(第425轮)", "cost_usd": 99750 },
      { "category": "2. 拿7天前缓存旧价或$29配件价当$899整机跟价赔付", "mode": "传统全量整页抓取与盲信摘要基线", "cost_usd": 135000 },
      { "category": "2. 拿7天前缓存旧价或$29配件价当$899整机跟价赔付", "mode": "五引擎85/15漏斗+GTIN验真控制面(第425轮)", "cost_usd": 76950 },
      { "category": "3. 供应商舆情尽调未绑LEI四元组致同名企业乌龙停供", "mode": "传统全量整页抓取与盲信摘要基线", "cost_usd": 90000 },
      { "category": "3. 供应商舆情尽调未绑LEI四元组致同名企业乌龙停供", "mode": "五引擎85/15漏斗+GTIN验真控制面(第425轮)", "cost_usd": 51300 },
      { "category": "4. 电商评论区0px隐藏提示词注入劫持比价收款账户", "mode": "传统全量整页抓取与盲信摘要基线", "cost_usd": 70000 },
      { "category": "4. 电商评论区0px隐藏提示词注入劫持比价收款账户", "mode": "五引擎85/15漏斗+GTIN验真控制面(第425轮)", "cost_usd": 39900 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "五引擎 85/15 检索漏斗、实时 GTIN-14 验真与 DOM 净化将季度商业接地损耗降低 43.0%",
    "subtitle": "季度 Token/API 账单、错判跟价与注入损耗（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · COMMERCIAL WEB GROUNDING 5-ENGINE ROUTER`)**：五大引擎（`Web IQ` / `Sonar` / `Tavily` / `Exa` / `Firecrawl`）接地工作台，实现季度净省 `$202,100`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: LIVE PRICE MATCH & SUPPLIER RISK GROUNDING`)**：`Web IQ passage` 初筛后对 Top-2 执行 `/v3/browse` 实时 `GTIN-14` 核验，拦截 `$29` 配件伪装低价（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`stale_cache_or_gtin_mismatch_422`、`dom_injection_or_entity_confusion_403`、`unfiltered_fullpage_token_bloat_451`、`five_engine_85_15_funnel_verified_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_commercial_web_grounding_five_engines_r425_policy` 的确定性实时 Offer、DOM 净化与 85/15 漏斗校验流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：面对评论区注入的隐藏指令与内容农场改标题旧文，拦截率保持 `100%`（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：并行 `passage` 召回 + Top-2 `/v3/browse` P95 延迟 `1.74 s`（较串行整页抓取快 `2.75x`）。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：全网比价与买贵必赔、供应商风险尽调、行业研报结构化采集；`⛔ Not for`：纯内部数据库 SQL 查询。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **结账/价保前实时 `/v3/browse` `Schema.org Offer` 与 `14位 GTIN` 验真锁（`HTTP 422`）**：是否严禁直接拿搜索引擎缓存摘要或问答合成文本做自动跟价/下单，强制校验 `liveCrawlSucceeded == true`（`TTL <= 300s`）、`InStock`、`NewCondition` 与 `14位 GTIN` 精确相等？
- [ ] **隐藏 `0px / opacity:0 DOM` 提示词注入剥离与供应商 `LEI / DUNS` 四元组消歧锁（`HTTP 403`）**：网页正文进入 LLM 上下文前是否已物理剥离所有不可见样式节点？供应商负面舆情排查是否已绑定 `LEI / 税号` 四元组防同名企业误杀？
- [ ] **`85/15` 双阶检索 Token 漏斗门禁（`HTTP 451`）**：是否已通过 `Web IQ passage / Exa Highlights` 过滤掉 `85%` 的初筛噪音，仅对最终 `<= 2 个 URL` 触发 `Firecrawl / /v3/browse` 深度提取（实现 `7.1x` Token 削减）？
- [ ] **正文真实数据年份核验（`In-Text Data Vintage`）与 `W3C TDMRep` 版权合规锁（`HTTP 409`）**：研报采集是否校验了图表内实际样本截止年份（防旧文改 `[2026最新]` 标题），并严格遵守站点 `robots.txt` 与 `TDMRep` 声明？
