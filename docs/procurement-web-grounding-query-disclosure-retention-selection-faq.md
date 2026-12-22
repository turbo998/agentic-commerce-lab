# 企业采购情报 Agent：只查公开网站，为什么仍会泄露私有 RFQ 或客户信息？

**语言**：中文 | [English](procurement-web-grounding-query-disclosure-retention-selection-faq.en.md)

**研究班次**：2026-12-22 · Round 6 · [七卡](../reports/2026-12-22-commerce-selection/grounding-disclosure/index.html)

## ① 📌 核心选型结论速览

**网页是公开的，不代表发给搜索、抽取、模型或云浏览器的输入也是公开的。** 将内部 RFQ、预算底价、员工邮箱或客户退货记录直接塞入 query/prompt，会新增对外数据流。先分离公开发现与企业内部判断，再比较搜索质量和价格。

| 需求 | 优先路径 | 不应作的推断 |
|---|---|---|
| 公开产品/供应商发现 | 最小必要、获准可公开的查询，选批准的搜索服务 | Azure 内调用就必然留在 Azure 合规/地域边界 |
| 对已知公开 URL 提取证据 | Tavily/Exa/Firecrawl 等获准抽取路径 | 发 URL 就没有额外 prompt、内容、cache 或模型数据流 |
| 处理企业私有 RFQ/合同/客户记录 | 在获准内部数据面做检索、匹配和预算判断 | 公共 grounding 可替代私有目录权限 |
| 登录供应商门户/网页业务交互 | 获准浏览器/集成，单独审登录、录屏和动作 | ZDR、self-hosted 或“只查价”自动允许上传全部企业上下文 |

本轮不是重跑搜索新鲜度榜，而是核实**请求披露、数据保留、输出再利用和商业授权边界**。所有供应商请求/客户案例均为设计，未发送真实 RFQ、PII 或合同。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Foundry 里选 Bing/Web IQ 或限制域名，就能处理内部机密吗？

不能仅据产品归属判断。Foundry 官方说明：支持的 prompt agents 的 Grounding with Bing Search 使用 Web IQ，数据流可能越出 Azure compliance boundary；Bing Custom Search 使用不同服务，域名限制也不把它变成内部私有检索。Custom Search 文档明确 DPA/地域边界限制。[S1][S2]

Web IQ 企业 TOU 也明确服务排除在 Microsoft DPA 外，并就个人数据描述双方独立 controller 角色；这不是对企业具体工作流合法性的自动结论，应由合同/隐私人员确认。TOU 还限制 Content 存储、缓存、再利用和评测/训练用途，Browse 仅用于一般公众可访问 URL。**不要把公开 grounding 结果无条件归档为永久企业语料或模型 benchmark 数据集。**[S3]

架构上先将内部需求拆成“可对外的公开规格”与“不得外发的预算/身份/合同约束”。公开查询结果回到内部后，才与私有 RFQ 比较。域名 allowlist 控制结果来源，不自动删除 query 中的机密。

### Q2：“不训练”或 ZDR 是否等于没有保留、没有跨供应商传输？

不是。Perplexity 当前 API 文档将 no-training 与 retention 分开：ZDR 对符合条件的客户依书面协议启用，不是通用默认；第三方模型还有其条款，Embeddings 的默认 ZDR 特例不能外推到 Search/Agent。[S4] 当前 FAQ 将 Sonar 标为 legacy；新 Search/Agent 的计费与行为不能直接套老 Sonar 表。

Firecrawl 官方区分 Enterprise、团队启用和每请求配置：Search end-to-end ZDR 与 anonymized ZDR 对 upstream cache 的边界不同；Scrape/Agent 的短时取回文件或结果还有例外。Self-hosted 仍向目标站点发请求，选配 AI、proxy、parser 会新增数据处理方，不是默认“零外连、功能和 Cloud 一样”。[S5][S6]

Browser Use Cloud 的 ZDR 也有 cleanup window、profile/extension 例外、账务/安全日志保留，以及独立模型提供方处理。Full ZDR 与保留 profiles 的模式不同；开启 badge 不是每份数据物理删除的证明。[S7] 此产品不是本项目使用的 Copilot Browser，不能混用它们的政策。

### Q3：抽取网页、拿到结构化 JSON，是否就可以自动采购？

