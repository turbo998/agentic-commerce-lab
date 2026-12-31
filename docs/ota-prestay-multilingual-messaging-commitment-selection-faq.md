# OTA 入住前沟通 Agent：消息发出，不等于酒店已答应，更不等于改订或付费完成

[English](ota-prestay-multilingual-messaging-commitment-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向晚到、床型、提前入住等多语客服流程。案例 `synthetic`、业务结果 `not_measured`；未读取真实对话、联系酒店、上传附件或支付。

## 📌 核心选型结论速览

**已有Rapid且需自定义旅客/客服体验，评估Conversation API；需要预建UI且库存适配，评估Property Message Center；Demand伙伴按其Messaging API做独立适配，未准入/紧急例外交TMC人工。** 先选真实预订渠道与能力，再选Copilot Studio客服代办或专业代码编排，不能把聊天机器人上线当酒店服务接通。[S1][S2][S3]

通信链应分清：旅客批准发送 → 系统接收/处理 → 消息/附件送达 → 酒店原文答复及条件 → 必要的正式改订/费用批准 → 订单/财务回执。**技术ACK、topic tag、message accepted均不代替酒店承诺或买家付款授权。**

发信也不一定低风险：自动发“我同意加价换房”可能产生商业义务。只允许政策内的受限询问，涉及费用、取消、改订或条件承诺时，先让旅客/企业审批准确内容，不给模型无限代客答应的权力。

## 🎯 Q&A：怎样把“联系酒店”变成可负责的商业服务？

### Q1：多人多房预订，Agent能否把一条对话当整份行程的授权？

不能。Rapid每个booked room有一条conversation，入口来自当前Manage Booking；多房可以各有不同对话。Demand需accommodation加conversation/reservation ID，两个ID同时给时conversation优先。[S1][S2]

服务端校验当前旅客/代理确有该预订与房间权限，只把必要文本交给翻译/模型，不能把整批账户消息或签名链接放进单个顾客上下文。Rapid代旅客发送在对方与API中会表现为traveler，文案必须披露由代理代表旅客发送；内部也保存真实actor和批准版本。[S1]

### Q2：Booking的confirm、Rapid的上传204，能告诉旅客“酒店已收到并确认”吗？

不能。Demand `/messages/latest/confirm`确认**本集成已经处理消息**，不是客人已收到，也不是酒店同意。`/latest`请求体被忽略，不按conversation过滤；宜由受控账户级inbox接收、按预订分发，持久化/路由处理后确认对应IDs，并核对confirmedMessages。没有确认会影响继续接收新消息。[S2][S3]

Rapid附件先上传，再异步扫描/关联；S3的204只是传输确认，只有对应attachment.success表示附件已处理并加入，不代表酒店已读。附件请求携带的文本会随成功文件一起发，另调add_message会重复发文；failure/rejected事件要显式通知/人工处理，不绕过平台保护重复外发。[S1]

### Q3：酒店回复“可视空房安排”或发来加价链接，Agent应该做什么？

保留原文、房间、时间与条件，不能在翻译总结中变成“保证提前入住”。明确区分询问、条件答复、酒店明确承诺和正式预订变更；收费或改订需求返回准确报价/批准与受支持执行流程，不按消息里的链接自动付款。

对酒店HTML、链接和附件按不可信内容处理，不能变成Agent工具指令。发送超时先回读原conversation或已知message IDs，无法确认时不自动重发带承诺内容；临近入住/能力不可用交有owner的人工工单，而非成功形回退。原生改订/支付与消息工单分别对账。

## 🧭 图解：渠道选择与端到端服务闭环

[交互式消息/承诺场景](../reports/2026-12-31-commerce-peer/study.html#prestay-messaging) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/prestay-messaging/architecture.svg)

```mermaid
flowchart TD
    A["入住前沟通诉求"] --> B{"真实预订渠道/库存/准入"}
    B -->|Rapid，需自定义体验或Vrbo| C["Conversation API + 自建/已有客服UI"]
    B -->|Rapid且需预建UI、非Vrbo支持范围| P["Property Message Center"]
    B -->|Demand Messaging合格预订，非TPI| D["Demand消息适配"]
    B -->|未准入/不支持/紧急| H["有owner的TMC人工"]
    C --> G["旅客批准内容 → 原文答复与条件 → 明确服务状态"]
    P --> G
    D --> G
    G --> F["有费用/改订则独立报价批准与订单/财务执行"]
```

```mermaid
flowchart LR
    U["旅客诉求与发送批准"] --> A["Agent：翻译/提案/摘要，保原文"]
    A --> C["控制面：actor/预订/room/内容范围"]
    C --> M["原生消息适配与send-intent记录"]
    M --> P["酒店/物业"]
    P --> I["账户级inbox/通知：持久化、去重、按预订分发"]
    I --> A
    I --> S["服务承诺/条件/人工待办"]
    S --> F["独立改订/费用批准服务"]
    F --> R["原生订单与财务回执"]
```

```mermaid
sequenceDiagram
    participant U as 旅客/企业批准方
    participant G as 沟通控制面
    participant V as 原预订消息渠道
    participant H as 酒店
    U->>G: 需求、日期时区与允许发送范围
    G-->>U: 准确翻译草稿，费用承诺另批
    U->>G: 批准此消息
    G->>V: 当前合法room/conversation上下文发送
    V-->>G: 技术接收/附件处理中，不是酒店承诺
    V->>H: 按渠道实际规则递送
    H-->>V: 原文答复及条件
    V-->>G: 消息/通知
    G->>G: 去重、处理、保原文与权限隔离
    G-->>U: 明确条件/未解决问题，不扩大保证
    Note over U,G: 有费用或改订，再走独立批准与真实执行回执
```

## 📊 平台/构建路径选型矩阵

| 路径 | 应用/生态与接入 | 关键边界 | 成本/运维 |
|---|---|---|---|
| Rapid Conversation API + 专业代码Agent服务 | 自定义旅客/客服前端、已有Rapid及已enroll物业；支持Vrbo沟通 | 一房一conversation；agent代发披露；原生链接/过期、通知和附件异步状态 | 自建UI/inbox/翻译、事件/附件处理与人工接管；无数字价目 [S1] |
| Rapid Property Message Center + 客服辅助 | 需要预建沟通UI、符合其旅客/agent模型的供应 | 不适配Vrbo；上线要求和邮件路由要另核，不等于自定义API全能力 | 少自建UI但自定义/自动化边界不同；合同与人工作业未测 [S1] |
| Demand Messaging + 受控消息服务 | 合格affiliate，API v3.2/v3.3按实际契约；连CRM/客服前端 | 当前TPI库存不支持；latest是账户级feed，处理ACK非guest receipt | 轮询/inbox、confirm核对、图片处理、按预订隔离与异常 [S2][S3] |
| Copilot Studio客服代办 + 后端适配 | 员工发起/复核、已有服务工单治理 | 生成编排可选工具，但不代表有现成Rapid/Demand连接器或内容/费用授权 | 低代码前端仍需安全业务工具与连接/后端运维 [S4] |
| TMC/人工 | 能力缺失、临近入住、条件复杂或需升级 | 明确接管人/期限/原文与批准；不把工单创建当解决 | 以已解决请求/人工时间核算，不能假定总比API贵 |

附件校验不能互套：Rapid文档列PNG/PDF/JPEG、5 MB；Demand列PNG/JPEG base64、1 MiB。原生可读/发送窗口也不等于企业应保留数据的期限。[S1][S2]

## 🧪 服务完成率、成本与七卡报告

测“旅客正确理解且得到所需条件答复/人工方案”的解决率、错承诺/重复消息、翻译数值/日期错误、酒店响应与人工接管；不要把API耗时、技术ACK或topic分类当服务解决。

`C = 渠道合同 + 消息轮询/通知 + 附件处理/存储 + 翻译/模型 + 权限/审计 + 人工接管 + 错承诺补救`。发送量、会话数和已解决服务请求是不同分母。

| 项目 | 状态 / 属性 |
|---|---|
| 解决率、取消挽留、P95、翻译正确率、真实成本 | `not_measured` / JSON `null` |
| 消息范围、ACK、附件规则与库存限制 | 官方契约，非本次运行 |
| 费用/预订确认 | 必须另有真实事实与批准；不从消息投递推出 |
| 数字official_list_price | 本轮未核，未知不补零 |

[七卡](../reports/2026-12-31-commerce-peer/prestay-messaging/index.html)列为待测：多房上下文、agent披露、附件204/扫描失败、processed ACK、条件答复与费用承诺。只做声明场景，不测试真实酒店。

**能力雷达**：本轮核验Rapid Conversation/预建UI与Demand Messaging现行能力；Demand检索metadata标12月17日，正文未给可证明当日首发的记录。例子里的入住日期、消息时间和“new”文案不当首次发布日期或热度。

## 🛠️ 商业上线评审 Checklist

- [ ] 核伙伴准入、真实预订、物业enrollment、库存与渠道支持。
- [ ] actor/guest/room/conversation权限正确，账户feed不直接给单顾客或模型。
- [ ] 多语保留原文/日期/金额/条件；发送内容范围有旅客/企业批准。
- [ ] 代发角色透明，不能承诺未获准费用、取消或改订。
- [ ] 处理ACK、投递、扫描、酒店答复与服务完成分开记录。
- [ ] Demand确认processed IDs并核confirmedMessages；不因200假定全确认。
- [ ] Rapid附件文本不重复add_message；失败/抑制显式升级，不绕过保护。
- [ ] 链接按expires与合法上下文更新；权限不足停用，不猜conversation IDs。
- [ ] HTML/链接/附件不是工具指令；费用与改订返回受控正式流程。
- [ ] 超时先回读，人工接管有owner；消息、订单和财务分别对账。
- [ ] 保存与删除按企业用途/合规政策，不把供应商最大可读期当保留要求。

### 官方来源

- [S1 · Rapid Conversation API、附件、代发身份与Property Message Center](https://developers.expediagroup.com/rapid/lodging/manage-booking/conversation-solutions)
- [S2 · Demand Messaging概览、TPI限制与附件](https://developers.booking.com/demand/docs/messaging/about-messaging)
- [S3 · Demand消息处理、账户feed与confirm语义](https://developers.booking.com/demand/docs/messaging/manage-messages)
- [S4 · Copilot Studio standard-harness生成编排](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)

原创 AI 辅助研究，不构成真实发信、酒店承诺、改订或付款权限。
