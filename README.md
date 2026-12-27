# Loon Crypto & Finance Routing Rules

专为 **Loon（3.x）** 设计的交易所、加密钱包、跨境支付及海外数字银行订阅规则集（Remote Rule `.list`），按 **英国自选 / 欧盟自选 / 小众 / 新加坡自选** 四大策略组分流。
各服务的核验范围见下文。其中 Altery 与 Lloyds Bank 依据公开页面、TLS/HTTPS 响应和 App 关联文件整理；Zopa Bank 已结合 Loon iOS 真机请求记录补充实测核验。

---

## 快速导入（Loon 订阅规则 URL）

> **更新延迟与镜像选型提醒**：
> - **首选 GitHub Raw**（`max-age=300`，仅 5 分钟缓存；自动追踪 `main` 最新更新，需在 Loon 中让 `raw.githubusercontent.com` 走代理更新）。
> - 若国内直连 GitHub 超时，请使用下方 **jsDelivr 不可变版本镜像（`@v2.3.0`，`immutable` 永久一致，无边缘脏缓存漂移）**；请避免直接使用 `fastly.jsdelivr.net/...@main/...`，因其边缘缓存长达 12 小时且客户端缓存头最高 7 天（`max-age=604800`）。

### 1. 英国自选策略组（145 条）
覆盖：**Altery**、**Kraken**、**Krak**、**Bitget Wallet (BitKeep)**、**PayPal（UK 与核心）**、**Lloyds Bank**、**Zopa Bank**

> 英国组新增的银行与 Altery 规则请使用下方 GitHub Raw 链接。固定版本 `@v2.3.0` 不含这些更新。

- **GitHub Raw（首选，自动追踪最新，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/UK_Crypto_Wallet.list
```

### 2. 欧盟自选策略组（46 条）
覆盖：**OKX**、**Bybit**

- **GitHub Raw（首选，自动追踪最新，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/EU_Exchanges.list
```
- **jsDelivr（国内不可变版本镜像，推荐防脏缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.3.0/rules/EU_Exchanges.list
```

### 3. 小众策略组（17 条）
覆盖：**Maya（菲律宾银行 / PayMaya）**、**Ethena Pay（含 App 生产网关 `ethenapay-api.co`）**

- **GitHub Raw（首选，自动追踪最新，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list
```
- **jsDelivr（国内不可变版本镜像，推荐防脏缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.3.0/rules/Niche_Finance.list
```

### 4. 新加坡自选策略组（15 条）
覆盖：**Starryblu（WoTransfer Pte. Ltd.，MAS MPI `PS20200501`）**

- **GitHub Raw（首选，自动追踪最新，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/SG_Finance.list
```
- **jsDelivr（国内不可变版本镜像，推荐防脏缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.3.0/rules/SG_Finance.list
```

### 5. 币安自选策略组（27 条）
覆盖：**Binance（币安主站、BNB Chain、官方镜像、静态 CDN、`saasexch.*` 与 AppsFlyer 精确归因域；已剔除停放与死域）**

- **GitHub Raw（首选，自动追踪最新，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Binance.list
```

---

## Loon 添加方法与防截胡必读

### 方式一：Loon App 界面添加（推荐）
1. 打开 Loon -> **配置** -> **订阅规则**（旧版称「远程规则」）-> 点击右上角 `+`。
2. 粘贴上方四个 URL，**策略** 分别选择你本地已存在的 `英国自选`、`欧盟自选`、`小众` 和 `新加坡自选` 策略组（导入后可对照上方条数 `145 / 46 / 17 / 15` 核验是否同步到最新版）。
3. **规则优先级排查（必看）**：
   - Loon 官方规则匹配优先级为：**本地 `[Rule]` > 插件 `[Plugin]` 内规则 > 订阅规则 `[Remote Rule]` > `FINAL`**（目标为域名时先走域名规则，未命中才解析 IP 规则）。
   - 请将这四条拖动到**订阅规则列表最顶部**（位于所有第三方大规则集，如 `Global`、`Proxy`、机场自带规则之上）。
   - 同时检查**本地 `[Rule]`** 以及**已启用的第三方插件**中是否包含 PayPal / OKX / Bybit / Kraken / Starryblu 规则，因为本地规则和插件规则都会无条件截胡订阅规则。

