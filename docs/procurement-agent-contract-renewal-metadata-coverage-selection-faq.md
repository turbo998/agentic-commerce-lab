# 合同续约 Agent：提醒清单为空，不证明没有即将到期的通知义务

[English](procurement-agent-contract-renewal-metadata-coverage-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/study.html) · [SVG](../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未创建/修改协议、提取字段、报告订阅、提醒、对外通知或续约。商业指标均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：采购 Agent 审查软件/支持合同，决定哪些续约需谈判或终止复核。必须分清**获准合同库存、AI 建议元数据、已复核合同事实、筛选仪表盘结果、内部提醒、对外有效通知**。

Ironclad 文档明确了具体失败边界：若触发字段如 Expiration Date 缺失，该记录**永远不会出现在对应日期触发提醒**中。因此没收到邮件不等于没有续约敞口。[1]

- **Docusign IAM Renewals dashboard**：图表混合已验证/未验证 AI 建议，并有默认续约筛选；用于分流，不当完整已审义务台账。[2]
- **Ironclad AI properties**：核验字段与覆盖；所引 custom-property 路径支持英/法/德和表格单元格提取，不支持跨表格值聚合。[3]
- **Ironclad reminders**：内部用户/权限范围通知，本身不证明已通知合同对手方。[4]
- **自建采购 Agent**：先对账库存和缺字段异常，再草拟有权复核的动作包；既有 CLM 仍为文档/权限记录系统。

**有日期的证据**：Docusign 当前正文标明 **2026-11-20** 更新；Ironclad 元数据复核和续约邮件 recipes 为 **11 月 18 日**，其中 **pilot** 指 Recipes program，不扩大成整个 CLM 产品预览。[1][5] 未核验到 1 月 1 日同日发布。

## 2. 业务与架构师问答

### Q1：仪表盘计算都正确，为什么仍会漏重要合同？

因为 view 只回答对可访问元数据配置的查询。Docusign Upcoming renewals 默认选 Auto Renewal 且 Renewal Notice Date 在未来十二个月；另一续约类型图也依赖 notice date/type。默认筛选不是全部待处理合同的普遍定义。[2]

其指南说明图表是混合已验证/未验证 AI suggestions 的估计值。十五分钟刷新是仪表盘行为，不是提取正确率、完整库存证明或 Agent 时延实测。IAM CSV 报告有 25,000 协议限制，导出需显式核对覆盖，不能认为首个文件含全部合同。[2]

应在获准范围建立覆盖账本：合同/版本引用、必需字段有值或未知、复核状态、适用条款证据、view/filter 命中与责任人。缺日期/type/owner 的合同进入复核队列，不补默认日期，也不因字段空就推断“不是自动续约”。

### Q2：被 AI 标记的续约元数据，等于条款已核实吗？

不是。Ironclad 明确 AI-detectable properties 也可由人工或 launch form 填充；workflow 完成时冻结，而 record 当前元数据可随后经 Extract Metadata 改变。应比较正确 record/version，不能因为统一归入 AI properties 区域就认定来源或人工已验证。[5]

其 custom AI property 指南还分别规定语言、clause/search boundary 与 table-cell 限制。需要多行合并或跨文档 amendment 优先级的续约规则，不会被单元格值提取自动解决。英/法/德支持声明不证明中文提取可用；核验实际产品路径，不静默翻译后保证法律等价。[3]

保留原条款/文档引用、期限单位、通知方向、适用合同/修订与复核结论。Agent 可解释未知并建议复核；法务/合同负责人决定含义、通知方式/对象和期限。修改元数据不修改已签协议。

### Q3：提醒已经发出，公司就保住取消权了吗？

没有。Ironclad reminder 只能发给 Ironclad 用户，接收人只看到有权查看的合同。邮件最多列十五份合同、每份五个 properties，完整清单需打开 Dashboard。[4] 邮件正文既不是全部组合，也不是对外 notice receipt。

Prompt 与 periodic schedule 不同。当前指南警告，每周一次、到期前一天的规则可能漏掉当周稍晚到期合同；还区分 periodic “Nothing to review today!” 与没有 prompt 邮件。[4] 都不证明缺字段合同已被覆盖。

独立获准通知流程还需核验真实协议、签发/通知权限、对手方、方式、时点和投递证据；续约建议则需当前报价、预算和采购批准。Agent 生成提醒、邮件草稿或修正元数据，都不授权这些商业承诺。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 审查合同续约] --> B[核对获准合同库存]
    B --> C{必需元数据和原条款已验证}
    C -->|否| D[缺失或不确定字段复核队列]
    C -->|是| E[应用明确续约通知筛选]
    E --> F{目标动作}
    F -->|内部分流| G[权限内提醒或任务]
    F -->|对外通知| H[法务合同复核方式与权限]
    F -->|续约购买| I[当前报价和预算批准]
    G --> J[记录真实覆盖及后续商业结果]
    H --> J
    I --> J
