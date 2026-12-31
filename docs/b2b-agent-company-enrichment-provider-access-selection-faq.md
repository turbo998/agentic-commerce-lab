# 企业资料更新 Agent：一个数据平台密钥，不等于可登录客户 CRM

[English](b2b-agent-company-enrichment-provider-access-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/study.html) · [SVG](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未执行enrichment、查询个人资料、接受条款或更新CRM。KPI：`null / not_measured`。

## 1. 执行选型结论

**场景**：采购运营希望更新供应商公司行业、总部国家和集团信息，Agent先形成字段差异，不能凭数据服务接入就改CRM、供应商银行资料或付款主体。

- **Firecrawl Alexandria** 是调用data providers的library，文档明确**不登录用户自己的app账户，也不在其中执行动作**。Team access与credit balance不是CRM授权。[1]
- **Direct Apollo company enrichment** 有endpoint级API key access与`organizations_enrich` OAuth scope；可用domain/website/LinkedIn URL及name辅助匹配。没有必要为仅公司补全发Master key或启用联系人/sequence写权限。[2]
- **Exa Companies & People Search** 用于发现与研究；可混合返回公司/职业profile/招聘等来源。需要跨源结构化结果时是另一个Exa Agent任务，不等于原生CRM已更新。[3]

选**公司级资料读取、provider契约核验、带来源的差异建议、内部批准写入**。本次不研究个人找人/电话/邮件收集，也不以公司profile替代采购资格、合同主体或财务parent关系。

**日期/资格**：Apollo source标记2026-12-01更新；Alexandria company目录标记2026-12-16更新。[2][4] 文档维护不等于同日发布或所有team已开通。未核验1月1日新发布或真实tenant/API执行。

## 2. 业务与架构师问答

### Q1：普通scrape能调用，为什么Alexandria还可能不可用？

Alexandria需要已启用的Firecrawl team；keyless MCP sessions不含该能力。发现tool、查看inputs/response与实际执行是不同步骤。部分provider/options需特定plan或已接受第三方data terms；要求条款时交org admin审阅，Agent不自动同意。[1][5]

同一个`/scrape`名字也不保证总是URL采集：Alexandria是provider/capability执行，不能混入普通URL/formats等参数。`domainTools`匹配contract只是发现，不证明已执行、合资格或已获业务授权。[5]

默认先用获准公司的domain，不传私有RFQ、bank/account资料或个人联系信息。不能为了完成case，遇403就换team、关数据保护设置或未经批准waterfall到另一个provider。

### Q2：通过Alexandria的Apollo和直接Apollo，是同一份权限/响应保证吗？

不是。Alexandria Apollo公司enrich契约描述domain匹配、miss为not_found、部分bulk记录/optional fields可null；要检查实际tool contract与每项error，而不只看最外层HTTP成功。[1][6]

Direct Apollo则用自己的endpoint/OAuth授权和实际account eligibility；文档要求free account使用work email注册，并可能有其他资格条件。其公司记录可含estimated employee counts及parent/subsidiary Apollo IDs；这不是政府registration ID，也不是商户系统的invoice/payment-owner ID。[2]

Provider目录中的质量百分比没有被本研究独立复现，不能当效果指标。Miss/null也不是“供应商不存在/员工为零”。保留原始provider、公司匹配依据与字段时点，冲突交人核；不能把不同来源同名公司自动合并。

### Q3：如何让资料建议安全进入CRM？

Agent工具仅暴露approved company-read能力，CRM写入身份独立；字段级记录旧值、建议值、来源/日期与不确定性，由有权运营人员批准。仅有公司数据许可不等于可以接受新provider条款、公开转载或更新金融资料。

Alexandria还有用owner team key管理自己listing的独立control-plane能力；运行时公司research不应暴露listing管理或其敏感code。[7] 不要因为工具名含read、统一endpoint或“no separate key”就推导安全范围。

内部真正写CRM时核tenant/company/record version与allowed fields，再读回业务receipt。公司层级与供应商资格、合同签署、付款各走原有审批；得到profile或schema-valid研究表不产生这些权利。

## 3. 三张架构图

```mermaid
flowchart TD
 A[更新供应商公司资料] --> B{发现候选还是已知domain补全}
 B -->|发现| E[Exa来源候选与核验]
 B -->|补全| C[已准provider contract和terms]
 C --> D{Team scope plan与数据范围满足}
 D -->|不满足或未知| H[人工或管理员处理]
 D -->|满足| F[读取公司字段并保miss和null]
 E --> G[公司匹配和字段差异]
 F --> G
 G --> I[内部批准CRM写入并读回]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 T[企业数据范围与provider条款] --> A[Agent字段差异建议]
 A --> H[运营人员批准]
 end
 subgraph DP[数据面]
 F[Alexandria已准公司tool]
 P[Direct Apollo company read]
 E[Exa company-source discovery]
 C[内部CRM原生记录]
 end
 F --> A
 P --> A
 E --> A
 H --> C --> R[变更receipt及审计]
```

```mermaid
sequenceDiagram
 participant A as 公司资料Agent
 participant D as 许可数据provider
 participant O as 企业运营人员
 participant C as 内部CRM
 A->>A: 核domain 许可 contract与read scope
 A->>D: 仅获准公司级查询
 D-->>A: 字段 来源和逐项错误或miss
 A->>O: 旧值建议值与匹配不确定性
 O-->>A: 批准特定记录字段变更
 A->>C: 独立授权的受支持写入
 C-->>O: 实际record receipt
```

## 4. 选型矩阵与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Alexandria Apollo公司tool | 已开通team统一provider接入；中 | 实际contract、terms、逐项errors/null；不登录CRM | Firecrawl team与第三方data terms；内部写入独立 | provider执行、匹配cases、复核/保留；不换算credits |
| Direct Apollo | 已有Apollo集成、需endpoint scope；中 | Domain匹配与estimated fields；不保证所有公司/地区覆盖 | 本企业API key/OAuth；公司read不同于CRM动作 | 许可、company calls/records、adapter运营 |
| Exa Search/Agent | 公司候选发现、来源研究/结构化建议；中高 | 来源可混合；schema-valid不等于真实/已批准CRM资料 | Search/Agent能力分别核，引用与数据权另审 | research tasks、来源核验、review与存储 |
| 内部CRM原生更新 | 最后记录修复；中高 | 需tenant、record与field权限、实际readback | 企业业务owner；金融/采购资格不继承 | change cases、审计和运营 |

不将平台credit与另一个provider信用单位或美元直接等同，不做计费扇出比较。`official_list_price=null`；无实测命中率、provider质量、时延或节省。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/index.html) · [学习页](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/study.html) · [SVG](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/architecture.svg)

