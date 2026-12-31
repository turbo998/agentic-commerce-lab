# 电商售后 Agent 转人工：发出 transfer 不等真人接待，哪个系统此刻能回答顾客？

[English](retail-service-human-queue-control-handoff-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。聚焦退换货/订单异常的真实队列、会话控制与未决业务，不把转接当完成处理。`synthetic` / 业务 `not_measured`；未连接真实客服队列、创建工单或执行退款。

## 📌 核心选型结论速览

**转接提案、会话控制交给human hub、真人开始接待与售后商业动作完成，是四件事。** 顾客说“转人工”，不能只创建ticket/发一句转接消息，就报真人已接管并关闭未知退款。

Copilot Studio当前文档限standard harness：没有连接engagement hub时，Escalate默认只是给用户简单说明；真正接管还需hub、Transfer conversation与匹配客户端/适配器。到达Transfer节点会在分析中标为Escalated，不是现场真人已接待的测量。[S1][S2]

Zendesk Messaging switchboard指定期望响应的integration：`passControl`立即改变active integration，交给Agent Workspace使ticket可进入分配，**不等已有真人在线回复**。其control状态是协作信号，不是API权限隔离；应用必须遵守owner，而不是仍收到事件就继续抢答。[S3][S4]

## 🎯 Q&A：怎样避免顾客排队无人理，Bot和人工又同时办两次？

### Q1：Copilot Studio放一个Escalate或Transfer节点就完成转人工了吗？

不一定。未链接hub的默认Escalate可只是支持链接/联系说明。Copilot Studio新建agent与从Dynamics Customer Service创建的agent，默认Transfer节点配置也不同。官方generic hub路线需要有API/SDK的hub和自定义adapter；该文档当前handoff基于Direct Line，不是任意渠道自动适配。[S1][S2]

Transfer可能带完整历史和跨topic合并变量；同名变量可取最新值。接收侧要分清摘要、用户原话、已证状态与未决业务引用，不把“AI已记录退款成功”当原生回执。治理应从上游不收集秘密与最小必要上下文开始，不承诺一个节点自动满足所有隐私要求。

### Q2：Zendesk能先offerControl，等Agent Workspace真正ready再accept，做更安全的两阶段接管吗？

**不能把协议理论支持当具体产品支持。** Zendesk明确，offer/accept可供自己开发的integrations使用，但其系统不使用该流程；对`zd:agentWorkspace`发offer不会被accept。与Zendesk系统交互按文档用passControl，而真人接待另取hub/assignment/接待证据。[S3]

active integration只有一个，但standby或不参与switchboard的监听器仍可能收到事件。`deliverStandbyEvents=true`不授予回复权，必须按当前conversation的active integration决定谁发消息；也不能只凭`author.type=business`就把任意business消息叫作真人接待。[S3][S4]

### Q3：passControl超时/返回200但没新webhook，或者人工结束后，能重试next或直接让Bot恢复吗？

先读原conversation控制状态。指定id/name/type目标已active时，passControl可200 no-op且**没有新webhook**，不应无限等待新事件。`next`重试的幂等依赖integration-scoped身份；app-scoped重复next可能多走控制链。按实际scope、明确目标与原生回读协调，不靠新建conversation碰运气。[S3]

`releaseControl`清掉active/pending，用户下次交互才按当时默认路由重新分配；不等立即归旧Bot。它与提前pass回某个default不同。Bot或人工都不能因转接/关闭会话而假定外部已运行动作回滚：保留原订单/退款意图、未知结果与处理owner，[独立核工具/商业回执](retail-voice-agent-function-vs-remote-mcp-execution-selection-faq.md)。

## 🧭 图解：会话owner、真人接待与未决商业动作

[交互式handoff预检](../reports/2026-12-31-commerce-peer/study.html#human-queue-control) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/human-queue-control/architecture.svg)

```mermaid
flowchart TD
    A["顾客要求人工处理订单异常"] --> B{"真实接管路径已配置？"}
    B -->|仅Escalate文案/工单| C["说明真实联系路径，不报真人已接待"]
    B -->|Copilot standard harness + hub| D["核客户端/adapter/队列与可用人员"]
    B -->|Zendesk Messaging| E["按支持的passControl流程，不对Workspace等offer accept"]
    D --> R["回读当前conversation owner与实际接待"]
    E --> R
    R -->|hub控制但尚无人| Q["真实排队/接待未确认；Bot不抢答"]
    R -->|真人接待已证| H["真人连续处理，保未决业务引用"]
    R -->|失败/未知/冲突| F["有owner恢复，不自动新增商业变更"]
```

```mermaid
flowchart LR
    U["顾客消息/售后诉求"] --> B["Bot/Agent"]
    B --> C["转接控制适配器"]
    C --> M["Dynamics engagement hub / Zendesk switchboard"]
    M --> Q["队列/assignment/真人接待证据"]
    M --> O["当前control owner"]
    O --> D["单一消息dispatcher，非owner不抢答"]
    Q --> D
    B --> L["持久原业务意图/未知订单退款"]
    L --> H["有权原系统回读与恢复"]
    D --> U
    H --> U
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant B as Bot/控制适配器
    participant H as Engagement hub
    participant M as 商家业务后台
    U->>B: 转人工，退款结果还没确认
    B->>M: 保留/核原业务意图，不重复退款
    B->>H: 受支持转接，必要上下文与未决引用
    H-->>B: 控制/路由结果，不一定已有人接待
    B->>H: 原conversation回读owner/assignment
    B-->>U: 准确排队或失败状态
    H-->>U: 经核真人在原会话接待
    H->>M: 依据原业务引用查询状态
    M-->>H: 真实订单/退款结果
    H-->>U: 已证事实，后续动作另批
```

## 📊 接管平台/路径矩阵

| 路径 | 适用/接入 | 控制/接待边界 | TCO/上线注意 |
|---|---|---|---|
| Copilot Studio + Dynamics engagement hub | 现有微软客服；核standard harness、Transfer、渠道/hub | Escalated分析分类不是真人接待；完整上下文需治理 | agent/hub/渠道许可、队列人员、客户端与集成 [S1] |
| Copilot generic hub adapter | 现有其他hub可编程，愿自建Direct Line适配 | adapter负责转接/上下文/可用人员路由；非通用一键插件 | 双向消息、映射、失败/重试、历史与隐私工程 [S2] |
| Zendesk Messaging switchboard | 已有Agent Workspace/多bot路径 | active是协作信号；pass→可分配，不等真人；offer/accept不用于其系统 | scope/幂等、实际owner、队列、双向webhook与客服许可 [S3][S4] |
| 仅异步ticket/支持链接 | 业务本就接受异步工单，不要求实时接待 | 明说异步与owner，不伪装live transfer或退款完成 | 工单/通知/人工时间与服务承诺另测 |

Zendesk同一显式目标的no-op不发新事件；重复pass也不保证更新此前ticket custom-field metadata。把控制转移与后续上下文/ticket更新分别按原生契约核验。[S3]

## 🧪 接待率、双发与恢复成本

测实际接待率/等待、跨语言上下文保真、Bot与人工双发、重复商业动作和无人负责例外。分母应是真正转接意图/接待事件，不拿“到达Escalate节点”或ticket创建当所有成功。

`C = Agent + engagement hub/客服许可 + 渠道 + adapter/事件/持久化 + 人工队列 + 上下文治理 + 未知业务恢复`。不能以少一条Bot消息当已减少一张退款或省掉客服工时。

| 数据 | 状态 / 属性 |
|---|---|
| 真实接待/排队、P95、双发、重复退款/下单、实际TCO | `not_measured` / JSON `null` |
| 本地handoff预检 | 合成应用状态，非原生enum或生产授权；不连接hub |
| 供应商numeric official_list_price / SLA / 成功率排名 | 本轮未核 / 不输出 |

[七卡](../reports/2026-12-31-commerce-peer/human-queue-control/index.html)保留缺测数据。学习页分owner未知、Bot待调和、hub控制但无人、真人已证、released与未决商业动作；一个下拉值不是真实接待证据。

**能力雷达**：跟踪当前Copilot standard-harness适配边界与Zendesk实际支持的control流程；协议schema存在不是组件支持或当天新发布证明。未验证本账号接入/渠道与当日热度。

## 🛠️ 上线评审 Checklist

- [ ] Escalate说明、Transfer发起、hub控制、队列、真人接待、商业完成分层。
- [ ] 核真实harness/渠道/客户端/adapter与hub人员，不报默认节点即live成功。
- [ ] Zendesk系统走其支持流程，不等待Workspace接受offerControl。
- [ ] 按原conversation回读active owner，standby/旁路监听不抢答。
- [ ] control信号与API/商业权限分开，应用执行单一回复owner。
- [ ] scope/目标决定重试语义；200 no-op无新webhook也可正确回读。
- [ ] 对比请求代际/当前控制/接待证据，晚到失败不盲恢复Bot。
- [ ] released按原生后续分配处理，不默认旧Bot已拥有控制。
- [ ] 不把business作者、ticket或Escalated指标当真人已接待。
- [ ] 原业务未决请求/回执持续持久化；转接不取消或重做财务动作。
- [ ] 上下文有来源/时间/必要引用，摘要与变量不冒充原生业务证据。
- [ ] 失败、无人、超时有明确owner与真实客户状态，不假结案/省钱。

### 官方来源

- [S1 · Copilot Studio转人工、standard harness与Escalated含义](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-hand-off)
- [S2 · Generic hub的adapter/Direct Line契约](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configure-generic-handoff)
- [S3 · Zendesk switchboard、支持流程/幂等/release](https://developer.zendesk.com/documentation/conversations/messaging-platform/programmable-conversations/switchboard/)
- [S4 · 消息路由、active integration与standby事件](https://developer.zendesk.com/documentation/conversations/messaging-platform/programmable-conversations/receiving-messages/)

原创 AI 辅助研究，非真实人工接待、权限提升或退款操作。
