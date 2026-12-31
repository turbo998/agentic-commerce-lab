# 零售售后分流：Flow 的 confidence、probability 与退款授权不能混用

[English](retail-flow-evaluation-confidence-vs-transaction-authority-selection-faq.en.md) · [七卡](../reports/2026-12-31-commerce-peer/flow-evaluation-authority/index.html) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 2026-12-31 BJT 核验；面向多语种订单备注、售后请求与商品评论分流。`synthetic` 架构案例，商业结果 `not_measured`；未执行 Flow 或模型调用。不是模型 benchmark。

## 📌 核心选型结论速览

**文本“像退款诉求”只决定去哪个队列，不决定客户有没有退款资格，更不决定能退多少钱。** Shopify Flow 的 Evaluate data 适合规则难以表达的自由文本分类；订单归属、已退款余额、支付状态、退货政策与批准权限仍由确定性服务核验。[S1][S2]

最容易接错的不是模型答案，而是输出语义：Single answer / Score 用 **confidence** 门控；Multiple answers / Yes or no 用 **probability**。Score 的 `score` 在 `answer` 因低置信为空时仍可能返回；直接用 `score` 触发资金动作会绕过原先以为存在的 `answer` 门控。[S2]

**优先级**：明确金额/时间规则用普通 Flow Condition；店内非敏感文本分流用 Evaluate data；跨 CRM/ERP、多步审批再选 Copilot Studio 或专业代码编排。平台选择不能替代后端授权。

## 🎯 Q&A：分类输出如何安全进入商业流程？

### Q1：四种输出能复用一套“分数大于阈值就执行”的代码吗？

不能。Single answer 的 confidence 表示所选答案相对其他选项突出程度，不等于该答案的 probability；其 `probabilities` 总和为 1。字符串 `"None"` 是可配置的有效分类，不是低置信导致的空值。

Multiple answers 是独立判断，各项概率不要求和为 1；读取 `answers_above_minimum` 才能处理所有入选主题，而 `answer` 仅代表其中最可能的一项。Yes/no 是固定选择，不是字符串关键词检索。Score 是有序等级上的位置，`score` 为概率加权位置；不是“0–100%正确率”。[S2]

### Q2：如何避免“高紧急度、低置信”漏掉投诉，又不擅自退款？

分成两个动作域：**服务分流**可将低置信但高紧急度的消息送人工优先队列；**交易执行**必须另有订单身份核验、当前余额、退款上限、原支付轨和批准记录。升级人工不是失败，也不是默许付款。

模型返回空答案、文本本身为空、超限/限流失败是不同情况；都不应默认为“无投诉”或“允许退款”。记录输入类型、阈值配置、动作版本和返回 `model` 标识。Flow 可更换模型且用户不能自选模型；模型变更需重验既有分流质量。[S2]

### Q3：何时从 Flow 升级到 Copilot Studio 或 LangGraph？

店内单步文本判定且允许该外部数据处理，可保留 Flow；跨 Dynamics/ERP 取证、权限不同的多工具与会话需求可用 Copilot Studio。官方 standard harness 的生成编排能自动选择 tools/topics/knowledge，但并不证明选中的资金操作已获业务授权。[S3]

专业代码需要持久审批与自定义恢复时，LangGraph `interrupt()` 可保存 checkpoint 并等待外部输入；生产要 durable checkpointer 与同一 `thread_id`。**恢复会从所在 node 起点重跑，interrupt 之前的副作用可能重做。** 把退款/发券等操作隔离、幂等化，批准绑定准确订单/金额/版本，并由服务认证审批人；`resume=True` 本身不证明审批人身份。[S4]

## 🧭 图解：确定性规则、文本判断与资金门禁

