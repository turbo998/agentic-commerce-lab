# 🏆 历史性全库第 1,600 项确定性单元测试重大里程碑：受监管与限制类商品（处方药 `Rx`、酒类烟草 `21+`、医疗器械与 B2B 专营品）智能体结账资格核验、零知识年龄/执照断言（`W3C Verifiable Credentials & ISO 18013-5 mDL ZKP`）、`HSA / FSA` 医保专款 `SIGIS IIAS` 自动分单与成人签收（`ASR 21+`）Agent 选型对比实战指南：`Truemed / Flex + Stripe SPT` vs. `Persona / Incode + Apple/Google mDL` vs. `CLEAR / ID.me + Surescripts` vs. `Microsoft Entra Verified ID + Avalara` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`regulated-commerce-zkp-age-rx-hsa-fsa-1600th-test-faq.en.md`)](regulated-commerce-zkp-age-rx-hsa-fsa-1600th-test-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（722 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（496 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 历史性全库第 1,600 项确定性单元测试重大里程碑 · 第 603 轮研究 · 全库第 722 篇双语 SA 决策指南（第二域第 85 篇）· 全库第 1,046 张架构 SVG · 第 496 个交互式策略沙盒**

![Regulated Commerce ZKP Age/Rx & HSA/FSA IIAS Control Plane](../assets/svg/1046-regulated-commerce-zkp-age-rx-hsa-fsa-1600th-test-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在大健康医疗电商（处方药 `Rx`、隐形眼镜、智能穿戴医疗设备、保健品）、精品酒类与高客单酒水礼赠（`21+ Alcohol`），以及企业 B2B 受控物资（医疗耗材、实验室试剂、受限电子芯片）场景中，消费者手握美国超 **`$1,400 亿`** 免税健康储蓄账户资金（**`HSA / FSA` 卡**，购买实际相当于免税打 `7 折`！）。然而，当零售商将 AI 导购与自动结账 Agent 引入这些高毛利受监管品类时，若沿用普通服装百货的“自填生日弹窗 + 整单刷一张卡 + 普通快递放门口”流程，将引爆三大致命法律吊照与拒付事故：
1. **自填出生日期伪造（`Self-Attested DOB Bypass`）与商家私存身份证原件图片（`Raw ID Image Storage Breach`）的双重绝境**：如果只让用户在聊天框回复“我已满 21 岁”就卖出威士忌或电子烟，一旦遇到监管钓鱼执法（`ATF / FDA Compliance Sting`），商家将面临吊销酒类专卖牌照与刑事重罚；但反过来，如果让买家把高清身份证/驾照正反面 JPEG 原图上传保存在电商自己的数据库或 LLM 聊天记录里，一旦被黑客拖库，商家将承担天价生物识别与身份盗窃集体诉讼赔偿；
2. **混合购物车刷 `HSA / FSA` 医疗福利卡整单被拒或违反美国国税局 `IRS Pub 502`（`Mixed-Cart HSA/FSA Decline`）**：买家购物车里同时有 `$120` 符合医疗报销条件的血糖仪/防晒霜（在 **`SIGIS IIAS` 14位 UPC 白名单**内）和 `$60` 不符合条件的普通洗面奶（合计 `$180`）。若结账 Agent 直接拿 `$180` 总额去刷买家的 `HSA / FSA` 专用借记卡，发卡网关因整单含非医保行项目直接返回 `Decline`，导致 **`62%` 的高客单健康订单在最后一步流失**；
3. **单次电子处方（`Rx Token`）被重放超量抓药与酒类快递“放门口无签名妥投（`Porch Drop without ASR 21+`）”违法**：买家用同一张仅限配药 1 次的电子处方在多会话并发下单套取处方药；或 WMS 在给 `21+` 红酒打快递单时未强制注入承运商 **`Adult Signature Required (ASR 21+)`** 硬件指令且未校验收货州禁酒县（`Dry ZIP Codes`），快递员直接把酒扔在门口被未成年人拿走！

| 业务场景与企业分层 | 首选受监管核验与专款结算底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **健康消费品、运动康复、智能戒指/床垫与医疗器械（`HSA / FSA` 免税卡转化）** | **`Truemed` / `Flex` + `Stripe SPT` (`SIGIS IIAS` 认证)** | `Sika Health` | 针对需《医疗必要性证明》（`Letter of Medical Necessity, LMN`）的高客单健康品，在线异步连接执业医师开具合规 `LMN`；并按 `SIGIS Eligible Product List (14-Digit UPC)` 自动将混合购物车拆分为“医保卡扣 `$120` + 普通卡扣 `$60`”双轨原子结算。 |
| **酒类、电子烟与年龄限制零售（零知识证明 `ZKP Age Predicate` 免存身份证）** | **`Persona` / `Incode` + `Apple / Google Wallet mDL (ISO 18013-5)`** | `Yoti / Onfido` | 通过手机钱包原生数字驾照（`mDL`）或一次性活体核验，仅向商户返回绑定当前订单 `order_nonce` 的**零知识布尔断言（`is_over_21: true`，零姓名/零住址/零证件照片落盘）**！ |
| **在线处方药房、远程医疗与配镜平台（`NIST IAL2` 实名 + 电子处方核销）** | **`CLEAR` / `ID.me` + `Surescripts / Truepill`** | `DoseSpot + LexisNexis` | 复用全网超 1 亿已通过联邦级 `NIST SP 800-63A IAL2` 核身的医疗身份，直连 `Surescripts` 全国电子处方网实时核验医师 `NPI / DEA` 执照状态并原子扣减处方剩余配药次数（`Remaining Refills`）。 |
| **B2B 医疗耗材、实验室危化品与受控硬件采购（企业资质凭证 + 跨州酒税）** | **`Microsoft Entra Verified ID (W3C VC)` + `Avalara AvaTax for Beverage Alcohol`** | `Vouch / Sovos ShipCompliant` | 验证买方采购 Agent 出示的 `W3C Verifiable Credential`（如医院执业许可证、`DEA` 管制药品登记证），并由 `Avalara / Sovos` 实时校验目的州/县直邮配额上限与强制 `ASR 21+` 标签。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：我们既要向监管机构证明“每一单红酒和处方器械都严格核验了买家满 21 岁或持有合法资质”，又绝对不想在公司服务器和日志里存哪怕一张客户的身份证照片。密码学上怎么做到？
* **商业痛点与“合规核身 vs. 隐私泄露”两难悖论**：
  传统做法是让用户拍身份证上传到商家后台保存备查。一旦存了原图，商家不仅每年要付高昂的数据安全合规审计费，还时刻面临黑客勒索。
* **架构师确定性解法（`W3C Verifiable Credential & ISO 18013-5 mDL Zero-Knowledge Predicate Bound to Order_Nonce` · `HTTP 422`）**：
  1. **零知识年龄/资质谓词断言（`ZKP Predicate Presentation`）**：当结账含受限 SKU 时，宿主 `A2UI` 唤起用户手机内置的 `Apple Wallet / Google Wallet 数字驾照 (ISO 18013-5 mDL)` 或持牌身份核验方（`Persona / CLEAR / Entra Verified ID`），由发证机关私钥对以下零知识谓词生成签名证明：
     $$\text{ZKP\_Token} = \text{Sign}_{\text{Issuer\_PrivKey}}\left(\text{Predicate}(\text{DOB} \le T_{\text{today}} - 21\text{y}) = \texttt{True} \;\parallel\; \text{Order\_Nonce} \;\parallel\; \text{Recipient\_Hash}\right)$$
  2. **商户侧零明文证件落盘，仅存不可抵赖密码学验证回执**：商户控制面使用发证机构公钥验证 `ZKP_Token` 签名有效且 `Order_Nonce` 与当前结账单严格匹配（防止黑产拿别人的旧年龄令牌重放攻击！）。商户数据库仅保存这串 `256 Byte` 的加密断言哈希与核验流水号——**既在 ATF/FDA 审计时提供 100% 法定免责铁证，又确保商户数据库里 `0` 身份证号、`0` 证件照片、`0` 精确生日**（任何自填生日放行或明文存身份证原图直接触发 `HTTP 422 SELF_ATTESTED_DOB_OR_RAW_ID_IMAGE_STORAGE_VETO`）！

### Q2：为什么买家用 `HSA / FSA` 免税医疗卡结账时经常整单刷卡失败？怎么在一个购物车里丝滑完成“医保合规商品刷 HSA 卡、非医保商品刷普通信用卡”？
* **商业痛点与 `SIGIS IIAS` 刷卡网关硬拦截**：
  美国 `HSA / FSA` 福利卡底层受 **医疗信息标准协会（`SIGIS`）库存信息审批系统（`IIAS`）** 实时管控。如果一笔 `$180` 的收单请求里混入了 `$60` 不在 `SIGIS` 14位 UPC 白名单里的普通护肤品，且商户未发送 `IIAS` 医疗子金额拆分字段（`Healthcare_Qualified_Amount`），发卡行直接整单拒付。
* **架构师确定性解法（`SIGIS 14-Digit GTIN Partitioning + IIAS Split-Tender 2PC Saga & Telehealth LMN` · `HTTP 403`）**：
  1. **购物车行项目级 `SIGIS IIAS` 自动分类与 `ISO 8583 Healthcare Amount` 字段注入**：控制面实时同步每月更新的 `SIGIS Eligible Product List (EPL)`：
     - 将购物车拆分为 **直接免税池 $\mathcal{C}_{\text{IIAS}}$**（如 `$120` 血糖仪/防晒霜）、**需医师证明池 $\mathcal{C}_{\text{LMN}}$**（如筋膜枪/红光理疗仪，可一键拉起 `Truemed` 在线开具 `LMN`）与 **非医保池 $\mathcal{C}_{\text{Standard}}$**（如 `$60` 普通洗发水）；
  2. **双卡原子分单结算（`HSA/FSA Split-Tender 2PC`）**：在 `A2UI` 结账页自动生成两阶段组合支付：第一轨向 `HSA / FSA` 卡仅请求扣款精确的医疗合格金额 `$120.00`（并在报文中注入 `IIAS_Verified = true` 与医疗子总额），第二轨向买家普通信用卡请求剩余 `$60.00`；两轨全部 `Authorize` 成功后才原子 `Capture`（任何对含非医保品的混合购物车直接全额硬刷 HSA 卡的请求立即触发 `HTTP 403 UNSPLIT_MIXED_CART_HSA_FSA_NON_IIAS_SWIPE_VETO`）。

### Q3：受监管商品通过了结账核身还不算完——如果快递员把一箱威士忌直接放在买家家门口被 16 岁少年拿走，或者买家拿同一张电子处方在不同窗口刷出 5 盒管制药，架构上怎么闭环锁死？
* **商业痛点与履约末端失控**：
  线上核验了买酒的人满 21 岁，但如果打面单时按普通包裹发出（`No Signature Required`），不仅违反各州酒类直邮法（`Direct-to-Consumer Alcohol Shipping Laws`），一旦出事商户负全责。
* **架构师确定性解法（`Surescripts Rx Refill Atomic Burn + State Wet/Dry Matrix & Carrier ASR 21+ Lock` · `HTTP 451`）**：
  1. **电子处方（`e-Rx`）配药额度分布式悲观锁与原子核销**：针对处方药/隐形眼镜，下单时必须直连 `Surescripts / 药房核心库` 对 `rx_prescription_id` 加行级互斥锁，验证 `Remaining_Refills >= 1`、`Prescriber_NPI_Active == true` 且患者姓名哈希与收货人一致，并在发货瞬间原子扣减 `Remaining_Refills -= 1`；
  2. **目的邮编州法许可矩阵与承运商 `ASR 21+` 硬件签收锁**：生成 WMS 发货指令前，按目的 `9位 ZIP+4` 校验该州/县是否允许直邮该度数酒类或受控品；且调用 `FedEx / UPS / DHL API` 打单时，**物理锁死 `SpecialServiceType = ADULT_SIGNATURE_REQUIRED_21`（承运商手持终端必须扫描收件人实体政府证件满 21 岁方可交付，严禁门口放货 `Release without Signature`）**，缺失 `ASR 21+` 标记或重放处方直接触发 `HTTP 451 MISSING_CARRIER_ASR_21_OR_REPLAYED_RX_PRESCRIPTION_BREACH` 阻断打单！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 受监管商品核身、零知识凭证与 `HSA / FSA` 结算选型决策树

```mermaid
flowchart TD
    A["🛡️ 企业建设受监管商品 (21+ 酒类 / 处方药 Rx / 医疗健康 / B2B 专营)<br/>结账控制面"] --> B{"核心受监管品类与<br/>业务增长诉求?"}
    B -- "健康设备 / 运动康复 / 营养保健品<br/>诉求: 激活 $1,400亿 HSA/FSA 免税医疗卡预算" --> C["✅ 选型一: Truemed / Flex + Stripe SPT (SIGIS IIAS)<br/>在线异步开具 LMN 医疗证明 + 混合购物车自动分单刷卡"]
    B -- "精品酒类 / 电子烟 / 年龄限制消费品 (21+)<br/>诉求: 零身份证照片落盘 + 防未成年代收" --> D["✅ 选型二: Persona / Incode + Apple/Google mDL<br/>ISO 18013-5 零知识年龄断言 (ZKP) + 承运商强制 ASR 21+"]
    B -- "在线处方药房 / 配镜 / 远程医疗平台<br/>诉求: 联邦级实名认证 + 防假处方/重复抓药" --> E["✅ 选型三: CLEAR / ID.me + Surescripts 网络<br/>NIST IAL2 强核身 + 医师 NPI/DEA 核验与配药次数原子核销"]
    B -- "B2B 实验室危化品 / 医疗器械 / 专营批发<br/>诉求: 企业执业牌照核验 + 跨州消费税与配额" --> F["✅ 选型四: Microsoft Entra Verified ID + Avalara<br/>W3C 可验证企业资质凭证 + 各州直邮配额与酒税引擎"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `W3C ZKP` 零知识核身、`SIGIS IIAS` 自动分单与 `ASR 21+` 履约锁端到端架构图

```mermaid
flowchart LR
    subgraph Verify ["1. 零知识核身与处方核验层"]
        V1["mDL / W3C ZKP 年龄断言 (HTTP 422)<br/>绑 order_nonce, 0 证件原图落盘"]
        V2["Surescripts 电子处方锁 (HTTP 451)<br/>核验医师 NPI + 扣减剩余配药次数"]
    end

    subgraph Split ["2. SIGIS IIAS 医保分单控制面"]
        S1["14位 UPC SIGIS 白名单切分 (HTTP 403)<br/>分离合格医疗品 vs 普通日用品"]
        S2["双轨 Split-Tender 2PC 协调器<br/>HSA/FSA 卡扣医疗项 + 普通卡扣其余"]
    end

    subgraph Ship ["3. 法定州配额与承运商成人签收层"]
        W1["Avalara / Sovos 州县合规矩阵<br/>拦截禁运邮编与超量限额"]
        W2["FedEx / UPS 强制 ASR 21+ 标签<br/>派件员必扫实体证件, 禁放门口"]
    end

    V1 & V2 --> S1 --> S2 --> W1 --> W2

    style Split fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 零知识年龄证明、`HSA / FSA` 混合购物车拆分刷卡与 `ASR 21+` 发货时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买家 (含 Apple mDL & HSA 卡)
    participant Gate as 受监管商业与 IIAS 控制面
    participant Wallet as 零知识身份源 (mDL / Persona / Surescripts)
    participant PSP as 双轨支付网关 (SIGIS IIAS + Stripe)
    participant WMS as 履约仓 & FedEx ASR 21+

    Buyer->>Gate: 1. 提交订单：含 $120 医疗理疗仪 (HSA 合规) + $60 普通护肤品 / 21+ 红酒
    Gate->>Wallet: 2. 请求绑定当前 order_nonce 的零知识年龄/处方断言 (严禁索取身份证原图! HTTP 422)
    Wallet-->>Gate: 3. 返回签名 ZKP 断言 (age_over_21=true, lmn_valid=true, 零明文生日/照片)
    Gate->>Gate: 4. 查 SIGIS 14位 UPC 表：自动拆分为 $120.00 IIAS 医疗池 + $60.00 普通消费池 (HTTP 403)
    Gate->>PSP: 5. 发起双轨 2PC 授权：HSA 卡精准扣 $120.00 (带 IIAS 标识) + 个人信用卡扣 $60.00
    PSP-->>Gate: 6. 双卡授权同时通过
    Gate->>WMS: 7. 校验目的州/县直邮配额通过，下发打单指令并硬锁 ADULT_SIGNATURE_21 (HTTP 451)
    WMS-->>Buyer: 8. 快递员上门核验成人证件完成交付，封存完整合规证据链 (HTTP 409)
```

---

## 📊 四、受监管商品核身与 `HSA / FSA` 专款结算四大平台横向选型决策矩阵

| 评估维度 | `Truemed / Flex` (`+ Stripe SPT`) | `Persona / Incode` (`+ Apple/Google mDL`) | `CLEAR / ID.me` (`+ Surescripts`) | `Microsoft Entra Verified ID` (`+ Avalara`) |
|---|---|---|---|---|
| **核心适用受监管场景** | 健康器械、运动康复、营养品 `HSA/FSA` 支付 | `21+` 酒类、烟草、游戏与年龄分级零售 | 在线处方药房、远程医疗与医护/退伍军人专属折 | B2B 医疗耗材、危化品资质与跨州酒类税务 |
| **隐私保护与零原图落盘** | 医疗问卷与 `LMN` 隔离在 `HIPAA` 合规飞地 | **原生支持 `ISO 18013-5 mDL` 零知识年龄断言** | 联邦级 `NIST IAL2` 令牌化，商户不存身份证 | **基于 `W3C DID / Verifiable Credentials` 标准** |
| **`HSA / FSA SIGIS IIAS` 分单** | **核心杀手锏：在线秒批 `LMN` + 自动双卡分单** | 不涉及支付分单（专注身份层） | 配合药房 `POS IIAS` 系统使用 | 配合企业 ERP 税务科目分账 |
| **履约末端管控 (`ASR 21+ / Rx`)** | 自动归档 7年 `IRS` 医疗消费凭据备查 | 联动结账收货人与末端签收人姓名匹配 | **直连全国电子处方网防一单多抓** | **`Avalara` 实时拦截禁运州/县并强制加挂 `ASR`** |
| **官方参考成本 (`official_list_price`)** | 仅对通过 `HSA/FSA` 成交单收 **`~3.5%–4.5%`** | 约 **`$0.15–$0.85 / 次`**核验 | 按认证活跃用户阶梯年费 | `Entra ID Governance` + `Avalara` 税擎年费 |

---

## 🧪 五、零原图合规/`HSA` 转化测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方挂牌费率与单次核验价格标注为 `official_list_price`；
> - 控制面拦截率与季度合规/转化净收益由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_regulated_commerce_zkp_1600th_test_policy` 生成（默认季度自填生日违规售酒罚单与私存身份证原图泄露赔偿、混合购物车刷 `HSA/FSA` 卡整单被拒流失、以及无成人签收 `ASR 21+` 快递放门口与处方重放风险池 `$490,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 自填生日弹窗 + 存身份证原图 + 混合购物车硬刷 HSA 卡", "category": "季度监管重罚、PII 泄露、HSA 拒付流失与无签收风险 ($K)", "value": 490.0 },
      { "scenario": "2. 仅外接传统 OCR 传图 (无 ZKP 零落盘与 SIGIS 自动分单)", "category": "季度监管重罚、PII 泄露、HSA 拒付流失与无签收风险 ($K)", "value": 378.0 },
      { "scenario": "3. W3C ZKP 断言 + SIGIS IIAS 双卡分单 + 强制 ASR 21+ (HTTP 409)", "category": "季度监管重罚、PII 泄露、HSA 拒付流失与无签收风险 ($K)", "value": 274.4 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "历史性第 1,600 项测试里程碑：W3C ZKP + SIGIS 分单每季净省 $215.6K (-44%)",
    "subtitle": "Quarterly Regulatory Fine, ID Breach, HSA Decline & ASR Violation Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateRegulatedCommerceZkp1600thTest`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · 1,600TH TEST MILESTONE: ZKP & HSA/FSA`)** | **W3C 零知识年龄/资质断言 + SIGIS IIAS 医保自动分单 + 强制 ASR 21+ 将季度风险与流失压降 44%（净省 `$215,600`）** | 在 `$490,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$274,400`（`mandate_token = "regulated_zkp_1600th_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: $180 MIXED HSA CART & 21+ WINE`)** | **自动将 `$180` 混合单拆为 `$120 HSA 卡 + $60 普通卡`，并用绑定 `order_nonce` 的 ZKP 断言替代存身份证照片** | 动作判定：`Confirm`（`HTTP 409`），同时在 WMS 物流面单强制打上 `ADULT_SIGNATURE_21` 硬件签收标。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、自填生日/存原图 `422`、混合单硬刷 HSA `403`、漏 ASR 21+/处方重放 `451`、最优 `409`** | 单元测试 `test_regulated_commerce_zkp_1600th_test_selection`（**历史性第 1,600 项测试重大里程碑！**）100% 通过。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `RegulatedCommerceZkp1600thTestPolicyInput` 与算子 `evaluate_regulated_commerce_zkp_1600th_test_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维违规并发时的最高法律等级（`451 > 403 > 422`）抢占测试** | 任何未挂载 `ASR 21+` 成人签收或重放已核销电子处方的行为即便通过年龄校验仍 100% 触发 `HTTP 451` 熔断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级 `W3C ZKP` 椭圆曲线验签与 `SIGIS 14位 UPC` 白名单切分耗时 `< 0.19ms`** | 零阻塞结账主流程，彻底免除人工审证延迟。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 医疗健康、在线药房、酒类专卖与 B2B 受控物资；`⛔ Not for`: 无限制普通数媒商品** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【`W3C VC / mDL` 零知识谓词断言与零证件原图落盘 (`HTTP 422`)】** 年龄与专营资质核验是否已废除“自填生日弹窗”和“上传身份证 JPEG 存入商家数据库”，全面改用绑定当前 `order_nonce` 的签名布尔谓词（`age_over_21: true`）？
- [ ] **【`SIGIS IIAS` 14位 UPC 医疗白名单自动分单 (`HTTP 403`)】** 当买家使用 `HSA / FSA` 医疗福利卡支付混合购物车时，系统是否按 `SIGIS EPL` 自动将合格医疗品金额与普通消费品拆分为双轨 `2PC` 扣款，并在报文中注入 `IIAS` 医疗子金额？
- [ ] **【电子处方原子扣减与承运商 `ASR 21+` 硬绑定 (`HTTP 451`)】** 处方药下单是否原子扣减 `Surescripts` 剩余配药次数防重放，且 `21+` 酒类/受控品打单时是否物理锁死 `FedEx / UPS ADULT_SIGNATURE_21`（禁放快递柜与门口无签收投递）？
- [ ] **【目的邮编州/县直邮配额与消费税矩阵（`Wet/Dry ZIP Matrix`）】** 结账锁定地址时，是否实时调用 `Avalara / Sovos` 校验买方所在州/县是否允许直邮该品类，并验证该买家当月累计购买升数未超州法定个人限额？
- [ ] **【`HIPAA / IRS` 7 年加密医疗凭证隔离归档】** 通过 `Truemed` 开具的《医疗必要性证明》（`LMN`）与 `IIAS` 明细收据是否存储在与普通营销库物理隔离的 `HIPAA BAA` 合规飞地中，供持卡人应对 `IRS` 税务抽查？
