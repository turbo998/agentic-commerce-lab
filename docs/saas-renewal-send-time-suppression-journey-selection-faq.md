# SaaS续费挽留Agent：客户已续费或退订后，怎样阻止过期优惠继续触达？

**语言**：中文 | [English](saas-renewal-send-time-suppression-journey-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 23  
[交互H5](../reports/2026-12-21-commerce-selection/renewal-journeys/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/renewal-journeys/index.html)

## ① 📌 核心选型结论速览

**进入“高流失风险”分群，不等于未来每次发送仍合格。** 续费挽留要分别验证目标订阅/周期的Billing事实、优惠范围、发送时同意和旅程退出/队列语义；营销编排不直接修改订阅或承诺折扣。

| 平台 | 优先考虑 | 关键门禁 |
|---|---|---|
| Customer Insights - Journeys | 既有Dataverse/Customer Insights | 入口排除与运行中exit不同；contact-point consent在发送前检查 |
| Braze Canvas | 事件驱动多渠道与上下文匹配 | exception event/Delay/triggered step不同，目标订阅匹配 |
| Marketing Cloud Engagement Journey Builder | Salesforce/Data360营销体系 | Journey Data快照、Contact Data评估时值、segment刷新非自动退旅程 |

没有真实客户分群、发消息、创建旅程、发优惠或改订阅；留存/转化/时延/成本 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：从入口分群剔除已续费客户，或者把旅程End date改为现在，就能停住所有后续优惠吗？

不能。Microsoft明确入口exclude只阻止进入，而exit by segment移除运行中客户；触发事件也可使客户退出。End date只停止新进入，已经在旅程中的客户继续；Stop又是不同操作，已发送邮件仍可能后续投递/打开，统计继续更新。[S1]

Salesforce官方Trailhead同样说明：Data360 segment刷新后不再属于该segment的既有旅程成员，不会自动被踢出；Journey Data是入口快照，Contact Data是评估时data extension值，仍需考虑源数据更新延迟。[S2]

因此订单/订阅的“已续费”必须来自正确业务权威并关联目标subscription和renewal period，不能把任意一次购买当作所有订阅都已续费。跨队列的取消/抑制按平台实际能力测试，不承诺一个异步信号就让已发送内容从客户邮箱消失。

### Q2：三个平台exit都是立即的吗？退出数能当挽留成功数吗？

不是同一语义。Microsoft文档描述event/segment运行中退出；Salesforce Help则说contacts在离开wait activity时按exit filters移除。[S1][S3]

Braze exception event会立即标记退出，但Delay要等该step结束才完全离开、不推进后续step；time-relative filters及triggered steps还有不同窗口行为。配置应区分事件型完成信号与“最近一小时”这类会随时间失效的条件。[S4]

Braze也明确conversion在退出后、归因窗口内仍可计数；exit与conversion不是相同指标。[S4] 应用要按同一订阅/周期核对实际续约、折扣和退款，不能把平台exit、点击或goal计数当增量留存/净收款。

### Q3：MCP连上Customer Insights，能否让Agent自动查分群、改同意、建旅程、发最大优惠？

不能从“同一服务器”推断所有工具同范围。当前MCP文档明确 `get_customer_segments`只返回Customer Insights - Data segments，没有工具返回Journeys segment membership；`check_consent`按contact point/channel/purpose/topic检查，不能用来修改consent。[S5]

`create_journey`是该server唯一写工具，**不幂等，重复调用会创建两个journeys**；超时先从授权原系统确认结果，不能默认失败重试。`validate_email`只验证既有邮件且不修改它，不表示已获商业优惠批准或已发送。[S5]

Journeys同意按email/phone等contact point而非contact record保存，发送前按实际purpose/topic/模型检查；产品技术“Will send”不是法律建议或自动折扣权限。[S6] 预测流失只是候选信号，批准的offer catalogue、Billing当前状态和用户接受仍应独立。

## ③ 🧭 直观可视化图解

先按数据/渠道体系选，再核验运行中的退出与发送行为。

```mermaid
flowchart TD
    A["SaaS续费挽留"] --> B{"现有数据与消息平台"}
    B --> C["Customer Insights - Journeys"]
    B --> R["Braze Canvas"]
    B --> S["MC Engagement Journey Builder"]
    C --> V["目标订阅/周期、当前Billing与offer资格"]
    R --> V
    S --> V
    V --> P["发送时同意/用途/频控与当前eligibility"]
    P --> G{"仍合格?"}
    G -->|是| M["批准范围内消息/优惠提议"]
    G -->|否/未知| E["明确抑制/退出/人工，不改订阅"]
```

不要让营销数据快照成为财务真相。

```mermaid
flowchart LR
    Billing["订阅/续费/资金权威"] --> Events["可靠业务事件与订阅周期映射"]
    CDP["CDP/预测分群候选"] --> Journey["旅程编排/等待/退出"]
    Events --> Journey
    Consent["当前contact-point同意与消息用途"] --> Gate["发送资格/优惠范围检查"]
    Journey --> Gate
    Offers["批准offer目录/预算/期限"] --> Gate
    Gate --> Send["消息平台实际发送/取消能力"]
    Send --> Customer["客户明确接受"]
    Customer --> Quote["当前报价/合同确认"]
    Quote --> Billing
```

已续费或opt-out时不再把旧旅程提案当执行授权。

```mermaid
sequenceDiagram
    participant Agent
    participant Journey
    participant Billing
    participant Consent
    participant Customer
    Agent->>Journey: 已批准范围的挽留候选
    Journey->>Billing: 核目标订阅/周期当前状态
    Journey->>Consent: 核当前渠道/purpose/topic
    alt 已续费或不合格或未知
        Journey->>Journey: 按平台抑制/退出并记明原因
    else 仍合格且offer获批
        Journey-->>Customer: 批准范围内提议
        Customer->>Billing: 接受当前报价/续费流程
        Billing-->>Journey: 原订阅/资金事件
        Journey->>Journey: 匹配目标实例再退出
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 平台 | 应用/生态 | 接入成本 | 关键边界 | TCO |
|---|---|---|---|---|
| Customer Insights Journeys | Dataverse/CRM/实时journey | Billing事件、purpose/topic、exit与适用MCP工具 | 入口exclude非exit；end非stop；Data与Journeys工具范围不同 | 许可/触达/数据、连接与offer/消息运营 |
| Braze Canvas | 事件/多渠道/上下文 | 入口/exit properties、Delay/triggered step与订阅匹配 | 标记退出/完全退出/已排队消息、conversion窗口分别核验 | 活跃用户/消息/数据/运行与支持合同 |
| MC Engagement | Salesforce/Data360营销 | Data extensions、Contact/Journey Data、wait/exit、suppression | Segment移除不自动退出；评估时值不是Billing零延迟镜像 | contacts/消息/平台、数据/集成与旅程运营 |
| 自有业务控制层 | 多平台共用Billing/offer权威 | 可靠事件、实例键、资格/同意/预算映射 | 不宣称能原子撤回所有已发送消息；失败要可见 | 开发/事件、状态/对账与人工恢复 |

同意默认、消息分类和enforcement以实际组织配置/法规审查为准；不同文档/模块默认说明不能替代运行时核验。不要让模型把营销优惠改标transactional或disabled来绕过同意。

## ⑤ 🧪 留存测量、成本与7-Card

```text
计划：已续费/另一个订阅完成/opt-out后排队/入口快照过期
      /Delay相对时间条件/多次进入/未知create_journey结果/优惠已过期
实例键 = 业务账户 + 目标订阅 + 续费周期 + 旅程版本
不让笼统No re-entry永久阻断下一周期合法业务
TCO = CDP/旅程/消息 + Billing/consent/offer集成 + 数据与状态更新
    + 实验/归因/退款折扣核对 + 客服与异常
真实增量留存/净收入、误触达率、p95、成本：not_measured
```

先定义一致的续费/净收款或净ARR口径和对照/归因窗口，再测量。`check_consent`的当前结果与一次journey创建成功不能当长期资格或留存效果。无法核实的促销资格按批准政策阻止并记录原因，非促销法定/服务通知另走其适用流程。

[H5三场景](../reports/2026-12-21-commerce-selection/renewal-journeys/workbench.html)覆盖入口快照、End date与create_journey超时重试；[七卡](../reports/2026-12-21-commerce-selection/renewal-journeys/index.html)为准备度，非效果benchmark。

**当日能力跟踪**：本班现读Customer Insights MCP的Data/Journeys工具边界与非幂等写操作、Braze上下文匹配和退出窗口、Salesforce实际Help退出定义。MCP工具存在不代表模型获得发送/优惠/改同意权限，亦不伪称本班当日新发布或实测留存。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 定义目标订阅/续费周期与当前Billing权威。
- [ ] 入口CDP/预测只作候选，不当长期发送资格。
- [ ] 正确关联完成事件，另一个订阅购买不误退当前实例。
- [ ] 同意按实际contact point/channel/purpose/topic核验。
- [ ] 不由模型更改同意分类或组织enforcement。
- [ ] 入口exclude/运行中exit/End date/Stop分别验收。
- [ ] Delay/triggered/wait与相对时间条件按平台实际行为验证。
- [ ] 已发/已排队消息的取消与残余投递明确，不承诺任意撤回。
- [ ] 对同一订阅周期幂等去重，并允许合法下一周期。
- [ ] MCP Data/Journeys数据范围与只读/写工具分别授予。
- [ ] create_journey未知结果先核对，不盲重试产生重复旅程。
- [ ] validate_email/技术Will send不冒充商业批准/法律结论。
- [ ] 优惠目录/预算/期限与客户接受、Billing变更独立审批。
- [ ] 真实客户数据/消息/旅程写入/优惠与生产测试另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Customer Insights旅程结束/退出](https://learn.microsoft.com/dynamics365/customer-insights/journeys/journey-end)
- [S2 Salesforce Data360/Journey与Contact Data](https://trailhead.salesforce.com/content/learn/modules/data-clouddriven-interactions-in-marketing-cloud/integrate-data-cloud-and-marketing-cloud)
- [S3 Salesforce exit定义](https://help.salesforce.com/s/articleView?id=mktg.mc_jb_define_exit_criteria.htm&type=5)，本班浏览器实读。
- [S4 Braze exit](https://www.braze.com/docs/user_guide/messaging/canvas/create_a_canvas/exit_criteria)
- [S5 Customer Insights MCP tools](https://learn.microsoft.com/dynamics365/customer-insights/journeys/mcp-server-tools-reference)
- [S6 Journeys同意/发送前检查](https://learn.microsoft.com/dynamics365/customer-insights/journeys/real-time-marketing-email-text-consent)
- [S7 Braze入口/退出事件匹配](https://www.braze.com/docs/user_guide/messaging/canvas/ideas_and_strategies/matching_entry_and_exit_criteria)

AI辅助方案研究，无真实客户或营销/财务操作；不绘制替代服务图标。