```

```mermaid
flowchart LR
    D[已执行合同与修订] --> A[Agent 提取与解释]
    A --> C[控制面<br/>获准库存 字段覆盖 来源 复核 权限]
    C --> S[Docusign IAM<br/>建议字段 筛选续约图表]
    C --> I[Ironclad<br/>AI properties 当前 record 提醒 view]
    S --> L[数据面<br/>已审义务台账与缺字段队列]
    I --> L
    L --> R[内部复核通知]
    L --> H[独立法务通知或续约批准]
    H --> B[获准投递或采购后端]
    B --> E[投递 商业文档 支付回执]
    E --> C
```

```mermaid
sequenceDiagram
    participant U as 合同负责人
    participant A as 采购 Agent
    participant C as 覆盖控制
    participant L as CLM 仓库
    participant H as 法务或采购审批
    participant B as 获准商业后端
    A->>L: 读取获准库存 元数据与来源引用
    L-->>C: 记录 建议 筛选与复核状态
    C->>C: 对账缺日期 未审字段和导出范围
    C-->>U: 已审候选与未覆盖合同队列
    U->>H: 校验准确条款和目标动作
    H->>C: 批准通知或续约范围
    C->>B: 独立获准操作
    B-->>C: 真实投递或采购回执
    C-->>U: 提醒覆盖与商业完成分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Docusign IAM renewal dashboard | 既有 IAM 协议组合 | 默认筛选、混合验证状态及导出上限；估计非完整法律台账 | 当前 Agreement Desk/Manager 文档；核验账号能力和权限 | IAM/AI 许可、提取、导出/覆盖复核和合同人工 |
| Ironclad Smart Import / Extract Metadata | 既有 CLM record/workflow properties | 当前 record 不同于冻结 workflow；custom-property 语言/表格/clause 边界 | 所引 custom AI 取决于当前套餐/客户安排 | CLM/AI 合同、文档/properties、校验和异常 |
| Ironclad Contract Reminders | 权限内内部分流 | 缺 trigger property 会遗漏；邮件上限；schedule 语义 | 仅内部 Ironclad 用户及相关管理权限 | Reminder/view 运营、数据维护和人工跟进 |
| 受控 Agent 加既有 CLM | 跨库覆盖和复核队列 | 团队负责库存对账、来源引用和有权动作门 | 保留仓库权限，不授予自主法律解释或采购权 | 模型、连接器、义务状态、复核和通知/采购集成 |

未核验数字厂商费或通用 `official_list_price`。Recipe 中工作量估计不是本次实现时长实测或节省承诺。

## 5. 指标计划与可视化学习

计划案例：缺 Expiration Date、未审 notice date、同协议后续 amendment、不支持 custom-extraction 语言、被筛掉的非自动续约合同、提醒/导出截断、内部提醒送达但未对外通知。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 库存覆盖 / 正确复核义务 | `null` | `not_measured` |
| 错过期限、实际避免支出、P95 | `null` | `not_measured` |
| 统一 USD/contract review | 未核验 | 不是 `official_list_price` |
| 案例与运营预算 | 架构示意 | `synthetic` |

`C_contract = 获准提取 + 元数据校验 + 覆盖对账 + 合同复核 + 获准动作证据`。明确统计缺失/未审记录，不把它们从分母删掉来制造完整覆盖。

[交互 H5](../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/study.html) · [SVG](../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/index.html)。

## 6. 商业上线检查表

- [ ] 定义获准库存及相关已执行版本/修订。
- [ ] 字段缺失不当否定合同事实。
- [ ] 区分建议、人工修改与已人工核实状态。
- [ ] 核验实际提取语言、clause/table 支持。
- [ ] 计算实质 notice date 前复核原条款。
- [ ] 保存明确筛选条件并核对完整导出。
- [ ] 核验提醒触发字段完整及 schedule 适合性。
- [ ] 查看完整权限内清单，不只邮件里的行。
- [ ] 内部提醒与对外合同通知分开。
- [ ] 通知需法务/合同权，续约需采购权。
- [ ] 投递、合同/订单和支付回执独立保留。
- [ ] 覆盖未知不补默认日期，不编正确率或节省。

### 官方证据

1. [Ironclad 续约邮件 recipe 与缺日期警告](https://support.ironcladapp.com/en-us/articles/18170832-use-automated-emails-to-streamline-your-renewals-process)
2. [Docusign IAM 当前 Renewals Dashboard](https://support.docusign.com/s/document-item?language=en_US&bundleId=msb1736279079453&topicId=vir1712251054892.html)
3. [Ironclad custom AI property 资格与限制](https://support.ironcladapp.com/en-us/articles/18170833-set-up-custom-ai-properties-for-smart-import-and-extract-metadata)
4. [Ironclad Contract Reminders](https://support.ironcladapp.com/en-us/articles/18170712-contract-reminders)
5. [Ironclad 元数据复核：当前 record 与 workflow](https://support.ironcladapp.com/en-us/articles/18170816-track-your-ai-labeled-properties-with-metadata-groups-and-matching-views)

AI 辅助综合。Docusign 当前文章及公开折叠章节已用隔离 headless Edge 阅读；旧验证文章不可用，不作为证据。未执行法律通知或合同判断，须有责任的法务/采购复核。
