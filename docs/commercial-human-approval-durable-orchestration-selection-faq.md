# 商业 Agent 人工批准：持久恢复、框架与交易门禁选型 FAQ

**语言**：中文 | [English](commercial-human-approval-durable-orchestration-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 27  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/durable-approval/index.html)  
**口径**：官方runtime能力 + `synthetic` 批准；真实workflow/付款/延迟/TCO `not_measured`。

## ① 📌 核心选型结论速览

**暂停与恢复不等于批准有效，timeout更不等于支付已停止。** 人工购买/采购批准必须绑定原请求、客户/角色、报价范围、有效期与交易结果。

- **LangGraph**：durable checkpointer + 同thread_id恢复；interrupt所在node会从头重跑，前面的副作用要幂等或移出。[S1]
- **Copilot Studio**：native workflow HITL guide仅适用Microsoft Copilot harness；agent-flow async是另一条渠道/环境契约。[S2][S3]
- **Durable Functions/Task**：适合长审批与timer/event竞争；外部事件仍需应用验证发送者、实例和业务范围。[S4]
- **Semantic Kernel orchestration**：当前experimental；result timeout不取消后台，cancel不停止正在处理的agent或runtime。[S5]

**当前能力追踪**：LangGraph≥1.2.12的typed response_schema与普通JSON Schema字典有不同验证语义；Copilot async在新infra支持超过正常two-minute流程，callback渠道有边界。[S1][S3] 不把表单显示或callback回到当前聊天当付款批准。

## ② 🎯 业务方与架构师 Q&A

### Q1：用户回复“是”，为何还要保存批准快照？

用户可能回复旧请求，或审批期间商品、报价、收款账户/合同发生变化。保存approval request ID、原quote version、scope、批准角色、有效期与实际decision；resume输入与当前实例准确对应。

合成q1被批准，恢复时q2取代q1，不能把旧yes直接应用到q2。有效standing criteria允许的变化可重新核验；超范围/过期/拒绝必须明确停付或重新确认。付款应由业务服务验证批准，不由LLM把普通聊天改写成授权。

### Q2：框架interrupt或强类型表单，是否已经保证不重扣？

不是。LangGraph恢复重跑node前半段，付款放在interrupt前会再执行；长期账本、交易幂等和正确checkpointer才形成控制。[S1]

Typed response_schema可验证输入，但普通JSON Schema字典仅曝光schema、不执行对应验证；Pydantic也有自己的coercion规则。[S1] 表单不是身份认证、role授权或价格/币种检查。

Copilot的predefined gate与agent-requested assistance不等价；不可预测的不确定性可交agent请求帮助，固定高风险门禁由业务设计。[S2] 合法预授权规则可自动处理，但AI判断不冒充购买人真实同意。

### Q3：后台workflow显示completed或超时，能否安全重试付款？

不能。Copilot不支持async的环境可能立即返回“flow completed”，实际flow仍在后台；支持环境中用户新消息也可能让agent转而响应新请求。Teams callbacks完整支持，Microsoft Copilot/telephony不支持该agent-flow callback，其他渠道未经正式测试。[S3]

SK result timeout不取消invocation，cancel仅阻止后续message，不停止当前agent/runtime。[S5] 不根据UI timeout发第二笔付款，先回读原业务/PSP状态。

Durable timer先到时按业务policy拒绝/过期，晚到批准不可重新开已关闭请求。暂停不自动冻结价格/库存，也不代表hosting成本为零。

## ③ 🧭 可视化图解

按渠道与持久控制需求选择。

```mermaid
flowchart TD
    A["商业批准与恢复"] --> B{"主要运行场景"}
    B -->|专业代码graph| C["LangGraph持久checkpoint"]
    B -->|适用Copilot harness/flow| D["区分native gates与async渠道"]
    B -->|长审批/事件/定时器| E["Durable Functions/Task"]
    B -->|SK agent orchestration| F["Experimental callback与生命周期核验"]
    C --> G["批准快照/身份/幂等交易服务"]
    D --> G
    E --> G
    F --> G
```

UI、状态存储与真实资金分开。

```mermaid
flowchart LR
    Q["原报价/请求"] --> A["持久approval snapshot"]
    A --> U["官方/受控人工UI"]
    U --> V["身份/role/request/有效期核验"]
    V --> S["持久恢复/去重"]
    S --> R["当前报价/库存/账户/范围重验"]
    R --> T["交易幂等门禁"]
    T --> P["PSP/ERP真实对象"]
    P --> L["资金/订单账本与客户解释"]
```