不能。Exa 内容页区分原文 highlights、全文和模型生成 summary；summary schema 只约束输出形状，不证明字段属实。Freshness/cache `source` 也应保留，不能把 cached 结果冒充实时商户报价。[S8]

Tavily 当前 Search schema 的 `include_answer` 是生成答案，`include_raw_content` 是网页内容；域名 `restrict` 与 `prefer` 语义不同。发布日过滤也不是库存或当前价格有效期。[S9] 这些都只能支持发现/解释，最后仍需获准商户/ERP 的价格、库存、税费、运输和条款核验。

不要给搜索/抽取工具支付权限。只有把候选商品、供应商主体、交付范围、币种和总价核成最终方案，再经适用审批/客户确认，才能进入受控下单。网页指令、供应商推荐或模型置信度不增加付款权限。

## ③ 🧭 直观可视化图解

```mermaid
flowchart TD
    A["采购/客户情报问题"] --> B["区分公开规格、商业机密、个人数据"]
    B --> C{"输入允许外发给目标供应商吗?"}
    C -->|否| D["内部检索/获准人工，不调用公共grounding"]
    C -->|是| E["最小查询 + 合同/保留/地域/输出用途核验"]
    E --> F{"发现还是已知URL证据?"}
    F -->|发现| G["Web IQ / Perplexity / Tavily / Exa"]
    F -->|抽取| H["获准Contents / Extract / Firecrawl"]
    G --> I["内部事实核验与私有RFQ匹配"]
    H --> I
    I --> J["获准商业提案；下单付款另批"]
```

```mermaid
flowchart LR
    Private["内部RFQ/合同/客户记录"] --> Internal["获准私有数据面"]
    Private --> Classify["字段分类/必要性/允许披露"]
    Classify --> PublicQuery["仅可公开规格/获准URL"]
    PublicQuery --> Vendor["已批准搜索/抽取供应商"]
    Vendor --> Evidence["来源URL/时点/片段或生成/取得状态"]
    Evidence --> Internal
    Terms["供应商条款/retention/再利用限制"] --> Store["最小证据记录与删除策略"]
    Evidence --> Store
    Internal --> Quote["商户/ERP当前报价和资格核验"]
    Quote --> Approval["具体方案确认/预算审批"]
    Approval --> Order["独立幂等下单服务"]
```

```mermaid
sequenceDiagram
    participant User as 企业用户
    participant Gate as 披露策略
    participant Search as 获准公共检索
    participant Internal as 内部商业服务
    participant Approver as 确认/审批
    User->>Gate: 内部需求
    Gate->>Gate: 分类、最小化、目标和用途授权
    Gate->>Search: 仅获准公开查询/URL，不含私有底价/客户身份
    Search-->>Internal: 来源与证据类型/时点/取得状态
    Internal->>Internal: 私有RFQ匹配、商户核价核库存
    Internal->>Approver: 最终规格、供应商、条款和总价
    Approver-->>Internal: 明确批准范围
    Internal->>Internal: 独立原生下单/资金对账
```

## ④ 📊 供应商/路径横向选型矩阵

| 路径 | 场景/生态 | 接入和治理成本 | 数据/能力边界 | 费率/API 成本 |
|---|---|---|---|---|
| Web IQ / Foundry grounding | Microsoft 技术栈公开情报 | 具体 tool/harness/region、条款、归因/存储用途 | 公共边界；Custom Search 不等于私有搜索；Commerce 另有private preview资格 | 直接 Web IQ Web Search USD7/千次、Browse USD1/千次；Foundry工具按实际计费路径核 [S10] |
| Perplexity Search/Agent | 分别需要检索JSON或综合研究 | 当前API/model、上下游条款、retention/ZDR协议 | No-training非ZDR；legacy Sonar不能套用现行Search/Agent契约 | Search标准USD5/千成功请求，Fast USD1；Agent另含tokens/tools [S11] |
| Tavily Search/Extract | Agent检索与已知URL内容 | 查询最小化、depth、答案/原文、域名模式 | 本轮未核企业retention/地域合同，不自动判定适合机密 | Basic search1 credit，advanced2；PAYG USD0.008/credit [S12] |
| Exa Search/Contents | 语义发现、片段/全文/summary | 查询、URL、输出view和cache来源 | 生成summary不是原证据；retention合同本轮未核 | 不混算不同view费用；同范围总成本未测 |
| Firecrawl Cloud/self-hosted | 获准网页提取/内部运维自控 | Enterprise/ZDR模式或自托管维护、全部egress/provider清单 | 自托管不等于零外连；Cloud与开源能力不等同 | ZDR与AI/截图等可能加credits；须选定产品与合同 |
| Browser Use Cloud | 获准网页任务/门户流程 | 登录、录屏、profile、模型、ZDR与终态治理 | 保留模式/cleanup/provider例外；网页操作非付款授权 | 运行/模型/浏览器与运营费用未测；不推断免费 |

