# SaaS续费触达 Agent：已付营销联系人费，为何还不能发？减少人数，为何账单没立即降？

[English](saas-renewal-outreach-contact-tier-consent-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。面向企业SaaS续费提醒/挽留与合规营销。聚焦平台计费身份、两个生效时钟和发送权，不重写既有uplift/频控专题。`synthetic` / 业务 `not_measured`；未读取真实联系人、改计费配置或发送消息。

## 📌 核心选型结论速览

**把续费名单变成“marketing contacts”本身就可能触发平台成本，尚未发信也要有预算批准；付过费仍不授予收件人同意。** 先选CRM/营销平台的真实计费模型，再独立核联系点、品牌/订阅类型或purpose/channel与抑制记录。

含marketing contacts的HubSpot Marketing Hub计划（legacy账户另核）按marketing contact计入contact tier；超过tier可自动升级，后续人数下降不在合同期中自动降档。改为non-marketing有下一个update date；`Marketing contact until next update=Yes`表示未来转non-marketing，**当前仍是marketing**。[S1][S2]

**两个时钟不能互相代替**：联系人状态update date与平台合同renewal date不同，更不是客户自己的SaaS合同续费日。D365 Customer Insights - Journeys又是另一套模型：tenant级rolling interacted people、月interaction pool与独立contact-point consent，不可照搬HubSpot的contact flag算账。[S5]–[S7]

## 🎯 Q&A：怎样让Agent既不乱加平台账单，也不把付费当许可？

### Q1：模型找出续费高风险客户，把他们批量设marketing并发优惠邮件就行吗？

不行。候选名单只是提案，新增marketing状态要先检查本账户合同tier、当前人数、尚未计入的去重在途预留与实际maximum设置。原生maximum可高于当前付费tier，因此“没撞maximum”也可能已经触发更高档；提高maximum是受权配置/成本动作，不由Agent悄悄做。[S1]

同时独立检查收件地址的品牌/订阅类型同意、获准消息用途和发送时抑制。HubSpot订阅状态绑email address而非CRM contact；删除/重建同一email不重置退订。`false/blank`的全局退订字段也不是通用affirmative opt-in，Not Specified是否技术可发送取决于privacy settings与适用政策。[S3][S4]

### Q2：客户退订后转non-marketing，为什么仍占容量？北京时间跨年了还没变？

营销退订与计费分类分别处理。对不再获准的营销停止触达，不能等计费月更新；但已排期的non-marketing仍不立即释放当前marketing人数。HubSpot月订阅update date通常随月续费日，年订阅为每月第一天；处理按购买所属HubSpot subsidiary时区，不能以BJT跨年替代账户回读。[S1][S2]

即便降人数已生效，也不等高tier合同立即退款/降价。S1规定升档后维持至下一合同renewal，降档在renewal处理。不要为“省掉当月钱”删除CRM历史、重置退订或承诺费用回滚。

原生maximum达到后，相关新增成员可能被保留为non-marketing；必须回读实际成员状态，不把工作流执行/批次完成当“全员已可发信”。[S1]

### Q3：迁到D365 Customer Insights后，只按一个email一个人、每人每月10封预算吗？

不是。Journeys的interacted people按发生过interaction的Dataverse实体计，停止互动满12个月才不再计；与Customer Insights - Data的unified people是独立meter。跨环境（含sandbox）汇总tenant用量，不能把复制环境当免费容量。[S5]

月interaction pool为已购interacted people容量的10倍，按tenant汇总，不是给每人10封的频控或收件人许可。短信供应商费用另核；使用自建app/API也不能免掉所访问Sales/Service等组件的适用许可。[S5]

发送则在临发前按contact point、compliance profile、purpose/可选topic与enforcement model检查。产品默认不等法律建议；Agent不能把续费促销改成transactional来绕过退订，parent purpose按配置评估为不可联系时，也不以topic opt-in覆盖。[S7]

## 🧭 图解：平台成本、收件人同意与消息结果三层分账

[交互式当前容量预检](../reports/2026-12-31-commerce-peer/study.html#renewal-outreach-capacity) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/renewal-outreach-capacity/architecture.svg)

```mermaid
flowchart TD
    A["SaaS续费/挽留候选提案"] --> B["核运营方营销平台合同，不混客户SaaS合同"]
    B --> C{"平台计费模型？"}
    C -->|HubSpot| H["当前marketing + 新增/在途；tier与maximum分开"]
    C -->|CI-Journeys| D["tenant interacted people / monthly pool /其他环境"]
    H --> K["必要成本动作先获准，不自动提额"]
    D --> K
    K --> P["联系点/品牌或purpose/渠道同意、抑制与消息版本"]
    P -->|缺证或拒绝| R["停相关营销/有owner审核，不改用途绕过"]
    P -->|当前规则与批准允许| S["原生发送时检查 → 发送/送达事实，不当续费成交"]
```

```mermaid
flowchart LR
    C["CRM客户自己的续费合同"] --> A["Agent：候选与消息提案"]
    A --> B["运营方平台成本控制"]
    B --> H["HubSpot tier / scheduled status"]
    B --> D["CI-Journeys tenant meters"]
    A --> P["独立contact-point同意/抑制"]
    H --> X["准确获准的原生营销动作"]
    D --> X
    P --> X
    X --> L["状态回读 / 发送与投递账本"]
    L --> F["商业结果需另证，不从邮件ACK推续费"]
```

```mermaid
sequenceDiagram
    participant A as 续费触达Agent
    participant O as 运营/预算owner
    participant M as CRM/营销平台
    A->>M: 只读候选身份、当前容量/合同与同意
    A-->>O: 精确cohort、用途、计费影响与消息提案
    O->>A: 批准允许范围或拒绝
    A->>M: 获准状态变更/编排，不改原生maximum或同意兜底
    M-->>A: 当前/排期状态和实际成员结果
    A->>M: 临发前重验渠道/purpose/品牌同意、抑制与容量
    M-->>A: 原生发送/拒绝结果
    A->>M: 另核投递与客户真实续费/付款
    A-->>O: 已证事实与未完成例外，不宣称节省或成交
```

## 📊 平台/执行路径矩阵

| 路径 | 适用与商业计量 | 同意/执行权 | 接入/TCO注意 |
|---|---|---|---|
| HubSpot Marketing Hub + workflow/受控Agent | 现有HubSpot运营；marketing联系人tier，状态与合同两个时钟 | email/品牌/订阅类型独立；原生maximum不是任意金额上限 | 配额/升档、import默认、实际成员状态；流程许可另核 [S1]–[S4] |
| D365 CI-Journeys + 受控编排 | 微软CRM运营；tenant interacted people与monthly interactions | contact-point purpose/channel临发前检查；默认需组织评审 | rolling12月、跨环境、Data meter独立、SMS/相关app许可 [S5]–[S7] |
| 自有后端 + 营销平台适配 | 多平台、精确审批与持久cohort/预留需求 | 保留原生同意/抑制与执行检查，不靠模型布尔值 | 原生费用仍在，另加身份/同步/审计/异常恢复；不是API免许可 |
| CRM员工审核/草稿 | 合同/同意/预算不足或高影响变更 | 人工只批有据用途，不重置收件人偏好 | 明确owner与实际执行状态，不能用工单关闭当已送达 |

HubSpot maximum的修改需相应Super Admin/Modify Billing权限；原生cap可能防新增marketing但不自动降低既有tier价。Journeys的容量提示也不等财务或收件人批准。[S1][S5]

## 🧪 留存、成本与容量实验

衡量获准且正确送达的续费触达、真实续费/增量效果、误触达、非预期升档、转non-marketing实际生效与处理成本。活跃人数、发送成功与客户续费不是同一分母。

HubSpot TCO按合同tier/剩余承诺、发送/附加能力、运行集成和人工评估，不用“减少几个人×想象单价”算即时返款。D365按tenant许可/people容量与短信/运行等评估；10x月pool是规划约束，不无依据再加一套独立interaction售价。

| 数据 | 状态 / 属性 |
|---|---|
| 真实续费/送达、误触达、P95、实际费用/节省 | `not_measured` / JSON `null` |
| HubSpot两个时钟、native maximum与tier | 官方合同/产品规则，非商户账号验证 |
| D365 rolling12月、tenant月pool | 官方许可计量，非独立收件人发送权 |
| 数字official_list_price / 平台收益排名 | 本轮未核 / 不输出 |

[七卡](../reports/2026-12-31-commerce-peer/renewal-outreach-capacity/index.html)与离线预检只做合成当前计数：排期降级不减当前人数；maximum高于tier仍可能升档；容量不等同意。合成小计数不是供应商真实SKU档位，不连接CRM。

**能力雷达**：Microsoft官方明确从**2026年12月**起Quota limits展示表单/event-registration入站interactions，且**不改变许可entitlements**。这是已核近期观测更新，不是“新获免费容量”或2027-01-01新首发；未证当日最热。[S6]

## 🛠️ 上线评审 Checklist

- [ ] 客户SaaS合同与运营方营销平台合同/计量分开。
- [ ] contact计费身份、contact-point consent、消息用途与发送结果分别记录。
- [ ] 新增marketing前核当前tier、去重人数/在途预留与maximum，费用变更先批。
- [ ] scheduled non-marketing未生效前不释放当前容量，不承诺中期降档/返款。
- [ ] 按账户update/renewal与时区回读，BJT跨年不自动当供应商更新。
- [ ] 达cap后核实际成员状态，不静默提额或以更换渠道兜底促销。
- [ ] email/品牌/订阅或purpose/topic/channel同意准确；不从paid/Not Specified推通用同意。
- [ ] 保留退订/抑制历史，不删建contact复位，不由模型改transactional用途绕过。
- [ ] 发送前原生重验，主题同意不覆盖父purpose拒绝；产品默认交组织审核。
- [ ] Journeys计tenant跨环境/rolling people与月pool，Data meter独立。
- [ ] quota可见性变化不当新增许可；SMS与相关app许可/费用另核。
- [ ] 投递与真实续费/付款分别取证，任何节省/效果须实测。

### 官方来源

- [S1 · HubSpot contact tier、maximum、update/renewal与时区](https://knowledge.hubspot.com/account/understand-marketing-contacts-billing)
- [S2 · Non-marketing排期与当前状态](https://knowledge.hubspot.com/records/set-contacts-as-non-marketing)
- [S3 · Email-address订阅与品牌/同意管理](https://knowledge.hubspot.com/records/manage-your-subscription-preferences-and-types)
- [S4 · 订阅状态与Not Specified](https://knowledge.hubspot.com/marketing-email/learn-a-contact-s-marketing-email-subscription-status)
- [S5 · Customer Insights许可、tenant与计量](https://learn.microsoft.com/dynamics365/customer-insights/journeys/license-setup)
- [S6 · 2026年12月quota报告更新](https://learn.microsoft.com/dynamics365/customer-insights/journeys/quota-management)
- [S7 · Journeys发送时contact-point/purpose/channel检查](https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-email-text-consent)

原创 AI 辅助研究，不构成真实营销、账单调整或法律合规结论。