[交互式类型/授权场景与预算计算](../reports/2026-12-31-commerce-peer/study.html#flow-evaluation-authority) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/flow-evaluation-authority/architecture.svg)。不调用任何模型或交易 API。

```mermaid
flowchart TD
    A["零售事件 / 消息"] --> B{"可用确定性条件判断？"}
    B -->|是：金额/时间/状态| C["Flow Condition + 原生事实"]
    B -->|否：文本语义| D{"允许向外部AI提供该输入？"}
    D -->|否| E["脱敏后重评或人工；不得偷偷改路外发"]
    D -->|是，店内单步| F["Evaluate data → 依类型解析与阈值"]
    D -->|跨系统多步| G["Copilot Studio / 专业代码 + 审批与持久状态"]
    F --> H["标签 / 队列 / 人工优先级"]
    G --> I["独立交易授权服务"]
    C --> I
```

```mermaid
flowchart LR
    U["客户消息：不可信内容"] --> R["输入最小化与预过滤"]
    R --> AI["Evaluate data：有限候选/等级"]
    AI --> V["类型检查：null / None / 列表 / score / confidence"]
    V --> Q["服务队列：标签/人工"]
    Q --> P["控制面：客户身份/订单/退款余额/审批"]
    P --> T["数据面：商户退款API（后端凭证）"]
    T --> L["原生结果回读 / 账本 / 例外"]
```

```mermaid
sequenceDiagram
    participant C as 客户
    participant F as Flow / Agent
    participant P as 授权服务
    participant H as 审批人
    participant M as 商户系统
    C->>F: 多语种诉求文本
    F->>F: 最小化输入，语义分类与类型化解析
    F->>P: 退款提案，不是退款授权
    P->>M: 查订单归属、付款、既有退款与政策
    P->>H: 准确订单/金额/币种/有效期/版本
    H-->>P: 经认证批准或拒绝
    P->>M: 校验最新事实后执行一次获准操作
    M-->>P: 原生交易状态；未知则对账
    P-->>F: 已核实结果，而非把分类当交易成功
```

## 📊 四条构建路径选型矩阵

| 路径 | 场景 / 生态覆盖 | 接入与运维成本 | 风控与权限 | 费率 / API 成本 |
|---|---|---|---|---|
| Flow Condition | 已有 Shopify 确定性字段与明确阈值 | 维护条件、事件去重及政策版本 | 不需要为金额比较调用模型；仍核交易权限 | 数字合同未核验；不假设工作流零成本 |
| Flow Evaluate data | Shopify 内自由文本分类与分流 | 四种返回类型、空结果、限流、模型漂移监控 | 外发第三方 AI；不能放在 For each；不直接批准退款 | 官方给出限流但本轮未核数字额度/单价，`not_measured` |
| Copilot Studio standard harness | 跨会话、多工具、CRM/ERP 协同 | 连接治理、主题/工具设计、权限与异常流程 | 自动选工具不是业务授权；交易服务独立执行 | 容量/连接器/后端消费按适用合同；本轮无数字价目 |
| LangGraph 专业代码 | 自定义状态机、持久审批与恢复 | checkpointer、thread生命周期、部署与运维自管 | node恢复可重跑前置代码；审批身份/幂等需应用保证 | 模型+存储+算力+工程，不将开源等同免费服务 |

来源 [S1]–[S4]。不宣称它们有相同模型、统一准确率或相同金融合规范围。

## 🧪 服务质量、成本与七卡报告

先定义人工标注标签、语言/意图分层、低置信覆盖与“错退/漏升人工”损失，再选择门槛。**平台默认门槛不是经过本店校准的金融风险阈值。** `precision = 正确路由 / 被路由样本`，需标明多标签计算方式；交易正确性另按真实退款账本评估。

`C = 平台合同 + 有效AI调用 + 重试/排队 + 连接器/后端 + 人工复核 + 错误补救`。输入最小化不是只删姓名：备注、Question 的 Liquid 替换内容、选项描述都可能包含客户资料。官方明确会外发这些展开后的字段。[S2]

| 项目 | 结果 / 属性 |
|---|---|
| 分类precision、人工比例、节省工时、转化/挽留提升 | `not_measured`；无标注集或运行 |
| P50 / P95 / 限流吞吐 / 单次实际账单 | `not_measured`；不补零 |
| 金额/时间普通条件、四类AI返回契约 | 官方机制；不是实测业务效果 |
| 价格 | 无已核实数字 `official_list_price`，不自造单价 |

[七卡与 report.json](../reports/2026-12-31-commerce-peer/flow-evaluation-authority/index.html)仅封存合成契约与待测扰动：语言切换、None/空值、Score 低置信、多个主题、恢复重复执行。**改 Score 等级顺序会改语义，不能当作应保持不变的选项逆序试验。**

**能力雷达**：官方公告日期 2026-12-09。2026-12-31 再次核验不表示当日首发，也没有热度排序证据。帮助页首段成功读取，后续分页请求遇 403；尾部限制仅引用可核对的官方公告及检索摘录，不伪称完整页面复读。

## 🛠️ 上线评审 Checklist

- [ ] 普通金额/状态规则不交给文本模型决定；分类与交易门禁分开。
- [ ] 四种答案类型各有解析；区别 null、字符串 None、空列表和运行错误。
- [ ] Score 的加权位置不冒充confidence；多标签不强行归一化。
- [ ] 展开后的 Question / Data / 选项描述做数据用途与最小化审查。
- [ ] 不在 For each 中放 Evaluate data；预过滤、限流和失败显式入队。
- [ ] 保存配置、类型、model标识与评审版本，模型替换后重验。
- [ ] 审批精确绑定真实订单/金额/币种，认证审批人，执行前重读。
- [ ] LangGraph 重跑不重复退款/发券；未知交易结果不另开新动作。
- [ ] 使用经批准的合成/脱敏数据测试，未测指标不作生产承诺。

### 官方来源

- [S1 · Flow Evaluate data，2026-12-09](https://changelog.shopify.com/posts/flow-new-evaluate-data-task)
- [S2 · Evaluate data 返回类型、阈值与第三方处理](https://help.shopify.com/en/manual/shopify-flow/reference/actions/evaluate-data)
- [S3 · Copilot Studio standard-harness 生成编排](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)
- [S4 · LangGraph interrupts 与恢复语义](https://docs.langchain.com/oss/python/langgraph/interrupts)

原创架构综合，AI 辅助；不构成供应商能力认证或法律/金融合规意见。