离线合成例覆盖：team未启用、terms待审、只发现contract、逐项失败、not_found、null估算字段、同名异domain、provider parent ID与CRM层级冲突。只核路由与批准，无外部data执行或内部记录写入。

未来授权试点才测公司错配、字段缺失/冲突、审批时间和actual CRM差异；当前值/分母、率、时延与节省为 `null / not_measured`。预算 `volume * (primary + operations)` 不是真实provider账单；勾选不接受terms或授予CRM权限。

## 6. 上线清单与官方证据

- [ ] 限公司级字段和获准domains，不混个人资料查找或私有金融数据。
- [ ] 查真实provider/capability/inputs/response，发现不等于执行。
- [ ] 核team、plan、terms与数据保护要求；Agent不自行接受条款或换源绕限。
- [ ] 保provider来源、匹配依据、estimated/null/miss与逐项errors，不引用质量宣传为实测。
- [ ] Runtime只读与listing管理、CRM写入分离，敏感key/code不进报告。
- [ ] 人工批准具体record/fields后读回receipt，不自动改变付款/采购资格。
- [ ] 许可、数据使用权与pilot另核；本次无业务/financial API写入。

官方正文检索日期：2027-01-01 BJT。

1. [Firecrawl Alexandria：data provider与用户app边界](https://docs.firecrawl.dev/features/alexandria)
2. [Apollo Direct Company Enrichment：scope与公司字段](https://docs.apollo.io/reference/organization-enrichment)
3. [Exa Companies & People discovery及Agent区别](https://docs.exa.ai/docs/search/data/companies-people)
4. [Alexandria company目录，2026-12-16更新](https://alexandria.firecrawl.dev/categories/company)
5. [Firecrawl Scrapev2 provider/terms错误与domainTools契约](https://docs.firecrawl.dev/api-reference/endpoint/scrape)
6. [Alexandria Apollo公司能力及miss/optional字段](https://alexandria.firecrawl.dev/providers/apollo)
7. [Alexandria listing管理：独立owner control plane](https://docs.firecrawl.dev/features/alexandria-listing)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非provider质量、公司身份、采购资格或真实CRM更新验证。
