# Loon Crypto & Finance Routing Rules

专为 **Loon（3.x）** 设计的交易所、加密钱包、跨境支付及小众海外金融订阅规则集（Remote Rule `.list`），按 **英国自选 / 欧盟自选 / 小众** 三大策略组分流。
全库规则均于 **2026-12-18** 经 Cloudflare DoH、TLS 证书及官网实时源码/CSP 逐条核验，仅采用精确 `DOMAIN` / `DOMAIN-SUFFIX`，零 `DOMAIN-KEYWORD` 误杀、零停放/死壳/邮箱空域、零 `USER-AGENT` 失效规则。

---

## 快速导入（Loon 订阅规则 URL）

> **更新延迟提醒**：首选 **GitHub Raw**（缓存仅 5 分钟，需在 Loon 中让 `raw.githubusercontent.com` 走代理更新）。若国内直连超时可选用 **jsDelivr 镜像**，但 `@main` 在 jsDelivr 上存在最长 **12 小时** CDN 边缘缓存（`s-maxage=43200`）；若刚更新完急需同步，可先在浏览器打开清缓存 URL（将下方镜像链接中的 `fastly.jsdelivr.net` 改为 `purge.jsdelivr.net`）或改用固定 Commit SHA。

### 1. 英国自选策略组
覆盖：**Kraken**、**Krak**、**Bitget Wallet (BitKeep)**、**PayPal**

- **GitHub Raw（首选，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/UK_Crypto_Wallet.list
```
- **jsDelivr（国内友好镜像，最多 12 小时缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/UK_Crypto_Wallet.list
```

### 2. 欧盟自选策略组
覆盖：**OKX**、**Bybit**

- **GitHub Raw（首选，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/EU_Exchanges.list
```
- **jsDelivr（国内友好镜像，最多 12 小时缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/EU_Exchanges.list
```

### 3. 小众策略组
覆盖：**Maya（菲律宾银行 / PayMaya）**、**Ethena Pay**

- **GitHub Raw（首选，5 分钟缓存）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list
```
- **jsDelivr（国内友好镜像，最多 12 小时缓存）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/Niche_Finance.list
```

---

## Loon 添加方法与防截胡必读

### 方式一：Loon App 界面添加（推荐）
1. 打开 Loon -> **配置** -> **订阅规则**（旧版称「远程规则」）-> 点击右上角 `+`。
2. 粘贴上方三个 URL，**策略** 分别选择你本地已存在的 `英国自选`、`欧盟自选` 和 `小众` 策略组。
3. **规则优先级排查（必看）**：
   - Loon 官方规则匹配优先级严格为：**本地 `[Rule]` > 插件 `[Plugin]` 内规则 > 订阅规则 `[Remote Rule]` > `FINAL`**（目标为域名时先走域名规则，未命中才解析 IP 规则）。
   - 请将这三条拖动到**订阅规则列表最顶部**（位于所有第三方大规则集，如 `Global`、`Proxy`、机场自带规则之上）。
   - 同时检查**本地 `[Rule]`** 以及**已启用的第三方插件**中是否包含 PayPal / OKX / Bybit / Kraken 规则，因为本地规则和插件规则都会无条件截胡订阅规则。

### 方式二：写入 `[Remote Rule]` 配置段
> 请确保 `policy=` 后的策略组名称与你本地配置**逐字完全一致（包含 Emoji 与空格）**。

```ini
[Remote Rule]
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/UK_Crypto_Wallet.list, policy=英国自选, tag=英国自选-Kraken与Bitget与PayPal, enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/EU_Exchanges.list, policy=欧盟自选, tag=欧盟自选-OKX与Bybit, enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list, policy=小众, tag=小众-Maya与EthenaPay, enabled=true
```

---

## 单服务独立规则（便于日后拆组）

每条均为纯 URL 独立成行，手机端可直接整行复制粘贴进 Loon（如需国内镜像，将前缀 `https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/` 替换为 `https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/`）：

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
- **为何适合独立走英国**：Kraken 与 Krak 在英国 FCA 监管下合法运营；Bitget Wallet 属自托管钱包不受英国 CEX 限制；若你的 PayPal 为英国区主体（`PayPal UK Ltd`），与 Kraken/Krak 共走**固定英国低风险/住宅 IP** 体验最佳。
- **风控注意**：若你的 PayPal 实为欧盟（卢森堡主体）或其他地区账户，请使用上方 `PayPal.list` 单独拆回注册国固定 IP，避免跨区登录触发 180 天风控冻结。

### 2. 欧盟自选（OKX / Bybit）
- **为何必须剥离英国走欧盟**：英国 FCA 已对 Bybit 零售清退并对 OKX 阉割合约/理财/P2P；剥离至「欧盟自选」后，OKX（马耳他 MFSA MiCA 持牌，`my.okx.com` / `eea.okx.com`）与 Bybit（奥地利 FMA MiCA 持牌，`bybit.eu`；原 `bybit.nl` 已于 2025-09-30 关停）可直接在德/荷/爱/奥等 EEA 节点稳定合规运行。
- **MiCA 限制提示**：自 **2026-07-01** MiCA 过渡期结束后，EEA 节点下 OKX 全面受限 USDT 现货交易对、Bybit 强分流至 `bybit.eu`；若持有非 EEA 全球站账户且需 USDT/合约功能，可将「欧盟自选」改指非 EEA 合规区节点（如瑞士等允许区，视 KYC 而定）。

