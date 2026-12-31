# 价格证据 Agent：请求一小时新鲜度，不等于返回内容最多一小时

[English](retail-agent-price-evidence-cache-fallback-age-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/study.html) · [SVG](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未调用付费检索/采集API或下单。实际价格、新鲜度命中、时延和节省：`null / not_measured`。

## 1. 执行选型结论

**场景**：零售采购/比价 Agent 要求公开商品价格证据“一小时内”，准备给买家建议。这个一小时是**合成企业政策示例**，不是所有商品的有效期，也不是厂商承诺。

- **Exa Contents 当前契约**：`maxAgeHours` 决定何时尝试fresh fetch；若fetch失败，有cache时可返回**任何年龄的latest cached copy**。正数阈值不自动成为返回年龄硬上限。[1]
- **Firecrawl Scrape v2**：`maxAge` 默认2天；`minAge` 是cache-only、不触发fresh scrape，无匹配cache报404。两者不等于一个跨厂商“fresh”开关。[2]
- **历史/当前分开**：Exa `snapshotAsOf` 返回该时点以前最新stored version，不抓live页面；它不证明当时全部实际市场状态。[1]

选**源结果进入商业建议前的新鲜度准入门禁**：保留来源/时间证据与失败状态。新鲜度未知或超标可作为标注的历史背景，不能伪装成当前可执行报价，更不能据此付款。

**版本/日期**：Exa current OpenAPI2.0.0 Contents；Firecrawl endpoint标明v2。未核验1月1日新发布或真实API行为；文档参数不是测得性能。本专题不重做source allowlist、change-tracking或计费扇出比较。

## 2. 业务与架构师问答

### Q1：Exa设maxAgeHours=1，再看HTTP200就够？

不够。文档写明超龄会尝试重抓，但失败可以返任意年龄的cache；忽略fallback就可能把旧价格当当前。[1] 成功取到内容与满足企业新鲜度是两项条件。

省略`maxAgeHours`时已有cache可任意年龄；`-1`只用cache。`0`的文档描述是last60seconds内获取的live内容，不是每个调用者各自重新打开一次商户页面。旧`livecrawl`已deprecated、不能与`maxAgeHours`组合，文档明确不保证freshly fetched content。[1]

逐URL检查statuses与可得provenance：`source`可为cached/crawled，但字段本身不证明完整年龄。`publishedDate`是从HTML估计的**创建日期**，不是本次crawl时间，更不是报价到期。[1] 缺少可信时间就unknown，不用本地retrieved_at替代源内容年龄。

### Q2：Firecrawl maxAge和minAge怎样影响当前/历史任务？

`maxAge`单位毫秒，默认172800000（2天），高于7天会按文档soft-cap限制（lockdown例外）。不能把Exa小时数字原封传进去。[2]

`minAge`仅查cache，文档举`1`为接受任意年龄cache；无匹配返回`SCRAPE_NO_CACHED_DATA`。这不是“至少等一毫秒再抓新内容”，404也不是商品无价或无库存。[2]

若确需历史视图，Exa `snapshotAsOf` 只从stored versions取最新适用版本，date-only按UTC午夜，不是BJT当日收盘；无完整历史就不能重建精确曾经报价。[1]

每种任务固定明确cache/历史契约，参数冲突或未证实优先级需验证；不因结果缺失偷偷放宽策略。Public页面不能访问时保留失败，走获授权的商户原生/人工渠道，不绕过限制。

### Q3：证据足够新，就能向买家承诺价格并买入？

还不能。页面可能是别的地区、币种、税口径、数量/会员条件，库存与运费也可能另计。新鲜内容是观察，不是本买家的binding quote。

建议记录URL、商品/商户上下文、请求cache政策、response source、可核时间、fallback/错误、关键条件与freshness verdict；这些是**应用证据字段**，不是统一厂商响应schema。检索工具身份只读获准公开来源，不把私有RFQ、买家记录或支付数据发给公开采集服务。

控制面可把超龄/unknown结果明确标为背景或送人工；只有原生商户当前报价或获授权销售确认、买家批准与业务工具权限都满足才进入购买。商户quote、订单与付款receipt仍独立，不由缓存命中或LLM信心决定。

## 3. 三张架构图

```mermaid
flowchart TD
 A[公开价格证据请求] --> B{当前观察还是历史snapshot}
 B -->|历史| C[Stored as-of并标注覆盖限制]
 B -->|当前| D[按供应商cache契约获取]
 D --> E{实际来源与年龄可证明}
 E -->|未知或超龄| F[历史背景或人工 不作当前报价]
 E -->|满足本任务政策| G[核商品 地区 币种 条件]
 G --> H[商户当前quote和买家批准]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 Q[买家任务与公开数据边界] --> P[当前或历史及新鲜度政策]
 P --> G[Provenance准入与人工处理]
 end
 subgraph DP[数据面]
 E[Exa Contents refresh与cache fallback]
 F[Firecrawl v2 cache或scrape]
 M[商户原生当前报价]
 O[订单和付款独立receipt]
 end
 P --> E --> G
 P --> F --> G
 G --> M --> O
 O --> A[买家授权与对账]
```

```mermaid
sequenceDiagram
 participant A as 价格证据Agent
 participant C as 内容服务
 participant G as 企业新鲜度门禁
 participant M as 商户或销售
 participant B as 买家
 A->>C: 获准公开URL和明确cache政策
 C-->>G: 内容 status和可得provenance
 G->>G: 检查fallback source与实际时间证据
 G-->>A: Fresh 历史或unknown而非零价格
 A->>M: 仅合资格结果进入当前报价核实
 M-->>B: 本买家商品数量及完整条件
 B-->>A: 独立购买批准
```

## 4. 选型矩阵与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Exa Contents current retrieval | 已知URL、当前观察与provenance；中 | Refresh失败可旧cache；source不是年龄证明 | 应用负责freshness准入；官方API契约 | URLs、获取/核验、人工与保留量；单价未核 |
| Exa stored as-of | 许可允许的历史研究；中 | 最新stored version不等于精确市场快照；UTC date-only | 需明确历史覆盖与使用权 | 历史URL/cases、缺口复核与保留 |
| Firecrawl Scrapev2 | 已知页面提取、明确cache策略；中 | 毫秒单位、默认2天、minAge cache-only；缺cache报错 | 商户站点权限与服务配置分别核 | pages/cases、scrape/证据复核与运营 |
| 商户原生报价/人工确认 | 最后可购买条件；中高 | 仍需买家、地区、库存与总价，不从公开页面补造 | 商户权威业务系统，采购/付款权限另核 | quote/订单、集成与异常人工 |

不复制厂商缓存加速宣传作实测，不以缓存命中率代替业务价值。`official_list_price=null`；本次不比较peer已研究的多查询计费/扇出单位，也没有新鲜度P95或成交提升数据。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/index.html) · [学习页](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/study.html) · [SVG](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/architecture.svg)

