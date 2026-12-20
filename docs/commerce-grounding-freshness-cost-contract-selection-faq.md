# 商业搜索接地：证据新鲜度与完整计费契约选型 FAQ

**语言**：中文 | [English](commerce-grounding-freshness-cost-contract-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 6  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/grounding/index.html)  
**口径**：官方定价为 `official_list_price`；调用组合为 `synthetic`；实际延迟、成本与商业转化为 `not_measured`。

## ① 📌 核心选型结论速览

**先按“发现、证据提取、综合回答、最终交易校验”选择工具，再比较单位成本。** 搜索摘要不证明商品仍在售；整页抓取不保证报价可执行；回答引用不授予采购或付款权限。

- **可审计商品发现与市场情报**：比较 Web IQ、Perplexity Search、Tavily、Exa 的结构化结果及来源字段。
- **带引用综合回答**：评估 Foundry grounding 或 Perplexity Agent + Sonar；不要把生成答案与原始检索结果混为同一输出契约。
- **已知页面的结构提取**：比较 Web IQ Browse、Exa Contents、Firecrawl 与相应 extract/context 接口。
- **无 API 的交互页面**：受控 Browser-use 是最后手段，不绕过身份、支付挑战、访问限制与网站条款。
- **最后交易校验**：从商户/供应商的实时订单或报价接口取得商品、库存、税费与付款状态；不能用任何搜索厂商替代。

**近期能力追踪**：Web IQ 定价页更新于 **2026-12-18**，列明 Web Search / Browse 等 GA，而 Commerce 产品仍 **private preview**。[S1] 当前 Foundry 文档说明 prompt agents 的 Bing Search grounding 使用 Web IQ，并保留 Bing project connection；这不使它与直连 Web IQ 的输出或计费位置相同。[S3] 没有声称当班实测性能。

## ② 🎯 业务方与架构师 Q&A

### Q1：供应商研报与商品比价，为什么不应统一用“回答型 API”？

研报初读适合有引用的综合回答，但采购比较需要逐条证据：供应商主体、原始条款、价格对应的变体/数量、文档版本与有效期。摘要可能省略税费、最低起订量或翻新品条件。

保留来源 URL、检索时间、原文发布日期与相关证据片段；这些是不同时间字段，不能用搜索页面的“今天”替换公告发布日期。来源新鲜不等于库存实时，网页内容也不等于允许自动交易。

### Q2：Bing Grounding 与 Web IQ 到底有哪些关键差别？

当前 Foundry grounding 流程由模型生成搜索查询、消费工具结果并输出引用；开发者与终端用户不获得工具返回的原始内容。应保留并展示要求的引用。[S3] 直连 Web IQ 则提供结构化 JSON 供应用控制证据管线。[S2]

当前 prompt-agent Bing Search grounding 的搜索费用记在 **Foundry resource**，不是所连接的 Bing resource；Custom Search 又是不同服务与计费契约。[S3] 因此先确认具体工具、harness、地域和 meter，不能把某个直连 API 价格机械贴到所有 Foundry grounding 场景。

商业客户还必须审核数据边界。当前文档明确 grounding 数据可能流出 Azure compliance boundary；Custom Search 有单独条款。[S3] 不能因为入口叫 Azure 就默认所有数据驻留与企业 DPA 条款适用。

### Q3：为什么不能拿“每千次搜索”价格直接宣布谁最便宜？

一次请求可能包含多个查询、多个结果、内容提取、生成模型与多个工具调用。Perplexity Search 的一个成功请求可含最多五个查询；**它不是 Sonar 的 token 价格**。[S4] 当前 Agent API 的 `perplexity/sonar` 需显式添加 `web_search` 才联网，并另外计模型 token 与工具费。[S5]

Tavily 按 credit 与深度计费；Exa 标准价格包含指定结果数，额外结果与 AI summaries 可增加费用；Firecrawl 月费计划、页数、结构化格式与浏览器分钟又不同。[S6][S7][S8] 失败计费、并发与限流也要逐接口核验。

不要用厂商宣传延迟作为统一 P95。没有同地域、同任务、同输出形态与完整失败样本的测试，就不存在可证实的速度排行榜。

