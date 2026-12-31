# 差旅财务 Agent：税费明细可以少于总税额，不能拿明细相加做对账

[English](business-travel-agent-airfare-tax-breakdown-evidence-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/study.html) · [SVG](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未查询航班、改票、导入expense或记账。税额/成功率：`null / not_measured`。

## 1. 执行选型结论

**场景**：公司希望Agent解释机票税费、起草cost-center分类，并把报价/订单与expense凭证对应。不能因为拿到更细字段，就自行拼出“完整可抵扣税额”或重算应付总价。

- **Duffel v2** `tax_breakdown` 可能不完整、currency与billing tax currency不同，同币种也可加不齐`tax_amount`；官方明确不用于reconcile或compute total。[1]
- **Travelport Universal API Airv34+** FareInfo的component TaxAmount是approximate/informational，分量不一定加到精确tax total，后续reservation/modify不应携带该说明字段。[2]
- **Travelport JSON Flights** 的Price是itinerary totals与PTC breakdown；不能把另一surface的UAPI税字段语义直接套进去。[3]

选**保留native total、逐字段currency/coverage与订单版本、未知分类转财务**，而不是Agent总表求和后覆盖票价或断定VAT抵扣资格。合法开票列示与财务资格也不能只由tax code/name决定。

**已核验发展**：Duffel官方 **2026-09-28** 发布tax_breakdown，说明search不返回、launch前创建orders为空，并随后续价格变化替换明细。[4] 这不是1月1日新发布或实测。

## 2. 业务与架构师问答

### Q1：空数组、carrier_imposed=null与小于总税额各代表什么？

Duffel schema说空list表示没有可用itemisation，不是无税。航空公司没给code/currency/amount的line会被丢弃，部分carrier本来就只列部分tax；不能把差额写成0或自动归为“政府税”。[1]

每line可用航空公司原始currency，转换成billing currency后会与`tax_currency`不同；即使看起来同币种，仍可能不完整。`name`、`description`、`carrier_imposed`在尚无法分类时可null；null不等于false。[1]

Agent可以辅助解释和发票列示，但保留“已列示部分/未知分类”并引用原始上下文；不把分类置信度或native code当可抵扣税款资格。实际税务处理交财务/税务人员和合格票据。

### Q2：当前search、旧order和变更后的order能复用同一税费说明吗？

不能。Duffel在retrieve/price/upsell单offer及创建order时提供；**search不含该breakdown，launch前orders为空**。改order、加services、held order按新价付款等会把明细替换为新`tax_amount`的itemisation。[4]

应用保留offer/order ID、实际读取版本/时间、priced context、tax totals与breakdown对应关系。不把旧snapshot贴在新总价旁，也不因旧order缺字段就伪造历史明细。更新后再核实际native数据。

Offer的total有其自身包含/不含services的定义；不能把税和附加费再次加到已包含它们的native total，也不把display-only细项作为booking价格override。[1]

### Q3：Travelport或Perk会把这组细项变成同一张可对账税票吗？

Travelport UAPI component TaxAmount仅用于说明；文档指出不应送入AirCreateReservation/UniversalRecordModify，送入也被忽略。[2] 这不是Agent可以写回税额的接口。

当前JSON Flights guide则描述itinerary Price totals及各PTC的base/tax/fee breakdown；它还区分priced offer与TermsAndConditions。此指南未证明所有字段可按UAPI的规则对账，不声称两条API完全同构。[3]

Perk expense import又是投影层：显示VAT需公司Enable tax和适用country的matching tax rate；缺映射可不显示VAT。Draft未issue invoice可能没PDF。[5] “expense无VAT”不证明原票无税，发票/公司卡/expense也不是天然一对一。

Agent只读本公司授权的booking/order/expense，先提分类与差异；当前native totals、issuer凭证、会计政策和财务批准分别核验。不自行改票、造凭证、改税率或退款。

## 3. 三张架构图

```mermaid
flowchart TD
 A[解释机票税费与财务分类] --> B{原生surface与priced版本已知}
 B -->|未知| C[取授权原始资料或财务复核]
 B -->|已知| D[核currency 缺行与nullable分类]
 D --> E{明细是否允许求和对账}
 E -->|文档禁止或未知| F[保native total并标coverage]
 E -->|明确可用| G[按实际契约核验]
 F --> H[核order版本 issuer凭证和expense投影]
 G --> H
 H --> I[财务批准分类或记账]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 I[公司旅客和财务任务范围] --> A[Agent税费解释与差异]
 A --> R[Finance审核与票据政策]
 end
 subgraph DP[数据面]
 D[Duffel priced offer或order]
 T[Travelport实际JSON或UAPI路径]
 C[Coverage currency与版本校验]
 E[Issuer票据及Perk expense投影]
 end
 D --> C --> A
 T --> C
 R --> E --> F[已批准会计处理]
```

```mermaid
sequenceDiagram
 participant A as 差旅财务Agent
 participant N as Native旅行平台
 participant E as Expense或issuer证据
 participant F as 财务
 A->>N: 读授权priced offer或当前order
 N-->>A: Native totals与可用tax itemisation
 A->>A: 核currency coverage nullable与版本
 A->>E: 对应已issue票据和expense投影
 E-->>A: 可用凭证或缺失信息
 A->>F: 部分明细和分类建议及差异
 F-->>A: 批准或补证 不以求和替代native total
```

## 4. 选型矩阵与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Duffelv2 tax_breakdown | 航班价格解释和订单税费显示；中 | 非search、可不完整/跨币种/null分类；不能compute total | Airline itemisation经Duffel；财务决定用途 | offer/order reads、解释cases、人工分类与保留 |
| Travelport JSON Flights | 实际TripServices pricing集成；中高 | Itinerary/PTC totals与terms，不能混用UAPI字段 | Carrier/PCC/content资格另核 | pricing requests、content集成、核验 |
| Travelport UAPI Airv34+ | 已有UAPI component说明；中高 | Approximate component tax不求和、不可作为reservation写回 | 部署schema/provider支持决定 | legacy adapter、cases、schema测试与人工 |
| Perk expense与issuer凭证 | 后续费用投影、对账和finance review；中 | VAT配置/映射与PDF出具时点影响可见数据 | 公司expense角色与issuer权属分开 | expense lines、matching、review与存储 |

产品处于不同业务层，不作速度/费率排名。`official_list_price=null`；未核验统一费用、VAT收益、FX成本或节省。Tax金额字段本身不是AI平台费用指标。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/index.html) · [学习页](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/study.html) · [SVG](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/architecture.svg)