合成例覆盖：一小时阈值但fetch失败回旧cache、无source时间、publication date误用、小时/毫秒混用、minAge缺cache、历史date-only、页面fresh但地区不同。只核证据准入设计，不调用检索/采集或商户API。

未来授权试点才测超龄/unknown误放、缺失状态、人工核验时间与最终quote差异；当前值和分母、成功率、时延、节省全为 `null / not_measured`。学习页预算 `volume * (primary + operations)` 不是商品价格或真实账单；空值不变零，勾选不产生付款批准。

## 6. 上线清单与官方证据

- [ ] 定义当前/历史任务、最大允许年龄及合法数据范围，不把政策示例当通用有效期。
- [ ] 核原生参数单位、default、fallback及deprecated字段，不统一为一个fresh布尔值。
- [ ] 逐URL核status/source与可信时间；retrieved_at/publishedDate不替代crawl年龄。
- [ ] 失败、超龄、缺cache或缺历史覆盖保留unknown，不放宽条件补答案。
- [ ] 缓存只作证据；核买家地区/数量/税/库存及商户当前quote。
- [ ] 公开检索不用私有买家/支付资料；不绕登录、付费墙或站点限制。
- [ ] 购买、订单和付款权限/receipt分离；本地合成未证明服务生产行为。

官方正文检索日期：2027-01-01 BJT。

1. [Exa Contents：maxAgeHours fallback、snapshotAsOf与statuses](https://docs.exa.ai/reference/get-contents)
2. [Firecrawl Scrapev2：maxAge/minAge与缺cache错误](https://docs.firecrawl.dev/api-reference/endpoint/scrape)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非真实价格、存货、缓存效果或交易验证。
