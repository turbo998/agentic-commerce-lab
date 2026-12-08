# 全渠道零售端到端 AI 融合架构与决策 FAQ（Store Agent × Voice × Web IQ × Microsoft Fabric × Azure Databricks × AP2）

> **语言 / Language**：中文（当前） | [English](./retail-store-agent-voice-fabric-databricks-webiq-architecture.en.md)  
> **交互式工作台**：[打开中文 H5 工作台 + 6 段实录视频](../../reports/retail-store-agent-fusion/index.html) · [Open English Workbench](../../reports/retail-store-agent-fusion/index.en.html)  
> **参考架构图**：[retail-store-agent-fusion-architecture.svg](../../assets/svg/retail-store-agent-fusion-architecture.svg)  
> **离线优先实现**：[`lab/retail_store_agent_bridge.py`](../../lab/retail_store_agent_bridge.py) · 测试套件 [`tests/test_retail_store_agent_bridge.py`](../../tests/test_retail_store_agent_bridge.py)

![Omnichannel Retail End-to-End AI Fusion Architecture](../../assets/svg/retail-store-agent-fusion-architecture.svg)

---

## 1. 执行摘要（Executive Summary）

在全渠道零售应急补货场景中，单点 AI 能力（视觉巡店、语音助手、外部检索、数据分析或支付结算）往往因为**控制面与数据面边界模糊**、**跨组织数据主权冲突**或**无约束自主写操作风险**而难以进入生产。

本架构演示如何将六个职责严格分离的平面组合成一条端到端、可审计、离线确定性优先的补货闭环：

1. **物理门店感知与终检面（Store Agent v1.7.0）**：管理 `demo-store-014`（10 货架 / 30 SKU / 210 ESL），执行 4 条确定性证据规则（`shelf_empty`、`stock_available`、`fresh_evidence`、`in_scope`），并在补货闭环时强制执行硬不变量——**“已核验巡检不是已核验补货”（A verified inspection is not a verified refill）**。
2. **一线免提交互面（GPT-Live-1 Voice Bridge）**：通过标准化 4 工具 JSON 桥接契约与控制面交互，所有查询工具强制 `read_only: true`，补货提案工具强制 `write_executed: false` + 确定性 `action_hash`，杜绝语音误识别直接触发采购写库。
3. **外部世界实时情报面（Microsoft Web IQ v3）**：严格限定 `scope = "external_public_web_only"`，仅采集外部公开互联网信号（高温气象、周边场馆演唱会人流、公开高速拥堵、公开竞品零售价与食安召回通报），**绝不访问内部门店、区域 DC 或供应商仓库库存**；同时执行 `PROMPT_INJECTION_RE` 注入清洗，一旦命中食安召回即刻拉闸 **Google AP2 §7.4 受托熔断器**。
4. **零售商企业数据仓库（Microsoft Fabric）**：通过 Eventhouse (KQL) 实时接入单店 OOS 脉冲，在 OneLake 中评估区域 DC 与周边 5 店调拨可行性，经 Fabric IQ Ontology 校验毛利底线后，借助 **OneLake Shortcut** 零拷贝消费供应商授权共享视图（`data_copied_bytes = 0`）。
5. **供应商企业数据仓库（Azure Databricks）**：供应商数据始终留在自有 Lakehouse 内；通过 **Unity Catalog RLS/CLS 动态脱敏与租户隔离** 确保 `retailer_partner` 仅见签约 ATP/FEFO/ETA 及脱敏调度联系方式，严格隐藏供应商单位成本、毛利率及竞争零售商配额；由 **AI/BI Genie** 定位主仓瓶颈（昆山冷库分拣延误 `17.3h`）并调度替代仓（嘉兴二仓 `1,460` 箱 ATP），叠加 Web IQ 路况绕行重算 ETA 至 `3.5h`。
6. **执行、结算与复核面（Agentic Commerce AP2 + B2B 三单核验）**：人工批准草案后，到货执行 `PO == GRN == Invoice` 拆单部分请款（18/20 箱实收结算）、BEC 收款账户安全筛查与 `2/10 Net 30` 动态早付折扣（隐含年化 `37.24% APR`），最终回到 Store Agent 校验 `refill-1007` 结案。

