# 🏆 第五域第 70 篇里程碑：商业智能体多模型级联路由（`Multi-Model SLM-to-Frontier Cascade Routing`）、价格纪元隔离语义缓存（`Price-Epoch Scoped Semantic Cache`）、结构化提示词前缀缓存（`KV Prefix Caching`）与按购物车毛利动态预算熔断（`Margin-Gated Token Budget`）FinOps 选型对比实战指南：`Azure AI Foundry Model Router + APIM` vs. `LiteLLM + Redis Vector Cache` vs. `Portkey.ai / Cloudflare AI Gateway` vs. `Martian / Not Diamond` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`agent-finops-slm-frontier-cascade-price-epoch-cache-r609-faq.en.md`)](agent-finops-slm-frontier-cascade-price-epoch-cache-r609-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（728 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（502 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 第五域第 70 篇里程碑 · 第 609 轮研究 · 全库第 728 篇双语 SA 决策指南 · 全库第 1,052 张架构 SVG · 第 502 个交互式策略沙盒 · 第 1,606 项确定性单元测试**

![Agent FinOps SLM-Frontier Cascade & Price-Epoch Cache Control Plane](../assets/svg/1052-agent-finops-slm-frontier-cascade-price-epoch-cache-r609-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

零售电商与 OTA 差旅网站具有一个与企业内部办公 Copilot 截然不同的致命经济学特征：**`96%–98%` 的公网访客只逛不买（平均转化率仅 `2%–3.5%`），但每一个匿名访客与 AI 导购对话的每一次推理都在消耗真金白银的 GPU Token**！如果平均每成交 1 单需要经历 35 个未成交会话、每个会话调 6 次携带 `32,000 Tokens` 商品目录与 MCP 工具定义的旗舰推理大模型（`Frontier Model`，如 `$2.50–$15.00 / 1M Tokens`），**分摊到每笔成交订单上的大模型推理费将高达 `$4.50–$12.00`**——直接把客单价 `$35`、毛利 `$8` 的零售订单变成净亏损！若缺乏确定性的**价格纪元语义缓存、小模型（`SLM`）级联分流与 `KV` 前缀缓存编排控制面**，将引爆三大 FinOps 与交易一致性事故：
1. **大促结束后语义缓存继续吐出“半价旧价格”或跨租户串味泄露 B2B 协议底价（`Stale Price-Epoch & Cross-Tenant Cache Hit`）**：为了省 Token 开启了 Redis 向量语义缓存（`Semantic Cache`）；结果中午 12:00 黑五限时秒杀结束价格恢复 `$199`，12:15 买家问“这款耳机多少钱”时，语义缓存直接命中了 11:50 的缓存向量并回答“`$99` 半价特惠中”，引发虚假价格投诉；或者将大客户 A 查询过的 `65折` B2B 专享价缓存在全局向量池中，直接吐给了普通散客 B！
2. **用 `$15/1M` 旗舰大模型回答“我的快递到哪了 / M码胸围多大”导致单会话 Token 费反超购物车毛利（`Margin-Inverting Frontier Burn`）**：不对用户意图复杂度做分级，把占总量 `80%` 的简单尺码查询、订单物流状态读取、FAQ 问答全部发给昂贵的旗舰模型；或者一名羊毛党在 `$15` T 恤页面与导购 Agent 闲聊了 50 轮，消耗了 `$2.80` Token 费却一分钱没买；
3. **在系统提示词第 1 行塞入动态毫秒时间戳（`current_time`）或用户 ID 导致 `32K Token` `KV Prefix Cache` 100% 失效**：各大模型厂商（Azure OpenAI / Anthropic / Google Gemini）对**完全相同的静态前缀提示词（`Prompt Prefix Caching`）提供高达 `50%–90%` 的输入 Token 折扣与 `-65%` 首字延迟（`TTFT`）加速**；但开发团队在拼接 Prompt 时，把每次请求都在变的 `current_timestamp` 或 `user_cart_json` 放在了提示词最开头（第 10 个 Token 处），导致后面长达 `28,000 Tokens` 的静态商品 Schema 与 40 个 `MCP` 工具定义在每一次调用时都从头重算 `KV Cache`，白白多交 **4–8 倍** 的输入 Token 账单！

| 业务场景与企业分层 | 首选智能体 FinOps 路由与缓存底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **微软云企业主力栈（预留吞吐量 `PTU` 削峰填谷 + `Phi-4 SLM` 级联路由 + `APIM` 网关）** | **`Azure AI Foundry Model Router` + `Azure API Management (GenAI Gateway)`** | `Semantic Kernel Process FinOps` | 原生利用 `Azure APIM` 实施按用户/购物车价值的每分钟 Token 配额锁（`llm-token-limit`）与 `Azure Managed Redis` 语义缓存；优先消耗固定包月成本的 `PTU` 底座，突发流量自动溢出至按量 `PAYG`，并将 `80%` 简单意图路由至成本低 **`35 倍`** 的 `Phi-4 / GPT-4o-mini` 小模型。 |
| **多云开源自建、按客户/购物车签发动态虚拟预算钥匙（`Virtual Budget Keys`）** | **`LiteLLM Proxy` + `Redis Enterprise (RediSearch Vector)`** | `vLLM + Envoy AI Gateway` | 开源事实标准：支持为每个购物会话动态分配带硬上限的预算控制上下文（如匿名浏览会话硬上限 `$0.03`、加购高客单会话解锁 `$0.40`），并在单家云厂商限流（`HTTP 429`）时 `<10ms` 无感切换备选模型。 |
| **全球 300+ 边缘节点超低延迟缓存与提示词前缀规范化（`Edge AI Gateway`）** | **`Portkey.ai` / `Cloudflare AI Gateway`** | `Helicone + Upstash` | 在离买家最近的 CDN 边缘节点直接命中价格纪元隔离的语义缓存（耗时 `<15ms`，`$0` 模型调用费），并自动监控各模型端点的 `Prompt Cache Hit Rate`。 |
| **基于机器学习预测单次 Prompt 最低达标模型（`Learned Complexity Router`）** | **`Martian` / `Not Diamond Model Router`** | `RouteLLM (LMSYS)` | 在 `<8ms` 内通过轻量分类器预测当前用户问题所需的最低模型能力等级：尺码/物流查询走 `$0.07/1M` 极速模型，复杂多约束跨品类礼赠规划与合同比对才升级至旗舰推理模型，综合 Token 成本直降 **`74%`**。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：通用问答可以随便用向量语义缓存（Semantic Cache），但电商价格、库存和促销每小时都在变。怎么防止语义缓存把过期的大促底价或别人的 VIP 协议价吐给当前买家？
* **商业痛点与无状态向量检索的时空失明**：
  普通语义缓存只计算 `Cosine_Similarity(Embed(Query_New), Embed(Query_Old)) >= 0.94`。但对于同一句 `"iPhone 16 Pro 多少钱？"`，上午大促中与下午恢复原价后、普通散客与企业金卡 VIP 的正确答案完全不同！
* **架构师确定性解法（`Price-Epoch & Tenant-ACL Partitioned Semantic Cache` · `HTTP 422`）**：
  1. **严禁对实时数字本身做纯文本缓存，改为缓存“结构化工具调用模板”或强绑定价格纪元哈希（`price_epoch_id`）**：将语义缓存的复合分区键（`Composite Partition Key`）定义为：
     $$\text{Semantic\_Cache\_Namespace} = \text{SHA256}\left(\text{Catalog\_Price\_Epoch\_ID} \;\parallel\; \text{Active\_Promo\_Bitmask} \;\parallel\; \text{Tenant\_Price\_Book\_Tier}\right)$$
  2. **价格变更触发毫秒级纪元推进（`Zero-Latency Epoch Rollover`）**：当 PIM/促销引擎发生任何价格调整或闪购结束时，全局 `Catalog_Price_Epoch_ID` 原子自增 `+1`——无需去 Redis 遍历删除百万条旧向量，所有新查询自动路由至新纪元命名空间，旧价格缓存 **`0 毫秒` 100% 物理失效**（任何未绑定价格纪元或未隔离租户价格本的语义缓存命中直接触发 `HTTP 422 STALE_PRICE_EPOCH_OR_CROSS_TENANT_SEMANTIC_CACHE_HIT_VETO`）！

### Q2：怎么设计一套确定性的“漏斗级联路由（`15% Cache -> 80% SLM -> 5% Frontier`）”，让每笔订单分摊的 AI 推理成本从 `$6.00` 降到 `$0.18` 以下，且绝不被恶意闲聊刷爆账单？
* **商业痛点与无差别高配浪费**：
  让万亿参数的旗舰推理模型去调用 `get_order_status(order_id)` 并复述“您的快递已到达上海转运中心”，就像开着法拉利送外卖一样荒谬。
* **架构师确定性解法（`15 / 80 / 5 Three-Tier Cascade + Margin-Gated Session Token Budget` · `HTTP 403`）**：
  1. **三级确定性流量漏斗**：
     - **Tier 0（`15%` 流量 · `$0.00` 成本 · `<15ms`）**：命中绑定当前 `price_epoch_id` 的边缘语义缓存与高频预设 FAQ；
     - **Tier 1（`80%` 流量 · `~$0.07–$0.15 / 1M Tokens`）**：由微调后的轻量小模型（`Microsoft Phi-4 / GPT-4o-mini / Gemini Flash`）处理全部单步属性过滤、尺码推荐、订单查询与标准加购；
     - **Tier 2（仅 `5%` 流量 · 旗舰推理模型）**：唯有当意图分类器识别到**多约束跨品类方案规划**（如“预算 `$1,500` 配齐一套滑雪装备”）或 **B2B 复杂合同/赔付争议裁决**时，才升级调用旗舰模型；
  2. **会话 Token 成本硬挂钩购物车预期毛利（`Margin-Proportionate Token Breaker`）**：实时统计当前会话累计消耗的推理与接地成本 $C_{\text{session\_ai}}$：
     $$C_{\text{session\_ai}} \le \max\left(\$0.04,\; 0.08 \times \text{Expected\_Cart\_Gross\_Margin\_USD}\right)$$
     对未加购的匿名闲聊会话，一旦累计消耗达 `$0.04`（约 15 轮 SLM 对话），立即自动锁定在极低成本的 `SLM / 规则卡片` 模式，物理阻断旗舰模型调用（越界烧钱触发 `HTTP 403 UNGATED_FRONTIER_MODEL_BURN_EXCEEDING_CART_MARGIN_VETO`）！

### Q3：为什么我们的系统提示词（含 40 个 MCP 工具 Schema 和 20 页商城规范，共 28,000 Tokens）明明一字没改，但在监控后台看到的 `Prompt Prefix Cache` 命中率却是 `0%`？
* **商业痛点与前缀缓存（`KV Cache`）自宫式拼接**：
  大模型的 `KV Prefix Cache` 是严格按 **Token 序列从左到右逐字精确匹配（Exact Prefix Match）** 的！很多工程师写模板时习惯在第一行写：`System: Current UTC Time is 2026-12-08T04:19:01.842Z. User ID: usr_992.`，然后再放 `28,000 Tokens` 的工具定义和商品规范——由于第 6 个 Token（秒数）每次请求都不一样，后面的 `28,000 Tokens` 前缀缓存 **100% 全部报废**！
* **架构师确定性解法（`Canonical Static-First Prompt Compiler & Alphabetical MCP Tool Sorting` · `HTTP 451`）**：
  1. **静态前缀绝对置顶（`Static Prefix First, Dynamic Suffix Last`）**：在 Prompt 编译器中立下铁律——前 `N` 个 Token（`System Instructions -> 安全护栏 -> 按字母序严格固定排序的 MCP Tools JSON Schema -> 静态品类知识库`）必须 **100% 字节级恒定不变**；
  2. **所有动态变量一律下沉至末尾最后 500 Tokens（`Dynamic Tail Injection`）**：将 `current_timestamp`（按分钟/小时粒度对齐而非毫秒）、`user_profile`、`active_cart_state` 与当前用户问题统一放置在最末尾的 `User / Context Suffix` 块中，使 `Prompt Prefix Cache` 命中率瞬间从 `0%` 飙升至 **`92%+`**，输入 Token 成本立减 **`75%`**，首字延迟（`TTFT`）缩短 **`65%`**（任何把动态时间戳/UUID 塞进静态前缀区的代码变更直接触发 `HTTP 451 DYNAMIC_TIMESTAMP_PREFIX_CACHE_BUSTING_BREACH` 阻断发布）！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 商业智能体多模型级联路由与 FinOps 网关选型决策树

```mermaid
flowchart TD
    A["⚡ 企业建设商业智能体多模型级联路由与 FinOps 成本控制面"] --> B{"主力云基础设施与<br/>核心降本诉求?"}
    B -- "微软云企业主力栈 (Azure AI Foundry + PTU)<br/>需 PTU 满载自动溢出 PAYG 与 Phi-4 SLM 级联" --> C["✅ 选型一: Azure AI Foundry Router + Azure APIM<br/>APIM 原生 Token 限流 + Managed Redis 语义缓存 + PTU 削峰"]
    B -- "多云混合部署与开源高可控团队<br/>需按购物车价值动态签发虚拟预算钥匙" --> D["✅ 选型二: LiteLLM Proxy + Redis Vector Cache<br/>100+ 模型统一网关 + 会话级美分预算硬熔断"]
    B -- "全球高并发公网零售 App / 独立站<br/>追求 300+ 边缘节点 <15ms 缓存响应与前缀监控" --> E["✅ 选型三: Portkey.ai / Cloudflare AI Gateway<br/>全球边缘语义缓存 + 自动追踪 Prompt Prefix 命中率"]
    B -- "复杂多步骤导购与采购推理场景<br/>需用机器学习自动挑选能答对的最便宜模型" --> F["✅ 选型四: Martian / Not Diamond Learned Router<br/>毫秒级预测任务难度，将 80% 流量从旗舰模型切至 SLM"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 价格纪元语义缓存、`15/80/5` 级联分流与静态前缀编译端到端架构图

```mermaid
flowchart LR
    subgraph Cache ["1. 价格纪元隔离语义缓存层 (Tier 0: 15%)"]
        C1["复合分区键 (HTTP 422)<br/>Hash(price_epoch_id || tenant_tier)"]
        C2["大促变价秒级推进纪元<br/>0% 旧价格幻觉 & 0% 跨租户串价"]
    end

    subgraph Router ["2. 毛利门禁与多模型级联控制面"]
        R1["购物车毛利预算锁 (HTTP 403)<br/>Session_Cost <= 8% * Cart_Margin"]
        R2["Tier 1 (80% 流量): Phi-4 / Flash SLM<br/>单价 ~$0.07/1M 处理尺码/物流/查询"]
        R3["Tier 2 (5% 流量): Frontier 旗舰模型<br/>仅限高客单跨品类规划与复杂 Saga"]
    end

    subgraph Compiler ["3. KV Prefix Cache 静态前缀编译器"]
        P1["前 28K Tokens 100% 静态固定 (HTTP 451)<br/>系统指令 + 字母序固定 MCP 工具 Schema"]
        P2["末尾 500 Tokens 注入动态变量<br/>时间戳/购物车置底 -> 92% 缓存命中!"]
    end

    C1 --> C2 --> R1
    R1 --> R2 & R3
    R2 & R3 --> P1 --> P2

    style Router fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 价格纪元核验、按购物车毛利级联路由与静态前缀缓存命中时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 买家 / 访客会话
    participant Gate as Agent FinOps 与级联路由网关
    participant Redis as 价格纪元语义缓存 (Managed Redis)
    participant SLM as Tier-1 轻量模型 (Phi-4 / Flash)
    participant Frontier as Tier-2 旗舰模型 (带 KV Prefix Cache)

    User->>Gate: 1. 发起导购对话 (携带当前 Tenant_Tier 与购物车预期毛利 $45.00)
    Gate->>Redis: 2. 检索语义缓存 Namespace = Hash(price_epoch_802 || tenant_tier, HTTP 422)
    alt 命中当前价格纪元高频问答 (15% 流量)
        Redis-->>User: 3a. <15ms 直接返回最新价格纪元合规响应 ($0 Token 成本)
    else 未命中缓存：进入毛利门禁与复杂度路由器 (HTTP 403)
        Gate->>Gate: 3b. 校验累计 Session_Cost ($0.01) <= 8% * Cart_Margin ($3.60)
        alt 常规尺码/库存/物流查询 (80% 流量)
            Gate->>SLM: 4a. 路由至 Phi-4 / Flash SLM ($0.07/1M Tokens) 快速响应
        else 高客单跨品类搭配或复杂合同推理 (5% 流量)
            Gate->> Gate: 4b. 编译 Prompt：前 28K Tokens 固定静态工具 Schema，时间戳置底 (HTTP 451)
            Gate->>Frontier: 5b. 触发 92% KV Prefix Cache 命中 (-75% 输入费 & -65% TTFT, HTTP 409)
        end
    end
```

---

## 📊 四、商业智能体多模型路由与 FinOps 网关四大平台横向选型决策矩阵

| 评估维度 | `Azure AI Foundry Router + APIM` | `LiteLLM Proxy + Redis Vector` | `Portkey.ai / Cloudflare AI Gateway` | `Martian / Not Diamond Router` |
|---|---|---|---|---|
| **核心适用客群** | 微软云企业主力栈与 `PTU` 规模化部署 | 开源自建、多云混合与细粒度预算管控 | 全球低延迟边缘缓存与全链路可观测 | 追求极致任务级模型性价比自动寻优团队 |
| **价格纪元与租户隔离缓存** | `APIM` 策略支持自定义 Header/Epoch 分区键 | **支持自定义 Metadata Filter（精准绑 `price_epoch`）** | 支持自定义 Cache Key 与 TTL 标签驱逐 | 专注模型路由层（需配合外部缓存） |
| **`SLM -> Frontier` 级联与限流** | **原生集成 `Phi-4` 小模型与 `PTU-to-PAYG` 溢出** | 支持按虚拟 Key 实时统计美分花费并自动降级 | 内置条件路由树与多云故障秒级切换 | **基于训练好的难度路由器自动挑选最省模型** |
| **`KV Prefix Cache` 命中率优化** | 原生支持 Azure OpenAI 自动前缀缓存监控 | 自动透传 Anthropic / OpenAI `cache_control` 断点 | 实时仪表盘展示缓存节省美金与 `TTFT` 收益 | 自动适配各模型底层上下文压缩 |
| **官方参考成本 (`official_list_price`)** | `APIM` 基础费 + 模型 Token 费（`Phi-4 ~$0.07/1M`） | **开源版 MIT 免费**；企业版按网关规模订阅 | 免费层 + 企业级按请求量阶梯计费 | 按路由请求量或节省 Token 费用分成 |

---

## 🧪 五、8.4倍 Token 降本/防旧价缓存测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 小模型（`~$0.07/1M`）与旗舰模型（`~$2.50–$15.00/1M`）官方单价及前缀缓存折扣标注为 `official_list_price`；
> - 控制面拦截率与季度推理 FinOps 净节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_agent_finops_cascade_round609_policy` 生成（默认季度大促变价后语义缓存吐旧价赔偿与跨租户泄价、100% 流量无差别调旗舰模型导致 Token 费吃光薄利订单毛利、以及动态时间戳置顶破坏 `KV Prefix Cache` 多付 4倍输入费风险池 `$480,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 100% 调旗舰大模型 + 时间戳置顶破前缀缓存 + 无纪元缓存", "category": "季度旗舰 Token 烧钱倒挂、前缀缓存失效与旧价赔偿 ($K)", "value": 480.0 },
      { "scenario": "2. 仅人工硬写简单分流 (无价格纪元锁与静态前缀排序)", "category": "季度旗舰 Token 烧钱倒挂、前缀缓存失效与旧价赔偿 ($K)", "value": 372.0 },
      { "scenario": "3. 价格纪元缓存 + 80% SLM 级联 + 静态前缀锁 (HTTP 409)", "category": "季度旗舰 Token 烧钱倒挂、前缀缓存失效与旧价赔偿 ($K)", "value": 268.8 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "第五域第 70 篇里程碑：80% SLM 级联 + 静态前缀锁每季净省 $211.2K (-44%)",
    "subtitle": "Quarterly Frontier LLM Overburn, Prefix Cache Miss & Stale Price Hit Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateAgentFinopsCascadeRound609`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · 70TH PILLAR-5 GUIDE: AGENT FINOPS`)** | **价格纪元语义缓存 + 15/80/5 SLM 级联 + 静态前缀锁将季度推理与错价成本压降 44%（净省 `$211,200`）** | 在 `$480,000` 季度成本池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净支出压降至 `$268,800`（`mandate_token = "agent_finops_r609_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: FLASH-SALE EPOCH & 28K PREFIX CACHE`)** | **大促结束秒级推进 `price_epoch_id` 消灭旧价幻觉，并将动态时间戳移至末尾使 `28K Token` 前缀命中率达 `92%`** | 动作判定：`Confirm`（`HTTP 409`），同时将单会话 AI 预算硬锁在购物车预期毛利的 `8%` 以内。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、旧价格纪元/跨租户缓存 `422`、旗舰模型烧穿毛利 `403`、动态变量破前缀缓存 `451`、最优 `409`** | 单元测试 `test_agent_finops_cascade_round609_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `AgentFinopsCascadeRound609PolicyInput` 与算子 `evaluate_agent_finops_cascade_round609_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高编译等级（`451 > 403 > 422`）抢占测试** | 任何在系统提示词前缀区混入动态时间戳或请求 UUID 的构建即便开启小模型分流仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **边缘语义缓存命中 `< 15ms`，`KV Prefix Cache` 命中将旗舰模型首字延迟（`TTFT`）从 `1.8s` 压降至 `0.62s`** | 兼顾极致响应速度与单位订单正向毛利。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 所有高并发公网零售导购、OTA 比价与企业 SaaS Agent；`⛔ Not for`: 无工具上下文的极短文本分类** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【价格纪元（`price_epoch_id`）与租户权限隔离语义缓存 (`HTTP 422`)】** 向量语义缓存的查询键是否已强制拼入 `SHA-256(catalog_price_epoch || active_promo_mask || tenant_price_book_tier)`，确保价格变动或大促结束瞬间旧价格缓存 `0ms` 自动失效且绝不跨租户泄价？
- [ ] **【`15% Cache / 80% SLM / 5% Frontier` 级联与 `8%` 毛利预算锁 (`HTTP 403`)】** 是否已将 `80%` 的尺码、物流、属性问答分流至 `$0.07/1M` 级轻量小模型（`Phi-4 / Flash`），并将单会话累计推理费用硬锁在购物车预期毛利的 `8%`（匿名未加购会话 `<=$0.04`）以内？
- [ ] **【静态前缀置顶与 `MCP` 工具字母序固定编译 (`HTTP 451`)】** Prompt 编译器是否已强制将所有动态变量（时间戳、用户 ID、购物车 JSON）移至提示词最末尾的 `Suffix` 区，并对 `MCP` 工具数组按工具名固定排序以保持 `>90%` `KV Prefix Cache` 命中率？
- [ ] **【`PTU` 预留吞吐量优先与多区 `PAYG` 弹性溢出】** 核心生产流量是否优先路由至已包月预付的 `Azure OpenAI PTU` 端点，仅在队列深度达阈值或返回 `HTTP 429` 时毫秒级无感溢出至按量计费（`PAYG`）端点？
- [ ] **【工具返回结果（`Tool Output JSON`）字段裁剪】** ERP / 商品搜索工具返回给大模型的 JSON 载荷是否已在网关层剔除无关的内部审计字段、冗长 HTML 样式与空值属性，将单次工具响应体积压缩 `70%+`？
