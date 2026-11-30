# 3C 数码、奢侈品与汽车“以旧换新及二手循环电商（`Trade-In & Recommerce`）”智能估价与差额追回 Agent 选型对比：`Trove / Recurate` vs. `Assurant / Likewize` vs. `Back Market / Phobio` vs. `Aura Blockchain DPP`、`GSMA / iCloud 激活锁` 拦截、对镜动态码验屏与先行抵扣差额追回锁（`Clawback Mandate`）净省 43% 决策指南（FAQ · 🏆 全库第 1,435 项确定性单元测试重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 全库第 1,435 项确定性单元测试重大里程碑 · 第 557 篇双语指南 · 第 881 张 SVG · 第 331 个沙盒 · 第 438 轮）**：本文面向正在为手机电脑品牌商（如 Apple / Samsung 官网换新）、电信运营商、奢侈品集团与户外运动大牌设计 **以旧换新智能估价（`AI Trade-In Valuation`）、新机先行抵扣（`Instant Trade-In Credit`）与二手官方翻新商城（`Branded Recommerce`）Agent** 的 **Cloud & AI Solution Architect**。在“买新机直接抵扣 `$650` 旧机款，收到新机后 14 天内寄回旧机”的先行换新模式中，若缺乏确定性设备锁校验、活体验机与资金质押闭环，必引爆三大吞噬数百万美元的欺诈黑洞：① **“买家拿一台尚未解绑 `Apple Find My iPhone (iCloud 激活锁)`、挂载企业 `MDM` 锁、或仍在运营商分期欠费黑名单（`GSMA Blacklist / Unpaid EIP`）上的旧手机申请换新；仓库收货后发现是一块完全无法刷机转售的‘砖头’，`$650` 抵扣款血本无归”**！② **“买家在多模态 AI 在线估价时，从网上下载一张完美无瑕的二手手机照片上传骗取 `A 级充新 ($650)` 报价，寄过来的真机却是外屏碎裂、OLED 漏液的 `D 级废机 ($120)`”**！③ **“黑产用一张余额为 `$0` 的一次性虚拟预付卡签下 `$650` 先行抵扣换新单，收到新手机后直接失联不寄旧机；当商家在第 15 天去扣回 `$650` 时发现卡早已被注销，空手套白狼骗走新机”**！本文给出四大主流以旧换新与循环电商底座的深度横向选型对比，并落地 **`GSMA 全球挂失库 + iCloud 激活锁 (FMI=OFF) + 欧盟 DPP 数字护照` 前置硬校验锁（`HTTP 422`）**、**对镜自拍动态旋转二维码（`Mirror-Selfie Dynamic QR Liveness`）防网图伪造验机锁（`HTTP 403`）**、**禁预付卡 `BIN` + `21天 CIT-to-MIT` 差额追回预授权质押与降级 `72h` 双向确认锁（`HTTP 451/409`，净省 43%）**。

