# OTA酒店预订恢复：超时与过早404，不授权另建一份新预订

[English](ota-booking-unknown-outcome-affiliate-recovery-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/ota-booking-recovery/index.html)

## ① 摘要：原供应商结果未查清前，保留原始预订身份

**Expedia Rapid警告：丢响应、5xx或非标准响应，可能发生在预订已扣款并确认之后。** 恢复应使用原`affiliate_reference_id`和预订email，或返回的itinerary/retrieve链接。重发相同预订明细必须保持原affiliate reference；传输错误不授权生成新reference。[S1][S2]

**合成案例：**企业旅客批准酒店预订，但create响应丢失。智能体应如实说明未知并恢复原订单，不立即重订较便宜替代或发退款。本研究未预订、查询真实行程、建旅客记录、扣款、取消或发支持消息。

本题是**单份预订未知结果恢复**，不同于多供应商行程saga及家庭分房资格。官方一手正文访问日期为**2026-12-23 BJT**。S1涉及多个Rapid业务并说明存在差异；本文限定**Lodging**，不泛化成Flight/Car重试契约。实际partner准入、版本、支付模式及合同须另验，不宣称GA日期、费率或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。厂商故障处理建议不是本研究实测成绩。

## ② Q1 / Q2 / Q3：任何替代前，先确定原请求结果

### Q1：超时后保留什么身份，404能证明什么？

S1说明新预订用唯一affiliate reference，重发**同一明细**用**同一reference**。发送前持久保存reference、内部请求指纹、已批准选择、原身份映射及响应/交易关联。内部指纹只是应用设计，不冒称新的厂商API保证。

Retrieve必须使用原reference/email或返回的itinerary/retrieve上下文。不能出错后静默换email、房型、日期或reference。访问链接及旅客email留在受控适配器，不进入公开报告或模型日志。

S1说明过早404既可能仍在处理也可能失败；S2对“未创建”的解释限定了参数正确及早查需重试。因此**单个过早404不是最终否定**。S1描述按同reference重试原create；duplicate-itinerary可能表示原预订仍完成中，应再retrieve而非另建预订。

### Q2：不完整retrieve、过期链接与价格不一致有何不同？

S2说明成功的酒店预订在pending标志清除前，也可能返回**类似hold/resume的最小响应**。不能因此认定旅客选择了hold，或看到resume/cancel链接就自动调用。按文档继续查询，读取完成行程。S3另外描述真正hold的最小响应，因此仅看形状有歧义。

S4/S2说明首次`503`可能是短寿命Booking链接已过期；沿受支持Price Check刷新链接，按文档保留原身份恢复。这是特定分支，不是“所有503都没订上”；重复或不明错误仍需查原结果。

`409 price_mismatch`时，S2建议重做Price Check获取Booking URL，仍可使用同affiliate reference。**新链接不是涨价或换房授权。** 重新核金额、币种、政策和批准范围，发生实质变更时重新取权。S4只说短时间过期，不能编造固定TTL。

S3说明Retrieve行程合计为**billable currency**，不返回request currency合计。不能直接当同币数字对比，更不能推断汇兑收益。

### Q3：什么时候升级，客户应看到什么状态？

S1/S2提供酒店场景约**90秒**及降级恢复持续查询**30分钟**后联系支持的指导。这些是**厂商建议**，不是本地性能观察、完成承诺或SLA。按当前产品指引和有界调用/限流处理，不紧循环或无限盲查。

在原生证据充分前，客户状态明确为**结果未知/恢复中**。需要升级时，保留原create/retrieve时间、结果及transaction关联用于获授权支持。不能因为界面超时或智能体任务结束就宣称新预订确认。

S1要求争议诊断包括请求/响应及header上下文。只在获批受限支持存储保留，排除凭据，常规telemetry最小化旅客/支付数据。公开架构材料不含真实header、预订链接或住客资料。本研究未使用客户数据。

替代预订、取消、退款都是需要独立授权及原生结果证据的**新商业动作**。原结果未知不构成自动补偿或新reference的安全依据；读取到预订也不证明后续银行结算或退款。