### 方式二：写入 `[Remote Rule]` 配置段
> 遵循 Loon 官方紧凑逗号写法；请确保 `policy=` 后的策略组名称与你本地配置**逐字完全一致**。若策略组名或 `tag` 包含空格或逗号，必须使用英文双引号包裹（例如 `policy="🇬🇧 英国自选"`）。

```ini
[Remote Rule]
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/UK_Crypto_Wallet.list,policy=英国自选,tag=英国自选-Kraken与Bitget与PayPal,enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/EU_Exchanges.list,policy=欧盟自选,tag=欧盟自选-OKX与Bybit,enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list,policy=小众,tag=小众-Maya与EthenaPay,enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/SG_Finance.list,policy=新加坡自选,tag=新加坡自选-Starryblu,enabled=true
```

---

## 单服务独立规则（便于日后拆组）

每条均为纯 URL 独立成行，手机端可直接整行复制粘贴进 Loon（如需国内不可变镜像，将前缀 `https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/` 替换为 `https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.3.0/`）：

**Bitget Wallet（英国自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/BitgetWallet.list
```
**Krak & Kraken（英国自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Krak_Kraken.list
```
**PayPal（英国自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/PayPal.list
```
**Lloyds Bank（英国自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/LloydsBank.list
```
**Zopa Bank（英国自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Zopa.list
```
**OKX（欧盟自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/OKX.list
```
**Bybit（欧盟自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Bybit.list
```
**Maya 菲律宾银行（小众）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Maya.list
```
**Ethena Pay（小众）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/EthenaPay.list
```
**Starryblu（新加坡自选）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Starryblu.list
```

---

## 2026 合规节点避坑指南（英国 / 欧盟 MiCA / 小众组）

### 1. 英国自选（Altery / Kraken / Krak / Bitget Wallet / PayPal / Lloyds Bank / Zopa Bank）
- **为何适合独立走英国**：Altery（`Altery Ltd`，英国 FCA EMI 牌照 `901037`）、Kraken 与 Krak（`Payward Ltd`）均在英国 FCA 监管下合法运营；Bitget Wallet 属自托管钱包不受英国 CEX 禁令限制（内嵌衍生品/法币受 FCA 金融推广规则约束）；英国区 PayPal（`PayPal UK Ltd`）搭配固定英国低风险/住宅 IP 体验最佳。
- **精准防反杀排除**：已显式排除**明确禁止英国零售用户的 `xstocks.fi` / `xstocks.com`**，并剥离了 17 个非英国欧洲大陆/瑞/挪 PayPal 国别域（`.eu/.lu/.de/.fr/...`），避免欧盟 PayPal 账户被误拐去英国出口触发 180 天风控冻结。若你的 PayPal 实为欧盟主体，请用上方 `PayPal.list` 拆回注册国固定 IP。

### 2. 欧盟自选（OKX / Bybit）
- **为何必须剥离英国走欧盟**：英国 FCA 已对 Bybit 零售清退并对 OKX 阉割合约/理财/P2P；剥离至「欧盟自选」后，OKX（马耳他 MFSA MiCA 持牌，`my.okx.com` / `eea.okx.com`）与 Bybit（奥地利 FMA MiCA 持牌，`bybit.eu`；原 `bybit.nl` 已于 2025-09-30 关停）可在德/荷/爱/奥等 EEA 节点稳定合规运行。
- **MiCA 限制提示**：自 **2026-07-01** MiCA 过渡期结束后，EEA 节点下 OKX 全面受限 USDT 现货交易对、Bybit 强分流至 `bybit.eu`；若持有非 EEA 全球站账户且需 USDT/合约功能，可将「欧盟自选」改指符合你 KYC 的非 EEA 合规区节点（如瑞士等允许区）。

