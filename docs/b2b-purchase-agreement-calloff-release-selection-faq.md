# B2B自动补货Agent：采购协议目标、分批释放PO和预算上限如何分开？

**语言**：中文 | [English](b2b-purchase-agreement-calloff-release-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 15  
[交互H5](../reports/2026-12-21-commerce-selection/procurement-calloff/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/procurement-calloff/index.html)

## ① 📌 核心选型结论速览

**长期采购协议可以给重复补货提供价格与承诺，但“协议还剩额度”不是预算预留，也不是本次PO已经批准。** 自动补办公耗材应保留协议行、有效期、价格/单位、释放消耗、组织预算和原PO状态的关联。

| 企业平台 | 核心模型 | 最容易误读的边界 |
|---|---|---|
| Dynamics 365 SCM | quantity/value/category等purchase agreement承诺 | Max is enforced作用于PO行，不是PR；PR不预留协议额度 |
| SAP S/4HANA | 数量/价值合同及release orders | 教学文档描述超目标warning，不能据此当硬预算拒绝 |
| Oracle Fusion Procurement 26D | blanket/contract agreements与order automation | Agreement Amount是预期，Amount Limit才是对应上限控制 |

本文不重复电子签署或PunchOut购物车；聚焦已存在协议的分批补货与释放。未创建真实PR/PO、联系供应商或付款；指标 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：协议最多1000件，两个采购申请各150件，是否各自锁住了额度？

Dynamics官方明确：PR可继承协议价但请求量仍可能超协议max，因为未批准PR不预留协议quantity/amount；`Max is enforced`控制的是相关PO行的累计量/额。[S1] 不能把两个Agent读到的同一剩余额度当两份独立授权。

应在实际生成/提交PO前回读原协议和预算政策，并依赖ERP实际释放控制/企业批准的预算机制。预检查只是提示，不是服务端原子执行的替代。若结果未知，先对账原PO业务键；不另造订单或拆成小单规避控制。

同一PO还可以包含关联协议与未关联协议的行。[S1] 所以“协议内金额未超”不代表整张PO或整个成本中心未超预算；所有行都应经过适用企业采购授权。

### Q2：把固定价改低一点，为什么协议履约统计反而不对？

Dynamics若启用 `Price and discount is fixed`，PO行价格与承诺不一致会断开关联，断开后该行不再贡献协议fulfillment。[S1][S2] 不能为了提交成功静默改价、解除关联或关闭max控制；按授权重新报价/修改协议，并保留版本与影响。

协议还要求收货日期在有效期内，创建后须标Effective才能生效；选择协议应在PO创建时完成，不能事后假定已经绑定。[S1] “确认”另用于保存版本历史；官方说未确认也能创建PO，不能把平台能力与本企业可选择的更严格审批政策混为一谈。

价格单位、品类/产品承诺、供应商/组织/交付地址及实际行关联都应回读。Oracle的cumulative与noncumulative price breaks也按不同数量基准选价，不能只看到相同SKU就复制上次价格。[S5]

### Q3：SAP合同target、Oracle Amount Limit和自动创建，是否都意味着自动批准？

不是。SAP官方课程描述数量/价值目标、release order消耗，以及超目标的warning；这不等于SAP不能配置更强控制，但项目不能只凭“合同target”声称硬上限已生效。文档也区分PR批准/自动批准、来源确定和后续PO生成。[S3]

Oracle26D把预期采购额与Amount Limit分开，并校验总released金额、最低release等规则。[S4] 自动化设置又分 `Automatically generate orders` 与 `Automatically submit for approval`，后者不是“自动批准”。合并申请feature还会改变何时生成/归组PO。[S6]

因此合法重复补货可以在已批准范围和实际ERP审批策略内自动化，不必每次额外加无意义人工点选；但Agent不能把“系统自动生成/提交”当供应商已接受、公司已承诺任意新增金额或已付款。

## ③ 🧭 直观可视化图解

选择协议模型与原生释放控制，不另造一套提示词预算账本。

```mermaid
flowchart TD
    A["办公耗材重复补货"] --> B{"现有ERP"}
    B -->|Dynamics| D["承诺类型/Effective/Max/PO行关联"]
    B -->|SAP| S["数量或价值target/release文档/实际审批"]
    B -->|Oracle 26D| O["Amount Limit/BU与site/自动生成与提交"]
    D --> V["当前协议、价格、释放消耗与独立预算"]
    S --> V
    O --> V
    V --> G{"本次范围与原生校验满足?"}
    G -->|是| P["幂等生成/推进实际PO"]
    G -->|否/未知| H["保留草稿/异常交采购"]
```

供需建议不拥有合同修改或资金审批权限。

```mermaid
flowchart LR
    R["批准的补货需求/频率/范围"] --> L["Agent数量与日期建议"]
    L --> C["协议有效期/行/价/单位/组织"]
    C --> B["采购权限与独立预算控制"]
    B --> E["ERP PR→释放PO适配"]
    E --> F["实际审批/发送/供应商响应"]
    F --> Q["收货/发票/付款各自流程"]
    E --> A["原消耗/关联/业务键/版本审计"]
```

两个申请看到同一余额，不代表两份预留。

```mermaid
sequenceDiagram
    participant Buyer as 采购负责人
    participant Agent
    participant ERP
    participant Supplier as 供应商
    Buyer->>Agent: 批准补货策略/组织与预算范围
    Agent->>ERP: 查询协议/价格/累计释放/实际预算
    ERP-->>Agent: 当前事实，不是PR预留承诺
    Agent->>ERP: 带唯一业务键的合法PR/PO请求
    ERP->>ERP: 实际累计额度/行关联/预算与审批校验
    alt 超范围或结果未知
        ERP-->>Agent: 明确限制/草稿/待对账
        Agent-->>Buyer: 不拆单规避、不重复下单
    else 原生流程允许
        ERP->>Supplier: 按实际批准/发送流程释放PO
        ERP-->>Agent: 原PO/行关联/审批与发送状态
        Agent-->>Buyer: 如实回执，非付款或交货保证
    end
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 应用/生态 | 接入成本 | 关键风控与运维 | TCO |
|---|---|---|---|---|
| Dynamics purchase agreements | 已有SCM采购/ERP | 承诺类型、PO创建时选协议、行与维度、预算/审批 | PR不占额度；fixed price断链；Effective/收货日期 | 许可/采购适配/版本与异常/运行 |
| SAP purchase contracts | 既有S/4HANA采购 | target/释放文档、来源、组织授权与job | warning不自动等于hard cap；合同泄漏与价格条件 | ERP/本地流程/预算与工作流/运维 |
| Oracle Fusion26D | 集中采购BU/重复订单 | agreement/site/BU、limits、生成/提交与归组 | amount与limit分离；自动submit非approve | 应用/实施/自动化/对账与支持 |
| 仅Agent自管表格 | 研究草稿/人工辅助 | 初始简单但无权威ERP事务语义 | 不能替代预算、并发累计控制、正式PO或履约 | 表面成本低，重复/失联/审计成本未测 |

不是只比合同“有没有API”。选型必须验证本企业实际配置、组织授权、预算、供应商沟通与后续变更路径；不直接操作ERP数据库绕过应用校验。

## ⑤ 🧪 并发额度示例、成本与7-Card

**合成条件**：同一数量承诺max1000且强制，已关联释放800；两个PR各150且尚未形成PO。

```text
初始协议headroom = 1000-800 = 200
PR1/PR2都不是原生协议预留
若PO1成功释放150，剩余50；不能再承诺PO2的150也能成功
不通过拆单/断开协议/改控制来“解决”
该算术不是ERP并发控制或真实PO执行实测
```

```text
TCO = ERP/许可 + 来源/协议/预算适配 + 原生自动化与事件对账
    + 价格/版本/断链/过期异常 + 采购人工/供应商沟通
分母 = 合法、正确关联并完成预期采购阶段的release，不是生成草稿数
节省、价格收益、重复率、p95、实际费用：not_measured
```

[H5三场景](../reports/2026-12-21-commerce-selection/procurement-calloff/workbench.html)覆盖PR不占额度、固定价断链、自动submit非approve；[七卡](../reports/2026-12-21-commerce-selection/procurement-calloff/index.html)为准备度说明，无虚构benchmark。

**当日能力跟踪**：本班现读Microsoft文档的PR max澄清，以及Oracle26D的限额与归组/自动化行为；不把旧Oracle EBS文档当Fusion26D，也不把SAP教学中的warning当全球统一硬控。[S1][S3][S4][S6] 无可证实的本班当日新发布或实测收益。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 使用真实ERP/版本/协议类型，不混SAP合同、Oracle EBS/Fusion等语义。
- [ ] 协议/组织/供应商site/产品或品类范围与角色授权明确。
- [ ] Effective、有效期与适用收货日期按原系统核验。
- [ ] 价格、price unit、币种、税费与累计/单次price break正确。
- [ ] 目标/Max/Amount Limit/独立预算控制分开。
- [ ] PR不误当协议预留；并发释放依原生服务端控制。
- [ ] PO创建时正确绑定协议；混合关联/非关联行均验预算。
- [ ] 固定价变化导致断链时明确提示，不静默解除控制。
- [ ] 版本确认历史与实际生效/企业审批政策分别记录。
- [ ] 自动生成/自动提交/批准/发送/接受分别回读。
- [ ] 归组feature与自动生成/最低release等真实行为联调。
- [ ] 唯一业务键恢复未知结果，不重复PO或拆单规避。
- [ ] 收货/发票/付款不由协议剩余额度直接触发。
- [ ] 真实供应商沟通/PO/付款与生产测试另行授权；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Dynamics协议/PR/价格/履约](https://learn.microsoft.com/dynamics365/supply-chain/procurement/purchase-agreements)
- [S2 PO应用协议](https://learn.microsoft.com/dynamics365/supply-chain/procurement/tasks/create-purchase-release-order-purchase-agreement)
- [S3 SAP合同与PR/PO](https://learning.sap.com/courses/detailing-sourcing-and-contract-management/creating-and-using-purchase-contracts_cfd7a50d-679d-4108-940f-7bad63aaaf91)
- [S4 Oracle26D协议/限额](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/considerations-for-creating-supplier-agreements.html)；[校验](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/purchasing-document-validation-checks.html)
- [S5 Oracle26D价格阶梯](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/blanket-purchase-agreement-lines.html)
- [S6 Oracle26D自动化/归组](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/supplier-agreement-order-automation-controls.html)

H5使用真实参考产品Dynamics 365 Supply Chain Management官方图标，不表示厂商背书。AI辅助方案研究，无真实采购。
