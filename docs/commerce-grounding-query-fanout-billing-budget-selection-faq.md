# 商业搜索预算：一次 Agent 请求，不等于一个搜索计费单位

[English](commerce-grounding-query-fanout-billing-budget-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 2026-12-31 夜班，价格页核验跨至 2027-01-01 BJT。面向商品比价、采购情报和研报采集；无付费供应商调用。场景 `synthetic`、业务结果 `not_measured`；价目数字单独标 `official_list_price`。不是模型 benchmark，也不是旧 Sonar 迁移指南。

## 📌 核心选型结论速览

**预算门禁应约束实际计费维度，而不是把每次用户提问一律记作一个 search。** 多 query 可能只算一个成功请求；一次 tool invocation 也可能再产生抓取、模型、额外结果、格式处理或浏览器存续费用。先归一化单位，再比较方案。[S1]–[S8]

最有操作价值的两个差异：Perplexity Search 一次成功请求可含最多五个 query，仍算一个计费单位；Tavily `auto_parameters` 可自动选 advanced，使一次 Search 从 1 credit 变成 2，显式 `search_depth` 可覆盖自动值。[S1][S2][S3]

**低价成功响应不一定产生可用商业证据。** 搜索无结果仍可能计费；抓到404文档也可能计费。商品型号、市场/币种、取数时间、卖家与可履约条件不齐，就不能进入最终报价；结账仍由商家权威校验，不把证据成本优化变成乱下单。[S1][S6]

## 🎯 Q&A：同为“Search”，为什么账单和有效证据数不同？

### Q1：把五个商品查询合成一请求，是不是天然便宜五倍？

只能说在 Perplexity Search 当前公开规则下，**成功请求单位**可以合并，不能声称业务成本固定缩小五倍。还要看每个商品是否获得独立且合格证据、解析/重试次数、后续内容提取和模型用量。成功空结果也计费；无效请求、限流与上游失败不计该 Search 请求费。[S1]

不要把该规则套到 Perplexity Agent API 的 `web_search` 工具费，或套到历史 Sonar 的旧费率：API 产品、操作与版本必须写入成本记录。Agent API 另计模型token和每次工具调用；此文不重新使用旧 Sonar 数字。[S1]

### Q2：自动深度、更多结果和JSON提取会怎样突破“每次一credit”的预算？

Tavily 自动深度未被显式覆盖时，预留应按允许的 advanced 上限考虑，并回读 `include_usage`，不要事后仍按basic记账。`max_results`、`include_raw_content`、`include_answer` 仍须手动指定；自动参数不是无限制的成本授权。[S2][S3]

Exa 当前 Search 基价包括前10个结果，超出结果另计；`/contents` 按 page 与 content type 计费，text+highlights不是一份内容。Firecrawl Search 按每10结果向上取整，抓结果页、JSON等格式再加费；“能搜索”和“已结构化完整商品报价”是不同工作量。[S5][S6]

### Q3：设了session cap，或者API最终报错，是否就不会超预算？

不能通用推断。Browser Use 的普通 session `maxCostUsd` 覆盖模型与搜索，不含浏览器时间/代理流量，且是调用前检查的soft cap，已开始的调用可超出。断开CDP也不停止浏览器计时；需要真实stop与最终session成本回读。[S7]

Firecrawl 返回404/500文档可照常收取base及选项费；401/403/429有其明确不收base/选项规则，但已经执行的特定扫描等有例外。Perplexity Decisions 的web_grounding在后续整体请求失败时，已完成的搜索/成功URL抓取仍可计费。失败预算必须按**产品与阶段**记录，不用统一 `success=false → cost=0`。[S1][S6]

## 🧭 图解：选择任务层、预留费用、验收证据

[交互场景与显式预算](../reports/2026-12-31-commerce-peer/study.html#grounding-fanout-budget) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/grounding-fanout-budget/architecture.svg)

```mermaid
flowchart TD
    A["商业信息需求"] --> B{"需要哪一层结果？"}
    B -->|发现候选URL/商品| C["结构化Search；核request/query/result单位"]
    B -->|已知URL正文/字段| D["Browse/Contents/Extract；核page/format单位"]
    B -->|多步综合回答| E["Agent路径；模型token+工具扇出"]
    B -->|授权交互必须用浏览器| F["Browser路径；模型+会话时间+流量"]
    C --> G["质量/市场/时效/权限验收"]
    D --> G
    E --> G
    F --> G
    G --> H["合格证据才进入商家实时报价复核"]
```

```mermaid
flowchart LR
    U["用户需求"] --> P["控制面：任务/预算/数据用途"]
    P --> R["按允许参数预留：深度/结果/抓页/格式/会话"]
    R --> X["供应商适配层：不同计费契约"]
    X --> L["用量账本：阶段、原生usage、in-flight预留"]
    X --> Q["证据验收：来源/型号/币种/时间/字段"]
    L --> P
    Q --> M["商家价格库存/条款权威"]
    M --> H["买家批准后才交易"]
```

```mermaid
sequenceDiagram
    participant A as Agent
    participant B as 预算服务
    participant S as 搜索/抓取供应商
    participant Q as 证据验收
    A->>B: 提案：API产品、参数、扇出上限
    B->>B: 已花+并发预留+本次保守预留不得超应用预算
    B->>S: 受限执行，未获准不升级深度/扩站/开新会话
    S-->>B: 原生usage/部分结果/阶段错误
    B->>B: 按真实费用对账，未结算保留pending
    B->>Q: 结果与来源/取数上下文
    Q-->>A: 合格证据或明确缺口
    Note over A,Q: 缺口不是库存为零，也不是购买批准
```

应用层保守预留是设计建议，不是声称供应商cap天然提供严格原子预算保证。

## 📊 六家方案计费与接入矩阵

下列USD数字为核验时公开价目 `official_list_price`，非发票、含税报价或全路径总价。免费额度/合同折扣不用于伪造可比性。

| 方案 | 适合的工作层 / 接入 | 已核计费单位与价目片段 | 风控 / 生态边界 |
|---|---|---|---|
| Microsoft Web IQ / Foundry Web Search | Azure编排下接地；已知URL用Browse | **直接Web IQ API**：Web Search $7/1K calls，Browse $1/1K；Foundry工具用量归Foundry search transactions，不能把整轮等同一次API | general search由Web IQ提供；Commerce Search/Offers/Product Details仍private preview；数据边界需审查 [S4][S8] |
| Perplexity Search / Agent | 原始排名结果 vs 综合Agent分别选 | Search标准$5/1K成功请求；最多5 queries/请求；Agent standard web_search $0.0025/invocation，另计模型 | 同厂不同产品不能混单价；空结果成功响应仍收费；不拿旧Sonar价替新路径 [S1] |
| Tavily | Search + 已知URL Extract；显式预算配置 | PAYG $0.008/credit；basic/fast/ultra-fast 1，advanced 2 credits/request | auto_parameters可能选advanced；usage回读；不是实时可付款报价 [S2][S3] |
| Exa | 语义发现与已知URL内容 | Lite $4/1K requests含10结果；超出每结果$1/1K；contents $1/1K pages/**每content type** | 更多结果/summary/Agent另计，不能只报最低基价 [S5] |
| Firecrawl | Search后抓页与结构化采集 | PAYG $2/1K credits；Search每10结果2credits、向上取整；普通scrape1/page，JSON再+4/page | 错误文档与无文档收费不同；来源权限/条款不因API可抓而消失 [S6] |
| Browser Use | 确需授权浏览器交互的兜底 | 普通cloud browser $0.06/hour，按分钟且最少1分钟；另有模型/流量/搜索 | 普通session cap不含全部费用；遇登录/CAPTCHA/支付敏感步骤交用户，不绕过站点控制 [S7] |

Microsoft规则由2026-12-17/18两份官方文档交叉核验，**对公开单位的证据置信度高**；实际租户费率、税费与总账单未验证。表中没有新旧Sonar迁移性能结论。

## 🧪 有效证据成本、算例与七卡报告

`cost_per_eligible_evidence_set = 全阶段实际成本 / 满足预定义字段与新鲜度的去重证据组数`。分母缺失或零则不算；一次HTTP200、五条query或十个URL都不是分母的自动替身。

以下是**按官方价目推导的synthetic算例**，不是运行账单：Perplexity Search一请求装五query标准费为$0.005；Tavily一条advanced PAYG为2×$0.008=$0.016；Exa Lite实际返回20结果为$0.004+10×$0.001=$0.014；Firecrawl搜索11结果并对11页各做普通scrape+JSON为4+11×(1+4)=59 credits，即$0.118（排除其他选项/特殊路由）。这些任务量不同，**不据此排行谁最便宜**。[S1][S2][S5][S6]

| 项目 | 状态 / 属性 |
|---|---|
| 上述公开单价 | `official_list_price`；封存于价格证据JSON |
| 假设调用数量与计算结果 | `synthetic`，非供应商实际usage |
| 转化提升、合格证据率、付款成功率、P95 | `not_measured` / JSON `null` |
| 最终账单/并发超支/soft-cap超量 | `not_measured`，需获准测试与账单对照 |

[七卡](../reports/2026-12-31-commerce-peer/grounding-fanout-budget/index.html)不画延迟或准确率柱；分别列多query、自动深度、结果数分段与部分失败待测场景。

**能力雷达**：本轮核验当前自动参数与计费条款；Exa官方价格说明博客显示2026-12-22，Microsoft页metadata为12月17/18日。没有证明它们是12月31日/1月1日当日首发或热度第一；不把metadata更新时间当产品首发。

## 🛠️ 商业上线评审 Checklist

- [ ] 用provider/product/endpoint/version记录费率，分清request/query/result/page/format/token/minute。
- [ ] 明确允许的auto/depth/results/contents参数与并发预留，不给模型无限扇出。
- [ ] 记录返回usage与阶段错误；部分失败、空成功与pending账单不补零。
- [ ] 浏览器真实stop，待session成本结算；run成本不冒称全部成本。
- [ ] 合格证据分母先定义并去重；缺失不记库存为零。
- [ ] 搜索证据只用于候选/解释，最终价格库存由商家接口重核。
- [ ] 对外查询与取页用途/版权/地区数据边界通过审查；仅访问获准内容。
- [ ] 模型置信度不放开预算、不跳过买家同意；不绕登录或支付敏感步骤。
- [ ] 价目有核验日期/合同范围；未测不报降本百分比或商业提升。

### 官方来源

- [S1 · Perplexity各API计费单位与价目](https://docs.perplexity.ai/docs/getting-started/pricing)
- [S2 · Tavily credits与PAYG](https://docs.tavily.com/documentation/api-credits)
- [S3 · Tavily Search参数与auto_parameters](https://docs.tavily.com/documentation/api-reference/endpoint/search)
- [S4 · Microsoft Web IQ直接API价目](https://learn.microsoft.com/en-us/web-iq/resources/pricing)
- [S5 · Exa基价、额外结果与content type](https://exa.ai/docs/admin/pricing)
- [S6 · Firecrawl credits、舍入与失败计费](https://docs.firecrawl.dev/billing)
- [S7 · Browser Use会话计费与soft cap](https://docs.browser-use.com/cloud/guides/billing)
- [S8 · Foundry接地选项、数据边界和计费资源](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-overview)

> **价格与Azure能力核验于2027-01-01 BJT。** 条款会变化，正式承诺前核对[Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)及各供应商适用合同。原创AI辅助综合，不是生产成本或模型能力认证。
