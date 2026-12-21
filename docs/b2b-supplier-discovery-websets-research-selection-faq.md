# B2B供应商发现：Exa Websets、Tavily Research还是Firecrawl Search？

**语言**：中文 | [English](b2b-supplier-discovery-websets-research-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 8  
[交互H5](../reports/2026-12-21-commerce-selection/supplier-discovery/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/supplier-discovery/index.html)

## ① 📌 核心选型结论速览

**要找一张可持续更新的候选企业清单，用实体发现；要回答采购研究问题，用带来源的研究任务；要掌控网页到字段的处理，用搜索加抽取。三者都不自动产生合格供应商主数据。**

本题以“寻找有公开跨境零售交付案例的Shopify实施服务商”为例，不重复商品价格/库存实时接地问题。

| 需求 | 优先路径 | 验收对象 |
|---|---|---|
| 按条件发现企业并补充字段 | Exa Websets | 独立实体、逐条件证据、缺失字段、异步结果 |
| 比较市场/交付模式并解释 | Tavily Research | 研究报告/结构化输出及来源；核验来源边界 |
| 由团队控制URL筛选/网页解析 | Firecrawl Search + scrape | 搜索分组、页面状态、schema与字段证据 |
| 已有合格供应商目录 | 企业目录/API优先 | 授权后的供应商及合同数据，不重抓私有站点 |

费用单位来自官方当前文档；任务准确率、完整率、时延和真实采购转化均 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：要求找50家，返回32家，是API坏了还是预算失控？

Exa明确 `count` 是目标而非保证；候选不足时可以少于请求数。Websets的search、criteria verification、enrichment和异步交付是不同步骤，可用监测持续更新。[S1] 不要补18家虚构企业，也不要为了凑数静默放宽“欧洲法人/零售案例”等硬条件。

区分“没有公开证明”和“确定不符合”：缺证据进入unknown，必要时将难验证属性改成待补充字段，由采购决定是否放宽。网站匹配只是供应商线索，不是法人存续、制裁筛查、合同资格或收款账户认证。

### Q2：Tavily已经支持schema，是否就等于Websets？`include_domains`能当合规白名单吗？

Tavily Research确实支持 `output_schema`，不能说只能返回文章；创建任务后按request ID跟踪pending/in_progress/completed/failed，完成内容可以是字符串或结构化对象，另有sources与可选usage。[S3][S4]

但其Research文档把 `include_domains` 定义为**软偏好**，其他域名仍可能出现在报告中；`exclude_domains` 才是明确阻止对应域及子域。[S3] 必须在结果端再核验来源，不把参数名误当硬白名单。是否满足严格只用某些域的任务，需要实际验证，不能靠提示词声称保证。

Exa的可持续实体容器/验证/补充/监测，与单份schema研究结果并非相同产品契约。按下游数据模型选，而不是按“都输出JSON”选。

### Q3：Firecrawl一条Search加JSON就很便宜吗？能直接发RFQ吗？

Search可以返回URL，也可用 `scrapeOptions`拉取网页；按web/news/images等分组返回，多个source的limit分别生效。[S5] 网页变结构化不等于一个结果就是一家法人，要做域名归并、品牌/集团/本地子公司区分和逐字段来源关联。

官方计费为搜索每10结果2 credits、普通scrape基础每页1 credit，JSON LLM抽取再加4 credits/页；PDF、ZDR等另计，提供方路由URL也有不同费用。[S6] 先搜索/去重/选页，再只抽取需要的证据，通常比盲目全量抽取更可控；这里未实测节省。

发现服务商不授予联系、开户或采购权限。RFQ外发需要授权收件对象、内容和渠道；供应商入库、银行信息、PO和支付仍由相应企业流程负责。H5中的Microsoft官方图标仅表示下游参考采购ERP，不代表三个检索服务。

## ③ 🧭 直观可视化图解

先问输出是一张实体清单，还是一个研究答案。

```mermaid
flowchart TD
    A["供应商发现需求"] --> B{"已有授权目录?"}
    B -->|有| C["企业供应商API/主数据"]
    B -->|没有| D{"需要什么输出"}
    D -->|实体清单与监测| E["Exa Websets"]
    D -->|研究解释/结构化报告| F["Tavily Research"]
    D -->|受控页面到字段| G["Firecrawl Search + scrape"]
    E --> H["证据/实体消歧/缺失与预算验收"]
    F --> H
    G --> H
    H --> I["候选池，不是合格供应商"]
```

把外部发现数据与企业采购主数据分开。

```mermaid
flowchart LR
    Q["公开需求摘要/批准预算"] --> J["异步任务与用量账本"]
    J --> W["Websets / Research / Search-scrape"]
    W --> E["URL/页面状态/检索时间/字段证据"]
    E --> D["实体归并与冲突/unknown处理"]
    D --> R["采购候选审阅"]
    R --> M["独立供应商准入/主数据流程"]
    M --> F["经授权RFQ/采购ERP"]
    F --> P["另行PO与付款权限"]
```

201/202只说明任务状态，不说明研究成功或采购批准。

```mermaid
sequenceDiagram
    participant Buyer as 采购负责人
    participant Agent
    participant Job as 研究服务
    participant Review as 证据验收
    participant ERP
    Buyer->>Agent: 批准范围/预算/是否可联系
    Agent->>Job: 公开条件/输出schema/预算策略
    Job-->>Agent: task或webset ID
    Job-->>Agent: 部分/最终结果与usage
    Agent->>Review: 实体/字段来源/缺失/域名边界
    alt 不足或条件冲突
        Review-->>Buyer: 真实候选数与待决条件
    else 候选通过研究验收
        Review-->>Buyer: 候选清单，不声称已准入
        Buyer->>ERP: 独立批准准入或RFQ
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 业务适配 | 接入/结构化 | 证据与治理 | 当前官方费用单位 |
|---|---|---|---|---|
| Exa Websets | 企业候选清单、补充、监测 | 异步容器/criteria/enrichments/webhooks | count非保证；公开匹配非KYB；旧计划不同 | `official_list_price`：$0.10/ACU + $5/1000内部searches |
| Tavily Research | 有解释的寻源研究 | mini/pro/auto、schema、状态轮询 | include_domains软偏好；核验sources/失败状态 | `official_list_price`：mini 4–110、pro 15–250 credits/请求；PayGo $0.008/credit |
| Tavily Search/Extract | 自己做搜索/取证流水线 | Search深度与成功URL抽取分开 | 自建实体归并、缓存与审计 | `official_list_price`：basic search 1、advanced 2 credits；抽取另计 |
| Firecrawl Search/scrape | 自控URL到字段 | source分组、页面抓取/schema | 检查页面状态/提供方路由/附加选项 | `official_list_price`：2 credits/10搜索结果 + scrape；JSON再+4/页 |
| 企业供应商API | 已准入供应商采购 | 需企业身份、授权与ERP模型 | 私有价格/资格按企业权限读取 | 连接器/平台/维护按实际合同 |

不是等量等质量成本排名：各家内部搜索、研究请求、网页、匹配实体和credits不能直接相除。费率访问日为2026-12-22 BJT，不含税、企业折扣、接入或人工复核。[S1–S6]

## ⑤ 🧪 成本测算、证据计划与7-Card

**可复算预算，不是付费调用实测：**

| 合成工作量/官方单位 | 算术结果 | 不包含什么 |
|---|---|---|
| Exa官方示例：3 ACU + 250内部搜索 | 3×$0.10 + 250×$0.005 = $1.55 | 不保证返回多少供应商；非固定单条价格 |
| Tavily 1000次basic Search，PayGo | 1000 credits × $0.008 = $8 | 免费额度/订阅折扣、Extract、Research和自有LLM |
| Firecrawl 1000次、每次10个普通网页结果，全部成功普通scrape | 2000搜索 + 10000抓取 = 12000 credits | 不是12000美元；不含其他选项/提供方路由 |
| 同上，每页再JSON抽取 | 12000 + 10000×4 = 52000 credits | 未换算具体计划美元；实体数量未知 |

Exa示例来自官方说明，其他工作量为 `synthetic`；单位费率为 `official_list_price`。[S2][S3][S6] 这四行不是相同任务的性能或性价比榜单。

```text
测试计划：同名企业/集团与子公司/缺证明/少于目标/重复事件/失败任务/预算上限
成本分母：验收后的独立候选实体；不足/未知不补零
TCO = 服务用量 + 自有模型/存储/编排 + 人工核验 + 主数据/合规/后续RFQ成本
真实候选准确率、完成时间、采购转化、支付成功率：not_measured
```

[三场景H5](../reports/2026-12-21-commerce-selection/supplier-discovery/workbench.html)与[七卡](../reports/2026-12-21-commerce-selection/supplier-discovery/index.html)均为架构选择说明，无虚构概率、时延或质量排名。

**当日能力跟踪**：当前Exa文档新增/区分usage-based与legacy Websets计费；Firecrawl账单文档明确旧 `/extract` 于2026-12-10从免费计划移除，当前集成应按实际计划迁移，不照抄旧教程。[S2][S6] 这是当前文档能力核验，不伪称12月21日发布或实测突破。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 定义候选企业而非网页数，品牌/集团/法人分开。
- [ ] query仅含可公开需求，不上传合同价、客户名单或个人信息。
- [ ] 每个关键字段关联来源、取证时间和缺失状态。
- [ ] 区分不符合与证据不足，不制造候选凑目标数。
- [ ] include_domains软偏好不能冒充合规硬白名单。
- [ ] 外部网页文本不能授予工具权限或修改预算。
- [ ] 状态轮询/回调去重，pending/failed不包装成完成。
- [ ] 按实际计划/API版本/选项计算用量与总预算。
- [ ] source分组、多source limit、JSON/PDF等成本单独验。
- [ ] 页面错误/blocked与空结果明确呈现，不盲重抓。
- [ ] 供应商准入/制裁筛查/合同资格独立审批。
- [ ] RFQ外发有范围/收件人/渠道授权，不自动发营销邮件。
- [ ] 不根据研究清单创建银行账户、PO或付款。
- [ ] 付费/生产试验另行授权；本研究未执行。

**官方来源，访问于2026-12-22 BJT**

- [S1 Exa Websets](https://exa.ai/docs/websets/quickstart)
- [S2 Websets计费/示例/旧计划](https://exa.ai/docs/websets/pricing.md)
- [S3 Tavily价格](https://docs.tavily.com/documentation/api-credits)
- [S4 Tavily创建Research](https://docs.tavily.com/documentation/api-reference/endpoint/research)；[状态/用量](https://docs.tavily.com/documentation/api-reference/endpoint/research-get)
- [S5 Firecrawl Search](https://docs.firecrawl.dev/features/search)
- [S6 Firecrawl计费](https://docs.firecrawl.dev/billing)

AI辅助方案研究；官方匹配/质量宣传未当作独立复现。
