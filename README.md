# Loon Crypto & Finance Routing Rules

专为 **Loon（3.x）** 设计的交易所、加密钱包、跨境支付及小众海外金融订阅规则集（Remote Rule `.list`），按 **英国自选 / 欧盟自选 / 小众** 三大策略组分流。
全库规则均于 **2026-12-18** 经 Cloudflare DoH、TLS 证书、App Store 后端接口及官网实时源码/CSP 逐条核验，仅采用精确 `DOMAIN` / `DOMAIN-SUFFIX`，零 `DOMAIN-KEYWORD` 误杀、零停放/死壳/邮箱空域、零 `USER-AGENT` 失效规则。

---

## 快速导入（Loon 订阅规则 URL）

> **更新延迟与镜像选型提醒**：
> - **首选 GitHub Raw**（`max-age=300`，仅 5 分钟缓存；需在 Loon 中让 `raw.githubusercontent.com` 走代理更新）。
> - 若国内直连超时，可使用 **jsDelivr 镜像**：**强烈建议使用不可变版本链接（如 `@v2.0.0`）**；若直接订阅可变分支 `@main`，jsDelivr 会下发 `Cache-Control: public, max-age=604800, s-maxage=43200`（**边缘节点缓存 12 小时、客户端缓存头最高 7 天**），更新后需在浏览器访问 `purge.jsdelivr.net` 对应路径清缓存并在 Loon 中手动强刷。

### 1. 英国自选策略组（49 条）
覆盖：**Kraken**、**Krak**、**Bitget Wallet (BitKeep)**、**PayPal（UK 与核心）**

- **GitHub Raw（首选，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/UK_Crypto_Wallet.list
```
- **jsDelivr（不可变版本镜像，推荐国内免缓存漂移）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.0.0/rules/UK_Crypto_Wallet.list
```
- **jsDelivr（`@main` 追踪分支，存在最长 12h 边缘 / 7d 客户端缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/UK_Crypto_Wallet.list
```

### 2. 欧盟自选策略组（15 条）
覆盖：**OKX**、**Bybit**

- **GitHub Raw（首选，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/EU_Exchanges.list
```
- **jsDelivr（不可变版本镜像，推荐国内免缓存漂移）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.0.0/rules/EU_Exchanges.list
```
- **jsDelivr（`@main` 追踪分支，存在最长 12h 边缘 / 7d 客户端缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/EU_Exchanges.list
```

### 3. 小众策略组（9 条）
覆盖：**Maya（菲律宾银行 / PayMaya）**、**Ethena Pay（含 App 生产网关 `ethenapay-api.co`）**

