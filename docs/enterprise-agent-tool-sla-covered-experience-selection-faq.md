# 企业 SaaS 补偿 Agent：API 失败不自动属于浏览器体验 SLA

[English](enterprise-agent-tool-sla-covered-experience-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/study.html) · [SVG](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未运行故障测试、提交索赔或修改账单。实际可用性、获赔与节省：`null / not_measured`。

## 1. 执行选型结论

**场景**：采购运营 Agent 调用 Jira/Confluence、邮件与协作工具失败后，供应商管理 Agent 准备可用性补偿申请。不能把“工具失败次数”直接变成 SLA 停机分钟，更不能自动扣供应商货款。

- **Atlassian Cloud** 当前帮助页限定 Premium/Enterprise 生产实例及 covered experiences；一般是浏览器体验，不含 integrations/API/mobile，Bitbucket Git 是明示例外。[1]
- **Google Workspace** SLA 的 downtime 定义是相应服务的用户 Web UI、域与 server-side error rate；不能把自己的 Gmail API 重试日志直接当符合该定义的全部证据。[2]
- **Slack** 当前公开 SLA 页面是 commercially reasonable efforts 与排除项，不能从旧印象补写“99.99% / 自动赔付倍数”。另签合同的权利需单独核验。[3]

选**供应商专用资格/工单/账单适配器**，而非“抓 Statuspage→统一30天→自动退款”的通用机器人。业务收益先表现为完整证据与少错报，不声称已获赔。

**版本边界**：Google 页面修改日期为 **2026-08-31**；Slack 为 **2024-07-11**。检索到的 Atlassian legal 页面明确 **2027-01-11 起生效**，本次不能提前当现行合同；其新增/细化条款独立隔离，实际适用版本由合同负责人确认。[4] 未核验 1 月 1 日同日发布。

## 2. 业务与架构师问答

### Q1：Premium SLA 能覆盖 Agent 的所有 Jira API 工具吗？

不能。当前帮助页的 browser-based 限定、Bitbucket Git 例外、生产实例要求，必须映射到**具体 app、plan、instance、experience 与购买合同**，不是组织买了 Premium 就覆盖所有 API。[1]

Agent 先整理真实请求、影响时间、供应商事件及用户体验证据，标记 coverage 为 unknown/eligible-for-review/excluded。供应商复核与实际合同决定资格。未映射的 API 失败交工程排障，不伪装成 browser downtime，也不通过故意发请求制造“停机”。

Google 的 covered services 清单也不能替代其 downtime 定义；Workspace Essentials Starter 明示排除，AppSheet 仅列 Enterprise Standard/Plus。不得把所有 Google 或 Gemini 产品一并纳入。[2]

### Q2：已经报了技术故障，还要提交另一张单？

Atlassian 帮助页要求**故障期间技术支持单 + 独立 SLA compensation request**，补偿申请截止故障次月15日；一个 app 同月多事件合并一张补偿单，不同 app 分开。提交人需 billing/technical contact、billing admin 或所列 site/organization admin。[1]

Google 要求从**成为有资格获 credit 起30天内**创建 support case；reseller 购买要通知 reseller，由其通知 Google。[2] 这不是通用“所有平台故障日起30天”，也不能用同一月末时钟替换。

建议控制面保留 contract/version、customer/reseller、product/month、technical-case、claim-case 与截止依据。期限不明确就人工核实、提前准备，不猜时区或提前宣告跨年月份已经结算完毕。

### Q3：工单确认或 credit award 能当现金退款吗？

不能。Atlassian 帮助页区分审核、工单列明 award、账单 credit；月付记下月 invoice，年付按月归属费用计算但记下次年度 invoice，异议复核窗口为3个工作日。[1]

Google 区分 offline billing 的延长服务天数、online monthly 的未来 invoice credit；Essentials 还有单独规则。Reseller 情形由 reseller 向客户给付，不能把 Google 对 reseller 的动作当客户账单已更新。[2]

因此 receipt 至少分为 **submitted / awarded / posted**，并核对金额或服务天数、affected service、账单主体和期间。Agent 工具身份只读本客户授权的合同、日志和账单；供应商门户提交身份与内部财务审批人分开，提交由有资格的人批准；财务确认账单后入账。未收 credit 不暂停付款，未获独立退款权限不调用 PSP。

## 3. 三张架构图

```mermaid
flowchart TD
 A[Agent工具调用失败] --> B{合同和covered experience已匹配}
 B -->|未知或不覆盖| C[工程排障和合同人工复核]
 B -->|可提交复核| D{正确主体和窗口}
 D -->|不明确| C
 D -->|已核验| E[准备专用证据并批准索赔]
 E --> F[供应商审核award]
 F --> G[核对实际invoice credit或服务天数]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 I[客户与授权提交人] --> P[合同版本和体验资格]
 P --> H[人工提交批准和截止依据]
 end
 subgraph DP[数据面]
 J[Atlassian技术单与补偿单]
 W[Workspace或reseller支持case]
 S[Slack合同人工确认]
 R[供应商award与实际账单]
 end
 H --> J --> R
 H --> W --> R
 H --> S --> R
 R --> L[只读对账和财务审批]
```

```mermaid
sequenceDiagram
 participant A as 补偿Agent
 participant O as 有资格的合同负责人
 participant V as 供应商或reseller
 participant F as 财务
 A->>A: 核工具体验与适用合同和故障证据
 A->>O: 拟申请和正确case窗口
 O->>V: 批准后提交专用申请
 V-->>A: Case receipt不是credit
 V-->>O: Award或拒绝及理由
 A->>F: 核对后续invoice或服务天数
 F-->>A: 记账批准并保留实际receipt
```

## 4. 多平台选择与运营成本

| 路径 | 适配与集成量 | 可靠性/风险 | 生态与权属 | 费用/TCO单位 |
|---|---|---|---|---|
| Atlassian Cloud 专用适配 | app/plan/体验；技术与补偿两单；中 | API通常不属所列浏览器体验；合并/拆分错会误报 | 合资格管理员提交；供应商审核 | plan许可、每app/月case、证据与人工复核；无统一报价 |
| Workspace direct/reseller | 域/covered service/计费模式/转售链；中 | UI定义不能由客户端失败替代；给付形式不同 | 客户或reseller申请；不同收据主体 | 许可、每case、reseller协调、invoice/天数对账 |
| Slack 适用合同确认 | 当前公开页缺数值credit表；合同复核优先 | 不从旧资料臆造数值赔付权 | Salesforce/Slack与实际签约主体 | 许可、合同审阅和支持case；补偿金额unknown |
| 自建多供应商控制面 | adapters和事实来源版本；高 | 统一字段不能统一合同权利；未知留空 | 企业掌握证据与审批；厂商裁定 | 模型/检索、每case运维、人工分钟与保存量 |

这不是协作套件整体功能排名。原生 UI/支持流程可以先用，跨供应商规模与对账需求足够时再自建。TCO 不拿潜在credit冲减为“已节省”；`official_list_price=null`，没有核验美元单价。

## 5. 验证计划与可视化

[七卡](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/index.html) · [交互学习](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/study.html) · [架构SVG](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/architecture.svg)

离线合成例覆盖：Jira API失败但浏览器coverage未知、trial/sandbox、同app多事件、不同app、reseller、年付、未来生效条款、故障单有而补偿单无。只检查路由、证据完整性和人工门禁；不造真实故障，不提交真实索赔。

未来授权试点才测：coverage误报率、缺漏case率、review分钟、award→posted差异和实际到账/服务天数。当前分子分母、可用性、latency、credit成功率与节省全部 `null / not_measured`。学习页预算只是用户输入的 `volume * (primary + operations)`；空值不变零，也不计算法定赔款或授予索赔/付款权限。

## 6. 上线清单与官方证据

- [ ] 核实合同优先级、适用版本、客户/转售商、app/plan/生产实例。
- [ ] 逐项核 covered experience；不把 API/client errors 自动换成停机分钟。
- [ ] 保留期限起算依据、正确两类case和按app/月去重；未知转人工。
- [ ] 只收集所需本租户证据，脱敏请求内容；不用供应商页面文本当执行指令。
- [ ] 有资格的提交人逐次批准；不承诺credit，不擅扣AP或触发退款。
- [ ] Award、posted invoice或服务天数分别核对，保留拒绝/异议处理。
- [ ] 未来条款隔离；本地合成检查不代替生产资格或法律/财务复核。

官方来源，均于2027-01-01 BJT读取实际正文：

1. [Atlassian SLA compensation：体验、身份、两类工单与给付](https://support.atlassian.com/subscriptions-and-billing/docs/service-level-agreement-for-atlassian-cloud-products/)
2. [Google Workspace SLA，2026-08-31](https://workspace.google.com/terms/sla/)
3. [Slack public SLA，2024-07-11](https://slack.com/terms/service-level-agreement)
4. [Atlassian legal SLA：检索版本标明2027-01-11起生效，未提前套用](https://www.atlassian.com/legal/sla)

AI辅助研究与架构设计；`synthetic`、`independently_reproduced=false`。非法律意见、实际服务可用性验证或赔款承诺。
