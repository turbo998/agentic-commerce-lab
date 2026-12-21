# 企业采购 PunchOut Agent：购物车回传、申请与正式 PO 选型 FAQ

**语言**：中文 | [English](enterprise-punchout-cart-requisition-po-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 1，与上班30轮分开计数。  
[交互工作台](../reports/2026-12-21-commerce-selection/punchout/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/punchout/index.html)

## ① 📌 核心选型结论速览

**供应商网站的“Checkout”可以只表示返回采购申请，不是向供应商下单。** 企业导购应优化寻源与申请准备，正式采购仍由采购系统/ERP产生被批准的PO。

| 已有生态 | 推荐起点 | 不能省略的边界 |
|---|---|---|
| Dynamics SCM采购 | External catalog + requisition workflow + PO发送 | 报价有效期、法律主体/品类政策、PO确认与batch发送 |
| Coupa采购 | Supplier PunchOut + Coupa申请/PO流程 | Cart return、申请批准、PO投递分别验证 |
| SAP采购/Commerce | 已验证的Ariba–Commerce PunchOut集成 | Supplier cart不代替采购批准，具体产品版本/伙伴支持另验 |
| 多ERP/专业代码Agent | 受控catalog适配 + 原生采购系统 | 不自造PO批准；API身份不扩大采购权限 |

本篇比较商业流程，不钻cXML字节细节。没有用户数据、真实采购或模型评测；商业指标 `not_measured`。

## ② 🎯 业务方与架构师 Q&A

### Q1：采购员已在供应商页面Checkout，为什么Agent还不能说“订单已成功”？

Dynamics官方说明该站点目的是收集报价，不是允许员工在外部站点实际下单；返回购物车转为requisition lines，之后提交workflow。[S1][S2] Coupa官方流程同样先cart回传、再申请批准、然后生成PO发送供应商。[S3]

面向用户至少区分：**目录已返回 → 申请已提交 → 批准已完成 → PO已确认/发送 → 供应商接单 → 履约/发票/付款**。哪些状态合并展示由真实产品决定，不能由LLM一句“done”覆盖。

### Q2：PunchOut价格很新，能跳过批准后的价格/主体重验吗？

不能把“目录返回时新”当成“稍后发PO时仍有效”。Dynamics有配置的Default expiration；requester、buying legal entity和receiving unit改变会影响可访问目录与采购政策。[S1][S2]

在原批准范围内重验供应商、sku/单位、数量、币种、运费/税费、地址与quote有效期。发现实质变化按企业政策重批，不能私自替换供应商/付款条件。品类权限、企业预算与支付授权分开；有目录登录权限不代表可支付。

### Q3：PO已Acknowledged是否代表已发货，取消PO是否保证取消供应商订单？

不是通用保证。Dynamics的PO请求Acknowledged可能根据配置的供应商响应文本判定，是投递层信号，不足证明发货/付款。Test模式生成文档但不发送。[S5]

更新/delete消息也受配置和供应商接受能力限制，官方指南指出有供应商要求通过人工联系变更/取消。[S5] 保存PO版本、原投递标识与supplier order引用；结果未知先查询/人工，不能换ID重复下单，也不能把本地取消当资金已退。

## ③ 🧭 直观可视化图解

按已有采购权威选平台，而不是按能否运行浏览器。

```mermaid
flowchart TD
    A["企业商品寻源/导购"] --> B{"采购权威"}
    B -->|Dynamics SCM| C["External catalog与requisition"]
    B -->|Coupa| D["PunchOut cart与Coupa workflow"]
    B -->|SAP采购| E["已验Ariba/Commerce流程"]
    C --> F["批准申请与正式PO"]
    D --> F
    E --> F
    F --> G["供应商接单与资金/履约核验"]
```

控制面负责策略/批准，交易数据面负责有界操作与回读。

```mermaid
flowchart LR
    U["用户/Agent候选"] --> P["身份/法律主体/品类政策"]
    P --> C["供应商目录与报价"]
    C --> R["Cart回传/申请"]
    R --> A["预算与采购批准"]
    A --> O["PO确认/投递Outbox"]
    O --> S["供应商真实订单"]
    S --> L["履约/发票/付款对账"]
```

超出原批准范围时不自动发单。

```mermaid
sequenceDiagram
    participant Agent
    participant Supplier
    participant Procure as 采购系统
    participant Reviewer
    Agent->>Supplier: 受权PunchOut会话选品
    Supplier-->>Procure: Cart/报价回传，不是PO
    Procure->>Reviewer: 当前申请与完整条款
    Reviewer-->>Procure: 真实采购决定
    Procure->>Procure: 范围/版本/有效期/预算重验
    alt 变化或未知
        Procure-->>Agent: 更正/重批，不执行新PO
    else 条件满足
        Procure->>Supplier: 正式PO有界幂等投递
        Supplier-->>Procure: 原投递/真实接单状态分开
    end
```

## ④ 📊 多平台横向决策矩阵

| 平台/路径 | 适用场景与覆盖 | 接入成本 | 风控/运维边界 | 费率/API与TCO |
|---|---|---|---|---|
| Dynamics External catalogs | 已有SCM法律主体/采购品类 | 供应商、units/currency、catalog和workflow配置 | Cart return非PO；test/live/batch、expiry与版本单独验收 | ERP许可、连接器/运行/人工，当前报价未测 |
| Coupa PunchOut | 已有Coupa供应商网络 | Supplier onboarding、PunchOut/PO契约与验收 | 回传仅生成申请，批准后PO；生产资格/具体版本需核验 | 合同/集成/支持/异常人工，未测 |
| SAP Ariba/Commerce | 已有SAP采购与供应商Commerce | 产品/版本与伙伴链路验证 | 用户界面返回requisition；不能外推所有cXML实现已认证 | SAP合同、适配、治理与运行，未测 |
| 专业代码 + 原生采购API | 多目录/多ERP与定制策略 | 较高；身份、持久状态、Outbox与对账 | 框架不赋采购批准；付款/预算保持独立权威 | Model/tools/hosting/DB/人工/补偿，未测 |
| 人工申请辅助 | 目录/接口或条款不明 | 较低开发、较高人工 | 生成草稿不声称成功下单；使用原生批准 | 人工成本/延误/差错，未测 |

本次Coupa正文跳转unsupported-browser，SAP正文为骨架；相关商业流程仅用官方索引并明确证据边界，不冒充客户账户或端到端互通验证。

## ⑤ 🧪 验收、成本与七卡

**合成场景**：10件办公用品×100=1000；cart returned=true、requisition approved=false。只可显示“采购申请待批准”，不能产生PO或付款。`1000`为synthetic金额，不是official_list_price。

```text
计划验收：未批准cart、过期报价、主体变化、重复回传、未知投递、取消不支持
完整TCO = 平台许可 + 适配/运维 + 人工批准/异常 + 有证据的错单/补偿
每有效PO成本的分母须是真实有效PO，不是cart checkout次数
转化/节省/p95/付款成功率：not_measured
```

[交互H5](../reports/2026-12-21-commerce-selection/punchout/workbench.html)允许切换三种声明场景，展示控制决定；[七卡](../reports/2026-12-21-commerce-selection/punchout/index.html)为架构阅读，不是模型benchmark，未造性能柱图。

**当日能力追踪（2026-12-21）**：未建立同日新发布/热度证据。可核查的Coupa公开2026 release-note索引更新于12月9日，多数产品release notes需登录；这不能推出新PunchOut能力。保留“公开资料不足”，不制造当日突破。[S6]

## ⑥ 🛠️ 商业上线评审 Checklist

- [ ] Cart return、requisition、PO、supplier order与payment状态分开。
- [ ] 可信身份映射requester/法律主体/品类与供应商。
- [ ] 目录会话不可直接绕过申请发实际订单。
- [ ] 报价有效期、单位、币种、费用和地址完整。
- [ ] 批准绑定实际申请/PO版本与购买范围。
- [ ] 预算、采购批准和付款权限独立。
- [ ] Test模式不报真实投递；Acknowledged不报履约。
- [ ] 原请求/PO幂等去重，未知结果先回读。
- [ ] Supplier变更/取消支持有真实契约，失败人工闭环。
- [ ] 不能把浏览器/API可调用当生产互通认证。
- [ ] 成本分母与原事件可审，缺测量不补零。
- [ ] Token/采购凭证不进模型/日志或公开包。

**官方来源，检索于2026-12-21 BJT**

- [S1 Dynamics setup](https://learn.microsoft.com/dynamics365/supply-chain/procurement/set-up-external-catalog-for-punchout)
- [S2 Dynamics use](https://learn.microsoft.com/dynamics365/supply-chain/procurement/use-external-catalogs-for-punchout)
- [S3 Coupa ordering](https://docs.coupa.com/en/supplier-documentation/coupa-for-suppliers/supplier-integration-resources/cxml-examples/purchase-orders-and-punchouts/punchout-ordering)，官方索引，直取被页面兼容门禁限制。
- [S4 SAP PunchOut UI](https://help.sap.com/docs/SAP_COMMERCE_COMPOSABLE_STOREFRONT/d1ca9a1517f847a5b57b4e08400807c1/5313a1c045424e5497a98067b38059f2.html)，官方索引，直取骨架。
- [S5 Purchasing enhancements](https://learn.microsoft.com/dynamics365/supply-chain/procurement/purchasing-cxml-enhancements)
- [S6 Coupa release notes](https://docs.coupa.com/en-us/supplier-documentation/coupa-for-suppliers/announcements-and-general-information/coupa-supplier-portal-release-notes)，官方索引，非同日发布验收。

AI辅助商业架构研究；非法律、实际采购或平台许可承诺。