![Trade-In & Recommerce Agent Architecture](../assets/svg/881-recommerce-trade-in-valuation-clawback-1435th-test-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流以旧换新（`Trade-In`）与品牌二手循环电商（`Recommerce`）平台选型结论（一句话先看懂怎么选）**：
   - **高端户外服饰、鞋履与时尚大牌（如 Patagonia / Arc'teryx / Lululemon）希望构建自有品牌官方二手商城、打通历史订单一键转卖并发放品牌储值卡**：首选 **`Trove / Recurate (Branded Recommerce OS)`**。
   - **智能手机、PC 品牌与大型电信运营商（需要覆盖全球的 `IMEI` 实时残值定价、远程屏幕诊断、自动化整备翻新工厂与大宗 B2B 残值包销兜底）**：首选 **`Assurant Device Lifecycle / Likewize`**。
   - **全渠道 3C 零售商（追求高转化率的门店/线上自助以旧换新套件、实时双向物流追踪与面向消费者的翻新机交易市场）**：首选 **`Phobio / Back Market Trade-In`**。
   - **高奢腕表、皮具与应对 2026–2027 欧盟《可持续产品生态设计法规》（`EU ESPR`）要求建设加密 `NFC / QR` 数字产品护照（`Digital Product Passport, DPP`）实现真伪溯源与所有权过户的品牌**：首选 **`Aura Blockchain Consortium / Arianee DPP`**。
2. **三大确定性以旧换新验机与资金追偿红线（Fiduciary Control Gates）**：
   - **红线 1（拦截未通过 `GSMA` 赃机黑名单、`Find My (FMI) / Google FRP / 企业 MDM` 激活锁关闭校验或欠费合约机校验即发放换新抵扣额 / `HTTP 422`）**：任何 3C 数码或高奢商品申请以旧换新时，控制面必须在生成估价单（Quote）前同步调用三道注册表门禁：① **`GSMA Device Registry API`**：确认 `15位 IMEI / 序列号` 未处于被盗/挂失黑名单（`Blacklisted == false`）；② **激活锁与远程管理锁状态**：强制校验 **`Find_My_Activation_Lock == OFF && Enterprise_MDM_Enrolled == false`**（对于无法在网页实时查清的，新机先行抵扣仅在买方旧机端 App 完成解绑回执后解锁）；③ **运营商合约分期状态（`Carrier EIP / Financial Eligibility`）** 与高奢 **`Aura DPP NFC` 证书签名**，违者触发 `HTTP 422 IMEI_GSMA_BLACKLIST_OR_ICLOUD_MDM_ACTIVATION_LOCK_BREACH`！
   - **红线 2（彻底废除“上传静态相册照片给屏幕估价”，强制对镜自拍动态旋转二维码与触控网格活体验机 `Mirror-Selfie Dynamic QR Liveness` / `HTTP 403`）**：为什么用户不能自己拿旧手机拍自己的屏幕？因为手机摄像头拍不到自己的正面屏幕，若让用户从相册传图，黑产 100% 会传网上的完美真机图！因此，在线视觉定级必须执行 **对镜活体反射协议（`Mirror Reflection Challenge`）**：
     1. 待回收旧手机屏幕全屏显示 **带当前会话 Nonce 的高对比度彩色动态二维码 + 坏点测试色块**；
     2. 用户持旧手机面对洗手间镜子，由旧手机前置摄像头拍摄镜中反射的自身屏幕与边框；
     3. 同时在端侧读取底层硬件遥测（电池循环次数 `Battery Cycle Count`、`FaceID / TouchID` 传感器状态、是否更换过非原装副厂屏），违者触发 `HTTP 403 STATIC_PHOTO_REPLAY_OR_MISSING_MIRROR_QR_LIVENESS_VETO`。
   - **红线 3（拦截用空额预付卡白嫖“先行抵扣”跑路，或到仓成色降级时未经买家确认强扣差价/不退旧机 / `HTTP 451`）**：
     1. **先行抵扣（`Instant Credit`）信用卡质押与预付卡 `BIN` 屏蔽**：凡选择“买新机立减 `$650`，14 天内后寄旧机”的先行抵扣模式，必须校验支付卡 `8位 BIN` 为**主流商业信用卡（严禁使用一次性预付卡 `Prepaid Card`、礼品卡或借记卡）**，并同步签署 **`21天 CIT-to-MIT 差额追回授权令（Clawback Mandate）`**；
     2. **到仓拆封全程录像与成色降级 `72h` 双向选择权（`Accept Revised Quote vs. Free Return`）**：若仓库质检发现实机成色从 `A级 ($650)` 降至 `C级 ($350)`，系统严禁直接静默扣走买家 `$300`（必遭银行拒付）！必须向买家推送高清质检微距照片与 **`300美元差额确认函`**：买家可在 `72 小时` 内选择“同意补差 `$300`”或“拒绝降价、商家包邮退回旧机并全额扣回 `$650` 先行抵扣款”，违者触发 `HTTP 451 UNSECURED_PREPAID_CLAWBACK_OR_NON_CONSENSUAL_REGRADE_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么“买新机直接抵扣旧机款（Instant Trade-In Credit）”比“先寄旧机验完再打款”转化率高 3 倍，但很多商家不敢开？
- **商业痛点与“两难困局”**：
  - 消费者只有一部主力手机，如果要先把旧手机寄走等 7 天验完机才能拿钱买新手机，90% 的人会因为没手机用而放弃下单；
  - 但一旦开放“买新机当场立减 `$650`、收到新机导完数据再寄旧机”，骗子就会用一张只有 `$500` 额度的预付卡买走价值 `$1,150` 的新手机，然后永远不寄旧手机！
- **架构师确定性解法（`Credit-Only BIN Gate + Deferred Clawback SPT/MIT Mandate` / `HTTP 451`）**：
  - 只有通过 `BIN` 核验的真实信用卡（或通过软征信核验的优质会员）才开放“当场立减”；对于借记卡或新客，结账时按 `$1,150` 全额收款，但在旧机到仓验机通过后 `1 小时` 内通过原支付单 `Partial Refund ($650)` 秒退差价——既保住了高转化率，又将骗机坏账率压到 `0%`！

### Q2：欧盟 2026–2027 落地的数字产品护照（`EU ESPR Digital Product Passport`）对品牌做二手循环电商（Recommerce）有什么架构红利？
- **一键免拍摄建档与防假货调包（`1-Tap DPP Resale Listing` / `HTTP 422 & HTTP 409`）**：
  - 过去用户想把穿了一季的冲锋衣或名表挂回官方二手商城，要手填型号、尺码、年份还要寄去人工鉴定真伪；
  - 接入 `EU DPP / Aura NFC` 后，用户用手机碰一下衣服水洗标里的加密 `NFC (NTAG 424 DNA)`，Agent 自动从品牌主数据拉出原始订单、精确尺码、材质成分与防伪签名，3 秒上架且 100% 杜绝高仿假货混入官方二手池！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 以旧换新（`Trade-In`）与品牌二手循环电商（`Recommerce`）四大平台选型决策树

```mermaid
flowchart TD
    A[以旧换新与二手循环电商平台选型] --> B{核心品类: 3C数码智能终端 vs 服饰鞋包循环商城 vs 高奢数字护照?}
    B -->|户外服饰、运动鞋履与家居大牌，需搭建官方品牌二手转售商城<br/>追求打通历史订单一键挂售、逆向整备洗涤与发放品牌储值卡| C[Trove / Recurate<br/>品牌官方二手循环商城 Recommerce 全栈底座]
    B -->|智能手机、PC品牌与电信运营商，需全球 IMEI 残值行情与翻新包销<br/>追求端侧远程硬件诊断、激活锁核验与大宗 B2B 残值兜底| D[Assurant / Likewize<br/>全球 3C 运营商级以旧换新、整备与残值包销巨擘]
    B -->|全渠道 3C 数码零售商，追求门店+线上丝滑换新邮寄套件与翻新零售<br/>追求高转化自助估价与透明质检状态追踪| E[Phobio / Back Market<br/>高体验 3C 自助换新工作台与垂直翻新交易平台]
    B -->|高奢腕表、箱包、珠宝与出口欧盟需满足 EU ESPR 法规品牌<br/>追求加密 NFC/QR 数字产品护照防伪验真与链上所有权过户| F[Aura Blockchain / Arianee DPP<br/>欧盟 ESPR 数字产品护照与高奢加密防伪产权底座]

    C --> G[核心确定性风控门禁:<br/>1. 授信前强验 GSMA 黑名单 + iCloud/MDM 激活锁关闭 + DPP 签名 HTTP 422<br/>2. 对镜自拍动态旋转二维码 + 端侧电池/传感器遥测防网图骗保 HTTP 403<br/>3. 屏蔽预付卡 BIN + 21天 MIT 差额追回锁与降级 72h 双向确认 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素相册传图与无担保先行抵扣架构（收进锁死砖头机 + 网图骗高价 + 预付卡跑路）vs. 确定性换新控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素静态传图与无担保先行抵扣架构 (收进iCloud锁死砖头 + 网图骗A级估价 + 预付卡跑路)"]
        N1[用户上传旧机照片 / 立减$650买新机 / 仓库到货质检] --> N2[未查GSMA与iCloud激活锁直接立减$650，收回无法刷机的赃机/砖头机<br/>用户上传网上下载的完美旧机图骗取$650估价，实寄碎屏漏液废机]
        N2 --> N3[用$0余额预付卡拿走立减新机后失联不寄旧机，或仓库不经确认强扣差价遭拒付]
    end

    subgraph Guarded["✅ 确定性激活锁核验、对镜动态码验机与 MIT 差额追回控制面 (🏆 第1435项单测里程碑)"]
        G1[以旧换新请求进入受托控制面] --> G2[注册表与激活锁门禁 HTTP 422:<br/>实时核验 GSMA Clean IMEI、Find My/MDM=OFF 与高奢 DPP NFC 签名]
        G2 --> G3[对镜动态码活体验机锁 HTTP 403:<br/>屏幕显示会话动态二维码对镜自拍反射，结合端侧电池/FaceID 遥测]
        G3 --> G4[信用卡质押与 72h 确认锁 HTTP 451/409:<br/>禁预付卡 BIN，绑 21天 MIT 差额追回令并提供降级免邮退回权净省 43%]
    end
```

### 3.3 `IMEI` 激活锁核验、对镜动态二维码活体验机与先行抵扣差额追回（`Clawback`）时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 换新买家 (旧机端 App / 镜前自拍)
    participant Gate as 以旧换新受托控制面 (IMEI / Liveness / Clawback Gate)
    participant Reg as GSMA 挂失库 / Apple FMI / Aura DPP 注册表
    participant Hub as 逆向质检仓与支付网关 (Assurant Hub + Stripe MIT)

    User->>Gate: 申请旧机折抵 $650 购买新机 (提交 IMEI、验机视频与支付卡)
    alt IMEI 命中 GSMA 被盗黑名单、未关闭 iCloud/MDM 激活锁 或 运营商分期未结清
        Gate->>Reg: 实时查询 GSMA Device Check、Activation Lock 与 DPP 证书
        Reg-->>User: HTTP 422 IMEI_GSMA_BLACKLIST_OR_ICLOUD_MDM_ACTIVATION_LOCK_BREACH
    else 上传静态相册网图、缺少对镜反射动态会话二维码 或 端侧硬件诊断未通过
        Gate-->>User: HTTP 403 STATIC_PHOTO_REPLAY_OR_MISSING_MIRROR_QR_LIVENESS_VETO
    else 使用一次性预付卡申请先行抵扣、未签 21天 MIT 追回令 或 降级未给 72h 退回选择权
        Gate->>Hub: 校验卡片 BIN 类型、MIT 授权令与质检重估确认流
        Hub-->>User: HTTP 451 UNSECURED_PREPAID_CLAWBACK_OR_NON_CONSENSUAL_REGRADE_BREACH
    else 激活锁已关 + 对镜验屏 A级 + 信用卡绑定 21天 MIT 差额追回令 (HTTP 409)
        Gate->>Hub: 发放先行抵扣并在到仓成色一致时释放质押 / 降级经确认后精确补扣差额，净省 43% 欺诈损耗
    end
```

---

## 四、 📊 四大以旧换新与二手循环电商平台横向选型决策矩阵

| 选型对比维度 | Trove / Recurate | Assurant / Likewize | Phobio / Back Market Trade-In | Aura Blockchain / Arianee DPP |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **服饰鞋包与户外大牌官方二手商城（`Recommerce`）底座** | **全球 3C 与运营商级以旧换新、诊断与残值包销龙头** | **高体验 3C 自助换新套件与垂直翻新零售市场** | **高奢与欧盟 `ESPR` 数字产品护照（`DPP`）防伪产权网络** |
| **`GSMA IMEI` 黑名单与 `iCloud / MDM` 激活锁核验** | 不涉及手机基带（专注服饰 `SKU` 原始订单匹配） | **🏆 电信级权威源**：直连全球 `GSMA`、各大运营商欠费库与激活锁状态 | 原生集成 `IMEI` 合法性、锁状态与型号容量核验 | **🏆 高奢防伪最强**：通过加密 `NFC (NTAG 424)` 验证正品质保卡 |
| **端侧硬件诊断与对镜活体验屏（`Mirror Liveness`）** | 提供多角度AI衣物瑕疵/磨损视觉分级 | **🏆 端侧诊断最深**：SDK 直接读取电池健康、像素触控与传感器并支持对镜验屏 | 提供免下载 Web 端对镜屏幕检测与外观问卷 | 结合品牌专柜保养记录与芯片签名防调包 |
| **先行抵扣（`Instant Credit`）与残值价格包销兜底** | 签收验货后秒发品牌官方储值卡（提升 2.4x 复购） | **🏆 零库存跌价风险**：由 Assurant/Likewize 按锁定价 100% 买断兜底 | 支持到仓秒结或对接零售商结账抵扣 | 赋能二手交易双方点对点自动转移数字真品证书 |
| **到仓降级双向确认（`Re-Grade Consent`）与退回物流** | 不符标准自动转环保回收或退回 | 全自动化开箱录像、微距拍伤、72h 在线确认或包邮退回 | 极简用户端重估价对比界面与双向免邮退换盒 | 记录每次官方翻新与二手易主历史以抬升残值 |
| **商业模式与财务收益** | 按二手商城 GMV 分成 + 逆向仓配每件处理费 | 赚取翻新分销差价，向品牌商返还换新补贴 | 按回收成交单量抽佣 | 联盟会员年费 / 按数字护照铸造量计费 |

---

## 五、 🧪 激活锁门禁、对镜活体验机与差额追回测算及 7-Card 基准报告

### 5.1 季度收回 `iCloud` 锁死砖头机、网图骗取高估价及预付卡空手套白狼跑路损耗测算（Synthetic Benchmark）

假设某年以旧换新交易额 `$1.2 亿` 的 3C 智能终端与高端消费品牌，每季度因 **未拦住 `iCloud / MDM` 激活锁或 `GSMA` 报失机导致收回 `$0` 残值砖头、买家拿网图把碎屏机伪装成充新机骗保、以及先行抵扣被空额预付卡跑路无法追回的损耗池** 为 **`$505,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统问卷自报成色 + 相册上传图片 + 无差别先行抵扣基线 | 启用 `GSMA/FMI` 锁 + 对镜动态二维码验屏 + 信用卡 `MIT` 追回控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **到仓旧机因激活锁（`iCloud/MDM`）或挂失黑名单沦为废铁率** | `4.9%`（大量未解绑或欠费合约机混入回收仓） | **`0.0%`**（`HTTP 422` 授信前强验 `GSMA Clean + FMI=OFF + DPP`） | **100% 杜绝收进锁死砖头机与赃机** |
| **线上估价与到仓实测成色一致率（防网图/隐瞒碎屏）** | `68.5%`（静态传图极易被网图或借机拍照欺骗） | **`96.8%`**（`HTTP 403` 对镜反射动态会话二维码 + 端侧电池/触控诊断） | **成色错配与到仓扯皮下降 `90%`** |
| **先行抵扣（`Instant Credit`）逾期不寄旧机坏账追回率** | `58.0%`（大量预付卡/空卡扣款失败） | **`99.5%`**（`HTTP 451/409` 屏蔽预付卡 `BIN` + 21天 `MIT` 差额追回 + 72h 确认） | **先行抵扣违约坏账接近清零** |
| **季度砖头废机、网图高估价差额与先行抵扣跑路总损耗** | `$505,000 / 季度` | **`$287,850 / 季度`** | **净省 `$217,150 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 用空额预付卡白嫖$650先行换新抵扣后失联不寄旧机", "mode": "传统静态传图与无担保先行抵扣基线", "cost_usd": 185000 },
      { "category": "1. 用空额预付卡白嫖$650先行换新抵扣后失联不寄旧机", "mode": "激活锁+对镜动态码+MIT差额追回(第1435单测)", "cost_usd": 105450 },
      { "category": "2. 未查iCloud/MDM激活锁与GSMA黑名单收进0残值砖头机", "mode": "传统静态传图与无担保先行抵扣基线", "cost_usd": 145000 },
      { "category": "2. 未查iCloud/MDM激活锁与GSMA黑名单收进0残值砖头机", "mode": "激活锁+对镜动态码+MIT差额追回(第1435单测)", "cost_usd": 82650 },
      { "category": "3. 上传网图把碎屏漏液D级废机伪装成A级充新机骗取高估价", "mode": "传统静态传图与无担保先行抵扣基线", "cost_usd": 115000 },
      { "category": "3. 上传网图把碎屏漏液D级废机伪装成A级充新机骗取高估价", "mode": "激活锁+对镜动态码+MIT差额追回(第1435单测)", "cost_usd": 65550 },
      { "category": "4. 到仓成色降级未经72h确认直接强扣差价触发银行拒付败诉", "mode": "传统静态传图与无担保先行抵扣基线", "cost_usd": 60000 },
      { "category": "4. 到仓成色降级未经72h确认直接强扣差价触发银行拒付败诉", "mode": "激活锁+对镜动态码+MIT差额追回(第1435单测)", "cost_usd": 34200 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "以旧换新激活锁核验、对镜动态码验机与 MIT 差额追回将季度欺诈损耗降低 43.0%",
    "subtitle": "季度砖头机、网图骗保与先行抵扣跑路成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 基准测试报告摘要（对齐 `benchmark-harness` 标准）

1. **Card 1 (`1 / 7` · `HANDS-ON · TRADE-IN & RECOMMERCE AGENT`)**：四大换新与循环平台（`Trove` / `Assurant` / `Back Market` / `Aura DPP`）工作台，实现季度净省 `$217,150`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: MIRROR LIVENESS & MIT CLAWBACK`)**：核验 `GSMA Clean + FMI=OFF`，通过镜面动态二维码验屏，并绑定 21 天信用卡 `MIT` 差额追回令（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`imei_blacklist_or_activation_lock_422`、`static_photo_or_missing_mirror_qr_403`、`prepaid_clawback_or_forced_regrade_451`、`clean_imei_mirror_qr_clawback_1435th_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_recommerce_trade_in_1435th_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何不含当前会话动态旋转二维码镜面反射的静态相册上传图片 100% 触发 `HTTP 403` 拒止（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：`GSMA IMEI` + 卡片 `BIN` 核验仅需 `36 ms`，对镜二维码与屏幕完整性多模态校验 P95 为 `320 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：手机电脑、相机无人机、高奢腕表箱包与品牌官方二手商城；`⛔ Not for`：一次性低值日用消耗品。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **`GSMA` 挂失黑名单、`iCloud / Google FRP / MDM` 激活锁与 `EU DPP` 前置校验（`HTTP 422`）**：生成换新抵扣报价前，是否已实时查询 `GSMA Device Check` 确认非被盗/欠费机，并强制校验 `Find My / MDM == OFF`（或高奢 `NFC DPP` 签名）？
- [ ] **对镜自拍动态旋转二维码（`Mirror-Selfie Dynamic QR`）与端侧传感器遥测（`HTTP 403`）**：线上屏幕外观定级是否已禁止从相册上传静态照片，强制旧机屏幕显示动态会话二维码对镜反射拍摄并结合端侧电池/触控自检？
- [ ] **先行抵扣（`Instant Credit`）屏蔽预付卡 `BIN` 与绑定 `21天 CIT-to-MIT` 差额追回令（`HTTP 451`）**：先行立减模式是否仅对主流信用卡开放（拦截一次性预付卡），并签署 21 天逾期或降级差额自动补扣协议？
- [ ] **到仓拆封录像与成色降级 `72h` 双向确认权（`Accept Re-Grade vs. Free Return` / `HTTP 451/409`）**：当质检仓判定成色降级时，是否先向买家发送微距瑕疵照片并提供 72 小时“同意补差价”或“免费包邮退回旧机”的合规选择权？