合成例覆盖：空tax list、launch前order、部分税code、原币与billing币不同、null carrier flag、order变价替换、UAPI approximate component、Perk VAT未映射/未issue PDF。只核证据处理，不连实际旅行或财务系统。

未来授权试点才测错误求和/分类、旧版本说明、缺票据和review时间；当前金额、分母、率、时延和节省全为 `null / not_measured`。预算 `volume * (primary + operations)` 不计算税费/FX/应付款；未知不变零，勾选不批准记账或退款。

## 6. 上线清单与官方证据

- [ ] 核公司/旅客权限与实际API surface，不混JSON/UAPI字段。
- [ ] 用当前priced offer/order版本对应native total与breakdown。
- [ ] 空、缺行、null分类、跨币种分别保留；不假设差额0或直接求和。
- [ ] 遵守native字段用途；不将informational税项写回booking或覆盖total。
- [ ] 订单价格变更后重读，旧order缺字段不造历史tax明细。
- [ ] 对应issuer票据、expense映射和财务政策，不能仅凭tax name判断VAT抵扣。
- [ ] 分类/记账、改票、税设置和资金动作各有批准；本次无业务写入。

官方正文检索日期：2027-01-01 BJT。

1. [Duffel v2 Offers schema，tax_breakdown契约](https://duffel.com/docs/api/v2/offers/price-offer)
2. [Travelport UAPI component taxes与说明用途](https://support.travelport.com/webhelp/uapi/Content/Air/Air_Pricing/Air_Pricing_with_Taxes_and_Surcharges.htm)
3. [Travelport JSON Flights Pricing Guide](https://developer.travelport.com/docs/flights/guides/flights-pricing-guide)
4. [Duffel 2026-09-28官方发布：返回路径、旧order与替换语义](https://changelog.duffel.com/announcements/tax-breakdown-on-offers-and-orders)
5. [Perk official public article API：VAT与PDF映射条件](https://support.perk.com/api/v2/help_center/en-us/articles/22004055638172.json)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非真实机票价格、税票资格、会计或税额验证。
