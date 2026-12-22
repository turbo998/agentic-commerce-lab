# Marketplace SaaS变更：webhook收妥不等于套餐或席位已完成变更

[English](saas-marketplace-plan-quantity-operation-entitlement-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/marketplace-change-operations/index.html)

## ① 摘要：Subscribed未变，不代表商业变更没有进行中

**把变更operation、订阅和实际服务权益分开建模。** Microsoft Marketplace在变更套餐或数量时，活跃SaaS订阅仍保持`Subscribed`。发行商PATCH返回`202`，或webhook收到HTTP `200`，都不证明套餐/席位已在各侧生效。[S1–S4]

**合成案例：**零售分析SaaS客户批准先迁入合格套餐，再增加席位。智能体准备方案，确定性适配器协调Marketplace operation与发行商权益台账。本研究没有购买、批准、修改订阅或发送客户信息。

本题是**激活后变更协调**，不是此前购买/激活FAQ或通用私有报价接受。官方一手正文访问日期为**2026-12-23 BJT**。S1描述Fulfillment APIs **v2**，`api-version=2018-08-31`；版本字符串不是新发布日期。不据此宣称普遍可用、SLA、协商折扣或渠道费。

`provenance=synthetic`；`independently_reproduced=false`；商业指标均为`null` / `not_measured`。这是架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：批准、收妥、operation结果与实际可用权益分离

### Q1：广泛授权的智能体能选择任意公开/私有套餐吗？

不能。S1要求套餐/数量变更前取得**最终用户明确批准**。批准应绑定订阅、目标套餐或数量、商业条款及有效期；发行商API权限不是采购权。用该订阅/客户的`listAvailablePlans`及实际地理范围，不凭抓取的目录判断资格。私有目标套餐须将客户tenant列入受众；还要核验套餐数量范围及`allowedCustomerOperations`。

API每次只能改**套餐或数量，不能同次改两者**。目标席位超过当前套餐限制时，先完成合格套餐变更，再重验并改数量；不能承诺两次operation跨步原子成功。

S1限定活跃/`Subscribed`订阅，拒绝发行商侧修改CSP购买的订阅，并记载转移后续订前的管理限制。需要时与CSP协作，不以受益人访问权或旧批准绕过渠道责任。

### Q2：发行商发起与Marketplace发起的变更如何汇合？

发行商发起时，按S1先调用订阅API。`202`给出`Operation-Location`；跟踪operation并处理对应webhook。通知表明可完成变更后，发行商才应用服务侧变更，再报告operation成功/失败。不能提交请求即授予拟增容量。[S1][S3]

Marketplace发起时，沿成熟的Microsoft Entra校验路径核验通知并调用**Get Operation**，匹配publisher/offer/subscription/action/target，再执行支持的服务变更并回报。HTTP `200`只是收妥，不是operation PATCH。用operation ID对重试去重，按订阅串行协调冲突变更；对未知新增webhook字段不要严格反序列化失败。[S2][S4]

webhook示例中顶层`planId`/`quantity`是请求值，嵌套subscription是当前值。保留两种角色，不用旧嵌套值覆盖目标。完成后分别读回权威订阅和服务权益。

### Q3：为什么十秒callback不能等模型或财务审批？

S2/S3对`ChangePlan`/`ChangeQuantity`记载**10秒operation回应窗口**，未回应会自动接受。这是厂商协议规则，**不是实测延迟或SLA**。把长人工批准或模型循环放入callback，不能构成失败关闭的商业控制。

发起前取得所需批准并完成可行性决策，callback只做有界校验/应用。不能接受时，在支持窗口内按文档报告失败。若超时或结果未知，不能说“沉默已拒绝采购”：要读operation、订阅和实际服务状态，核对偏差，并把修复单独批准。

S4请求状态为`Success`/`Failure`，查询结果包含`Succeeded`/`Failed`和`Conflict`；S1文字还有`Succeed`写法。区分请求/响应并核验实际API契约，不自造统一枚举。`409`可能表示较新更新已经完成；重试或回滚前读当前状态。本题不把变更事件规则推广至全部事件；官方页面对部分`Reinstate`回执说明存在差异。

## ③ 三幅图：变更资格、双侧状态与授权协调