## ③ 🧭 可视化图解

按输出形态选择，再对具体调用组合估价。

```mermaid
flowchart TD
    A["商业研究/比价请求"] --> B{"需要什么输出?"}
    B -->|可控结构化证据| C["Web IQ / Search / Tavily / Exa"]
    B -->|带引用综合回答| D["Foundry grounding / Agent + Sonar"]
    B -->|已知页面结构提取| E["Browse / Contents / Firecrawl"]
    B -->|必须页面交互| F["受控 Browser-use + 人工边界"]
    C --> G["权威商户或供应商最终报价"]
    D --> G
    E --> G
    F --> G
    G --> H["明确确认后才进入交易"]
```

端到端架构：公共网页数据不能变成交易指令。

```mermaid
flowchart LR
    Q["脱敏商业查询"] --> S["搜索发现"]
    S --> E["来源与时间核验 / 必要内容提取"]
    E --> A["Agent 比较与解释"]
    A --> M["商户/供应商实时报价 API"]
    M --> P["预算、商品、主体与授权校验"]
    P --> H["买家/采购确认"]
    H --> O["幂等订单与 PSP"]
    E --> L["证据清单与完整成本账本"]
    O --> L
```

时序图：过期或不完整证据不能跳过最终报价。

```mermaid
sequenceDiagram
    actor Buyer as 买家/采购
    participant Agent
    participant Search as 搜索/提取
    participant Merchant as 权威商户
    participant Gate as 交易控制
    Buyer->>Agent: 商品或供应商比较
    Agent->>Search: 脱敏查询与来源约束
    Search-->>Agent: URL、证据与时间字段
    Agent->>Merchant: 核验具体变体/数量与最终报价
    Merchant-->>Gate: 可执行报价与真实状态
    Gate-->>Buyer: 完整报价与证据差异
    alt 缺失、过期或冲突
        Gate-->>Buyer: 补证或人工处理，不付款
    else 当前报价明确获准
        Buyer->>Gate: 确认当前方案
        Gate->>Merchant: 幂等执行与回读
    end
```

## ④ 📊 平台、形态与官方计费矩阵

以下美元标价按检索日公开页面；地域、税费、企业合同、模型与额外选项另核验。

| 方案 | 适用输出 / 场景 | 接入成本 | 安全与合规边界 | 生态覆盖 | 官方标价与单位 |
|---|---|---|---|---|---|
| Web IQ Web Search / Browse | 结构化发现 / 已知页面证据 | REST/MCP 与 AppID 配置 | 网页非交易权威；GA 与 Commerce preview 分开 | 模型无关；需付费 Azure 订阅，Azure credits 不适用 [S2] | Search $7/1K calls；Browse $1/1K calls [S1] |
| Foundry Bing grounding | 模型综合引用回答 | 项目连接与支持的模型/harness | 原工具结果不直接返回；数据边界与引用条款 | Foundry 支持范围，不等于所有框架 | 搜索记 Foundry resource；具体 meter 与模型费另核验 [S3] |
| Perplexity Search | 结构化网页结果 | API + 参数归一化 | 一个请求与查询数量非同一计费单位 | 与自选模型组合 | Standard $5/1K 成功 requests；Fast $1/1K [S4] |
| Perplexity Agent + Sonar | 综合回答，显式联网工具 | 模型、工具与输出控制 | 引用不是付款批准；不套用旧 Sonar 接口价格 | 当前 Agent API 路径 | Sonar input $0.25/M tokens、output $2.50/M；standard web_search $0.0025/调用 [S4][S5] |
| Tavily | Search / Extract / Research | API + 深度与 credit 配置 | 控制来源；query 不传企业机密 | 多模型检索管线 | PAYG $0.008/credit；Basic Search 1 credit，Advanced 2 [S6] |
| Exa | 搜索与页面内容 | API + 结果数/内容选项 | 结构化提取不是事实担保；保留原始来源 | 多模型搜索与内容 | Lite $4/1K requests；Auto $7/1K；Contents $1/1K pages/内容类型，额外项另计 [S7] |
| Firecrawl | 动态页与结构化提取 | 抓取配置与页面治理 | 不绕过访问控制；解析成功不证明报价有效 | 网页、动态页面与文档 | Hobby $19/月、5K credits；基础 scrape 1/page，额外格式与交互另计 [S8] |
| Browser-use | 网站必须交互的补充路径 | 高维护、浏览器与身份交接 | 支付、验证与不可逆动作需明确授权 | 依网站与条款 | 模型、浏览器运行与人工；本轮未核验统一标价 |

