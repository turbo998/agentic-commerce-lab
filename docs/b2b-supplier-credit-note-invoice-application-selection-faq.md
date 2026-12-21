# 供应商Credit Note处理Agent：负数、核销、过账与收到退款为什么不能混为一谈？

**语言**：中文 | [English](b2b-supplier-credit-note-invoice-application-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 26  
[交互H5](../reports/2026-12-21-commerce-selection/payables-credit-notes/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/payables-credit-notes/index.html)

## ① 📌 核心选型结论速览

**本篇是企业买方处理供应商credit note，不是商家向消费者退款。** 文档识别、原应付发票关联/核销、过账和供应商实际返还现金必须分层。负数不是充分单据类型，已Finalize不代表已过账，已抵减应付不代表银行已收款。

| 路径 | 优先考虑 | 核心边界 |
|---|---|---|
| Business Central Payables Agent | PDF供应商credit note、既有BC | 跳过PO matching、审原发票/警告、finalize为unposted credit memo |
| Oracle Payables26D | 既有Oracle AP及匹配审计 | 已匹配credit/debit memo按invoice distribution与币种审，不把报告当退款指令 |
| Odoo19 | 已有vendor bill/reversal流程 | 不同Reverse操作的draft/validate/reconcile效果不同，资金另核 |

没有真实供应商文档、账簿写入、过账、核销或收退款；准确率、节省、p95、费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：PDF金额是负数，就能识别成credit memo，自动找同金额最早发票冲掉吗？

不能。BC当前文档明确**负数金额本身不确定credit note**，正数显示的cancellation/credit document也可被识别；draft Document Type由提取类型决定且只读，必须对照原PDF审阅。[S1][S2]

对credit note，Payables Agent跳过PO matching，Business Central建议可识别的单一eligible open invoice；人核 `Applies-to Vendor Inv. No.`、选中的 `Applies-to Doc. No.` 与application warnings。[S1][S2] AI分类置信度不等于原发票可核销性。

本架构以供应商/company、原invoice identity、币种、金额/行项与剩余可核销状态为边界，不仅凭金额或名字。选择不明确就纠正原引用/选项或明确未分配，不杜撰匹配；各ERP具体资格规则单独核验。

### Q2：用户确认Agent review或看到Finalize，是否已完成ERP批准/过账/抵扣？

不是。BC review confirmation不是Business Central approval workflow；Agent可把已审draft finalize成**unposted purchase credit memo**，但不post，也不代替vendor/invoice approval。未选invoice时，即使vendor设Apply to Oldest，过账后也仍**unapplied**；所选invoice在finalization时不再eligible，Agent会求助。[S1][S2]

不要以“修复匹配”为由让Agent直接写application fields或无依据换一张发票。用原系统的可选eligible invoice/清除选择，再按授权审阅。

Odoo19文档的Reverse示例创建draft credit note；Reverse and Create invoice则会自动validate/reconcile credit note，并开新draft invoice。vendor credit note可从原vendor bill或新建refund记录进入。[S3] 因而也不能把所有“反转”按钮当只读/仅草稿，更不能把其会计更正效果当银行退款。

### Q3：Oracle报告能看到credit memo已匹配，为什么还不能告诉采购“钱已退到银行”？

Oracle26D Matching Report展示供应商credit/debit memos、匹配的invoices，以及**invoice distribution level**明细和entered/ledger currencies金额；它是审计/分析报告，不是资金到账凭证。[S4]

买方可按政策把credit应用到应付、保留未来可用余额或另行向供应商追回现金，但这些不是同一种事件。现金返还要看适用的实际入账/银行对账；不因为credit note PDF、posted entry或report row就启动相反方向的对外退款。

BC当前overview还明确Payables Agent验证/支持English；本篇中英双语不是产品中文能力/跨区域处理承诺，部署前核具体地区、语言、附件/容量与数据移动政策。[S1][S2]

## ③ 🧭 直观可视化图解

先识别单据与目标业务，再用原财务规则处理。

```mermaid
flowchart TD
    A["供应商credit note"] --> T{"原文/类型与供应商明确?"}
    T -->|否| R["人核，不只看正负号"]
    T -->|是| B{"财务生态"}
    B --> C["BC draft/原invoice/application warnings"]
    B --> O["Oracle原AP匹配/报告审计"]
    B --> D["Odoo原bill/适用reverse路径"]
    C --> V["按原系统资格与授权核销/过账"]
    O --> V
    D --> V
    V --> F["应付抵减/未分配/另行现金回收分别记录"]
```

不要把提取模型、账簿和银行合成一个“refund”状态。

```mermaid
flowchart LR
    PDF["原供应商PDF/可信引用"] --> Extract["类型/字段提取与人核"]
    Vendor["原vendor/company/币种"] --> Match["原invoice可核销资格/余额"]
    Extract --> Draft["purchase credit draft"]
    Draft --> Match
    Match --> Review["选择/警告/批准"]
    Review --> Ledger["受授权过账与application"]
    Ledger --> AP["应付/credit余额与核销事实"]
    Ledger --> Report["distribution/币种审计"]
    Cash["实际供应商返现/银行入账"] --> Reconcile["单独资金对账"]
    AP --> Reconcile
```

无目标与目标失效分别恢复，不偷偷选择最早发票。

```mermaid
sequenceDiagram
    participant Agent
    participant BC
    participant Reviewer
    participant Ledger
    Agent->>BC: 已识别credit note与原引用
    BC-->>Reviewer: draft/eligible invoice/application warnings
    Reviewer->>BC: 审选择与原文
    alt 无invoice或所选已不eligible
        BC-->>Reviewer: 未分配/求助，纠正或清除
    else 选择有效且review通过
        Agent->>BC: Finalize reviewed draft
        BC-->>Reviewer: Unposted purchase credit memo
        Reviewer->>Ledger: 按原批准/权限过账并核application
        Ledger-->>Reviewer: 原账簿结果，不是银行返现
    end
```

## ④ 📊 平台/流程横向选型矩阵

| 路径 | 场景/生态 | 接入成本 | 财务边界 | TCO |
|---|---|---|---|---|
| BC Payables Agent | PDF收件/供应商分类与draft | 专用邮箱、vendor/账科目、supervisor/语言/权限 | Credit不走PO匹配；Finalize unposted；review非approval | Agent/产品许可与用量、提取/人审/对账，未测 |
| BC原e-document处理 | 不需生成式Agent的原财务控制 | 原文/界面与application检查 | 文档说明有无Agent适用相同application checks | 原流程/人工/集成，未测 |
| Oracle26D AP | 已有AP匹配与财务审计 | 原invoice/分配与币种、报告/权限 | 本篇证实报告审计面，不据报告臆造自动匹配API/退款 | 许可/原AP/报告/恢复，未测 |
| Odoo19 | vendor bill及会计反转 | 原单/Journal/日期/权限与按钮语义 | Reverse与Reverse-and-Create不同；ledger非cash | 部署/会计/集成/对账，未测 |

对比的是处理入口、原会计控制与审计路径，不宣称它们有相同AI功能、自动化程度或银行接口。

## ⑤ 🧪 成本/核销测量与7-Card

```text
计划：正数credit document/负数普通单/多个原invoice/无eligible invoice
      /review后invoice失效/未选而Apply to Oldest/同额不同币种
      /重复邮件/posted但unapplied/会计抵减但现金未到账
业务绑定 = company + vendor + 原credit identity + 原invoice/application + 币种
TCO = 接收/提取/Agent或原流程 + 主数据/核销/审核 + 过账/审计/资金对账
真实识别/正确核销率、净现金回收、人工节省、p95/费用：not_measured
```

用原credit identity与原系统结果防重复处理；未知过账结果先查询/对账，不再创建第二张credit单。成功draft数、会计冲回额与实际收回现金分别报，不把信用额度直接算追回现金。

[H5三场景](../reports/2026-12-21-commerce-selection/payables-credit-notes/workbench.html)和[七卡](../reports/2026-12-21-commerce-selection/payables-credit-notes/index.html)为合成准备度，非自动记账/银行实测。

**当前能力跟踪**：BC overview原metadata更新于2026-12-04，当前正文明确credit note类型、原invoice选择与unposted边界；更新时间不是该功能首次发布日期。Oracle26D与Odoo19对照实读，未宣称本班新增GA或效果。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 明确买方AP信用单，不误走消费者对外退款。
- [ ] 原PDF/单据类型核验，不单凭金额正负号。
- [ ] vendor/company/币种/原credit与invoice稳定关联。
- [ ] Eligible open invoice与warnings由原规则/权限核验。
- [ ] 原invoice参考/选择由授权人纠正，Agent不擅改application fields。
- [ ] 未选invoice不假定Apply to Oldest替你核销。
- [ ] Finalize前重核资格变化，未知明确求助。
- [ ] Agent review、业务approval、unposted、posted分别验收。
- [ ] Credit note不机械套用PO匹配流程。
- [ ] Odoo具体Reverse操作与实际账簿影响确认。
- [ ] 报告distribution与entered/ledger currencies不混加。
- [ ] 未分配credit、应付抵减和现金回收分开。
- [ ] 重复邮件/未知post先查原结果，不重复建单。
- [ ] 语言/区域/附件/日量/数据移动按实际产品配置核验。
- [ ] 真实邮箱/供应商/过账/核销/银行测试另行批准。

**官方来源，访问于2026-12-22 BJT**

- [S1 BC Payables Agent当前overview](https://learn.microsoft.com/en-us/dynamics365/business-central/payables-agent)
- [S2 BC Payables Agent FAQ](https://learn.microsoft.com/en-us/dynamics365/business-central/faqs-payables-agent)
- [S3 Odoo19 credit notes/refunds](https://www.odoo.com/documentation/19.0/applications/finance/accounting/customer_invoices/credit_notes.html)
- [S4 Oracle26D credit memo matching report](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/payables-credit-memo-matching-report.html)

AI辅助研究，非实际会计/法律或付款验收；无真实供应商/财务操作，不绘制替代服务图标。