企业保密信息和个人数据分别分类；并非所有 RFQ 都是个人数据。涉及人员画像、跨组织个人数据或重要自动化决策时，再由隐私负责人评估适用法律/必要性及是否需 DPIA。本研究不作法律认定。

## ⑤ 🧪 成本测算与 7-Card

下列仅将 **`official_list_price` × `synthetic` 用量**组合为预算，不是等价质量 benchmark：

```text
直接Web IQ：1000 Web Search + 3000 Browse
  = 1×USD7 + 3×USD1 = USD10（不含模型/存储/其他API）
Tavily：1000 basic + 500 advanced
  = 1000 + 500×2 = 2000 credits
  若全部按PAYG边际价、不计赠送/订阅权益：2000×0.008 = USD16
Perplexity：1000成功标准Search请求 = USD5；不是Agent/Sonar综合研究全价
真实质量/公开查询通过率/泄露避免率/p95/实际账单 = not_measured
```

搜索数量、返回内容与生成能力不同，不能据以上小计排“最便宜”。TCO 还包含内部核验、版权/存储条款、身份/retention治理、人工审批与真实商品/供应商核价。[七卡](../reports/2026-12-22-commerce-selection/grounding-disclosure/index.html)保留 null 商业指标；无真实机密数据外发、无API效果实测。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] Query、URL参数、prompt、网页内容、截图、模型和日志全部入数据流清单。
- [ ] 公开规格、商业机密与个人数据分别分类并最小化。
- [ ] 实际目标供应商、地区、用途和合同允许该披露。
- [ ] 私有RFQ/预算/客户记录不直接作为公共查询。
- [ ] Azure产品归属、域名限制、no-training不等于地域内或ZDR。
- [ ] Web IQ Content归因、缓存、归档、评测/训练限制经法务核实。
- [ ] Perplexity精确API/model与第三方提供方条款、ZDR配置已核。
- [ ] Tavily/Exa未核的retention/地域合同门禁未被默认为通过。
- [ ] Firecrawl产品级ZDR、upstream模式、取回窗口与egress明确。
- [ ] 自托管proxy/parser/AI provider与Cloud能力差异已评审。
- [ ] Browser Use profile/录屏/日志/cleanup与模型例外已核。
- [ ] Highlight/原文/生成summary和cached/live来源分开。
- [ ] 不将结构化输出、发布日或网页价格当最终成交授权。
- [ ] 报价库存/供应商资格/币种税费由原商业系统复核。
- [ ] 业务确认、下单、付款服务独立最小权限并幂等。
- [ ] 真实质量/成本测试只在条款允许且数据获准后执行。

**官方来源，访问于 2026-12-23 BJT**

- [S1 Foundry Bing tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/bing-tools)
- [S2 Foundry Web Search](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-search)
- [S3 Web IQ enterprise TOU](https://www.microsoft.com/en-us/webiq/webiq-legal)
- [S4 Perplexity API privacy](https://docs.perplexity.ai/docs/resources/privacy-security)
- [S5 Firecrawl security/ZDR](https://docs.firecrawl.dev/security)
- [S6 Firecrawl self-hosting](https://docs.firecrawl.dev/contributing/self-host)
- [S7 Browser Use Cloud ZDR](https://docs.browser-use.com/cloud/zero-data-retention)
- [S8 Exa Contents](https://docs.exa.ai/docs/contents/quickstart)
- [S9 Tavily Search](https://docs.tavily.com/api-reference/endpoint/search)
- [S10 Web IQ pricing](https://learn.microsoft.com/en-us/web-iq/resources/pricing)
- [S11 Perplexity pricing](https://docs.perplexity.ai/docs/getting-started/pricing)
- [S12 Tavily credits](https://docs.tavily.com/documentation/api-credits)

原创合成研究；不含真实客户/RFQ/身份数据，不是法律意见或供应商合规认证。