### 3. 小众策略组（Maya × Ethena Pay）
- **Ethena Pay（2026-09 推出）**：覆盖约 48 个国家（含菲律宾、新加坡、日本、香港、阿联酋、澳大利亚等），**严格屏蔽 EU/EEA、英国、瑞士、加拿大、韩国、台湾**，Spend Card 亦禁美国人；底层 Visa 卡计划管理由 **Rain（`raincards.xyz`）** 承接。
- **Maya（菲律宾持牌数字银行）**：受菲律宾央行（BSP）严管，对**商业 VPN 与机房代理 IP（含普通菲律宾机房节点）极其敏感**，易触发人脸复核或 Restricted Mode；海外持漫游 SIM 时反而在直连/干净住宅网络下更稳定。
- **实操建议**：仅当你拥有**干净的菲律宾静态住宅 IP** 时，适合二者共用「小众」策略组；若无菲家宽，建议按上方单服务 URL 拆组——`Maya.list` 走直连或菲住宅 IP，`EthenaPay.list` 单独分配新加坡 / 日本 / 香港 / 阿联酋等白名单低风险节点。

---

## 各服务覆盖边界与共享风控说明

1. **Bitget Wallet**：精准限定 `web3.bitget.com`、`portal-web3.bitget.com`、`bitgetwallet.io`、`bgw.global`、`bgw.live`、现役 `bitkeep.*` API 与首页静态 CDN（`static-web.jjdsn.vip`、`cdn.jjdsn.site`、`bgbstatic.com`、`bitgetimg.com`、`bgstatic.com`），**不会接管 Bitget CEX 主站 `bitget.com` 交易接口**（注：公共静态 CDN 与 CEX 共用图片资源；BWB 已于 2024-12 合并至 BGB，`bwb.global` 仅保留现役分享页兼容）。
2. **OKX**：包含 `okx.com`（覆盖马耳他 MiCA 入口 `my.okx.com` / `eea.okx.com`）、活跃镜像 `okx.pro`/`okx.reise`、欧洲 Captcha 与首页现役静态域 `static.coinall.ltd` / `static.jingyunyilian.com` 及 `okx-dns*.com`；已剔除无解析死域 `okex.com`，且**刻意排除第三方非官方域 `okx.eu`**。
3. **Krak & Kraken**：覆盖 `krak.app`/`krak.io`/`krak.money`、`kraken.com`、`payward.com`、`cfbenchmarks.com` 以及 Payward/Kraken 2025-2026 代币化股票平台 `xstocks.fi`/`xstocks.com`。
4. **PayPal**：涵盖核心域、2025-2026 全球跨钱包网络 `paypalworld.com`、泛欧 `.eu`、卢森堡总部 `.lu` 及 16 个实测活跃欧洲/英国国别域（含 `paypal.co.uk`）、`zettle.com`（已更名 PayPal Point of Sale，含精准静态域 `cdn.izettle.com`）、`hyperwallet.com` 与 3 条现役 Braintree 核心域（`braintree-api.com`/`braintreegateway.com`/`braintreepayments.com`），已剥离美区 `venmo.com` 与中国区 `paypal.*.cn`；若非目标区独立站经 Braintree 刷卡遇到 3DS 拒付，可自行删去 3 条 Braintree 规则。
5. **Maya & Ethena Pay**：`Maya.list` 保留 `maya.ph`/`mayabank.ph` 及遗留深度链接/OAuth/Sandbox 兼容域 `paymaya.com`（官方生产网关已从 `pg.paymaya.com` 迁至 `pg.maya.ph`）；`EthenaPay.list` 收录 `ethena.fi`（覆盖 `pay.ethena.fi` 与 `api.ethena.fi`），若不希望 DeFi 主站 `app.ethena.fi` 随小众组走，可手动收窄为 `pay.ethena.fi` + `api.ethena.fi`。
6. **共享型第三方风控 / KYC / Passkey**：Kraken 登录设备指纹（`api.sardine.ai`、`nsureapi.com`）、Ethena Pay 登录/发卡/KYC（`privy.io`、`sumsub.com`、`raincards.xyz`）属于多平台共用基础设施，未硬绑定到单一策略组以防跨组互掐；首次登录、开卡或提交 KYC 时，建议临时切单节点/全局同出口完成后再切回分流模式。

---

## 本地维护、自动 CI 与活性巡检

本仓库已配置 GitHub Actions（[`.github/workflows/validate.yml`](.github/workflows/validate.yml)），每次推送与 PR 自动校验规则语法、RFC 1035 域名、公网规范 `IP-CIDR`（强制 `no-resolve`）、组内冗余、跨组语义冲突、孤儿文件及产物一致性。

```bash
# 重新生成总规则并执行全量严格校验
python scripts/build_and_validate.py

# 只读校验与产物一致性检查（CI / 提交前）
python scripts/build_and_validate.py --check

# 可选：通过 Cloudflare DoH 对全库规则执行实时活性巡检
python scripts/build_and_validate.py --live-audit
```