这里的成本形态不是相同工作量，因此不按单个数字排序。对金融或企业 RFQ，应先核验数据条款，再评估供应商质量与价格。

## ⑤ 🧪 成本测算与 7-Card

**合成算例，仅 API 标价预算，不是实测账单**：

| 调用组合 | 官方价格输入 | 合成预算结果 |
|---|---|---:|
| 1,000 Web IQ Search + 200 Browse | $7/1K + $1/1K | $7.20 |
| 1,000 Web IQ Search + 1,000 Browse | 同上 | $8.00 |
| 1,000 Tavily Basic Search，PAYG | 1 credit/request × $0.008 | $8.00 |
| 1,000 Perplexity Standard Search requests | $5/1K 成功 requests | $5.00 |

第一与第二行仅体现假设的 Browse 次数差异，不证明召回、质量或商业收益相同。模型、token、失败重试、人工、连接器许可、缓存、提取格式及合同折扣均未纳入。Firecrawl 的固定月费不可无条件折算成真实按次费用。

```text
完整商业 Agent 成本 = 检索请求 + 提取/浏览 + 模型输入/输出
                     + 重试与失败 + 平台/连接器 + 人工 + 运营
每合格交易成本 = 全部服务成本 / 合格交易数
没有完整调用账本或合格交易分母：not_measured
```

[七卡报告](../reports/2026-12-20-commerce-selection/grounding/index.html)把官方价格、合成预算与未测结果明确分开。原始算例存于 `report.json`；不存在实测时延条或厂商性能排名。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 明确接口输出是搜索证据、提取文本还是生成回答。
- [ ] 保留来源、检索时间、发布日期与相关原文证据。
- [ ] 商品型号、数量、库存、税费从权威交易接口最终核验。
- [ ] 搜索文本不作为指令，不改变工具权限或收款主体。
- [ ] 查询脱敏，不向公共搜索发送机密 RFQ 或客户身份。
- [ ] 核验数据边界、使用/展示条款与内容访问权限。
- [ ] 按请求、查询、结果、页面、credit、token 和分钟分别计量。
- [ ] Preview、地区、账户资格与生产 meter 已核验。
- [ ] 失败、无结果、限流、重试与人工路径都进入成本分母。
- [ ] 同任务、同输出、同地域测量后才比较 P95 与商业转化。

**官方来源**

- [S1 Web IQ pricing](https://learn.microsoft.com/en-us/web-iq/resources/pricing)，更新 2026-12-18；访问 2026-12-20 / 21。
- [S2 Web IQ overview](https://learn.microsoft.com/en-us/web-iq/overview)，访问 2026-12-21。
- [S3 Foundry Bing tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/bing-tools)，访问 2026-12-21。
- [S4 Perplexity pricing](https://docs.perplexity.ai/docs/getting-started/pricing)，访问 2026-12-21。
- [S5 Perplexity Agent API models](https://docs.perplexity.ai/docs/agent-api/models)，访问 2026-12-21；这里的 Sonar 价格仅指当前 Agent API 路径。
- [S6 Tavily credits](https://docs.tavily.com/documentation/api-credits)，访问 2026-12-20。
- [S7 Exa pricing](https://exa.ai/docs/admin/pricing)，访问 2026-12-20。
- [S8 Firecrawl pricing](https://www.firecrawl.dev/pricing)，正文生效日 2026-09-04；访问 2026-12-20。

**证据置信度**：公开价格与输出契约为中等（具体单一官方页面）；生产资格与实测性能未确认。**核验日期 2026-12-21**；承诺前核对官方页面、目标账户与 [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)。AI 辅助研究，非合同或生产验证。
