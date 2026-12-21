# 企业财务研报接地：Foundry Web IQ、Perplexity现行API还是原始财报流水线？

**语言**：中文 | [English](business-financial-research-web-grounding-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 16  
[交互H5](../reports/2026-12-21-commerce-selection/financial-grounding/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/financial-grounding/index.html)

## ① 📌 核心选型结论速览

**商业尽调/供应商财务研究先区分“找公开证据”“托管研究答案”和“可复核财报指标”，再比较服务。** 有引用不等于年度/季度、币种、单位、重述版本和指标口径都正确，更不等于可自动授信/交易。

| 需求 | 优先路径 | 验收边界 |
|---|---|---|
| 在Foundry自有Agent中使用公开网页 | Web Search/Web IQ；需限域时配置Bing Custom Search | 公开网络/数据边界与模型费用；非私有ERP搜索 |
| 自有模型，只需要排序网页证据 | Perplexity Search API | snippets非全文；多query共享结果上限；计费非逐query |
| 托管多步研究/结构化财务工具 | Perplexity Agent API + 适用工具 | Sonar旧API迁移、typed output、覆盖/延迟/模型与工具费 |
| 审计可复核的年度/季度比较 | 合法原始财报/公告取证 + 结构化校验 + 模型解释 | 原报告与脚注、期间/单位/定义、来源版本及人工复核 |

未运行付费API或分析真实公司财报；准确率、完整率、时延和业务收益 `not_measured`。不提供投资、授信或税务建议。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：还可以直接按Sonar Pro/Deep Research旧接口和旧报价设计新项目吗？

不能。Perplexity官方说Sonar Chat Completions支持已于2026-09-27结束；同步/stream请求仍通过逐步兼容改写继续工作，旧异步请求不再支持，需转Agent API background mode。[S1] 这不是“所有Sonar模型都消失”。

新Agent API的请求/响应契约不同：`input`与typed `output`，来源在search_results等条目，不能仍只解析 `choices[0]`。官方也允许在新API用特定全名保留Sonar模型，但不能直接复制旧model ID；本篇不抄厂商性能提升宣传为独立实测。[S1]

当前finance_search可取公开公司/ETF等财务市场数据，覆盖依symbol/交易所/地区/数据源，可能延迟、不全或缺失；direct-model配置还要给够运行步骤。[S2] “工具支持财务”不是所有公司、实时价格或每个报表字段必然可得。

### Q2：Search返回日期、Agent返回JSON与URL，为什么仍要财报原文核验？

Perplexity Search返回query相关snippet，不是整页，且没有强制实时取页/控制缓存年龄的参数；未知日期会缺失。[S3] JSON schema约束输出形状，不保证财务口径正确；官方还提醒不要让模型在JSON里生成来源链接，应取工具返回的citations/search_results。[S4]

商业指标至少保存公司/法人、指标定义、财年/季度起止、币种/单位、报告发布/修订时间、来源定位与unknown状态。不能把网页last_updated当财报期末，把季度收入与年度收入直接比较，或把缺值改0。

需要审计时，合法读取原始披露/公司IR文档和适用脚注，记录原文定位/版本，再解释；本班未抓实际财报，SEC开发文档访问403也未被当成已验证API能力。来源不可读则说明证据不足，不制造原文页码或引用。

### Q3：Foundry部署在Azure私有网络，Web IQ就一定不出合规边界吗？限域要另建资源吗？

不是。Microsoft明确web grounding是公开端点，不遵循VPN/private endpoints边界，Web IQ数据可能离开Azure合规边界；Bing Custom Search又有单独条款/DPA与地理边界说明。[S5][S6] 公开财务研究query也不能夹带企业私有合同价、客户名单、凭证或未披露财务数据。

当前general Web Search无需额外Bing project connection；限域Web Search需Bing Custom Search资源/instance配置。Web Search限域GA与**独立**Bing Custom Search tool的preview不能混为一谈。[S5]

Web IQ GA的Web/News/Browse等公开能力也不能扩写为Commerce已GA；官方价格页仍把Commerce Search/Offers/Product Details标private preview。[S7] 这与财务研究公开接地、私有授权RAG和实时交易权威是不同层。

## ③ 🧭 直观可视化图解

按输出责任与取证要求选，不把所有产品叫“搜索模型”。

```mermaid
flowchart TD
    A["企业公开财务研究"] --> B{"输出/控制需求"}
    B -->|Foundry内研究Agent| F["Web Search/Web IQ + 自有模型"]
    B -->|自有模型取网页| S["Perplexity Search + 结果验收"]
    B -->|托管多步研究| P["Agent API + web/finance/fetch工具"]
    B -->|原指标需审计| O["合法原始披露/财报流水线"]
    F --> V["期间/单位/口径/版本/引用核验"]
    S --> V
    P --> V
    O --> V
    V --> R["证据齐备的商业摘要/明确未知"]
    R --> H["重大采购/授信决策另由授权流程"]
```

私有数据不自动进入公开web query。

```mermaid
flowchart LR
    Q["仅公开研究问题"] --> P["公开检索/财务工具"]
    P --> E["真实来源/字段与文档状态"]
    E --> D["原文/脚注取证与版本固定"]
    D --> V["结构化期间/币种/单位/指标校验"]
    V --> L["模型解释与来源引用"]
    C["私有企业数据/访问控制"] --> G["独立授权数据路径"]
    G --> R["批准范围内的最终汇总"]
    L --> R
    R --> H["商业负责人复核，不自动发起资金"]
```

没有真实来源链接或口径冲突时不包装成确定答案。

```mermaid
sequenceDiagram
    participant SA as 业务研究者
    participant Agent
    participant Search as 公开研究服务
    participant Source as 原始来源
    participant Gate as 证据校验
    SA->>Agent: 公司/期间/指标/公开范围
    Agent->>Search: 已最小化公开query与运行配置
    Search-->>Agent: 原结果/来源/usage/缺失
    Agent->>Source: 经许可取必要原文和脚注
    Source-->>Gate: 文档/版本/定位或不可读
    Gate->>Gate: 期间/币种/单位/定义/来源关联
    alt 缺证据或口径冲突
        Gate-->>SA: 明确unknown/不宜比较与复核项
    else 可比且来源充分
        Gate-->>Agent: 已核验的结构化事实
        Agent-->>SA: 引用摘要，非投资/授信指令
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 应用适配 | 接入/结构化 | 合规/证据边界 | 官方单位与TCO |
|---|---|---|---|---|
| Foundry Web Search/Web IQ | 已有Foundry工具治理 | 模型+搜索、citation annotations、可toolbox复用 | 公共端点；限域需配置；不搜私有ERP | `official_list_price`：Web IQ Web Search $7/1000 calls，模型等另计 |
| Perplexity Search | 自有模型/取证流水线 | ranked JSON/snippets、域/日期过滤 | snippet非全文；未知日期不填0；多query共享max_results | `official_list_price`：standard $5/1000成功请求；Fast $1/1000 |
| Perplexity Agent API | 托管研究/多工具财务问答 | typed outputs、web/finance/fetch、schema | 覆盖/新旧API/截断及原来源；厂商质量宣传非复现 | 模型tokens + 各工具invocations；finance_search $5/1000 invocations |
| 原始报告+自有RAG/校验 | 需可追溯财务比较 | 文档解析、单位/期间/版本、人工验收 | 许可/读取权限、重述/脚注与缺值 | 获取/许可、解析/存储/模型与财务复核；未测 |

Web IQ其余访问日标价为Auto $8、Auto Advanced $9、Browse $1/1000 calls；这些不是同样任务/质量的可比模型单价。[S7] Foundry实际search transactions、Agent工具调用和自有LLM账单按实际meter回读。

## ⑤ 🧪 可复算成本、验证计划与7-Card

**合成Search预算**：1000条query，若每5条放一个成功standard Search请求，则200请求×$0.005=$1；逐条1000请求则$5。[S3][S8]

```text
这不是等质量节约80%的实验：
max_results是跨query共享上限，部分query可无结果；
rate limit按query units，计费按成功request，不能混同；
自己的模型/取全文/核验/存储均未包含。
```

finance_search每次工具调用单计费，不保证一个商业问题只调用一次。真实财务研究TCO还包括模型tokens、web/fetch、原文许可/获取、核验、归档与人工。

验证计划覆盖：年度/季度混比、百万/十亿单位、同名公司、修订财报、缺字段、来源不可读、JSON生成假链接、旧Sonar异步、batch结果覆盖和公开query夹带私密信息。商业准确率/完成时间/节约均 `not_measured`。

[H5三场景](../reports/2026-12-21-commerce-selection/financial-grounding/workbench.html)与[七卡](../reports/2026-12-21-commerce-selection/financial-grounding/index.html)为准备度说明，不把厂商benchmark或模型能力宣传当独立结果。

**当日能力跟踪**：本班现读Sonar迁移规则、finance_search范围、Foundry12月17日更新的Web IQ/限域/计费边界。同步兼容不等于旧接口长期原样；Commerce仍private preview。[S1][S2][S5][S7] 这些不是本班当日新发布/真实性能实测。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 区分Search、Agent研究、财务数据工具、原始披露取证。
- [ ] 按现行API/typed response迁移，不复制旧Sonar异步/模型字段。
- [ ] 固定公司/法人、指标定义、期间、币种、单位与报告版本。
- [ ] 来源URL取真实工具结果，不让模型生成假链接。
- [ ] 原文/脚注不可读或缺值时明确unknown，不补零。
- [ ] 页面更新时间不冒充财报期末或真实报价时间。
- [ ] 可延迟/缺失的数据不标为实时、全覆盖或官方授信依据。
- [ ] 公开query不含私有合同/客户/凭证/未披露数据。
- [ ] Azure私网、Web IQ条款、Custom Search条款分别评估。
- [ ] 限域配置/GA/preview与实际账户可用性核实。
- [ ] Search批量计费、query限速、共享结果数分别预算。
- [ ] Agent模型/每工具invocation/原文许可与复核费用全计。
- [ ] 不基于研究摘要自动授信、采购或交易。
- [ ] 付费/真实财务与生产试验另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Sonar迁移](https://docs.perplexity.ai/docs/agent-api/migrate-from-sonar/overview.md)
- [S2 Finance Search范围/费用](https://docs.perplexity.ai/docs/agent-api/tools/finance-search.md)
- [S3 Search语义/多query](https://docs.perplexity.ai/docs/search/overview.md)
- [S4 结构化输出与引用警告](https://docs.perplexity.ai/docs/agent-api/building-agents/shape-output.md)
- [S5 Foundry web grounding比较](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-overview)
- [S6 Web Search工具/边界](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-search)
- [S7 Web IQ官方价格/GA](https://learn.microsoft.com/web-iq/resources/pricing)
- [S8 Perplexity当前价格](https://docs.perplexity.ai/docs/getting-started/pricing)

AI辅助方案研究；未展示未经核验的服务图标，无真实公司财务结论。
