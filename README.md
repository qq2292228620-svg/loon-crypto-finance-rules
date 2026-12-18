# Loon Crypto & Finance Routing Rules

专为 **Loon** 设计的交易所、加密钱包、跨境支付及海外数字银行远程分流规则集（Remote Rule `.list`），按策略组归档，支持直接通过 Raw URL 订阅导入。

## 快速导入（Loon 远程规则 URL）

### 1. 欧洲自选策略组
包含：**Bitget Wallet (BitKeep)**、**Krak**、**Kraken**、**OKX**、**Bybit**、**PayPal**

```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Europe_Crypto_Wallet.list
```

### 2. 小众策略组
包含：**Maya（菲律宾银行 / PayMaya）**、**Ethena Pay**

```text
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list
```

---

## Loon 添加方式

### 方式一：Loon App 界面添加（推荐）
1. 打开 Loon -> **配置** -> **分流规则** -> **远程规则** -> 点击右上角 `+`。
2. 粘贴上方对应分组的 URL，**策略** 分别选择 `欧洲自选` 和 `小众`。
3. 开启规则并保存，**建议将这两条规则拖动到通用代理 / `GEOIP,CN` / `FINAL` 规则上方**，防止被靠前的通用规则截胡。

### 方式二：写入 `[Remote Rule]` 配置段
```ini
[Remote Rule]
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Europe_Crypto_Wallet.list, policy=欧洲自选, tag=欧洲自选-交易所与钱包, enabled=true
https://raw.githubusercontent.com/qq2292228620-svg/loon-crypto-finance-rules/main/rules/Niche_Finance.list, policy=小众, tag=小众-Maya与EthenaPay, enabled=true
```

---

## 单服务独立规则（按需单独分流）

若后续需要将某个单一平台调整至其他策略组，可直接引用 `rules/services/` 下的独立文件：

| 平台 / 服务 | 建议策略组 | 独立规则文件 |
| :--- | :--- | :--- |
| Bitget Wallet (原 BitKeep) | 欧洲自选 | [`rules/services/BitgetWallet.list`](rules/services/BitgetWallet.list) |
| Krak & Kraken | 欧洲自选 | [`rules/services/Krak_Kraken.list`](rules/services/Krak_Kraken.list) |
| OKX | 欧洲自选 | [`rules/services/OKX.list`](rules/services/OKX.list) |
| Bybit | 欧洲自选 | [`rules/services/Bybit.list`](rules/services/Bybit.list) |
| PayPal (含 Braintree / Simility) | 欧洲自选 | [`rules/services/PayPal.list`](rules/services/PayPal.list) |
| Maya (菲律宾银行 / PayMaya) | 小众 | [`rules/services/Maya.list`](rules/services/Maya.list) |
| Ethena Pay | 小众 | [`rules/services/EthenaPay.list`](rules/services/EthenaPay.list) |

---

## 规则维护与防风控说明

- **精准排除误杀域**：已显式排除非官方同名域（如图片压缩服务 `kraken.io`、设计站 `krak.com`），亦未使用过宽关键字（如 `DOMAIN-KEYWORD,maya`）。
- **防跨组 KYC 冲突**：未将通用第三方身份认证/钱包 SDK（如 `sumsub.com`、`privy.io`）强行绑定至单一策略组，避免欧洲交易所与小众支付的 KYC 流量发生地区冲突。
- **自动构建与校验**：修改 `rules/services/*.list` 后，运行以下命令即可自动重新合并总规则并校验语法与跨组冲突：

```bash
python scripts/build_and_validate.py
```