### 3. 小众策略组（Maya × Ethena Pay）
- **Ethena Pay（2026-09 推出）**：覆盖约 48 个国家（含菲律宾、新加坡、日本、香港、阿联酋、澳大利亚等），**严格屏蔽 EU/EEA、英国、瑞士、加拿大、韩国、台湾**，Spend Card 亦禁美国人；移动端核心生产网关为 `wallet.ethenapay-api.co`（已通过 `ethenapay-api.co` 完整覆盖），底层 Visa 发卡与法币通道涉及 **Rain（`rain.xyz`，原 `raincards.xyz`）** 与 **MoonPay（`moonpay.com`）**。
- **Maya（菲律宾持牌数字银行）**：受菲律宾央行（BSP）严管，对**商业 VPN 与机房代理 IP（含普通菲律宾机房节点）极其敏感**，易触发人脸复核或 Restricted Mode；海外持漫游 SIM 时反而在直连/干净住宅网络下更稳定。
- **实操建议**：仅当你拥有**干净的菲律宾静态住宅 IP** 时，适合二者共用「小众」策略组；若无菲家宽，建议按上方单服务 URL 拆组——`Maya.list` 走直连或菲住宅 IP，`EthenaPay.list` 单独分配新加坡 / 日本 / 香港 / 阿联酋等白名单低风险节点。

### 4. 新加坡自选（Starryblu）
- **监管与风控特征**：Starryblu（WoTransfer Pte. Ltd.，MAS MPI 牌照 `PS20200501`，Mastercard 借记卡，支持 Apple Pay / Google Pay / Alipay+ / TenPay Go）客户资金托管于新加坡 OCBC 银行，对商业机房 IP 与跨国高频跳节点非常敏感。
- **实操建议**：固定使用低风险、稳定的新加坡单出口节点；首次开户、提交护照/人脸 KYC、申卡与绑定 Apple Pay / Google Pay 时建议临时切**全局同出口**（覆盖极验 `static.geetest.com` 与支付 token 验证），完成后切回分流模式。若同时使用 **Panda Remit（熊猫速汇）** 且汇款地区非新加坡，本规则已刻意避免写 `DOMAIN-SUFFIX,pandaremit.com` 以防误伤熊猫速汇多国路由。

---

## 英国银行与数字金融规则核验范围