---

## 2. 架构与治理核心 FAQ

### Q1：为什么 Microsoft Web IQ 绝不能用来查询门店或供应商库存？

**结论**：Web IQ 是面向开放互联网的外部信号适配器（`external_public_web_only`），将其混用于内部库存会破坏企业数据边界、引入提示词注入污染面，并混淆“公开外部环境变化”与“内部权威账务事实”。

- **Web IQ 的精确职责**：回答“外部世界正在发生什么？”——例如上海浦东 `38.5°C` 高温橙色预警、1.2 公里外 `45,000` 人场馆演唱会（`2.4x` 需求倍率）、G2 京沪高速昆山段 `+3.2h` 拥堵、公开竞品零售基准价（¥4.20）以及食安监管公开召回通报。
- **安全护栏**：外部网页属于**不受信任输入（Untrusted Input）**，必须经过 `lab/webiq_commerce_demo.py` 中的 `PROMPT_INJECTION_RE` 清洗后，才允许进入编排上下文。
- **库存真相归属**：零售商门店/区域 DC 库存由 **Microsoft Fabric** 权威持有；供应商仓库 ATP/FEFO 由 **Azure Databricks** 权威持有。

---

### Q2：零售商用 Microsoft Fabric，供应商用 Azure Databricks，两者如何在不搬运数据的前提下协同？

**结论**：采用 **Databricks Unity Catalog + Delta Sharing（供应端发布） ↔ Microsoft Fabric OneLake Shortcuts（零售端零拷贝消费）**。

| 维度 | 传统 ETL / API 拷贝模式 | Delta Sharing + OneLake Shortcut 零拷贝模式 |
| :--- | :--- | :--- |
| **数据移动量** | 定时全量/增量复制，存在同步延迟与副本漂移 | **0 Bytes 物理搬运**，零售商 Fabric 实时按需读取授权视图 |
| **租户与商业机密保护** | 易在中间表或接口过度暴露字段 | **Unity Catalog RLS/CLS** 在供应商侧强制隔离：`retailer_partner` 永远不可见 `supplier_unit_cost_cents`、`supplier_gross_margin_pct`、`other_retailer_allocations` |
| **故障与权责审计** | 多份副本难以追溯快照一致性 | 单一权威源 + 供应商侧统一审计日志，随时可撤销共享授权 |
| **分析与 AI 联动** | 跨组织手工对表耗时数小时 | 零售商 Fabric IQ Ontology 联合供应商 AI/BI Genie 替代仓计算，将 20.5h 延误压缩至 3.5h ETA（模型估算） |

---

### Q3：为什么语音 Agent（`gpt-live-1-demo`）不能直接调用 ERP/支付接口下单？

**结论**：实时语音流存在环境噪声、口语歧义与意图漂移风险。生产级零售控制面必须实施**读写分离与确定性哈希绑定**：

1. **查询全只读**：`inspect_store_shelf`、`query_external_retail_signals`、`query_cross_org_inventory` 全部显式返回 `"read_only": true`。
2. **写入仅草稿**：`draft_replenishment_proposal` 仅生成绑定 `scenario_revision` 与 `action_hash`（`sha256:...`）的草案，强制返回 `"approval_required": true` 与 `"write_executed": false`。
3. **熔断优先于意图**：若 Web IQ 监测到有效食安召回，即使店长口头催促补货，草案状态也会被确定性拦截为 `BLOCKED_BY_AP2_RECALL_BREAKER`。

---

### Q4：B2B 三单核验（`PO == GRN == Invoice`）与 Store Agent 复核分别防住什么故障？

