# 语音导购与订单客服 Agent：工具让应用自己执行，还是让语音 API 直接连接 MCP？

[English](retail-voice-agent-function-vs-remote-mcp-execution-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。面向服饰/配件导购、订单查询与获准下单；不是旧CCaaS/DTMF/声纹专题重写。`synthetic` / 业务 `not_measured`，未执行语音会话、商家MCP动作、订单或支付。

## 📌 核心选型结论速览

**先决定谁执行工具，再决定谁能批准和何时能播报成功。** 目录问答可采用受限remote MCP；需要私有订单规则、准确买家/报价批准及ERP/PSP对账的写操作，默认优先自有后端函数或受同等控制的商家MCP适配器，而非把浏览器收到事件当成执行门禁。

OpenAI Realtime的function由应用执行并回传`function_call_output`，remote MCP由Realtime API直接调用远端服务；Azure Voice Live同样区分应用侧function与服务管理的MCP。**本地function handler不会自动覆盖MCP动作。**[S1][S2]

**三份状态不能合并：语音response结束、工具终态、商家订单/支付终态。** OpenAI明确`response.done`可早于MCP完成，需等相关工具结束再发下一`response.create`使用结果；工具返回成功仍不证明商业下单或付款成功。[S1]

## 🎯 Q&A：怎样把“可以帮我买”变成准确、可核对的商业动作？

### Q1：已经有安全的下单函数，把同一功能放进MCP就自动受它保护吗？

不自动受保护。function路径是应用拿到调用参数后执行自己的规则；MCP路径是语音API调用工具服务器。客户端在看到`in_progress`后记录一句“被拦截”，不能撤回远端已经完成的写入。

把商家身份/买家scope、精确商品与选项、当前报价/币种/总额、工具/payload、批准和业务意图绑定在真正的执行后端。若MCP由第三方托管，需明确谁持有授权、谁能重读当前政策并阻止提交；不能满足就只开放目录或转自有执行/人审。

OpenAI还明确MCP服务器不自动取得全部对话，但能看到模型发进工具参数的数据。`allowed_tools`限制入口，不自动完成客户数据外发同意、字段最小化或参数业务校验。[S1]

### Q2：客户刚对某服务器说过“可以”，后面的下单都能auto-approve吗？

不能把server/turn同意当作精确采购授权。协议层`mcp_approval_request`需匹配其request ID响应；商业批准还应匹配actor、商户、动作、报价/总额/币种、受益对象与时效。目录查询同意不自动覆盖下单，旧报价同意不覆盖新报价。

Voice Live现行文档规定MCP `require_approval`默认`always`，也支持`never`/per-tool；MCP要求API `2026-04-10`或更新。其语音示例为减少重复prompt，会在同server/turn复用同意；这适合理解示例UX，**不能直接复制成任意订单/资金授权**。未列入per-tool配置的工具在该文档中默认`always`。[S2]

应用自行执行function没有这一MCP原生approval流程，也绝非免商业批准。客户需要认证或付款确认时交给受控商家checkout，不让模型收集卡号/CVV/OTP，也不承诺天然免审或保证免责。

### Q3：模型说完、工具失败或客户插话，哪一个能证明没下单？

都不能单独证明。`response.done`是模型响应事实；MCP/function返回可能只表示API调用完成，业务body仍可拒绝或待处理；传输失败/丢回执可能留下未知的已提交动作。

按response/call身份保存期望集合与终态，重复/乱序事件不靠计数器减到零。对于写操作，还需用原业务身份回读商家：订单是否建立、是哪份报价、是否付款分别取证。未查到一条记录不等于已获“确定不创建”的终态，不能换新call/business ID重买。

Voice Live示例在用户插话且MCP仍运行时，把结果标为旧任务的晚到结果，而不是假定远端自动回滚。停止播音、改话题或关闭UI，不等于撤单；真正取消/补偿另验商家状态和批准。[S2]

## 🧭 图解：执行owner、精确批准与晚到回执

[逐事件交互学习页](../reports/2026-12-31-commerce-peer/voice-tools-lab.html) · [场景学习台](../reports/2026-12-31-commerce-peer/study.html#voice-tool-execution) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/voice-tool-execution/architecture.svg)

```mermaid
flowchart TD
    A["顾客语音导购/订单服务"] --> B{"工具用途与执行控制？"}
    B -->|限定目录检索| R["受限MCP，核数据/费用授权与实际导入工具"]
    B -->|私有规则/写订单| F["自有后端function，或受控商家MCP适配器"]
    B -->|无足够身份/批准/能力| H["认证checkout / 有owner的人审"]
    R --> P["参数/数据最小化与必要协议approval"]
    F --> P
    P --> C["精确当前商业批准 → 真正执行边界重验"]
    C --> L["response、call与商家/支付账本分别处理"]
    L --> D["只播报已证实状态；未知先回读"]
```

```mermaid
flowchart LR
    U["顾客/语音界面"] --> V["OpenAI Realtime / Azure Voice Live"]
    V -->|function proposal| F["应用后端：批准与执行"]
    V -->|remote MCP execution| M["商家MCP：同等商业门禁"]
    F --> O["订单/ERP + PSP权威"]
    M --> O
    V --> L["语音response与call生命周期"]
    O --> B["原生订单/付款回执"]
    L --> C["持久业务意图/去重/未知恢复"]
    B --> C
    C --> U
```

```mermaid
sequenceDiagram
    participant U as 买家
    participant A as 应用控制面
    participant V as 语音API/MCP调度
    participant M as 商家执行适配器
    U->>A: 确认精确当前报价/动作
    V-->>A: 本次MCP approval request（如要求）
    A->>A: 核工具/payload/actor与当前批准
    A->>V: 匹配request ID的同意或拒绝
    V->>M: 调用获准商家工具
    M->>M: 写前重验商业意图/幂等/当前条件
    V-->>A: response.done（工具可能仍在运行）
    A-->>U: 正在处理，不说已付款
    M-->>V: 工具结果/业务引用
    V-->>A: 对应call终态
    A->>M: 按原业务身份核订单与付款
    M-->>A: 精确报价/订单/付款分别回执
    A-->>U: 只报告已证实的结果；未知有owner恢复
```

## 📊 执行面横向选型矩阵

| 路径 | 谁执行/适用 | 批准与风险边界 | 接入/TCO |
|---|---|---|---|
| Realtime function + 自有后端 | 应用；私有订单/合同/支付规则复杂 | 后端校验后执行，再回传函数输出；客户端/模型不能自报批准 | 自管工具实现、身份、幂等/持久化、语音与恢复 [S1] |
| Realtime remote MCP | API调用MCP；可复用受限目录/现有受控服务 | allowlist/原生approval并不替代商家业务规则；call可能晚于response结束 | 导入、OAuth/工具治理、外发/工具费用与异步事件管理 [S1] |
| Voice Live function | 应用侧执行，适合微软业务后端自控 | 没有MCP approval不等于无商业批准 | 应用执行器、Foundry/语音与集成，未实测优劣 [S2] |
| Voice Live remote MCP | Voice Live管理发现/执行 | 文档默认always，可never/per-tool；示例server/turn同意不能当通用购买权 | 核API/SDK/模型/区域；MCP与商家成本并列，不假定包进语音费 [S2] |
| 商家checkout/人工交接 | 当前工具/身份/授权不满足 | 不在语音里假定付款或绕过商家批准 | 明确接手人、当前报价和未知请求，避免重复执行 |

OpenAI现行文档对新模型的legacy `connector_id`支持另有限制，不能把旧connector示例泛化成所有模型的remote MCP能力。也不要混用Realtime与GPT-Live多API页面的事件/endpoint。[S1][S3]

## 🧪 可执行学习实验与成本口径

离线页使用同一份可运行状态逻辑，逐事件演示function、MCP并行晚到、下一笔无批准、报价变化、插话后未知及未导入工具。**USD129→139为明确合成输入**，不是商品官方价。独立Node检查直接加载浏览器核心逻辑；它验证演示约束，不代表供应商、模型、商家或分布式事务实测。

本示例只有单商户/单用户/单采购意图和一个response，不是wire parser、认证实现、全套Saga或生产授权器。真实幂等/原子批准须由持久商家后端实现；浏览器本地状态不能获得交易权威。原生订单证据也不代替付款证据。

`C = 语音/模型用量 + 通话/媒体 + MCP/商业API + 身份/审批 + 持久账本/对账 + 人工未知恢复`。对“核实完成的商业意图”计单位成本；read-only查询也可能外发/计费，不把MCP托管理解为零成本。

| 数据 | 状态 / 证据 |
|---|---|
| 真实下单/转化、误扣/重复、P95、音频体验与账单 | `not_measured` / JSON `null` |
| 代码与浏览器学习行为 | 只验证本地合成事件，不是模型或商户结果 |
| 数字official_list_price / 平台延迟排名 | 本轮未核 / 不排名 |
| Azure工具契约信心 | 单一官方how-to全文，Medium；未核实际订阅/区域开通 |

[七卡](../reports/2026-12-31-commerce-peer/voice-tool-execution/index.html)保留缺测数据，不绘制零延迟/零成本柱。

**能力雷达**：跟踪现行Realtime/Voice Live的服务托管MCP、approval与工具异步契约。现行文档/支持API版本不是同日首发证明；无证据给“当日最热”排名。

## 🛠️ 上线评审 Checklist

- [ ] 每个工具明确function或remote MCP真实执行owner，不在两个连接各执行一次。
- [ ] 从实际导入工具/失败事件取证，不用万能后门替代未导入工具。
- [ ] 后端核actor、商户、准确工具/参数、报价/金额/币种与批准时效。
- [ ] 协议approval绑定准确request ID；不按server/turn继承任意商业写权限。
- [ ] 只读查询也审核数据外发、权限与费用；模型不持有商家Admin凭据。
- [ ] 商业规则位于真正执行适配器；客户端观察/侧带不冒充回滚能力。
- [ ] response/call/业务终态分账，按稳定身份处理重复与晚到事件。
- [ ] 技术成功不等收单/付款，失败或未查到不自动当零义务。
- [ ] 插话只使未用批准失效；已运行动作回读/获准取消，不假定自动撤单。
- [ ] 旧报价晚到回执保留原版本，不宣称新报价已成交。
- [ ] 原幂等/业务ID恢复、最终拒绝与补偿有明确证据/owner。
- [ ] 核API/SDK/模型/区域与Realtime/Live差异，真实账单/用户体验另测。

### 官方来源

- [S1 · OpenAI Realtime with tools：执行owner、导入、approval与response.done晚到](https://developers.openai.com/api/docs/guides/realtime-mcp)
- [S2 · Microsoft Voice Live MCP：执行、默认approval、API要求与语音示例](https://learn.microsoft.com/azure/ai-services/speech-service/how-to-voice-live-mcp-server)
- [S3 · OpenAI多API Server-side controls：按所选API核事件/连接，不混endpoint](https://developers.openai.com/api/docs/guides/voice-server-controls)

> ⚠️ **2027-01-01核验。** Azure功能/定价与支持范围会变；商业承诺前复核官方文档和[Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)。原创 AI 辅助研究，未执行语音会话或商家动作。