- **Altery（12 条）**：基于公开网页、OV/TLS 证书、CSP 响应头、生产前端 JS（`app/business/sso/dashboard.altery.com` 与 `/n/` Angular）、CT 日志、Apple AASA / Android AssetLinks 与 Cloudflare DoH 实测整理（未接入真机登录或交易抓包）。`altery.com`（OV 证书 `O=ALTERY LTD`）覆盖主站、WebApp、API、SSO、企业端、静态资源、自建 Sentry、帮助中心、开发者文档、状态页及沙箱子域；`altery.io` 实测 `api.altery.io`（AWS API Gateway）活跃且 CT 子域结构与 `altery.com` 同源；`alteryconnect.com` 与 `altery.com` 共用同一 Cloudflare NS 与 Brevo 验证串，覆盖 Altery Connect 加密业务线及 `help.alteryconnect.com`；4 条深链（`altery.onelink.me`、`alterybusiness.onelink.me`、`altery.page.link`、`recary.page.link`）均经 AASA 与 AssetLinks 双向验签命中 `8FGPRTH647.com.recary.altery` / `com.recary.alterybusiness`；独占外部租户涵盖 Zendesk Pod 29（`alterysupport.zendesk.com`、`alteryconnect.zendesk.com`）、Statuspage（`altery.statuspage.io`、`jyz91t1thhwq.statuspage.io`）与 ReadMe（`altery.readme.io`）。已显式排除纯邮箱空域 `altery.co`、停放域 `recary.com`/`altery.co.uk`/`altery.uk`、已退役旧域 `recary.co.uk`、关闭租户 `altery.zendesk.com`、无关域 `alteryapi.com`/`altery.me`、重定向营销页 `yqjl6fbbm7wp.statuspage.io`，以及跨平台共享底座（`sumsub.com`、`plaid.com`、`stripe.com`、`checkout.com`、`cardpay.com`、`developer.tell.money`、`smooch.io`、`zdassets.com`、`appsflyer.com`、`clarity.ms`、`hubspot.com`）。
- **Lloyds Bank（6 条）**：[官网](https://www.lloydsbank.com/)和[移动银行页面](https://www.lloydsbank.com/help-guidance/everyday-banking/mobile-banking-app/app-download.html)列出个人及企业网银、证券交易、车险报价和集团网站。用三个后缀匹配银行和证券域名，单独匹配车险跳转前后的主机及集团首页。企业网银返回欢迎页，当前测试网络下个人网银返回 403，官网和集团首页虽返回 200，页面标题却显示错误。
- **Zopa Bank（8 条）**：结合公开入口校验与 **Loon iOS 真机请求实测**整理。`zopa.com` 实测覆盖 20 个生产子域（`current-accounts-mobile-bff` / `creditcardsapi` / `graphql-api` / `move-your-money-mobile-bff` / `savings-ea-bff` / `view-your-money-mobile-bff` / `ai-payment-link-service-bff` / `chat-coordinator-service-bff` / `membership-hub` / `loansapi` / `investments-frontend-api` / `zopa-isa-wrapper-frontend-api` / `payments-card-api-gateway` / `security-service` / `push-notification-service` / `agent-platform-evidence-collection` / `tps-ae` / `tps-at` / `otel` 及 OV 证书 `Zopa Bank Ltd` 的第一方 ThreatMetrix 域 `cdna.zopa.com`）；[官网](https://www.zopa.com/.well-known/apple-app-site-association)与 [OneLink](https://zopa.onelink.me/.well-known/apple-app-site-association) 的 Apple 关联文件均包含 `BX6FAJ6K32.com.zopa.zeos`；[客服页面](https://www.zopa.com/contact)指向 `accounts.dividebuy.co.uk` 及其 CloudFront 脚本 `d3962wi9nixga4.cloudfront.net`；真机补充收口 Bud Financial 商户图标 CDN（`assets.thisisbud.com`）及 Zopa 独占 AppsFlyer iOS 归因租户主机（`h6wmjp.launches.appsflyersdk.com`、`h6wmjp.inapps.appsflyersdk.com`、`h6wmjp.skadsdkless.appsflyersdk.com`）。已显式排除真机捕获的跨平台共享风控/分析/CMS 域（`h64.online-metrix.net`、`eu-aa.online-metrix.net`、`sr-client-cfg.amplitude.com`、`www.datocms-assets.com`、`app-analytics-services.com`、`device-provisioning.googleapis.com`、`googleads.g.doubleclick.net`）。
- 上述 Altery 与 Lloyds Bank 仅基于公开入口核验；Zopa Bank 已覆盖 iOS App 启动与常规账户浏览请求，未覆盖完整开户/大额转账风控链路。后缀规则可匹配其下的子域，未逐个测试所有子域。

## 各服务覆盖边界与共享风控说明

1. **Bitget Wallet**：采用业务子树隔离（`web3/portal-web3/wallet.bitget.com`、`wallet-activity.bitget.com`、`web3.bitget.{cloud,site,ng}`、`web3.bitgetpro.site`，**不接管 Bitget CEX 主站 `bitget.com` 及 CEX 静态域 `bgbstatic.com`/`bitgetimg.com`**），完整覆盖实弹解密 `CONFIG_V2` 拿到的默认第一主网关 `bitapi.vip`、日志/数据中心 `noxiaohao.com`、精准 7 条 `*.morph.network` 支付子域（绝不锁死开放 L2 公链后缀）、9 组现役引导/容灾马甲后缀（含 `drexaphongil.io`/`klorvenathix.pro`/`zephrondaquil.co`，发版必跑 `--live-audit`）、真机与 DigiCert IP-SAN 证书（`CN=8.223.3.232`）实锤的 4 个纯 IP 直连 HTTPS 网关（`8.212.117.80/32`、`8.223.3.232/32`、`8.223.13.45/32`、`8.223.13.254/32`）、AASA 验签深链（`bgw.world`/`bgw.plus`/`bkapp.vip`/`bkcode.vip`/`bitgetwallet.onelink.me`/`bitkeep.onelink.me`）、`bwb.{global,live,online,site}`、`keepshare.info`、`chainnear.com`、`bitkeep.*`、`jjdsn.*`、`bitgetwallet.zendesk.com` 及 `bitkeep-29c02.firebaseio.com`。
2. **Krak & Kraken**：覆盖 `krak.app`/`krak.io`/`krak.money`、`kraken.com`、`kraken.onl`、`payward.com`、`cfbenchmarks.com`，精准 4 条短链（`k.xyz`、`k/p/w.k.xyz`），Krak 独占 AASA 深链 `kraken.pxf.io` 与 Concierge 后端 `krak.gonexuslite.com`，以及经实测/AASA 验签的 Kraken 独占客服/深链/云端节点（`kraken.zendesk.com`、`kraken1573777824.zendesk.com`、`payward.zendesk.com`、`628302a47eb2e700f58cdf5e.config.smooch.io`、`kraken/krakenpro/kwallet.onelink.me`、`kraken/krakenpro*.app.link`、以及真机冷启动捕获的 AWS `eu-west-1` 静态资源桶 `d1485turnoiw4i.cloudfront.net`）；已排除禁英国的 `xstocks.*`、无解析内网域 `kraken.zone`、开放 L2 链 `inkonchain.com` 与无关图片工具 `kraken.statuspage.io`。
3. **PayPal**：聚焦英国主体与核心域（`paypal.com`、`paypalobjects.com`、`paypal.me`、官方 EV 证书短链 `py.pl`、`paypalworld.com`、`paypal-status.com`、`paypal-communication(s).com`、`paypal.co.uk`、`zettle.com` & 完整 `izettle.com` [覆盖 `oauth.izettle.com`]、`hyperwallet.com` 与 3 条现役 Braintree 核心域 + 2 条 Braintree Zendesk）；已剥离美区 `venmo.com`、中国区 `paypal.*.cn`、17 个非英国欧洲国别域、停放/办公域及实为 Poshmark 电商的 `paypal.onelink.me`（如另用英国 Xoom 可自行补充 `xoom.com`）。
4. **OKX**：包含 `okx.com`（覆盖马耳他 MiCA 入口 `my.okx.com` / `eea.okx.com`）、HTTPDNS/DoH 引导控制面（`okx-httpdns.com`、`okx-doh.com`、`d1pplp9e0zqlzg.cloudfront.net`）、实弹解密 HTTPDNS 下发的一/二顺位钱包 API（精确 `wallet.okex.org` / `wallet.ouxyi.cash`，严排 `beta/web3pre.okex.org` 测试域）、`oklink.com`、`xlayer.tech`（X Layer 主网 RPC）、AASA 验签深链（`okx.onelink.me`、`okg.sjv.io`）、`oklink.gitbook.io`、精确 `static/wsdexpri.coinall.ltd` & `static.jingyunyilian.com`、现役官网备用镜像及 `okx-dns*.com`；已排除阿根廷站 `okx.ar`、`okg.com` 内网域、死域 `okex.com` 及第三方 `okx.eu`。
5. **Bybit**：包含 `bybit.com`、`bybit.eu`、`bybit.nl`（旧域 301 跳转 `bybit.eu` 防首跳裂脑）、`bybit.org`/`bybit.cloud`（实测 V5 API 200）、`bybit-global.com`、`bybitglobal.com`、`bybitcard.com`、330MB 欧盟官方 APK SSL Pinning 硬编码集群（`byabcde.com`、`bybdc6.com`、`byd3c3.com`、`bybits.io`）、OV 证书（`WECHAIN FINTECH PTE LTD`）实锤全球/欧盟监控采集域（`ffbbbdc6d3c353211fe2ba39c9f744cd.com`、`ffe390afd658c19dcbf707e0597b846d.de`、`monitor-frontend-collector.a.bybit-aws.com`）、`static.bymj.io`、`byapis.com`、`bycsi.com`、`bytick.com`、`bycbe.com`，精确 `api.bybit.biz`（避开坏证书裸根）、客服 SDK（`bybit.ada.support`、`bybit.zendesk.com`）与 AASA 验签全球/欧盟深链（`bybit.onelink.me`、`bybit-eu.onelink.me`）；严禁混入美区合规体 `abfinance.com`/`byoresvc.com` 与内网测试域 `bitsvc.io`。
6. **Maya & Ethena Pay**：`Maya.list` 包含 `maya.ph`、`mayabank.ph`、`paymaya.com`（已排除停放页 `paymaya.ph`）、AASA/Branch 验签深链 `paymaya.onelink.me`/`paymaya.app.link`/`paymaya-alternate.app.link`（已排除无关 `maya.app.link`）以及完整 Salesforce Service Cloud App 内客服租户 `onevoyager.*`（5 域）；`EthenaPay.list` 包含移动生产 API 网关 `ethenapay-api.co`、`ethena.fi`、独占客服租户 `ethenapay.zendesk.com`、`ethena-pay/ethena.ghost.io` 与 AASA 验签深链 `ethenapay.onelink.me`。
7. **Starryblu**：覆盖 `starryblu.com` 全系（`www`/`sg`/`p`/`blog`/`static`/`sg-ocbc`）、WebView 生产 AI 后端 `ai.openwork.chat`、官方 Android APK `2.5.7` 实锤调用的 KYC/活体接口（`sgp/eu/jpidentify.pandaremit.com`）、协议与静态主机（`p/static/item.pandaremit.com`、`h2static/static.wotransfer.com`）、专属加速桶 `starryblu-public.oss-accelerate.aliyuncs.com`、激活客服租户 `pandaremit.udesk.cn` 及 Firebase 项目 `starryblu-e2391`；已刻意排除宽泛的 `pandaremit.com`/`wotransfer.com`/`nextpls.com` 后缀、熊猫速汇区域汇款后端（`prod/eu/us/jp/kr.pandaremit.com`）、上海 QA/Dev 测试域、杭州共享裸桶、仿冒停放域（`starryblue.com`/`starryblu.ph`/`wotransfer.co`/`wotransfer.web.app`/`pandaremit.cn`/`next-pls.com`）以及跨平台 SDK（极验 `geetest.com`、Alipay+、WeChat Pay、Umeng、阿里云 HTTPDNS）。
8. **严禁锁死至单组的跨平台共享基础设施**：以下域名被四组内多个 App 或多钱包共同调用，绝不可硬绑定到单一策略组以免跨组互掐——多钱包支付网关与公链（`paydify.com`、通用公链后缀 `morph.network`/`morphl2.io`/`inkonchain.com`）、客服底座（`static/ekr.zdassets.com`、`api/cdn/media.smooch.io`、`udesk.cn`）、风控/KYC/3DS/法币/验证码（`*.online-metrix.net`、`*.nsureapi.com`、`*.sardine.ai`、`*.withpersona.com`、`*.plaid.com`、`*.sumsub.com`、`privy.io`、`rain.xyz`、`moonpay.com`、`cardinalcommerce.com`、`geetest.com`、`alipayplus.com`）、云存储与 SDK CDN（`aliyuncs.com`、`www.datocms-assets.com`、`sr-client-cfg.amplitude.com`、`d2r1yp2w7bby2u.cloudfront.net` [CleverTap]、`dka575ofm4ao0.cloudfront.net` [Statuspage]）；首次登录、开卡或提交 KYC 时，建议临时切单节点/全局同出口完成后再切回分流模式。

---

## 本地维护、单元测试、CI 与活性巡检

本仓库已配置最小权限 GitHub Actions（[`.github/workflows/validate.yml`](.github/workflows/validate.yml)，锁定官方 Commit SHA），每次推送与 PR 自动运行完整单元测试与规则门禁校验（覆盖 RFC 1035 / Punycode 域名、多级公共后缀拦截、公网规范 `IP-CIDR` 强制 `no-resolve` 与 bogon 屏蔽、Policy Header 一致性、组内冗余、跨组语义冲突、全目录孤儿检测及产物一致性）。

```bash
# 运行完整单元测试（零外部依赖）
python -m unittest discover -s tests -v

# 重新生成总规则并执行全量严格校验
python scripts/build_and_validate.py

# 只读校验与产物一致性检查（CI / 提交前）
python scripts/build_and_validate.py --check

# 可选：对全库规则执行 Cloudflare DoH 实时活性与停放 IP 巡检（可与 --check 叠加）
python scripts/build_and_validate.py --check --live-audit
```
