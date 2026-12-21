# B2B订单查询Agent：Copilot Studio、Agentforce还是LangGraph？

**语言**：中文 | [English](b2b-order-status-agent-end-user-permissions-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 13  
[交互H5](../reports/2026-12-21-commerce-selection/order-status-auth/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/order-status-auth/index.html)

## ① 📌 核心选型结论速览

**客户能与Agent对话、连接器Connected、后端能查到订单，三件事都不单独证明客户有权看到该订单。** 登录身份要经可信映射落实到企业账户/角色、订单与字段权限；模型只能解释已授权返回的状态。

| 客户基础 | 优先路径 | 不能省略的责任 |
|---|---|---|
| Microsoft/Power Platform及D365 | Copilot Studio + 受支持渠道的用户认证工具 | 客户到Agent认证、工具连接身份和OMS权限分别验证 |
| Salesforce客户服务/订单体系 | Agentforce service agent + 私有Action | 验证客户上下文，不能把Agent执行身份当客户身份 |
| 跨系统/自有身份与复杂编排 | LangGraph + 明确的服务部署/AuthN/AuthZ | 用户级认证、资源授权、OMS工具授权与运维自己设计 |

本题只做订单/物流状态查询，不自动修改地址、取消、退款或付款。不读取真实订单；准确率、泄露率、时延和真实费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：把Copilot Studio连到ERP，为什么客户仍需单独授权？用maker连接更省事吗？

官方连接文档区分author authentication与user authentication。用户专属数据应使用适当用户身份/授权；连接Connected只表示可用连接，不证明目标客户能访问所有记录。受支持的工具用户认证渠道包括Custom Website、Teams等，Demo Website等不支持；自定义canvas还要实现连接弹窗与继续调用流程。[S1][S2]

管理员可控制maker-provided与end-user credentials；文档指出默认两者都可选，改成只允许end-user会影响整个环境/组的Agent工具，且无人值守触发会因缺实时用户认证而失败。[S3] 不能为减少提示就把所有B2B客户查询改用管理员/maker连接，也不能不评估就改全环境策略。

若经批准使用服务身份，应在后端独立执行可信客户/企业/订单ACL，不能靠提示词“只查自己的订单”。这是受控服务集成的责任，不是绕开客户权限的替代方案。

### Q2：Agentforce在Salesforce里运行，不是天然继承客户全部权限吗？

官方明确区分：employee-facing agent的Action按发起用户身份执行；service agent按Agent身份执行。因此服务Action必须额外验证终端客户并限定数据。[S4]

官方订单查询示例把 `VerifiedCustomerId` 从受控上下文传入，而非用户可控制的通用record ID；Action验证身份、限定客户关联记录，再匹配订单号，并执行CRUD/FLS/record-sharing等检查。[S4] B2B场景还需按实际企业采购角色/组织授权映射，不能把“Contact已验证”扩写为可读全公司的所有订单。

查询在有效权限内可自动完成，不需要每读一次物流状态都人工审批。若扩展到变更/敏感操作，须另行设计并遵循平台确认要求；本题不扩展这些动作。

### Q3：LangGraph部署有API key，是否就自动隔离每个客户？Copilot多租户preview能替代吗？

不能。LangSmith部署的custom-auth文档说明，没有自定义认证处理器时通常只看到API-key owner，不是各终端用户。资源授权处理器可限定threads等资源，但OMS/数据库工具仍须按可信用户/企业范围授权；秘密不应放graph state。[S5][S6]

该部署文档适用于其cloud/self-hosted服务，**不等于单独LangGraph OSS库给你的自建服务器安装好了认证**。自建API入口、会话/缓存/检索、后台队列与业务数据权限都要验收。

Copilot Studio跨租户模式当前仍public preview，文档明确**不支持下游end-user authentication**等限制。[S7] 跨租户能打开Agent，不代表可以委派客户身份查其ERP。需要这种委派时，不能把该preview当生产捷径；选择经过验证的部署/渠道和身份方案。

## ③ 🧭 直观可视化图解

按既有系统、客户身份和可支持渠道选，不按聊天演示是否成功选。

```mermaid
flowchart TD
    A["B2B订单状态客服"] --> B{"身份/业务系统基础"}
    B -->|Power Platform/D365| C["Copilot Studio用户认证工具/受支持渠道"]
    B -->|Salesforce服务| D["Agentforce私有Action + 验证客户"]
    B -->|跨系统定制| E["LangGraph服务 + 自建AuthN/AuthZ"]
    C --> F["可信客户→企业角色→订单/字段权限"]
    D --> F
    E --> F
    F --> G["仅授权OMS/物流字段"]
    G --> H["模型解释状态/时间与限制"]
```

不要把模型生成的customer_id作为授权依据。

```mermaid
flowchart LR
    U["客户客户端/企业身份"] --> I["身份验证与可信业务账户映射"]
    I --> A["会话/资源授权"]
    A --> P["工具动作/订单ACL与字段范围"]
    P --> O["ERP/OMS/物流原系统"]
    O --> M["授权数据最小化与来源时间"]
    M --> L["状态回答"]
    P --> H["权限不足/连接失败→明确提示/人工"]
```

登录、连接、资源访问和业务读取分层验收。

```mermaid
sequenceDiagram
    participant Buyer as 企业客户
    participant Agent
    participant Identity as 可信身份控制
    participant Tool as 订单工具
    participant OMS
    Buyer->>Agent: 查询订单号
    Agent->>Identity: 获取认证身份/批准企业角色
    Identity-->>Tool: 受控上下文，不取聊天中的身份声明
    Tool->>OMS: 范围受限的订单/字段查询
    alt 未授权或连接不可用
        OMS-->>Tool: 明确拒绝/连接错误
        Tool-->>Buyer: 不返回私有订单，给出恢复/人工路径
    else 合法授权
        OMS-->>Tool: 当前状态/来源时间/可见字段
        Tool-->>Agent: 最小必要结果
        Agent-->>Buyer: 如实解释，不自动修改或付款
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 应用/生态适配 | 接入成本 | 关键授权/运维边界 | TCO维度 |
|---|---|---|---|---|
| Copilot Studio | 已有Power Platform、D365/连接器 | 渠道、用户认证连接、ERP工具与环境治理 | maker/user身份、连接生命周期；渠道/preview限制 | Credits/模型/连接器/后端/环境运维/人工 |
| Agentforce | Salesforce客户/服务/订单数据 | service Action、verification、Flow/Apex访问检查 | Agent身份非客户身份；受控VerifiedCustomerId与记录/FLS | 授权/动作或会话方案、Flow/Apex、外部OMS与服务 |
| LangGraph + LangSmith部署 | 自有IdP/跨系统流程 | 自定义AuthN/AuthZ、资源过滤、业务工具、部署 | API key非终端用户；资源授权不替代OMS ACL | 部署/模型/数据/观测、身份、开发与值守 |
| LangGraph OSS自建服务 | 最大自主控制 | API网关/服务器/队列/状态/权限全栈 | OSS编排库不是完整身份/租户隔离平台 | 基础设施、身份/安全维护、模型/存储/恢复 |

价格方案和计费分母不同，不能用“每次Action”直接等同一次成功客服解决。本文未核定统一单价，不制造成本排行榜。

## ⑤ 🧪 业务验收、成本与7-Card

```text
计划：同企业授权角色/不同企业/字段限制/失效连接/角色撤销/会话切换/缓存范围
不输入真实个人/订单数据，不执行权限修改或生产调用
TCO = 平台/模型 + 身份/连接器/OMS + 会话/检索/观测
    + 实施/策略维护 + 认证失败/转人工/异常恢复
成本分母 = 合法且解决问题的客户会话，不是仅HTTP成功或模型有回答
解决率、越权阻断率、p95、人工节省、实际费用：not_measured
```

读取状态与发送邮件/改订单不是同一个授权动作。对权限不足、连接失效和源系统未知分别提示，不用“暂时查不到”掩盖所有错误，也不泄露无权订单明细。

[H5三场景](../reports/2026-12-21-commerce-selection/order-status-auth/workbench.html)覆盖maker连接、service agent客户范围、只有API-key owner；[七卡](../reports/2026-12-21-commerce-selection/order-status-auth/index.html)为架构准备度，不是安全或模型benchmark。

**当日能力跟踪**：本班核验12月16日更新的maker credential治理文档及其无人值守影响；跨租户文档仍标preview/不支持下游用户认证。[S3][S7] 不把预览能力当GA、把身份传播当自动授权，亦不声称完成生产安全验收。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 定义只读订单/物流范围，不夹带变更/退款/支付。
- [ ] 客户到客户端、Agent、工具、业务系统身份分别明确。
- [ ] 可信身份映射实际B2B企业/角色，不信聊天中的customer_id。
- [ ] 工具查询执行订单/记录与字段权限，模型只拿最小结果。
- [ ] Copilot渠道、SSO/连接弹窗、过期/撤销流程实测。
- [ ] maker/user连接和环境策略变更影响事先评估。
- [ ] 无人值守与交互用户身份工作负载按政策设计，不混同。
- [ ] Agentforce service身份和VerifiedCustomerId来源正确。
- [ ] Flow/Apex按实际执行上下文落实CRUD/FLS/记录范围。
- [ ] LangGraph服务认证/资源授权/业务授权分别实现。
- [ ] 密钥/凭证不放graph state、聊天或原始模型日志。
- [ ] 会话、缓存、检索与导出均按相同客户范围隔离。
- [ ] 连接错误/拒绝/源未知有明确、最小化的恢复提示。
- [ ] preview、生产批准及真实数据测试分开；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Copilot连接/身份](https://learn.microsoft.com/microsoft-copilot-studio/authoring-connections)，文档适用standard harness。
- [S2 工具用户认证/渠道](https://learn.microsoft.com/microsoft-copilot-studio/configure-enduser-authentication)
- [S3 maker credential治理](https://learn.microsoft.com/microsoft-copilot-studio/configure-no-maker-authentication)
- [S4 Agentforce私有Action与订单示例](https://developer.salesforce.com/docs/platform/isvforce/guide/secure-agentforce-actions.html)
- [S5 LangSmith custom auth部署边界](https://docs.langchain.com/langsmith/custom-auth)
- [S6 认证与资源授权](https://docs.langchain.com/langsmith/auth)
- [S7 Copilot跨租户preview](https://learn.microsoft.com/microsoft-copilot-studio/multi-tenant-overview)

H5官方Microsoft图标仅标识参考订单/履约ERP Supply Chain Management，不替代Copilot/Agentforce图标。AI辅助方案研究，无真实客户数据。
