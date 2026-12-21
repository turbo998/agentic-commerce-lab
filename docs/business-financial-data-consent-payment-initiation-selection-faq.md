# 商业财务 Agent：银行数据同意、现金视图与付款发起选型 FAQ

**语言**：中文 | [English](business-financial-data-consent-payment-initiation-selection-faq.en.md)  
**班次**：2026-12-21 · Round 5  
[H5](../reports/2026-12-21-commerce-selection/financial-data/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/financial-data/index.html)

## ① 📌 核心选型结论速览

**账户已连接或读到余额，不等于允许付款，也不等于资金已为这笔付款预留。** 面向商户现金视图/对账的Agent应先保持只读边界，付款由独立协议、用户/企业批准和资金服务负责。

- **Stripe Financial Connections**：permissions决定可读数据；余额refresh异步，需检查状态与as_of，而非只看账户active。[S1][S2]
- **Plaid Data + Transfer**：Auth/Transactions数据与Transfer授权/创建不同；pending→posted常是旧ID移除、新ID增加。[S3][S4]
- **TrueLayer Data v3**：当前文档新集成入口为v3、UK范围；data connection scope不是Payments权限。[S5]
- **ERP/现金视图服务**：来源、币种、状态、data freshness与发票匹配分开；不据模型预测做信用/投资决定。

本篇只用官方公开资料与合成数据，**未连接任何真实金融账户**。准确率、现金/支付/时延/TCO `not_measured`。

## ② 🎯 业务方与架构师 Q&A

### Q1：余额1000、要付900，能直接执行吗？

不充分。合成余额有as_of、币种与balance type；current不一定考虑pending/holds，available也只是来源计算时点，不为本次付款锁定资金。[S2]

Stripe refresh开始或webhook到达都不等于成功，事件可对应succeeded或failed，余额可能null或陈旧；inactive账户不能refresh。[S2] 缺授权/过期同意或数据未知时显式拒绝动作，不能用旧缓存当最新资金或删scope“兜底”。

### Q2：同一采购付款pending100又posted110，财务Agent要累计支出210？

不能简单相加。Plaid sync中pending被removed、posted是新的added记录，匹配时用pending_transaction_id；二者可能不在同一分页，名称/金额也可能变。[S3] 有银行不提供pending或匹配为null，不能根据缺字段强判关联。

原账保留added/modified/removed与cursor更新，按完整增量应用，展示pending和posted层次。Posted也不是永不变化；退款/机构调整仍可更新。付款发起、供应商实际到账和银行交易视图是不同证据。

### Q3：客户已同意data access，为什么还需付款同意或重新连接？

数据scope允许读取，不自动构成每笔debit的Proof of Authorization。Plaid Transfer还需授权对象、风控结果和创建；approved在某些无法评估风险情形也可能出现，decision_rationale不能忽略，不把它当无退回保证。[S4]

TrueLayer v3使用connection及其scope，过期或撤销需新的授权旅程；当前reconfirmation endpoint标in development，不能据概念文档自造可用接口。[S5] Data v1/v3集成流程差异明显，不能把v1示例当v3。客户银行认证由官方/合规UI完成，不向Agent传银行密码/验证码。

## ③ 🧭 端到端图解

先选只读商业需求，再决定是否独立加入付款轨。

```mermaid
flowchart TD
    A["商户现金视图/对账"] --> B{"数据产品"}
    B -->|Stripe生态| C["Financial Connections permissions/refresh"]
    B -->|Plaid覆盖| D["Data products/sync"]
    B -->|TrueLayer适用范围| E["Data v3 connection"]
    C --> F["受控只读账本与Agent解释"]
    D --> F
    E --> F
    F --> G{"需要付款?"}
    G -->|是| H["单独付款授权/资金服务"]
    G -->|否| I["保持只读，不扩scope"]
```

不要把银行数据接地当支付权威。

```mermaid
flowchart LR
    U["真实用户数据同意"] --> C["支持的connection/scope"]
    C --> R["Refresh/sync结果与时间"]
    R --> L["币种/状态/增量账本"]
    L --> A["Agent财务解释"]
    A --> P["单独企业/客户付款批准"]
    P --> T["Transfer/PSP原对象"]
    T --> E["银行/ERP实际资金对账"]
```

数据失败不升权或制造最新余额。

