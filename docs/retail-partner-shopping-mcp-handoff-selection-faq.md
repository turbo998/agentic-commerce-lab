# Amazon × Instinct新发布：Shopping MCP导购、结账交接与预授权代购怎么选？

**语言**：中文 | [English](retail-partner-shopping-mcp-handoff-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 24 · **当日能力突破跟踪**  
[交互H5](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/index.html)

## ① 📌 核心选型结论速览

**2026-12-21的新能力是跨助手发现/推荐与Amazon内继续购物，不是“连上MCP就能免确认全网代购”。** Amazon公告原始页面 `article:published_time=2026-12-21T13:30:16.021Z`，即BJT12月21日21:30；本班12月22日凌晨核验正文与metadata。[S1]

| 路径 | 已证实能力 | 不应推断 |
|---|---|---|
| Amazon × Instinct | 美国Instinct用户在iMessage/RCS发现Amazon商品，无需关联Amazon账户；跳Amazon继续研究/登录账户内购买 | 通用Shopping MCP公众接入、Instinct获得本次代下单权 |
| 商家自有OpenAI commerce plugin | 结构化产品/购物车/受支持checkout；否则continue_url | 所有plugin统一schema或所有商品都能对话内买 |
| Shop spend permissions | 经批准client、Shop内批准且get_account为active后，覆盖范围内Shopify checkout可按既有授权购买 | 仅创建pending就获批、可付所有外站或无视escalation |

这是分层选型：**工具连接 → 商业能力/准入 → 账户与范围授权 → 当前购买 → 原订单回执**。没有实购/授权/账户关联；热度排名、转化、时延和费用均未独立测量。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Amazon说无需登录/关联，是否代表Instinct可直接从Amazon扣款？

不代表。官方说明无需setup/账号关联即可发现，产品进一步研究和安全购买转到Amazon app/website，登录Amazon账户的客户可在Amazon结账；发布范围为美国Instinct用户的iMessage/RCS体验。[S1]

“agent-to-agent conversation”是公告对协作方式的描述，正文明确提到Shopping MCP，但**没有证明采用同名A2A标准协议**，也未给出通用开发者端点/准入/费率。本研究不把既有合作公告变成任何开发者都能直接调用的GA接口。

Instinct官网另有一般性“购买前向用户确认”和支付能力说明，不能把整个平台其他场景的权限移植到这次Amazon推荐合作。[S2] 推荐中换/删商品也不单独证明已操作真实Amazon订单或预留库存。

### Q2：自有商家要跨助手导购，MCP比网页自动化好在哪里？是不是装一个server就能端到端卖？

OpenAI当前指南建议headless plugin（MCP server + skills），结构化工具避免依赖页面布局；工具拥有商家价格、可用性、交易状态和确认。商品发现/购物车可guest，账号在适用checkout阶段接入并保留购物车；guest customer不表示server之间没有认证。[S3]

但指南中的tool名/schema是示例，不是统一强制标准。商品在库、当地可配送、选定offer可通过该integration结账仍不同；不能完成所需步骤就返回真实 `continue_url`。插件也不自动更快，必须测实际端到端流程。[S3]

因此合作导流、商家自有交易工具和付款授权是不同选项；不要从“MCP兼容”推断跨商家统一账户、购物车或支付权限。下图是参考架构，**不是Amazon已披露内部设计/tool schema**。

### Q3：既然有Shop spend permission，是否只要生成链接就可不再问用户，甚至覆盖Amazon？

不是。`create_spend_permission`仅向Shop提出条款并返回pending/continue_url，不付款；返回值不表示Shop已校验/保存。只有经批准client具备对应capability且用户在Shop批准、`get_account`返回active后，才可用于符合范围的Shopify `complete_checkout`。[S4]

它不支付非Shopify站点的spend requests；后者是独立逐笔批准流程。[S4] 应在用户明确提出预先批准需求，或已成交后接受一次设置提议时使用；不能在选品/当前checkout中把开通额度作为购买前置或反复诱导。

后续checkout仍核商家/商品/数量/币种/总额与用户意图：真正已有覆盖授权时 `reviewer=agent`，不应再无意义重复确认；真正人工审完最终总额才标human。`requires_escalation`就交原continue_url让用户处理，不能拆单、换卡或重试绕过。[S4]

## ③ 🧭 直观可视化图解

先判需要发现、当前购买，还是用户明确要求的未来范围授权。

```mermaid
flowchart TD
    A["跨助手零售购物"] --> B{"目标/已验证能力"}
    B --> D["Amazon/Instinct已公布发现与推荐"]
    D --> H["跳Amazon核当前商品/账户/最终总额"]
    B --> T["自有商家支持的MCP交易工具"]
    T --> C{"支持且获批当前checkout?"}
    C -->|是| O["原商家订单/支付结果"]
    C -->|否/未知| H2["真实continue_url与明确handoff"]
    B --> F["用户明确要求未来预授权"]
    F --> P["单独Shop条款/批准/active核验"]
    P --> S["仅覆盖的后续Shopify checkout"]
```

偏好不等于资金权限，推荐响应也不等于原订单。

```mermaid
flowchart LR
    User["用户需求/最小偏好"] --> Assistant["个人/企业助手"]
    Assistant --> Discovery["获准目录/Shopping MCP合作或自有工具"]
    Discovery --> Candidate["当前商品候选/来源/市场"]
    Candidate --> Handoff["原商家app/web账户与checkout"]
    Candidate --> Own["自有商家可支持交易工具"]
    Own --> Gate["当前offer/权限/意图/实际批准范围"]
    Permission["独立批准且active的适用额度"] --> Gate
    Gate --> Result["原订单/资金权威结果"]
    Handoff --> Result
    Result --> Reconcile["可靠对账/后续服务，不以点击结案"]
```

本次Amazon公告的已证实路径保留人工到Amazon完成交易。

```mermaid
sequenceDiagram
    participant User
    participant Instinct
    participant Shopping
    participant Amazon
    User->>Instinct: 商品需求与偏好
    Instinct->>Shopping: 合作范围内推荐协作
    Shopping-->>Instinct: Amazon商品推荐
    Instinct-->>User: 继续购物链接
    User->>Amazon: 到原app/web核对商品与账户
    Amazon-->>User: 当前可用性/最终购买步骤
    User->>Amazon: 登录账户内完成购买
    Amazon-->>User: 原订单结果
    Note over Instinct,Amazon: 不据公告推断通用API或Instinct代扣款
```

## ④ 📊 平台/协议/授权横向选型矩阵

| 路径 | 适用场景 | 接入/生态 | 权限/风险边界 | 成本 |
|---|---|---|---|---|
| Amazon × Instinct | 美国现有Instinct商品发现 | 公告合作、iMessage/RCS、Amazon接续 | 发现无需关联不等于交易授权；公众开发者接入未核实 | 本研究未核得合作/API价，不能假设免费 |
| 自有merchant plugin | 商家掌握商品/原购物车/交易后端 | MCP + skills、商家schema/认证/平台准入 | guest与受保护动作分开；不支持步骤明确handoff | 工具/后端/认证/模型/运维与商家支付合同 |
| Shop已批准client | 用户明确希望既定范围未来代购 | Shop sign-in/capability/条款批准/active与checkout | 仅覆盖Shopify；原总额/用户意图/额度/卡与商家范围 | 接入与商家支付合同、对账/支持；未测 |
| 普通网页交接 | 没有获准交易API或需原生步骤 | 保留原链接、原账户/页面状态 | 不读写或捏造授权cookie；到站重核价格/变体/配送 | 浏览/模型/维护、handoff流失需测 |

MCP不是统一购物审批/支付协议或价格表；“A2A协作描述”、商家交易schema和具体spend permission不要混为一种权限。

## ⑤ 🧪 转化/成本测算与7-Card

```text
计划：未关联账号发现/非美国渠道/外站购买/guest后登录
      /pending冒充active/不覆盖的商家或币种/escalation/未知订单结果
TCO = 合作/准入 + 目录/工具/认证 + 模型/消息 + 当前商品/checkout
    + 实际支付/归因/对账 + 客服与异常恢复
度量分开：推荐展示→有效handoff→原商家checkout→已确认订单/退款后收入
真实转化/佣金或合作费/支付费率/p95/热度排名：not_measured
```

新发布来自供应商公告，不是本研究实测；不照搬官方selection规模当本地数据集。延迟/流失比较应固定渠道、市场、商品/变体和最终步骤，不能用一个工具调用数替代完成率。

[H5三场景](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/workbench.html)与[七卡](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/index.html)为合成架构准备度，不是实购benchmark。Shop的capability可能在get_account能读时仍拒绝创建额度，不应显示“全功能已连通”。[S4]

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 记明公告日期/美国iMessage/RCS范围，不外推全球/所有渠道。
- [ ] 区分发现免关联与checkout的原账户/批准。
- [ ] 不把“agent-to-agent”表述当已证实A2A协议实现。
- [ ] 未给公众API/费率时明确未知，不生成伪接入指南。
- [ ] 商品/variant/offer/配送/总额在原系统当前核验。
- [ ] guest发现与server认证、受保护动作分别设计。
- [ ] 支持与不支持checkout分别返回真实结果/handoff。
- [ ] Shop创建权限与get_account读取权限分别核验。
- [ ] pending链接/用户口头批准后仍核get_account active。
- [ ] 当前购买不以设置未来额度为前置，不反复提议。
- [ ] 不扩张用户币种/period/商家/卡/额度；更改需Shop批准。
- [ ] checkout更新保留真实intent/reviewer，人工标签不伪造。
- [ ] escalation不拆单/换卡/重试绕过，按原URL交接。
- [ ] 只凭原订单/资金结果对账，不把点击/回跳当成交。
- [ ] 不共享账户密码/验证码或原始私人资料；真实购物另行批准。

**官方来源，访问于2026-12-22 BJT**

- [S1 Amazon × Instinct 12/21公告](https://www.aboutamazon.com/news/retail/amazon-instinct-alexa-for-shopping)，正文及原始metadata实读。
- [S2 Instinct官网一般能力/购买前确认](https://instinct.com/)，非本次Amazon合作的扩权证据。
- [S3 OpenAI商家plugin指南](https://developers.openai.com/commerce/guides/build-a-plugin.md)
- [S4 Shop官方spend permission指南](https://shop.dev/docs/spend-permissions)

AI辅助研究；无实购、私人账户或金融操作。不含个人署名/资料或仿制服务图标。
