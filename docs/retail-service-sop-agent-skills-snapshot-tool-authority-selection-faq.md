# 售后SOP选型：共享skill为何不是实时政策发布或退款授权？

[English](retail-service-sop-agent-skills-snapshot-tool-authority-selection-faq.en.md) · [七卡](../reports/2026-12-31-commerce-peer/sop-skill-release/index.html) · [交互学习台](../reports/2026-12-31-commerce-peer/study.html#sop-skill-release)

> 2027-01-01 BJT 核验公开文档。跨境零售售后合成架构；商业/模型指标 `not_measured`。没有创建、上传、分享或运行真实租户skill，没有调用订单或退款接口。

## 📌 核心选型结论速览

**把退换货经验做成可复用skill是“交付作业方法”，不是“把所有Agent实时切到同一份政策”，更不是发放退款权限。** 所核Microsoft Copilot harness共享skill文档明确：加入Agent后是保留原始引用的**快照**；有新版时收到通知，作者选择更新。owner修改已分享skill还须重新分享，才能让原接收方获得新版；不未经核验外推到其他harness的全部发布功能。[S1][S2]

商业瓶颈是多站点客服对同一运费、退货资格和补偿流程说法不一，而不是单纯缺少一个提示词文件。建议把系统拆成：

| 层 | 负责什么 | 不应冒充什么 |
|---|---|---|
| SOP skill与发布清单 | 场景说明、步骤、支持资源及被验证的版本 | 当前商店政策、买家同意或资金批准 |
| 工具/flow/代码skill | 查订单、算资格、提交明确的业务请求 | “能调用接口”就等于“此单可退款” |
| 商业后台 | 当前身份、订单/条款、金额/币种、审批、原意图去重与原生回执 | 模型一句“已加载新版” |

**选型先看控制需要**：可解释的咨询步骤用Generative skill；Customer Conversation中固定条件/分支可选Topic skill；外部I/O交工具与流程；standard中已托管的复杂多轮能力可保留Azure Bot Service代码skill。它们不是同一种包，也不应按同一个“skill个数”比较TCO。[S1][S3][S4]

共享skill的browse/share在所核文档中明确为preview、非生产用途；不要把这个局部状态扩大成“所有skills都preview”，也不反向宣布其他能力已在本账号GA。[S2]

## 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：总部改完退货SOP，海外客服Agent就都按新版执行了吗？

没有这项自动同步保证。原接收Agent持有快照；owner编辑后重新分享，使新版可获得，使用旧版的Agent打开时有更新通知，由作者选择更新。[S2]

实际发布应维护“政策负责人 → 共享版本 → 各Agent采用版本 → 测试/上线记录”的清单。把不同站点的运费、时区、商品例外和语言作为回归用例；**分享成功不是所有站点完成采用，更不是旧批准自动适用于新条款**。这是本方案的发布控制建议，不是假设平台提供了原生全局强制升级API。

对实质影响金额、资格、目标或同意的政策变更重新核批准；改错别字不必无差别重做所有订单。退款资格仍从当前权威业务系统读取，不让静态SOP取代实时条款。

### Q2：Agent正常回答，能证明必需SOP和资源都加载完整吗？

不能。官方排障说明：某skill加载校验失败时，受影响skill会跳过，而Agent其余部分仍可加载；支持文件部分写入时，skill甚至可能仍加载，但运行行为因内容缺失而变化。[S2]

因此“Agent启动了/能聊天”不是完整包验收。上线前检查完整资源清单、依赖、实际配置和回归；对必须依赖的流程，缺失证据时只答安全的咨询内容或转人工，**不把通用回答当受批交易路径**。具体必需版本/资源检查在应用发布和后台实现；本轮没有证明存在通用原生 `skill_loaded=true` 证明字段。

skill可包含说明、脚本和资源，不能简单叫“绝不会含代码的文档”。但这些内容也不能替代工具连接、后台身份和该笔商业批准；本方案将它们作为独立审查项，而不推断分享会自动复制或保证某种凭据。[S1][S4]

### Q3：Generative、Topic、flow与Azure Bot Service skill怎么选？

Generative skill用Markdown任务指导，运行时推理如何做；Customer Conversation Topic skill是明确步骤和条件的确定性流程。后者有助于固定问项、确认和转人工分支，但**流程拓扑可控不等于资金效果恰好一次**。[S1]

Tools连接外部服务、API、MCP与自动化流程。standard文档建议简单单轮操作用agent flows，复杂多轮/已托管专业代码能力用Azure Bot Service skills；“单轮”是对话形态建议，不是“一次HTTP请求”或“一笔原子数据库交易”。[S3][S4]

Azure Bot Service skill有远端manifest、托管端点与consumer授权。所核文档要求skill应用为单租户配置，注册到用户所在Entra租户，并允许相应Agent调用；新建应采用Microsoft 365 Agents SDK。**技术caller allowlist仍不是客户确认或退款额度批准。** 不把新agent skill、代码skill和plugin skill视为同名即可互换的配置。[S3]

## 🧭 直观可视化图解

### 选型决策树

```mermaid
flowchart TD
    A["零售售后SOP复用"] --> B{"主要缺口"}
    B -->|"作业指导与例外解释"| C["Generative agent skill"]
    B -->|"固定步骤与条件"| D["Customer Conversation Topic skill"]
    B -->|"外部读写"| E["Tool / agent flow / 后台API"]
    B -->|"standard已托管复杂多轮能力"| F["Azure Bot Service代码skill"]
    C --> G["版本采用与资源完整性验收"]
    D --> G
    E --> H["当前业务权限与原生状态"]
    F --> H
    G --> H
    H --> I{"本次目标 条款 金额 批准齐全"}
    I -->|"否或未知"| J["只读咨询或人工"]
    I -->|"是"| K["受控原意图执行与回读"]
```

### 发布控制面与业务执行面对比

```mermaid
flowchart LR
    subgraph Release["发布控制面：本方案建议"]
        O["SOP owner"] --> S["重新分享新版"]
        S --> P["Agent快照 显式采用"]
        P --> T["资源/依赖/场景回归"]
    end
    subgraph Business["业务数据与执行面"]
        U["顾客订单与请求"] --> A["Agent提案"]
        A --> R["实时条款与资格"]
        R --> C["顾客确认或人工批准"]
        C --> G["后台授权与原意图门"]
        G --> X["原生订单/退款系统"]
        X --> Y["原reference回读 对账"]
    end
    T --> A
    P -. "不是资金授权" .-> G
```

### 新SOP下的确认与退款时序

```mermaid
sequenceDiagram
    participant M as 发布负责人
    participant A as 售后Agent
    participant U as 顾客/人工
    participant B as 商业后台
    participant N as 原生业务系统
    M->>A: 采用已验SOP版本及完整资源
    A->>B: 只读查询原订单与当前政策
    B-->>A: 当前资格、条款、原意图状态
    A->>U: 提案与必要的费用/目标确认
    U-->>B: 当前作用域批准
    A->>B: 绑定本次目标的执行请求
    B->>B: 重验身份、条款、批准与重复意图
    alt 缺失或不一致
        B-->>A: 拒绝执行/转人工
    else 获准
        B->>N: 受控原意图请求
        N-->>B: 原生结果或未知
        B-->>A: 已知结果；未知则原reference恢复
    end
```

[可缩放SVG](../reports/2026-12-31-commerce-peer/sop-skill-release/architecture.svg)使用文字产品标识，不绘制替代服务图标。

## 📊 多路径横向选型决策矩阵

| 路径 | 适用场景与生态 | 接入/运行成本 | 风控与发布边界 | 费率/API成本 |
|---|---|---|---|---|
| Generative agent skill | 多语言售后解释、步骤与例外指导；新Microsoft Copilot/Customer Conversation相应支持 | 内容、资源、描述与场景回归 | 共享快照需显式采用；不能代替当前交易权 | 本轮无numeric `official_list_price` |
| Customer Conversation Topic skill | 确认问项、固定条件、转人工流程 | 低代码步骤维护与渠道测试 | 确定性流程不是原子退款/审批账本 | 按实际harness/用量合同核 |
| Tools + agent flows/后台API | 实时订单/政策读取、受控退换货执行 | 连接、身份、幂等、回读与运维 | 连接/技术调用权与单笔商业批准分开 | 工具、平台和外部API各自核价 |
| Azure Bot Service代码skill | standard中可复用、已托管的复杂多轮能力 | SDK、远端manifest、托管、Entra与consumer验证 | 租户/allowlist符合不等于顾客退款批准 | SDK选择不证明托管或调用免费 |
| 自有专业代码/现有后台编排 | 强版本发布、复杂异常、既有商业服务 | 自管部署、测试、监控和恢复 | 自己落实SOP/政策/批准绑定；不假设包一键跨平台互通 | 工程+托管+模型+工具+人工；待测 |

对于已经可靠运行的后台，不为“用了skill”重做资金核心。将SOP放在交互和提案层，继续利用已验后台审批、幂等与对账。与[运行时选型](commerce-customer-conversation-harness-runtime-selection-faq.md)不同，本题比较的是**作业方法如何复用、升级与执行**。

## 🧪 转化率/成本测算与 7-Card 报告

`月TCO = 平台/模型/工具 + 版本采用与资源回归工时 + 专业代码托管运维 + 人工例外与补偿`。

`每件真实解决售后成本 = 归属该业务的月成本 / 经原生业务结果与人工状态确认的解决件数`。未给成本或有效分母时保持未知；不把聊天结束、工具200或skill激活计作退货解决。

| 测量项 | 状态与口径 |
|---|---|
| 同口径解决率、错承诺率、转化提升、P95 | `not_measured`；JSON为`null`，无真实对照组 |
| 新版采用覆盖率、资源缺失率、回归成本 | 待测；不能由一次share成功反推 |
| 实际退款、重复效果、人工负担与费用 | `not_measured`；未执行交易 |
| 公开文档能力与限制 | `documented`，不是租户实测 |
| 数字官方价目 | 本轮未核验，不能补0或宣称skill免费 |

共享功能文档提示使用、构建、测试与评估都可能消耗Copilot Credits；不要只算线上聊天。[S2] [七卡](../reports/2026-12-31-commerce-peer/sop-skill-release/index.html)保留未测项；[学习台](../reports/2026-12-31-commerce-peer/study.html#sop-skill-release)可切六个SOP状态案例，并用明确输入的同币种月预算计算，不自动套用搜索价目。

**能力雷达**：本轮核实共享快照/更新与preview、资源部分加载和新旧skill语义；未核实首次发布日期或“当日最热”排名，不把页面可读取称作当日GA突破。

## 🛠️ 商业上线风控与架构评审 Checklist

- [ ] 定义真实售后结果与权威订单/政策源，不用聊天完成替代。
- [ ] 明确Generative、Topic、工具/flow、standard代码skill的实际边界。
- [ ] 不把共享preview当生产SOP分发保证；生产走已核部署/发布途径，不扩大/抹平preview范围。
- [ ] owner重新分享、接收方采用、部署与回归记录分别可追踪。
- [ ] 检查完整资源及依赖；Agent能启动不是必需SOP验收。
- [ ] 所需版本/完整性未知时不开放高影响交易，只读或人工可用。
- [ ] 当前身份/条款/目标/金额/币种和作用域批准在后台重验。
- [ ] 技术consumer allowlist不变成客户同意或资金权限。
- [ ] 有原意图去重、原reference未知恢复及独立原生结果对账。
- [ ] 按实际部署选择许可与计费，纳入构建/测试/评估和人工例外。

### 官方来源

- [S1 · Agent skills、Generative/Topic与组件边界](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-overview)
- [S2 · 共享快照、显式更新、preview与加载故障](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-manage)
- [S3 · Standard Azure Bot Service代码skill、SDK/租户/consumer注册](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configuration-add-skills)
- [S4 · Tools外部动作与编排](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/tools-overview)

原创AI辅助架构研究；未读取私有SOP或客户数据，未验证本账号功能、部署、许可或业务效果。
