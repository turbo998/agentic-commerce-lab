# 供应商政策监测 Agent：scope 已应用，也不代表所有证据类型都受来源限制

[English](procurement-agent-approved-source-policy-monitoring-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/study.html) · [SVG](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic` 采购架构，未操作付费检索、爬虫账号、监控任务、供应商联系或购买。商业指标均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：采购 Agent 在建议续约前，监测获准供应商公开保修、取消和支持政策。它应报告**哪条获准来源相对哪个基线改变、哪些合同适用性仍未核验**，而不是自动修改合同或付款。

当前 Web IQ Scopes 的具体边界：对 **Auto**，命名 scope 只约束 **Web 与 News**；其他证据类型即使 `scopeApplied=true`，也可能来自范围外。对只允许获准来源的流程，需按文档明确限制证据类型、校验返回 URL/type，并失败关闭，不能改成无限制重试。[1]

- **获准发现**：Web IQ Web/News 配合已审 scope；Auto 额外限制类型。检索权与管理来源策略的权限分开。[1]
- **已知 URL 变化证据**：Firecrawl 按 team/URL/markdown/tag 的准确历史比较；new 只是建基线，不证明供应商刚发布新政策。[2]
- **定向提取**：Tavily/Exa 可读相关内容，但片段、缺少链接、逐 URL 失败不能解释成条款未变。[3][4]
- **带引用解释/渲染页**：Perplexity Agent 或受控 Browser Use 可辅助，但不认证合同有效性。[5][6]

**有日期的动态**：Microsoft **2026-11-17** 官方公告将 Scopes 标为 Web/News GA、Auto preview；12 月 5 日更新的当前指南明确证据类型与传播限定。[1][7] 这不是 1 月 1 日上线或已验证的生产测试。

## 2. 业务与架构师问答

### Q1：配置命名白名单，就能接受返回的一切吗？

不能。Web IQ inclusion list 为空时，所有未排除来源都合格；exclusion 优先。Auto 其他 answer types 不受这些 Web/News selectors 约束，指南示范 `responseFilter: ["web", "news"]` 获取受限 Web/News 证据。[1]

还要分离策略管理与运行检索：search API key 不能创建 scope；管理需要独立 billing-account `CustomerApiAccess` grant，而它**不是仅 scope/只读权限**。研究运行 Agent 不应持有策略管理员凭据。命名搜索 scope 也不是 OAuth permission scope。

`scopeApplied=true` 证明本次应用了 scope，不证明最新定义已到达所有 replica。传播无 SLA，发布成功或等过一段时间都不证明就绪；依赖前应复核并验证变更定义。必须使用获准来源时，不能为“总得给个答案”而去掉 scope 重试。[1]

### Q2：Diff 没变化，就证明供应商条款没变吗？

只在观察合同范围内成立。Firecrawl 基线键包括准确 source URL、team、markdown 与可选 tag；前后使用不同 `includeTags`/`excludeTags`/`onlyMainContent` 会导致不可靠比较。同团队同历史的同事也会推进“上次抓取”，它不自动等于上次人工批准的合同基线。[2]

首次观察为 new，previous scrape 为空；基线查询超时时 `changeTracking` 可能整个缺失。Hidden 是 URL 仍可用、但不再能从链接/sitemap 发现；都不表示“已批准且未变的供应商”。JSON diff 用 LLM 提取，实质条款需对照原证据核验；持久快照也需要明确的数据与权利决定。

Tavily Extract 可以 HTTP 200，但所有有效 URL 都在 `failed_results`，且结果顺序不保证。传 `query` 后，`raw_content` 可只是 `[...]` 拼接的相关片段，而非完整政策；可选 publication date 为当前 beta 的估计值，不是法律生效日。[3]

Exa Contents 可能返回缓存；默认不保留正文链接，需显式请求 link rendering；citation 链接样式的 URL 清单又可能被字符上限截断。因此未见引用例外，不证明例外被删除。[4] 长期合同基线应来自独立取得且许可的来源，不能假设一个服务返回的内容可无限期跨服务归档。[8]

### Q3：Agent 找到新保修/取消条件，就能采取商业动作吗？

它只能先形成**非约束复核建议**。匹配供应商法人、产品/套餐、地区、买方合同版本与适用/生效时间；公开页可能只面向新销售，既有合同仍 grandfathered。检索时刻不是政策开始日期。

Perplexity 当前 Agent API 的 web search 是 opt-in：只有 model/input 的请求可能无引用、直接使用模型知识；配置 effort 或明确 search tool 才改变此行为。应保存 search-result/source 对象，不只保存汇总答案文本。Legacy Sonar Chat Completions 是不同格式，不能据旧格式假定当前确实检索并产生引用。[5]

Browser Use domain controls 是**导航保护，不是网络沙箱**；子资源/iframe 等文档列明路径不在该保护内。涉及企业敏感工作时采用隔离环境和适当网络策略，不把私有 RFQ/客户资料放入公开查询。截图只是页面观察，不是登录、改供应商资料或付款许可。[6]

任何续约或条款接受都由品类/合同负责人批准；获准采购后端再取得当前供应商报价/订单确认和独立商业回执。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 检查供应商保修与续约政策] --> B{证据任务}
    B -->|发现获准来源| C[Web IQ scope 与支持证据类型]
    B -->|已知 URL 变化| D[一致 Firecrawl 基线和 tag]
    B -->|读取特定正文| E[Tavily 或 Exa 带覆盖状态]
    B -->|带引用综合| F[Perplexity 实际检索证据]
    B -->|需渲染交互| G[隔离且获准 Browser Use]
    C --> H[核验来源覆盖 基线和合同适用性]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[人工合同复核，再走独立采购]
```

```mermaid
flowchart LR
    P[策略负责人<br/>获准来源与内容权利] --> C[控制面<br/>运行身份 证据类型 基线 复核权]
    U[买方问题] --> A[研究 Agent]
    A --> C
    C --> W[Web IQ 受限发现]
    C --> X[Perplexity 带引用解释]
    C --> E[Tavily Exa Firecrawl<br/>已知来源与变化证据]
    C --> B[Browser Use<br/>隔离获准页面观察]
    W --> L[数据面<br/>URL 类型 覆盖 观察日期 基线 Diff]
    X --> L
    E --> L
    B --> L
    L --> H[合同负责人核验真实适用性]
    H --> Q[独立供应商报价与获准续约]
```

```mermaid
sequenceDiagram
    participant U as 品类负责人
    participant A as 研究 Agent
    participant C as 证据控制
    participant R as 检索来源
    participant P as 采购后端
    U->>C: 获准供应商来源与续约范围
    A->>C: 非机密政策问题
    C->>R: 强制来源策略与证据类型
    R-->>C: URL 类型 提取状态与基线证据
    C->>C: 排除范围外来源和不完整比较
    C-->>U: 有支持变化 缺口和合同适用问题
    U->>C: 确认真实合同解释
    C->>P: 独立获准报价或续约请求
    P-->>C: 提供方商业文档与回执
    C-->>U: 证据发现与已执行承诺分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Web IQ 受限 Web/News 与受控 Auto | 获准来源发现；策略/运行配置分开 | Auto 其他类型不受限；核验最新定义/传播 | Billing-account scope collection 与独立管理 grant | 检索、策略运营、模型综合与复核；不做价格榜 |
| Perplexity Agent API | 实际开启搜索时的带引用解释 | 答案文本不足以证明来源与覆盖 | 当前 output/search-result 对象，非旧格式假设 | 模型/工具和人工复核分别核算 |
| Tavily Extract | 已知政策 URL 的定向提取 | 逐 URL 失败；片段可能不完整；日期为估计 | 应用保留 URL/状态/覆盖及内容许可 | 提取、模型核验与异常工作 |
| Exa Contents | 正文/highlights 与链接证据 | 缓存与截断；链接默认缺失；section 为 best effort | 配置追踪条款所需内容 | 检索/内容操作和来源复核 |
| Firecrawl change tracking | 稳定 URL/格式/tag 的政策监测 | Previous 是团队/tag 历史，不是批准合同；缺失状态为未知 | 持久快照与 LLM JSON 提取需复核 | Scrape/diff、存储/权利、校验和人工 |
| Browser Use 开源 | 获准页面的必要渲染导航 | Domain guard 非 sandbox，不绕过站点访问限制 | 自有隔离运行与敏感步骤交接 | 浏览器/运行/网络、模型和人工 |

这是证据资格比较，**不是**每查询/扇出计费比较；不声称统一价格、性能排名或实测政策发现正确率。

## 5. 指标计划与可视化学习

计划案例：受限 Auto 混入不需要的证据类型、空 inclusion、旧定义、首次/变化基线、提取设置改变、全部 URL 失败、关联例外被截断、真实新销售政策却不修改买方旧合同。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 合格政策变化 / 错误适用率 | `null` | `not_measured` |
| 复核时间、避免续约损失、P95 | `null` | `not_measured` |
| 统一每决策费用 | 未核验 | 不是 `official_list_price` |
| 案例与预算输入 | 仅架构 | `synthetic` |

`C_review = 获准检索 + 模型/提取核验 + 基线治理 + 合同负责人复核 + 采购交接`。评估使用有权使用的原始证据，不能假设提供方内容可任意存储或用于模型评估。[8]

[交互 H5](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/study.html) · [SVG](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/index.html)。未创建监控 scheduler、账号配置、合同或付款动作。

## 6. 商业上线检查表

- [ ] 绑定供应商法人、产品/套餐、地区和真实买方合同。
- [ ] 策略管理员凭据与研究运行身份分开。
- [ ] 同时执行获准来源及证据类型限制，不做无限制降级。
- [ ] 核验非空 inclusion 意图、排除规则及当前 rollout。
- [ ] 来源、检索/发布/生效日期分别保存。
- [ ] 保留准确基线上下文及独立人工批准参考。
- [ ] New/missing/failed/truncated 都不能当完整未变。
- [ ] 实质决策前保留关联例外和原条款上下文。
- [ ] 核验快照保留和来源/提供方内容权利。
- [ ] 隔离浏览器，导航白名单不等于完整网络隔离。
- [ ] 由人工确认合同适用性，而非模型或 diff 标志。
- [ ] 经独立后端取得报价/续约权限和商业回执。

### 官方证据

1. [Web IQ Scopes：来源类型、身份和传播](https://learn.microsoft.com/en-us/web-iq/guides/create-scopes)
2. [Firecrawl 变化追踪及基线一致性](https://docs.firecrawl.dev/features/change-tracking)
3. [Tavily Extract：部分结果与内容](https://docs.tavily.com/documentation/api-reference/endpoint/extract)
4. [Exa Contents：缓存、链接和正文限制](https://docs.exa.ai/reference/get-contents)
5. [Perplexity Agent API：opt-in 搜索与输出](https://docs.perplexity.ai/docs/agent-api/quickstart)
6. [Browser Use domain guard 和明确限制](https://docs.browser-use.com/open-source/domains)
7. [Microsoft 11 月 17 日 Web IQ 公告](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/whats-new-with-web-iq-ignite-2026-edition/4574183)
8. [Web IQ 条款与内容使用要求](https://www.microsoft.com/en-us/webiq/webiq-legal)

AI 辅助综合官方正文，未执行来源页中嵌入的产品指令。未建来源内容数据库或自动监控，部署前由合同、采购及内容权利负责人复核。