- **B2B 三单核验防住财务漏损与拆单超额请款**（复用 `lab/b2b_three_way_match_guard.py`）：
  - 当 PO 下单 `20` 箱、门店实际收货（GRN）仅 `18` 箱时，只允许针对已交付 `18` 箱执行部分请款（`34,920¢`）。
  - 若供应商发票试图按整单 `20` 箱请款或夹带 `+9%` 单价漂移，守卫立即拒付并输出 `UNFULFILLED_BACKORDER_CAPTURE_VIOLATION` 与 `THREE_WAY_MATCH_UNIT_PRICE_DRIFT`。
  - 核验通过且无召回熔断时，通过 `2/10 Net 30` 确定性公式计算隐含年化收益率 `37.2449% APR`，决策启用早付折扣。
- **Store Agent 终检防住“假闭环”与错架补货**：
  - 仅接受货架、SKU、门店、周期与时间戳全部匹配的 `refill-1007` / `refill-1009`。
  - 严格拒收 `wrong-shelf-refill-1007`（错架）、`early-refill-1005`（过早）、`older-refill-1000`（旧事件）以及 `inspection-1007`（巡检事件不可替代补货完成：`INSPECTION_IS_NOT_REFILL`）。

---

## 3. 控制面 / 数据主权边界矩阵

| 平面 | 所属方 | 核心组件 | 权威数据范围 | 允许写操作 | 关键治理护栏 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **物理门店面** | 零售商 | Store Agent v1.7.0 | 货架视觉、210 ESL、后仓库存、9 类验证事件 | 仅门店侧本地验证态 | `fresh_evidence ≤ 900s`；巡检 ≠ 补货 |
| **语音交互面** | 零售商 | GPT-Live-1 Voice Bridge | 4 个共享只读/草稿工具契约 | **禁止直接写库** | `read_only: true` / `write_executed: false` |
| **外部情报面** | 公开互联网 | Microsoft Web IQ v3 | 气象、活动、路况、竞品公开价、食安召回 | **只读** | `external_public_web_only` + 注入清洗 + AP2 熔断 |
| **零售商数仓** | 零售商 | Microsoft Fabric | Eventhouse OOS 流、区域 DC、周边 5 店库存、Ontology | 零售商内部 Lakehouse | OneLake Shortcut 0B 零拷贝消费 |
| **供应商数仓** | 供应商 | Azure Databricks | 供应商多仓 ATP/FEFO、成本/毛利、多客户配额 | 供应商内部 Lakehouse | Unity Catalog RLS/CLS 动态脱敏 + Delta Sharing |
| **结算控制面** | 零售商财务 | AP2 + B2B 3-Way Match | 补货草案哈希、PO/GRN/Invoice、早付折扣 | 人工审批后放行 | AP2 §7.4 熔断 + 拆单部分请款 + BEC 筛查 |

---

## 4. 端到端时序交互图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Store as Store Agent (Store 014)
    participant Voice as GPT-Live Voice Bridge
    participant WebIQ as Microsoft Web IQ (Public Web Only)
    participant Fabric as Retailer Microsoft Fabric
    participant DBX as Supplier Azure Databricks
    participant AP2 as AP2 & B2B 3-Way Match

    Store->>Voice: aisleA2 气泡水缺货 (后仓 0, evidence=240s)
    Voice->>Store: inspect_store_shelf (read_only=true)
    Voice->>WebIQ: query_external_retail_signals (external_public_web_only)
    WebIQ-->>Voice: 38.5°C + 4.5万人演唱会(2.4x) + G2拥堵 + 召回状态(CLEAR/ACTIVE)

    alt 食安召回激活 (RECALL_ACTIVE)
        WebIQ->>AP2: 触发 Google AP2 §7.4 受托熔断器
        AP2-->>Voice: BLOCKED_BY_AP2_RECALL_BREAKER (write_executed=false)
    else 召回安全 (CLEAR)
        Store->>Fabric: Eventhouse KQL OOS 脉冲
        Fabric->>Fabric: OneLake 评估 DC(48) + 周边5店可调拨(12) < 180峰值需求
        Fabric->>DBX: OneLake Shortcut 零拷贝读取 Delta Sharing (retailer_partner)
        Note over DBX: Unity Catalog RLS/CLS 隐藏成本、毛利与竞品配额
        DBX-->>Fabric: AI/BI Genie: 昆山延误17.3h -> 嘉兴替代仓 1,460箱 ATP (绕行ETA 3.5h)
        Voice->>AP2: draft_replenishment_proposal (20箱, action_hash, write_executed=false)
        AP2->>AP2: 店长人工批准 -> 到货 GRN 18箱 -> PO==GRN==Invoice 拆单部分请款 + 37.24% APR
        AP2->>Store: 校验 refill-1007 (拒收 inspection-1007 / wrong-shelf-refill-1007)
    end
