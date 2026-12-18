# Loon Crypto & Finance Routing Rules

专为 **Loon** 设计的交易所、加密钱包、欧洲支付及小众海外金融远程分流规则集（Remote Rule `.list`）。
全库仅采用经权威 DNS/NS 与活跃服务实测核验的精确 `DOMAIN` / `DOMAIN-SUFFIX` 规则，零 `DOMAIN-KEYWORD` 误杀、零停放/僵尸域、零 `USER-AGENT` 失效规则。

---

## 快速导入（Loon 远程规则 URL）

> 若国内移动网络直连 `raw.githubusercontent.com` 超时，优先使用下方 **jsDelivr 镜像**，或确保在 Loon 中让 `raw.githubusercontent.com` 走代理更新。

### 1. 欧洲自选策略组
覆盖：**Bitget Wallet (BitKeep)**、**Krak**、**Kraken**、**OKX**、**Bybit**、**PayPal（核心与欧洲站）**

- **GitHub Raw（原链）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Europe_Crypto_Wallet.list
```
- **jsDelivr（国内友好镜像）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/Europe_Crypto_Wallet.list
```

### 2. 小众策略组
覆盖：**Maya（菲律宾银行 / PayMaya）**、**Ethena Pay**

- **GitHub Raw（原链）**：
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list
```
- **jsDelivr（国内友好镜像）**：
```text
https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/rules/Niche_Finance.list
```

---

## Loon 添加方法与防截胡必读

### 方式一：Loon App 界面添加（推荐）
1. 打开 Loon -> **配置** -> **分流规则** -> **远程规则** -> 点击右上角 `+`。
2. 粘贴上方 URL，**策略** 分别选择你本地已存在的 `欧洲自选` 和 `小众` 策略组。
3. **关键排序检查（必看）**：
   - 在 Loon 中，规则匹配优先级严格为：**本地 `[Rule]` > 远程 `[Remote Rule]` > `FINAL`**。
   - 请将这两条远程规则拖动到**远程规则列表最顶部**（位于所有第三方大规则集，如 `Global`、`Proxy`、机场自带规则之上）。
   - 同时检查**本地 `[Rule]`** 中是否已手写过 `PayPal` / `OKX` / `Bybit` / `Kraken` 等规则，本地规则会无条件截胡远程规则。

### 方式二：写入 `[Remote Rule]` 配置段
> 请确保 `policy=` 后的策略组名称与你本地配置**逐字完全一致（包含 Emoji 与空格）**。

```ini
[Remote Rule]
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Europe_Crypto_Wallet.list, policy=欧洲自选, tag=欧洲自选-交易所与钱包, enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list, policy=小众, tag=小众-Maya与EthenaPay, enabled=true
```

---

## 单服务独立规则（便于日后拆组）

每条均为纯 URL 独立成行，手机端可直接整行复制粘贴进 Loon（如需国内镜像，将前缀 `https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/` 替换为 `https://fastly.jsdelivr.net/gh/qq2292228620-svg/loon-crypto-finance-rules@main/`）：

**Bitget Wallet（原 BitKeep）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/BitgetWallet.list
```
**Krak & Kraken**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Krak_Kraken.list
```
**OKX**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/OKX.list
```
**Bybit**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Bybit.list
```
**PayPal（核心与欧洲站）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/PayPal.list
```
**Maya（菲律宾银行 / PayMaya）**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/Maya.list
```
**Ethena Pay**
```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/services/EthenaPay.list
```

---

## 覆盖边界与风控实操提示

1. **Bitget Wallet 边界**：仅收录 `web3.bitget.com`、`portal-web3.bitget.com`、`bitgetwallet.io`、`bgw.live`、`bwb.global`、`bitkeep.*` 及官方静态 CDN，**不会劫持 Bitget CEX 主站（`bitget.com`）**；若希望 Bitget 交易所也走欧洲自选，按需补充 `DOMAIN-SUFFIX,bitget.com`。
2. **PayPal 边界**：涵盖核心域、欧洲各国域（`.eu/.de/.co.uk/.fr/.es/.it/.nl/.ie/.at/.ch/.pl/.be/.se`）、`zettle.com`/`izettle.com`、`hyperwallet.com` 与 3 条现役 Braintree 核心域（`braintree-api.com`、`braintreegateway.com`、`braintreepayments.com`），已剔除美区强限 IP 的 `venmo.com` 与中国区 `paypal.*.cn`。若常在非欧洲独立站使用非欧卡经 Braintree 结账遇到 3DS/风控拒付，可在 `PayPal.list` 中删去 3 条 Braintree 规则。
3. **Maya 与 Ethena Pay 地域提示**：
   - **Maya** 为菲律宾持牌数字银行，建议「小众」策略组或单独给 `Maya.list` 分配**菲律宾原生/低风险 IP**；若「小众」节点并非菲律宾 IP 且触发风控，建议直接使用上方 `Maya.list` 独立 URL 拆组。
   - **Ethena Pay** 收录 `ethena.fi`（覆盖 `pay.ethena.fi` 与 `api.ethena.fi`）及官方验证域 `ethenapay.co`；若不希望 Ethena DeFi 主站（`app.ethena.fi`）走小众节点，可将 `ethena.fi` 缩小为 `pay.ethena.fi` + `api.ethena.fi`。
4. **共享型风控/KYC/Passkey 服务提示**：Kraken 登录风控（`api.sardine.ai`、`nsureapi.com`）、Ethena Pay 登录/KYC（`privy.io`、`sumsub.com`）等属于跨平台共用第三方基础设施，未硬绑定到单一策略组以防互相冲突。在首次登录、开卡或提交 KYC 时，建议临时确认上述验证域名与当前操作平台走**同一出口节点**（或在 Loon 中开启全局单节点完成 KYC 后切回分流模式），避免 IP 跨区裂脑触发风控。

---

## 本地维护与严格校验

修改 `rules/services/*.list` 后运行构建与校验脚本（内置 RFC 1035 域名校验、`ipaddress` CIDR 校验、同组语义冗余拦截、跨组父子/IP 冲突拦截、孤儿文件检测、以及全量通过后才原子写盘机制）：

```bash
# 重新生成总规则并执行全量严格校验
python scripts/build_and_validate.py

# 仅执行只读校验与产物一致性检查（CI / 提交前）
python scripts/build_and_validate.py --check
```
