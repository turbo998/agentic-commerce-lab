# 商业客服 Agent 开启推理模型后：一条消息怎样拆 Credits，为什么有 M365 许可也不一定免计费？

[English](saas-service-agent-reasoning-credits-license-context-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。面向SaaS合同/零售售后客服的执行成本选型，不重述泛化“四平台谁便宜”。`synthetic` / 业务 `not_measured`；未调用真实客服模型、查询租户许可或生成账单。

## 📌 核心选型结论速览

**先核harness（Agent运行框架）、调用身份/触发方式和实际meter，再算feature与模型成本。** Copilot Studio当前standard-harness契约中，适用的托管推理编排同时有feature rate与premium token rate；一条用户消息可触发多次模型调用/多个feature，不是固定“2 Credits一轮”。[S1]

适用metered文本推理的premium为每1000 billed tokens **10 Copilot Credits**。Input计费、cache write作为input计费、output含reasoning计费，cache-read input在此meter不计；不要把这套规则推广到BYOM或其他云模型。[S1]

**M365包含权益取决于条件，不取决于公司买过一些席位。** 员工面对的standard-harness场景、实际持有许可且以该用户认证身份交互、flow的具体trigger等都要核。自主/其他触发flow、CUA与其他harness不能统一套No charge。[S1][S2]

## 🎯 Q&A：怎样把复杂客服能力与可解释预算一起设计？

### Q1：同一个agent在员工演示里几乎不扣费，放网站/改后台触发就能保持吗？

不能。S1的用户订阅许可（USL）包含条件强调B2E、真实licensed用户与认证身份。Agent flow的No charge限定在该用户交互期间通过`When an agent calls the flow`触发；自主事件、其他trigger等按适用标准率，组织里有人持M365许可不够。CUA另有不包含例外；该包含规则也不适用Microsoft Copilot harness。[S1]

S2说明合格使用可在报告中显示non-billed credits；“看到usage”不等“额外收费”，也不等所有usage不收费。应保留harness、channel、actor/identity、trigger与meter标签，再对原生消费/账单，不用maker身份替客户推免单。

测试也分路径：AI tools文档区分topic/action里测试prompt与agent-flow里的prompt/model；不能从“测试面板免费”推导所有flow测试都免费。消费与最终billable/inclusion仍按各自适用契约核验。[S4]

### Q2：怎么计算推理meter，为什么只看最后答案token会严重漏算？

聚合该推理编排及child agents的所有适用模型calls，按本meter的输入定义计算：

`billed tokens = total input（已含cache reads）− cache-read input + total output（已含reasoning）`

`premium Credits = billed tokens × 10 / 1000`

再加准确核实的feature subtotal。Cache write已在input，不再加；reasoning已在output，不再加。不能只算最后一段可见回答，更不能把prompt tools的独立处理行重复纳入该编排meter。

官方**illustrative**例子两次调用累计input92,600、cache read80,000、output1,500，得到14,100 billed tokens与141 premium Credits；feature rates另加。学习者若人为填合成feature subtotal2，算术输出143；这不是对该官方workflow全部feature的恢复，**更不是实际客服整轮账单**。[S1]

### Q3：Credits用完，是整个客服同时停机，还是还能答却不能执行？

要分agent与flow。文档说明新agent-flow runs可因容量不足被阻止，agent仍可能回答不依赖flow的问题；客服还能生成“好的”不证明退货/改订flow实际运行，必须核执行回执。[S1]

预付容量存在适用的125%技术enforcement规则，但这不是批准预算或免费额度保证；PAYG overage配置等改变停机行为，admin关闭/stop-limit又是独立条件。不要把quota grace当硬币种上限或无穷重试资金来源。

BYOM也不是全平台免费：S4明确**BYOM prompt tool**调用按agent action处理，处理费由Foundry模型token计，不额外收同一原生prompt处理credit。该局部规则不是所有BYOM/其他harness的通用报价；路由前匹配实际meter，防漏计/双计。[S4]

## 🧭 图解：计量上下文、模型与商业执行分账

[交互式推理credit拆账](../reports/2026-12-31-commerce-peer/study.html#reasoning-credit-accounting) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/reasoning-credit-accounting/architecture.svg)

```mermaid
flowchart TD
    A["SaaS/零售复杂客服需求"] --> B["核harness、actor/认证、channel、trigger与合同"]
    B --> C{"适用计量路径？"}
    C -->|standard托管metered文本推理| R["feature subtotal + 适用premium billed tokens"]
    C -->|已核USL包含场景| L["对non-billed/实际消费，不把席位当全场景免单"]
    C -->|BYOM/voice/其他harness| P["查专属meter与模型/许可，不套本公式或零成本"]
    R --> D["预算/能力预检与真实flow运行"]
    L --> D
    P --> D
    D -->|执行受阻/未知| H["真实恢复入口，不报已办成"]
    D -->|实际执行有据| E["业务回执与财务状态，非模型回答"]
```

```mermaid
flowchart LR
    U["客户/员工身份与客服诉求"] --> C["编排/许可上下文分类"]
    C --> M["模型calls / child agents"]
    C --> F["feature / flow / prompt工具"]
    M --> T["input/cache-read/output计量"]
    F --> B["原生meter与消费/包含权益"]
    T --> B
    F --> X["原生业务后端执行回执"]
    B --> R["按统一商业结果评TCO"]
    X --> R
    R --> O["运营与预算owner，不伪造节省"]
```

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as 客服/成本控制
    participant M as 模型与平台meter
    participant F as 业务flow/后台
    U->>A: 复杂条款/订单问题
    A->>A: 核适用harness/身份/trigger、批准与预算
    A->>M: 受控推理编排，按需多个calls
    M-->>A: 适用input/cache/output与feature消费
    A->>F: 仅获准商业动作
    alt flow blocked或结果未知
        F-->>A: 原生失败/未决证据
        A-->>U: 准确受阻状态与真实恢复路径
    else 原执行有据
        F-->>A: 独立业务回执
        A-->>U: 只报告已证业务状态
    end
    A->>M: 对账消费/包含权益，不靠回答文本猜费用
```

## 📊 执行/计费路径矩阵

| 路径 | 应用/准入 | 计费事实与控制 | 选型边界 |
|---|---|---|---|
| Standard harness合格B2E交互 | 员工认证、USL与能力/trigger满足 | 适用No charge消费可仍在报告中出现；CUA等例外另核 | 不是外部访客、自主任务或全harness免单 [S1][S2] |
| Standard托管metered客服推理 | 外部/非包含的适用文本编排 | feature +适用premium，cache/model多calls分别核 | 不按用户消息数或最终可见token估全账 [S1] |
| Studio BYOM prompt工具 | 需要自选Foundry模型的具体prompt路径 | agent-action调用与模型处理分开，按S4避免重复原生处理费 | 非全部BYOM/平台功能免费 [S4] |
| Agentforce | Salesforce业务工作流，按所选商业模型 | 公开Flex USD500/100k、标准action20 Flex；另有USD2/conversation选项 | Action定义不同，不把两个计费选项自动相加或与MS credit等价 [S3] |
| 专业代码/Foundry | 需要自管模型/工具与状态、能承担工程运维 | 模型、检索/工具、runtime、治理/人工分别计 | 不能先验报比套件便宜95%或固定每轮价 |

S1通用表basic/standard prompt项抓取同时带response/token文案；S4按具体能力给token/character/image/page等单位。本轮不把这些行强行折成同一编排token率，feature subtotal须按真实meter另核。

## 🧪 可复算成本与证据边界

[费率与封存输入](../reports/2026-12-31-commerce-peer/reasoning-credit-accounting/price-evidence.json)区分`official_list_price`公开计量率、官方illustrative用量与本地合成组合。141是该官方示例的premium分项；143仅是另填合成subtotal2的算术，不证明原workflow只有这些费用。

| 数据 | 状态 / 属性 |
|---|---|
| Copilot feature/premium与Agentforce公开价目 | `official_list_price`，前者为credit计量率不是USD报价 |
| 官方token例子与假设feature组合 | `official_illustrative_not_measured` / `synthetic` |
| 本商家真实calls、续费/转化、P95、消费/账单与节省 | `not_measured` / JSON `null` |
| USD/Copilot Credit、合约折扣与完整TCO | 未核，不以零代缺失 |

学习页只计算已声明的metered standard文本推理：premium可算但feature缺失时，整体仍unknown；四位小数输入与安全整数检查是演示格式限制，非原生billing parser。不得把模型内部内容交给计算器，它只需要计量**数值**。

[七卡](../reports/2026-12-31-commerce-peer/reasoning-credit-accounting/index.html)不画假延迟/成本比较。相同“action”或credit不是跨平台相同任务；需按正确完成的统一商业结果、完整meter和运营成本比较。

**能力雷达**：跟踪当前standard-harness推理meter、缓存计量、包含权益与flow-enforcement分层；官方页标2026年12月更新，不推断为2027-01-01首发或全产品同价。未证当日最热。

## 🛠️ 上线评审 Checklist

- [ ] 先识别harness/model/actor/身份/channel/trigger，再选费率/包含规则。
- [ ] 不把maker或组织部分用户的M365许可当全客服免费。
- [ ] 交互agent-call flow、自主与其他trigger分开；CUA/其他harness例外明确。
- [ ] 聚合所有适用编排/child calls，不仅最终回答。
- [ ] Input已含cache read/write，output已含reasoning，不重复加子项。
- [ ] 缓存免计规则限本meter；BYOM/其他供应商另核。
- [ ] feature subtotal与独立prompt能力按实际单位，不把一个动作/一条消息统一定价。
- [ ] premium已知而feature未知时保留总额unknown；不把缺项填零。
- [ ] Agent能答不当flow已执行，容量/stop/PAYG与业务回执分开。
- [ ] 125%grace不当批准预算；接管/恢复入口不依赖已被封禁路径。
- [ ] 平台credit、USD、席位/承诺、外部模型/工具与运维不混币种或漏算。
- [ ] 官方illustrative算例不当真实模型、商家质量或财务节省实验。

### 官方来源

- [S1 · Copilot Studio standard-harness费率、推理token与enforcement](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)
- [S2 · Standard harness许可与USL包含条件](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing)
- [S3 · Agentforce公开计费模型与Flex价目](https://www.salesforce.com/agentforce/pricing/)
- [S4 · AI tools/AI Builder能力单位、BYOM prompt与测试范围](https://learn.microsoft.com/en-us/ai-builder/message-management)

> ⚠️ **2027-01-01核验。** 已引用清晰契约由多份官方文档核验，High；实际账号/组合账单未测。费率、模型、harness与许可会变，承诺前核指南/账单和[Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)。原创 AI 辅助研究，无实际客服模型或商业动作执行。