```

---

## 5. 共享 Voice Tool 桥接契约（`POST /api/retail-bridge/voice-tool`）

启动本地确定性 / 可选实时桥接服务：

```bash
python -m lab.retail_store_agent_bridge --host 127.0.0.1 --port 8788 --mode offline
# 可选：启用只读 Live 模式探查线上 Store Agent v1.7.0
python -m lab.retail_store_agent_bridge --host 127.0.0.1 --port 8788 --mode live
```

| 工具名 | 必填/可选参数 | 核心返回约束 |
| :--- | :--- | :--- |
| `inspect_store_shelf` | `sku_or_shelf?`, `scenario?` | 返回 `store_id`, `scenario_revision`, `decision_rules`, **`read_only: true`** |
| `query_external_retail_signals` | `location?`, `sku_name?`, `simulate_recall?` | 返回 **`scope: "external_public_web_only"`**, `ap2_circuit_breaker_tripped`, `sources`, **`read_only: true`** |
| `query_cross_org_inventory` | `sku_id?`, `viewer_role?` | 返回 `retailer_fabric`（Microsoft Fabric）与 `supplier_databricks`（Delta Sharing + Unity Catalog 脱敏态），**`read_only: true`** |
| `draft_replenishment_proposal` | `sku_id`, `quantity_cases`, `destination_store?`, `simulate_recall?` | 返回 `DRAFT_PENDING_HUMAN_APPROVAL` 或 `BLOCKED_BY_AP2_RECALL_BREAKER`, `action_hash`, **`approval_required: true`**, **`write_executed: false`** |

---

## 6. 实施与验收检查清单（Implementation Checklist）

- [x] **离线确定性优先 + 可选 Live 只读探查**：默认零外部密钥即可完整跑通 5 幕；启用 `--mode live` 时仅通过 `GET` 探查 Store Agent `/api/workspace` 与 `/api/retail/esl`，不修改公共演示状态。
- [x] **Web IQ 外部世界红线验证**：自动化测试断言 `scope == "external_public_web_only"`、`PROMPT_INJECTION_RE` 清洗生效，以及 `simulate_recall=True` 阻断草案与早付折扣。
- [x] **Unity Catalog 租户隔离验证**：自动化测试断言 `retailer_partner` 返回字典中完全不存在 `supplier_unit_cost_cents`、`supplier_gross_margin_pct` 与 `other_retailer_allocations`。
- [x] **B2B 三单核验与门店终检门控**：自动化测试覆盖超额开票/单价漂移拒付、错架/过早/旧事件拒收，以及 `inspection-1007` 不能替代补货完成。
- [x] **Measured 与 Modeled 严格分离**：工作台与桥接 API 明确标注运行时实测指标（`measured`）与场景估算值（`modeled`），杜绝将估算值包装为生产基准。
- [x] **双语 H5 工作台 + 6 段离线 H.264 MP4 实录**：严格遵守 CSP `default-src 'none'`（无外部 CDN），内嵌总览故事动画视频与第 1–5 幕实录视频。