- **GitHub Raw（首选，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list
```
- **jsDelivr（不可变版本镜像，推荐国内免缓存漂移）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.0.0/rules/Niche_Finance.list
```
- **jsDelivr（`@main` 追踪分支，存在最长 12h 边缘 / 7d 客户端缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/Niche_Finance.list
```

---

## Loon 添加方法与防截胡必读

### 方式一：Loon App 界面添加（推荐）
1. 打开 Loon -> **配置** -> **订阅规则**（旧版称「远程规则」）-> 点击右上角 `+`。
2. 粘贴上方三个 URL，**策略** 分别选择你本地已存在的 `英国自选`、`欧盟自选` 和 `小众` 策略组（导入后可对照上方条数 `49 / 15 / 9` 核验是否同步到最新版）。
3. **规则优先级排查（必看）**：
   - Loon 官方规则匹配优先级为：**本地 `[Rule]` / 插件 `[Plugin]` 内规则 > 订阅规则 `[Remote Rule]` > `FINAL`**（目标为域名时先走域名规则，未命中才解析 IP 规则）。
   - 请将这三条拖动到**订阅规则列表最顶部**（位于所有第三方大规则集，如 `Global`、`Proxy`、机场自带规则之上）。
   - 同时检查**本地 `[Rule]`** 以及**已启用的第三方插件**中是否包含 PayPal / OKX / Bybit / Kraken 规则，因为本地规则和插件规则都会无条件截胡订阅规则。

### 方式二：写入 `[Remote Rule]` 配置段
> 遵循 Loon 官方紧凑逗号写法；请确保 `policy=` 后的策略组名称与你本地配置**逐字完全一致**。若策略组名或 `tag` 包含空格或逗号，必须使用英文双引号包裹（例如 `policy="🇬🇧 英国自选"`）。

```ini
[Remote Rule]
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/UK_Crypto_Wallet.list,policy=英国自选,tag=英国自选-Kraken与Bitget与PayPal,enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/EU_Exchanges.list,policy=欧盟自选,tag=欧盟自选-OKX与Bybit,enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list,policy=小众,tag=小众-Maya与EthenaPay,enabled=true
```

---

## 单服务独立规则（便于日后拆组）

每条均为纯 URL 独立成行，手机端可直接整行复制粘贴进 Loon（如需国内不可变镜像，将前缀 `https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/` 替换为 `https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@v2.0.0/`）：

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

---

## 2026 合规节点避坑指南（英国 / 欧盟 MiCA / 小众组）

### 1. 英国自选（Kraken / Krak / Bitget Wallet / PayPal）
- **为何适合独立走英国**：Kraken 与 Krak 在英国 FCA（`Payward Ltd`）监管下合法运营；Bitget Wallet 属自托管钱包不受英国 CEX 禁令限制（内嵌衍生品/法币受 FCA 金融推广规则约束）；英国区 PayPal（`PayPal UK Ltd`）搭配固定英国低风险/住宅 IP 体验最佳。
- **精准防反杀排除**：已显式排除**明确禁止英国零售用户的 `xstocks.fi` / `xstocks.com`**，并剥离了 17 个非英国欧洲大陆/瑞/挪 PayPal 国别域（`.eu/.lu/.de/.fr/...`），避免欧盟 PayPal 账户被误拐去英国出口触发 180 天风控冻结。若你的 PayPal 实为欧盟主体，请用上方 `PayPal.list` 拆回注册国固定 IP。

### 2. 欧盟自选（OKX / Bybit）
- **为何必须剥离英国走欧盟**：英国 FCA 已对 Bybit 零售清退并对 OKX 阉割合约/理财/P2P；剥离至「欧盟自选」后，OKX（马耳他 MFSA MiCA 持牌，`my.okx.com` / `eea.okx.com`）与 Bybit（奥地利 FMA MiCA 持牌，`bybit.eu`；原 `bybit.nl` 已于 2025-09-30 关停）可在德/荷/爱/奥等 EEA 节点稳定合规运行。
- **MiCA 限制提示**：自 **2026-07-01** MiCA 过渡期结束后，EEA 节点下 OKX 全面受限 USDT 现货交易对、Bybit 强分流至 `bybit.eu`；若持有非 EEA 全球站账户且需 USDT/合约功能，可将「欧盟自选」改指符合你 KYC 的非 EEA 合规区节点（如瑞士等允许区）。

### 3. 小众策略组（Maya × Ethena Pay）
- **Ethena Pay（2026-09 推出）**：覆盖约 48 个国家（含菲律宾、新加坡、日本、香港、阿联酋、澳大利亚等），**严格屏蔽 EU/EEA、英国、瑞士、加拿大、韩国、台湾**，Spend Card 亦禁美国人；移动端核心生产网关为 `wallet.ethenapay-api.co`（已通过 `ethenapay-api.co` 完整覆盖），底层 Visa 发卡与法币通道涉及 **Rain（`rain.xyz`，原 `raincards.xyz`）** 与 **MoonPay（`moonpay.com`）**。
- **Maya（菲律宾持牌数字银行）**：受菲律宾央行（BSP）严管，对**商业 VPN 与机房代理 IP（含普通菲律宾机房节点）极其敏感**，易触发人脸复核或 Restricted Mode；海外持漫游 SIM 时反而在直连/干净住宅网络下更稳定。
- **实操建议**：仅当你拥有**干净的菲律宾静态住宅 IP** 时，适合二者共用「小众」策略组；若无菲家宽，建议按上方单服务 URL 拆组——`Maya.list` 走直连或菲住宅 IP，`EthenaPay.list` 单独分配新加坡 / 日本 / 香港 / 阿联酋等白名单低风险节点。

---

## 各服务覆盖边界与共享风控说明

1. **Bitget Wallet**：涵盖 `web3.bitget.com`、`portal-web3.bitget.com`、`bitgetwallet.io`、`bgw.global`、`bgw.live`、WaaS/TON 桥接核心域 `bgwapi.io`、公共静态 CDN（`bgbstatic.com`、`bitgetimg.com`、`bgstatic.com`）、活跃主域（`bitkeep.com`、`bitkeep.io`、`bknode.vip`）以及精确单主机接口/CDN/深链（`api-web.bitkeep.*`、`api/cdn/fp-constantid.bitkeep.vip`、`cdn.jjdsn.{biz,site,tech,xyz}`、`static-web.jjdsn.vip`、`newshare/share.bwb.global`、`share.bitkeep.shop`、`bitkeep.page`、`bitgetwallet.onelink.me`）；**不接管 Bitget CEX 主站 `bitget.com` 交易接口**（注：公共静态 CDN 与 CEX 共用图片资源；BWB 已于 2024-12 合并至 BGB）。
2. **Krak & Kraken**：覆盖 `krak.app`/`krak.io`/`krak.money`、`kraken.com`、`payward.com`、`cfbenchmarks.com`（已剔除禁止英国用户的 `xstocks.fi`/`xstocks.com`）。
3. **PayPal**：聚焦英国主体与核心域（`paypal.com`、`paypalobjects.com`、`paypal.me`、`paypalworld.com`、`paypal-status.com`、`paypal.co.uk`、`zettle.com` + `cdn.izettle.com`、`hyperwallet.com` 与 3 条现役 Braintree 核心域）；已剥离美区 `venmo.com`、中国区 `paypal.*.cn` 及 17 个非英国欧洲国别域。若非目标区独立站经 Braintree 刷卡遇到 3DS 拒付，可自行删去 3 条 Braintree 规则。
4. **OKX**：包含 `okx.com`（覆盖马耳他 MiCA 入口 `my.okx.com` / `eea.okx.com`）、欧盟页加载多语言包必需域 `static.coinall.ltd`、静态灾备域 `static.jingyunyilian.com` 及 `okx-dns*.com`；已剔除无解析死域 `okex.com`、非欧盟受限国镜像及第三方 `okx.eu`。
5. **Bybit**：包含 `bybit.com`、`bybit.eu`、`bybit-global.com`、`bybitglobal.com`、`bybitcard.com`、`byapis.com`、`bycsi.com`、`bytick.com`、`bycbe.com`；已剔除 2025-09-30 关停的 `bybit.nl`、自签名测试证书域 `bybit.biz` 及非欧盟泛解析跳转域 `bybit.org`。
6. **Maya & Ethena Pay**：`Maya.list` 包含 `maya.ph`、`mayabank.ph`、`paymaya.com`（遗留深度链接/OAuth/Sandbox 兼容，已排除停放页 `paymaya.ph`）与 AppsFlyer 深链 `maya.onelink.me`/`paymaya.onelink.me`；`EthenaPay.list` 包含移动生产 API 网关 `ethenapay-api.co`、`ethena.fi`（覆盖 `pay.ethena.fi` 与 `api.ethena.fi`）、`ethena-pay.ghost.io` 与 `ethenapay.onelink.me`。
7. **共享型第三方风控 / KYC / 法币通道**：Kraken 登录设备指纹（`api.sardine.ai`、`nsureapi.com`）、Ethena Pay 登录/发卡/KYC/法币（`privy.io`、`sumsub.com`、`rain.xyz`、`moonpay.com`）属于多平台共用基础设施，未硬绑定到单一策略组以防跨组互掐；首次登录、开卡或提交 KYC 时，建议临时切单节点/全局同出口完成后再切回分流模式。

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