## ③ 三幅图：恢复分流、原身份与授权顺序

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["Create Booking结果不明"] --> B["保留原affiliate reference及获批请求"]
    B --> C["按准确原上下文Retrieve"]
    C --> D{"有完整原生结果？"}
    D -->|是| E["核行程、billable currency及付款状态"]
    D -->|早查未见或不完整| F["原身份按文档有界恢复"]
    F --> G{"原生重复或类似pending响应？"}
    G -->|是| C
    G -->|达到支持阈值仍未知| H["受限支持升级，如实报未知"]
    E --> I{"涨价、替代或取消请求？"}
    I -->|是| J["独立重验及商业批准"]
    I -->|否| K["说明原确认或拒绝结果"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["差旅商业控制面"]
        U["授权旅客或差旅经理"] --> A["智能体方案"]
        A --> P["准确选择、价格、政策及恢复范围"]
    end
    subgraph DP["预订恢复数据面"]
        P --> L["持久原请求及affiliate-reference台账"]
        L --> B["受支持Booking适配器"]
        B --> R["Rapid预订处理"]
        R --> T["原上下文Retrieve"]
        T --> O["完整、拒绝或未知结果"]
        O --> L
        O --> F["行程及billable-currency对账"]
        O --> E["受限支持证据"]
        F --> S["准确客户状态"]
        E --> S
    end
```

### 授权与未知结果恢复

```mermaid
sequenceDiagram
    participant U as 授权旅客
    participant A as 智能体及策略服务
    participant L as 原请求台账
    participant R as Rapid适配器
    U->>A: 批准准确酒店选择、价格及政策
    A->>L: 持久原affiliate reference及不变请求身份
    L->>R: 受支持Create Booking
    R-->>L: 丢失、5xx或不完整结果
    L->>R: 按准确原上下文Retrieve
    alt 过早404或类似pending最小响应
        L->>L: 保留未知，按文档有界恢复
        L->>R: 文档支持的同reference恢复或后续Retrieve
    else 完整原生行程
        R-->>L: 原预订及billable-currency明细
    end
    L-->>A: 真实确认、拒绝或未解决证据
    opt 提出新商业动作
        A->>U: 变化价格或替代取消范围，单独请求批准
    end
```

## ④ 比较矩阵：查询恢复不是重订或补偿

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 原reference Retrieve | 恢复丢失create结果 | 原reference/email或返回行程链接 | 早期缺失/不完整不是最终拒绝 | Rapid Lodging恢复 | API/partner条款及运营 |
| 同reference重发 | 文档支持的不变请求恢复 | 持久准确身份及原生duplicate处理 | 不静默改选择，不把身份当无限授权 | 供应商专属恢复契约 | 尝试、监控及例外 |
| 新Price Check/链接 | 过期链接或明确价格不一致 | 刷新支持链接，核价及政策 | 新链接非新价授权，不编TTL | Shopping到Booking交接 | 调用、商业变化及复核 |
| 不完整/类似pending Retrieve | 原生处理尚未完整可见 | 按文档状态而非链接形状判断 | Resume/cancel链接不能证明旅客选hold | Manage Booking响应解释 | 恢复与客户支持 |
| 受限支持升级 | 原结果仍未解决 | 关联、清理诊断及授权支持 | 不公开链接、header或住客资料 | 合同支持，不保证成功 | 复核及支持工作量 |
| 替代/取消/退款 | 单独批准的服务变更 | 查清原结果，重验政策并按支持路径执行 | 不是传输错误补偿或原子回滚 | 新商业授权 | 新房价、罚金、退款及敞口 |

## ⑤ 成本收益：公开恢复建议不是延迟实测

[七卡就绪报告](../reports/2026-12-22-commerce-selection/ota-booking-recovery/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。不把厂商总体成功率/延迟百分比挪用为本研究图形坐标或成绩。

- `恢复身份 = 原affiliate reference + 原查询上下文 + 不变预订意图`。
- `已确认承诺 = 核实的原生预订`，不是create尝试、UI成功或新reference数量。
- `C_total = 适用partner及预订条款 + 持久恢复状态 + Retrieve运营 + 支持复核 + 客服 + 已授权变更敞口`。
- `B_net = 核实避免的重复预订及工作 - 增量成本 - 核实损失`；未实测恢复率、节省或ROI。

**官方价目：**未验证数字化partner/API/预订/支持费表。厂商示例预订金额不是本案例价格。合成调用量、耗时及损失敞口未指定，不等于零；官方时间建议不是合成负载或性能条。

## ⑥ 上线清单与官方来源

- [ ] 核实际Rapid Lodging准入、版本及支付模型。
- [ ] 首次create前持久唯一原reference。
- [ ] 不变重试身份与真实新预订区分。
- [ ] 在受限适配器保存准确原查询上下文。
- [ ] 不以传输/5xx/非标准响应认定失败。
- [ ] 解释not-found前校验Retrieve参数。
- [ ] 过早404及不完整响应保留未知可能。
- [ ] Duplicate-itinerary不触发新reference。
- [ ] 区分类似pending最小响应与真正hold。
- [ ] 遵循当前有界产品恢复及限流指导。
- [ ] 刷新过期链接但不编造TTL。
- [ ] 变化价格/选择需要重新授权。
- [ ] 按真实billable currency核对Retrieve合计。
- [ ] 支持诊断脱敏，公开材料不含凭据/旅客数据。
- [ ] 向客服负责人如实展示未解决状态。
- [ ] 替代、取消及资金动作独立授权；均未执行。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [Handling booking requests](https://developers.expediagroup.com/rapid/lodging/reference/handle-booking-reqs)：原reference恢复、早期404/duplicate、有界升级建议及诊断关联。
- **S2** [Common error responses](https://developers.expediagroup.com/rapid/lodging/reference/error-responses)：暂态预订结果、类似hold最小响应、有限定404、价差及刷新链接。
- **S3** [Manage Booking](https://developers.expediagroup.com/rapid/lodging/manage-booking/about-mg-booking-api)：返回链接、真实hold响应及billable-currency合计。
- **S4** [Booking API](https://developers.expediagroup.com/rapid/lodging/booking/about-booking-api)：Price Check选择、成功响应链接及短寿命Booking链接说明。

AI辅助原创架构综合。差旅、财务及客服负责人批准真实预订与恢复动作；本研究未执行。