```mermaid
sequenceDiagram
    participant Agent
    participant Consent
    participant Data
    participant Buyer
    participant Pay
    Agent->>Consent: 业务必需scope/账户范围
    Consent->>Buyer: 官方同意/认证旅程
    Buyer-->>Consent: 真实data决定
    Consent->>Data: 有效scope的refresh/sync
    Data-->>Agent: 状态/as_of/币种/完整增量
    alt 数据/同意未知
        Agent-->>Buyer: 明确未知/重新连接，不付款
    else 需要付款且独立批准满足
        Agent->>Pay: 原范围内的有界提案
        Pay-->>Agent: 实际授权/transfer状态，非数据可读证明
    end
```

## ④ 📊 产品/权限矩阵

| 路径 | 场景/生态 | 接入成本 | 数据/付款边界 | 费率/TCO |
|---|---|---|---|---|
| Stripe Financial Connections | Stripe商户数据/银行账户收集 | 注册、权限、refresh与原支付映射 | active非fresh；permission_method非任意购买同意；payment path另验 | 数据/refresh、支付、运行/合规，未测 |
| Plaid Data + Transfer | 支持账户的数据与银行付款 | Item/Link、cursor增量、单独Transfer资格 | Auth≠授权；sync pending/posted非同ID；approved不保零风险 | 产品/调用/Transfer合同与运营，未测 |
| TrueLayer Data v3 + 独立Payments | 当前UK Data v3覆盖 | Connection/scopes、托管UX与版本 | Data非Payments；reconfirmation尚开发；实际regulated资格 | 合同/地区/数据/支付与运行，未测 |
| ERP/银行接口 + 专业代码 | 既有企业对账/现金可视 | 较高；来源/币种/时间、权限与对账 | 框架不赋支付权限，read-only默认边界明确 | Connectors/model/tools/DB/人工，未测 |

账户/国家/银行/产品覆盖按实际合同与provider核验；不以营销银行总数承诺本企业账户可连接，也不引用未经核验的全球统一单价。

## ⑤ 🧪 验收与完整成本

**合成**pending100被移除、posted110加入，声明匹配已建立；最终posted支出110，不是210。实际ID/时间/金额全为示例，未访问用户金融资料。关联未知时保留未知，不误合并无关交易。

```text
计划：同意撤销、refresh失败/陈旧、币种不同、跨页pending移除、posted修改
TCO = 数据产品/调用 + 支付轨 + 合规/存储/运行 + 人工对账/异常
数据refresh时延、银行as_of、付款settlement时延分开
余额/预测/支出匹配/付款成功率：not_measured
```

[H5](../reports/2026-12-21-commerce-selection/financial-data/workbench.html)展示数据同意、失败refresh与pending变更；[七卡](../reports/2026-12-21-commerce-selection/financial-data/index.html)不是金融数据模型评测。

**当日追踪**：已核查TrueLayer当前v3入口/UK范围与尚开发的reconfirmation、Stripe refresh可用性边界和Plaid增量语义；未建立12月21日同日launch/热度证据。旧Data v1“支持国家”不外推v3。

## ⑥ 🛠️ 上线 Checklist

- [ ] 只请求业务必需data scope与正确账户范围。
- [ ] 数据同意、付款POA与企业购买批准分开。
- [ ] 银行密码/OTP由用户直接完成，不交模型。
- [ ] Refresh事件后读取实际status、as_of与下次可用时间。
- [ ] Current/available/credit、币种、null/陈旧状态分开。
- [ ] Pending/posted/removed/modified与分页cursor一致应用。
- [ ] 无匹配ID不强行合并或重复计数。
- [ ] 过期/撤销同意显式重连，不扩权兜底。
- [ ] 真实产品版本、地区/机构与regulated资格核验。
- [ ] Transfer approved、created、settled与银行到账分层。
- [ ] 数据与现金/ERP对账原事件可审。
- [ ] 不存真实金融资料至公开包，不作信用/投资自动决策。

**官方来源，检索于2026-12-22 BJT**

- [S1 FC fundamentals](https://docs.stripe.com/financial-connections/fundamentals?locale=en-GB)
- [S2 FC balances](https://docs.stripe.com/financial-connections/balances?locale=en-GB)
- [S3 Plaid transaction states](https://plaid.com/docs/transactions/transactions-data/)
- [S4 Plaid Transfer](https://plaid.com/docs/transfer/creating-transfers/)
- [S5 TrueLayer Data v3](https://docs.truelayer.com/docs/enable-your-users-to-connect-their-bank-account)
- [Data v1版本对照](https://docs.truelayer.com/docs/data-api-basics)

AI辅助商业架构研究，非实际银行连接/支付、金融建议或监管合规认证。