拒绝/过期不默认转付款。

```mermaid
sequenceDiagram
    participant Agent
    participant State
    participant Reviewer
    participant Gate
    participant PSP
    Agent->>State: 原请求/报价/scope持久快照
    State->>Reviewer: 请求有权批准与有效期
    Reviewer-->>State: 对应request的decision
    State->>Gate: 恢复当前实例，不直接付款
    Gate->>Gate: 身份、期限、报价与原交易状态
    alt 拒绝/过期/超范围/未知
        Gate-->>Agent: 不执行，明确原因/新批准
    else 条件满足
        Gate->>PSP: 有界幂等操作
        PSP-->>Gate: 原支付/订单实际状态
    end
```

## ④ 📊 框架与批准矩阵

| 路径 | 适用/生态 | 接入成本 | 持久/权限边界 | TCO |
|---|---|---|---|---|
| LangGraph | 自定义商业graph | Checkpointer/thread、UI、交易服务 | Node重跑；typed schema不替代auth/scope | Hosting/DB/tools/model/review，未测 |
| Copilot native workflow HITL | 指定Microsoft Copilot harness | Gate/Teams/Outlook/外部review | Guide harness限定；by-design/by-judgment分开 | 当前许可/渠道/运行，未测 |
| Copilot agent-flow async | 支持新infra与渠道 | Trigger/response setting/callback与状态 | 正常2min不是所有路径；callback不支持所有渠道 | Flow/平台/后台/人工，未测 |
| Durable Functions/Task | 长审批/事件与deadline | 实例/事件auth、timer/业务事务 | Durable保存不自授支付权限；late events治理 | 运行/storage/scheduler/人工，未测 |
| SK agent orchestration | 支持语言的定制agent | Runtime/callback/持久业务服务 | experimental；timeout/cancel不停止所有工作 | Runtime/model/tools/DB/review，未测 |

这是商业持久控制选择，不用“暂停成功”证明安全或低成本；消息型human callback不等于独立长期批准账本。

## ⑤ 🧪 快照与成本验收

**合成**：approved_quote=q1、current_quote=q2，decision=yes。框架可恢复，但付款条件未证明；按原scope重验，过期/越界则请求新批准，而非自动付款。

```text
可执行 = 有权decision + 原request/scope + 当前重验 + 非终止请求 + 交易幂等
UI timeout / runtime cancel ≠ PSP void / refund
TCO = 平台/hosting/DB + model/tools + review + 重试/补偿
暂停等待的资源、平台与人工成本各自核验
```

[七卡](../reports/2026-12-20-commerce-selection/durable-approval/index.html)无真实approval workflow、重启、付款或p95测试；不构造“exactly once支付”保证。

## ⑥ 🛠️ 上线 Checklist

- [ ] 批准绑定request、quote/scope、角色与有效期。
- [ ] Durable存储与同实例恢复，不把演示内存作为生产持久层。
- [ ] 重跑前半node不产生未经批准副作用。
- [ ] Schema显示/coercion与业务验证区分。
- [ ] 用户真实decision不由LLM伪造。
- [ ] Native harness/async flow/渠道能力分别核验。
- [ ] Late/duplicate decisions和已关闭请求明确处理。
- [ ] 当前报价、库存、账户与购买范围恢复后重验。
- [ ] Timeout不当cancel，runtime cancel不当PSP void。
- [ ] 原资金结果未知先回读，不重复扣款。
- [ ] 暂停hosting/DB/model/人工不假设零费。
- [ ] 实验版本、实测性能和生产权限未验不冒充通过。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)。
- [S2 Copilot native HITL](https://learn.microsoft.com/microsoft-copilot-studio/guidance/workflows-human-in-the-loop)，Microsoft Copilot harness限定。
- [S3 Agent-flow async](https://learn.microsoft.com/microsoft-copilot-studio/flow-asynchronous-response)。
- [S4 Human interaction](https://learn.microsoft.com/azure/durable-task/common/durable-task-human-interaction)，Durable Functions/Task不同pivots。
- [S5 SK advanced topics](https://learn.microsoft.com/semantic-kernel/frameworks/agent/agent-orchestration/advanced-topics)，experimental。

AI辅助商业架构研究，非运行/安全/付款认证；许可、[Azure成本](https://azure.microsoft.com/pricing/calculator/)与版本另核验。
