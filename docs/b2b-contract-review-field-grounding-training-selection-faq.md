# 采购合同初审 Agent：有引用和高 confidence，就能比较整份合同、自动签核或训练所有字段吗？

[English](b2b-contract-review-field-grounding-training-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。面向企业SaaS供应商合同/SOW初审的字段证据与处理架构。`synthetic` / 业务 `not_measured`；未上传真实合同、训练模型或提供具体法律意见。

## 📌 核心选型结论速览

**把“材料是否齐全”“字段来自哪里”“是哪种推导”“能否训练”“谁签核”分开。** 采购Agent可以提取通知条款、分类需审项并生成带来源的摘要，但某页有引用不证明补充协议齐全，high confidence也不是合同批准。

Azure Content Understanding（CU）已核`2025-11-01` GA与`2026-06-01-preview`文档：extract/classify/generate字段都可配置confidence/grounding，但**labeled training不支持generate**。不要沿用“生成字段一定没source”或“有source就能训练”的假设。[S1][S2]

Bedrock Data Automation（BDA）须区分文档表示、生成摘要与blueprint匹配。**单blueprint且无fallback时，matcher不运行也固定给1.0匹配confidence**，不是字段100%正确；它不能与CU字段分数横比。[S3][S4]

## 🎯 Q&A：怎样把合同初审变成可复核工作，而不是带引用的错结论？

### Q1：模型找到了主合同的取消条款，就能说“所有材料没有其他取消义务”吗？

不能。建立经业务/法务确认的材料manifest：原件、转换件、版本、SOW/补充协议及适用关系；引用绑定准确文件/结果版本。不能用文件mtime或“最新上传”自行决定法律优先级。

CU的extract是文字原样提取，classify是限定类别，generate可做解释性输出；method省略时可自动决定。字段级`estimateSourceAndConfidence`与全局设置有覆盖关系，extract需相应source/confidence配置，不能只看字段名。[S2]

缺值、无source或部分返回还要核配置、OCR、材料缺口和guardrail warnings；S2明确生成字段可被抑制而提取内容仍可用。**null不是零责任、无自动续约或不存在条款。** Generated source是核查入口，不是律师已确认其解释。

### Q2：用自家合同样本改进后，是否不再留存或运行访问样本，费用也一定更低？

不能混GA与preview。两版都支持labeled document training，但不支持generate字段，且标注不能修好OCR把字符识错的问题。[S1]

Preview优化训练把样本模式提炼进analyzer，不在built analyzer包含标注文档，也不在分析时访问它们；**设计样本仍在Studio项目关联storage**，不是“不存客户合同”。该preview无SLA且不建议生产；组织需单独评审。[S1]

成本也不能只看token减少。S2显示preview自定义analyzer默认带labels会resolve为advanced workflow，走Advanced contextualization rate；应读回resolved workflow与实际账单，不把“少运行样本token”直接当总价下降。

### Q3：AWS BDA返回了JSON、confidence1.0与page，能直接接统一合同证据UI吗？

不能盲接。BDA文档standard output区分representation与生成summary；DOCX会转换PDF，原DOCX页码映射不成立。Sync不支持DOCX，且没有Async JSON+输出的额外crop/CSV/rectified-image文件。要跳原文，保留原件/对应转换件/element引用和权限，不猜Word页码。[S3]

S4的1.0可来自不跑matcher的单blueprint配置；MATCH/NO_MATCH/FALLBACK都要保留。该页表格说fallback score0，但同页FALLBACK示例却写1.0；[封存证据](../reports/2026-12-31-commerce-peer/contract-field-evidence/capability-evidence.json)保留差异，不伪造统一数字或把blueprint分数复制给每个字段。

本轮未将其他AWS产品的per-field explainability接口当BDA已支持证明。必须按具体产品/API输出层级适配，不能因JSON都叫confidence就换成相同语义。

## 🧭 图解：合同材料、字段证据、评审与正式执行

[CU证据/训练交互预检](../reports/2026-12-31-commerce-peer/study.html#contract-field-evidence) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/contract-field-evidence/architecture.svg)

```mermaid
flowchart TD
    A["供应商合同/SOW初审"] --> P["核原件/附件/版本manifest与适用范围"]
    P --> C{"处理需求？"}
    C -->|字段/source与可解释方法| U["CU：配置extract/classify/generate与grounding"]
    C -->|文档表示/blueprint输出| B["BDA：格式/Sync-Async、真实status与source层级"]
    C -->|需改进模板抽取| T["按API/method核labeled training；generate不适用"]
    U --> E["保原文/位置/方法/配置与结果版本"]
    B --> E
    T --> E
    E -->|材料缺/证据缺/推导未核| H["局部观察与人工复核，不下全合同结论"]
    E -->|可复核的完整材料| R["条款初审提案 → 法务/采购签核 → 正式流程"]
```

```mermaid
flowchart LR
    D["原合同/补充协议 + 受控版本"] --> M["完整材料manifest"]
    M --> X["内容/OCR/布局与转换件"]
    X --> F["字段值 + method + source/score"]
    F --> A["Agent：差异/问题/候选解释"]
    M --> A
    A --> H["有证据的法务/采购复核"]
    H --> S["获准签约/ERP流程"]
    F --> L["处理配置/结果/训练与storage审计"]
```

```mermaid
sequenceDiagram
    participant U as 采购/法务owner
    participant A as 初审Agent/适配器
    participant D as 文档服务
    U->>A: 授权的材料集合与审阅范围
    A->>A: 核版本/格式/缺件，匹配真实API能力
    A->>D: 受控文档处理，不放付款/签约工具
    D-->>A: 字段/来源/配置/警告/状态
    A->>A: 区分字面、分类、生成与匹配score层级
    A-->>U: 可定位原文、局部发现与材料/证据缺口
    U->>A: 复核或要求补件，不以confidence代签核
    A-->>U: 只记录已核决定；正式签约/采购另按原生流程
```

## 📊 文档处理与评审架构矩阵

| 路径 | 应用/准入 | 证据/训练边界 | 成本/治理 |
|---|---|---|---|
| CU GA document analyzer | 需schema字段、原文与位置、可解释method | 三种method可估source/score；labeled training不含generate | 核全局/字段设置、OCR/guardrail与实际GA计价 [S1][S2] |
| CU preview优化训练/agentic能力 | 可接受研究评审的特定preview需求 | 不运行访问标注文档不等设计storage无合同；不推荐生产 | resolved workflow可为advanced；token少不直接等总价低 [S1][S2] |
| BDA文档/blueprints | 已有AWS处理/对象存储，需要standard/custom结果 | Docx转换/Sync限制、生成summary与blueprint status/score分开 | Async文件证据、存储权限/转换版本；不合成per-field confidence [S3][S4] |
| 既有CLM/法务流程 + 受控Agent | 组织已管理合同版本/Playbook/签核 | 原生owner确认材料/适用关系与正式决定，提案非签约 | CLM/模型/处理/集成/人工，不承诺全自动法律结论 |

选择的是不同职责：文档API给结构与定位，Agent整理提案，CLM/采购/法务管正式判断与执行，不能互相冒充。

## 🧪 证据质量、人工复核与TCO

测字段值正确性、source绑定正确性、漏附件、错误全合同结论、人工复核与真实业务结果。先评同类字段/完整材料，再比较耗时；不能拿blueprint匹配1.0当跨平台法律准确率。

`C = 文件接入/受控转换 + OCR/布局 + contextualization/模型 + 字段/source metadata + storage/审计 + 复核/补件 + CLM/采购集成`。Preview省运行token的供应商描述不是本商户已测节省。

| 项目 | 状态 / 属性 |
|---|---|
| 真实字段/引用/合同判断质量、P95、复核量与TCO | `not_measured` / JSON `null` |
| GA/preview与BDA行为 | 官方契约证据；未调用/训练 |
| BDA fallback confidence表格/例子差异 | 显式保留，需原生实际payload验证 |
| numeric official_list_price / 最佳平台排名 | 本轮未核 / 不输出 |

[七卡](../reports/2026-12-31-commerce-peer/contract-field-evidence/index.html)与预检只推演字段方法、source/材料状态及训练路径，不上传合同、不捏造bbox/scores，不承担法律意见。

**能力雷达**：跟踪CU两版方法/训练/样本运行机制与resolved workflow，以及BDA fallback的实际confidence语义。API日期/网页更新不当当日首发；未证当日最热/当前账号可用。

## 🛠️ 上线评审 Checklist

- [ ] 材料manifest、原件/转换件、版本与适用关系由有权owner核。
- [ ] 字面extract、限定classify、解释generate明确，不让自动method隐藏语义。
- [ ] 核全局/字段source/confidence覆盖，真实引用缺失不填假页码/坐标。
- [ ] 审核OCR/警告/部分字段抑制，null不当无条款或零义务。
- [ ] 有grounding不等完整材料；局部发现不冒充法律结论。
- [ ] 不对generate套labeled training；标注不能保证修复OCR。
- [ ] Preview无SLA/不建议生产，设计样本storage与runtime使用分别治理。
- [ ] 读resolved workflow核contextualization rate，实际节省另测。
- [ ] BDA DOCX/Sync/Async与产物能力按实际接口，不猜原Word页码。
- [ ] 读取blueprint配置/status与score层级，不把1.0变全字段正确率。
- [ ] 官方文档差异显式记录，不通过统一DTO抹平成成功。
- [ ] 法务/采购签核、合同执行与资金工具保持独立权威。

### 官方来源

- [S1 · CU confidence/grounding、训练、preview样本与限制](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/analyzer-improvement)
- [S2 · Analyzer字段方法/覆盖、resolved workflow与费率层](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/analyzer-reference)
- [S3 · BDA document standard output、DOCX/Sync/Async](https://docs.aws.amazon.com/bedrock/latest/userguide/bda-output-documents.html)
- [S4 · BDA fallback matching与confidence](https://docs.aws.amazon.com/bedrock/latest/userguide/bda-fallback-blueprint.html)

> ⚠️ **2027-01-01核验。** CU引用契约多份官方正文核验，High；实际质量/许可/账单未测，AWS例子差异未替厂商裁定。功能/价格会变，承诺前核[Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)与原生条款。原创 AI 辅助研究，非法律意见或真实合同操作。