以下为逻辑角色文本，不是虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["请求SaaS套餐或席位变更"] --> B{"准确明确批准且允许该操作？"}
    B -->|否或未知| H["复核，不提交"]
    B -->|是| C{"活跃订阅且渠道/转移限制满足？"}
    C -->|否| H
    C -->|是| D{"目标套餐合格且数量有效？"}
    D -->|否| H
    D -->|是| E{"同时改套餐与席位？"}
    E -->|是| F["先套餐operation，再重验并独立改数量"]
    E -->|否| G["提交单项已授权operation"]
    F --> I["校验webhook，有界应用并回报operation"]
    G --> I
    I --> J["读operation、渠道订阅及真实权益"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业控制面"]
        U["获授权客户"] --> A["智能体方案"]
        A --> P["准确批准、可选套餐、CSP及数量策略"]
        P --> L["持久变更意图与operation台账"]
    end
    subgraph DP["履行数据面"]
        L --> S["Marketplace订阅API"]
        S --> O["异步operation"]
        O --> W["校验webhook及Get Operation"]
        W --> E["发行商权益适配器"]
        E --> R["真实服务状态"]
        E --> K["Operation Success或Failure"]
        K --> O
        O --> C["订阅读回"]
        C --> X["三方对账"]
        R --> X
        L --> X
    end
```

### 授权与变更时序

```mermaid
sequenceDiagram
    participant U as 获授权客户
    participant A as 智能体及策略服务
    participant M as Marketplace
    participant P as 发行商适配器
    participant E as 权益台账
    A->>M: 读取订阅与可选目标套餐
    U->>A: 批准准确套餐或数量及条款
    A->>M: 提交单项受支持订阅变更
    M-->>A: 202与Operation-Location
    M->>P: ChangePlan或ChangeQuantity webhook
    P->>M: Get Operation并校验身份和目标
    P-->>M: HTTP 200收妥
    P->>E: 应用预先批准的可行变更
    E-->>P: 真实应用结果
    P->>M: 文档窗口内PATCH Success或Failure
    A->>M: 读取operation结果与当前订阅
    A->>E: 读取真实权益
    A->>A: 对账，后续变更另行批准
```

## ④ 比较矩阵：选择协调契约，而不是单一成功标志

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 发行商发起套餐变更 | 客户在发行商界面批准升降配 | 可选套餐、订阅PATCH、operation查询和webhook | `202`未完成；私有受众/CSP/转移限制 | Marketplace计费与发行商服务 | 套餐条款、适配器及支持 |
| Marketplace发起变更 | 客户通过受支持微软管理界面修改 | 校验webhook、Get Operation、有界服务更新及operation PATCH | 收妥不等于结果；十秒自动接受 | 渠道商业operation | 常开端点与对账 |
| 仅数量变更 | 合格按席位调整 | 当前范围、准确批准、独立operation | 不能同时改套餐；不是SCIM建用户 | 购买容量与身份生命周期分开 | 席位条款及权益运营 |
| Operation读回 | 跟踪异步变更及冲突 | Operation ID、原生状态和订阅读回 | `Conflict`/新变更不能盲目重放 | 渠道状态不是服务就绪 | 查询、事件复核及审计 |
| 发行商权益台账 | 核验实际可用套餐/容量 | 幂等应用与真实状态读回 | 渠道自动接受可能与服务失败偏离 | ISV实现责任 | 托管、恢复及客户支持 |

## ⑤ 成本收益：callback窗口是协议数字，不是性能成绩

[七卡就绪报告](../reports/2026-12-22-commerce-selection/marketplace-change-operations/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。延迟、乱序和冲突用例仅规划，未执行。

- `C_total = 适用套餐及渠道条款 + 端点运营 + 变更适配 + 权益对账 + 例外复核 + 审计保留`。
- `批准范围 = 订阅 + 目标套餐或数量 + 商业条款 + 有效期`；教程套餐payload不是报价。
- `已开通容量 = 经核验的当前真实服务权益`，不是提交目标、收妥通知或不变的`Subscribed`。
- `B_net = 核实避免的工作与服务错误 - 增量成本 - 核实损失`；未实测转化、延迟、财务回报或自动化率。

**官方价目：**本案例未验证数字化Marketplace/渠道/套餐价目。私有条款、示例价格、计量维度与合成用量分别列入预算。数量、单价和运营时长未指定，不等于零。官方十秒规则既不是费率，也不是性能benchmark。

## ⑥ 上线清单与官方来源

- [ ] 核验实际发行商注册、支持API版本与商业offer。
- [ ] 留存针对准确变更的客户明确批准。
- [ ] 读取当前订阅及allowed customer operations。
- [ ] 展示自助修改前检查CSP和转移后限制。
- [ ] 只选客户实际可选套餐并核私有受众。
- [ ] 复核套餐数量范围与地理适用。
- [ ] 分离套餐/数量operation，不承诺跨步原子性。
- [ ] 保存operation ID并跟踪Operation-Location。
- [ ] 应用前校验webhook身份和Get Operation。
- [ ] 区分顶层请求值与嵌套当前订阅值。
- [ ] callback不等待慢模型或人工审批。
- [ ] 明确处理文档自动接受窗口。
- [ ] 区分请求Success/Failure与查询状态枚举。
- [ ] 去重并串行协调，冲突后先对账再重试。
- [ ] 完成后分别读渠道订阅和真实服务权益。
- [ ] 财务/权益修复另行授权；本研究未执行。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [Fulfillment Subscription APIs v2](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-subscription-api)：可选套餐、变更限制、明确批准、异步operation与套餐/数量分开调用。
- **S2** [SaaS webhook实现](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-webhook)：HTTP收妥、Get Operation校验、请求/当前payload角色与回应窗口。
- **S3** [SaaS订阅生命周期](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-life-cycle)：更新期间保持活跃、不同发起方流程及自动接受。
- **S4** [Fulfillment Operations APIs v2](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-operations-api)：pending/status/PATCH契约、状态拼写及较新更新冲突。

AI辅助原创架构综合。实际offer、批准及权益变更由商业、财务与服务负责人复核。
