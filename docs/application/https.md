---
level: 进阶
tags: [HTTPS, TLS, 证书, OCSP, HSTS]
summary: HTTPS 建立过程、证书链校验、SNI、OCSP/CRL 与 HSTS，理解浏览器提示「证书不可信」背后的真实原因。
---

# HTTPS 与证书体系

> [!ABSTRACT] 一句话版本
> - HTTPS = HTTP over TLS；TLS 提供身份认证、机密性与完整性。
> - 证书链从站点证书到中间 CA 再到根 CA；校验证书包括域名、有效期、吊销状态与信任链。
> - SNI 让同一 IP 托管多域名；HSTS 强制浏览器只走 HTTPS。

## 一、握手过程

```text
ClientHello (SNI, 支持的套件) →
← ServerHello + 证书 + 密钥交换
客户端校验证书 → 生成会话密钥 →
Finished ↔ Finished → 应用数据
```

TLS 1.3 减少往返，并把密钥交换提前，握手更快也更安全。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：TLS 握手在传输 HTTP 之前完成身份认证与密钥协商">
<text class="ts" x="380" y="24" text-anchor="middle">HTTPS 的问题多数出在证书链，不是加密算法</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">ClientHello</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">SNI + 套件</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">ServerHello</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">证书链</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">校验证书</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">域名/有效期/吊销</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">密钥交换</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">会话密钥</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">应用数据</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">加密 HTTP</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">SNI 多域名 · 链完整 · 吊销检查 · HSTS</text>
</svg>
<figcaption>图 1：TLS 握手在传输 HTTP 之前完成身份认证与密钥协商</figcaption>
</figure>

## 二、证书校验失败常见原因

- **域名不匹配**（证书签的是 www 但访问了 apex，或缺少 SAN 条目）；
- **链不完整**（缺中间证书）；
- 已过期或未生效；
- 自签名或私有 CA 不在信任库；
- **系统时间错误**（客户端时间偏差大会把有效证书判成过期）。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：证书链由叶子、中间 CA 与根 CA 组成，服务器必须发送中间证书">
<text class="th" x="380" y="34" text-anchor="middle">证书链：服务器必须把中间证书一起发</text>
<rect class="b1" x="40" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="130" y="76" text-anchor="middle" dominant-baseline="middle">叶子证书</text>
<text class="ts" x="130" y="96" text-anchor="middle" dominant-baseline="middle">example.com</text>
<line class="l" x1="220" y1="83" x2="260" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="260" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="350" y="76" text-anchor="middle" dominant-baseline="middle">中间 CA</text>
<text class="ts" x="350" y="96" text-anchor="middle" dominant-baseline="middle">服务器要发这个</text>
<line class="l" x1="440" y1="83" x2="480" y2="83" marker-end="url(#arr)"/>
<rect class="b2" x="480" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="570" y="76" text-anchor="middle" dominant-baseline="middle">根 CA</text>
<text class="ts" x="570" y="96" text-anchor="middle" dominant-baseline="middle">已在系统信任库</text>
<text class="ta" x="380" y="146" text-anchor="middle">漏发中间证书 → 部分客户端报「证书链不完整」</text>
<rect class="bg" x="40" y="166" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="186" text-anchor="middle" dominant-baseline="middle">浏览器可能缓存过中间证书而「看起来正常」，curl 和移动端则直接失败</text>
<text class="ts" x="380" y="208" text-anchor="middle" dominant-baseline="middle">用 openssl s_client -showcerts 确认服务器发了几张</text>
</svg>
<figcaption>图 2：根证书在客户端，中间证书要你自己带上</figcaption>
</figure>

第二条最容易漏，因为它**只在部分客户端上出错**：浏览器可能之前访问别的站点时缓存过同一张中间证书，于是显示正常；而 `curl`、Java 客户端、移动端没有这层缓存，直接报链不完整。「浏览器能开、接口调不通」十有八九是这个。

```bash
# 看服务器实际发了几张证书
openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null
```

## 三、OCSP 与吊销

浏览器通过 CRL 或 OCSP 检查证书是否吊销。OCSP Stapling 由服务器附带签名响应，减少一次外部请求并保护隐私。

> [!WARNING] 别忽略证书错误
> 生产环境不要让用户点「继续访问」；这会掩盖真实的中间人攻击。

## 四、HSTS

`Strict-Transport-Security: max-age=31536000; includeSubDomains` 告诉浏览器在该时间内只使用 HTTPS。

它能防止首次降级攻击，但配置错误会导致域名长期不可访问，上线前要谨慎。

## 例子：查看证书链

一条命令把证书链完整打出来：

```bash
openssl s_client -connect example.com:443 -servername example.com \
  -showcerts </dev/null 2>/dev/null | openssl x509 -noout -text | head -20
```

更常用的是只看关键信息：

```bash
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

```text
subject=CN = example.com
issuer=C = US, O = Let's Encrypt, CN = R3
notBefore=Jan  1 00:00:00 2025 GMT
notAfter=Apr  1 00:00:00 2025 GMT
```

**`-servername` 这个参数不能省。** 它就是 SNI——一个 IP 上往往挂着几百个站点，服务器靠它决定返回哪张证书。不带的话，拿到的可能是默认证书，看起来像「证书配错了」。

证书链相关的问题有三类，症状不同：

| 问题 | 症状 | 怎么确认 |
| --- | --- | --- |
| **缺中间证书** | 浏览器正常，curl 和部分客户端报错 | `s_client` 输出里链不完整 |
| 过期 | 所有客户端都报错，时间点明确 | 看 `notAfter` |
| 域名不匹配 | 报 hostname 不匹配 | 看 subject 和 SAN 扩展 |

**第一行最阴险。** 浏览器自带中间证书缓存，或者会自动去补全（AIA fetching），所以用浏览器测一切正常；而 curl、Java、Go 的客户端不会，于是只有服务端到服务端的调用失败。

```bash
# 专门验证链是否完整：不带本地信任库，只靠服务端发的链
openssl s_client -connect example.com:443 -servername example.com \
  -verify_return_error -CApath /dev/null </dev/null
```

**部署证书时一定要把中间证书一起配上**（fullchain 而不是 cert），这一条能挡掉绝大多数「只有某些客户端连不上」的问题。

## 深化：证书自动化

- Let’s Encrypt 等 CA 让证书免费自动化，但要注意续期与 OCSP 状态。
- 证书过期导致全站不可用，是最常见的可预防事故。
- 监控证书剩余有效期，低于 30 天就告警。

> [!TIP] HTTPS 不等于安全
> 它保护传输链路，不保护应用层的越权、注入与逻辑漏洞。

## 进阶：会话恢复与 0-RTT

TLS 握手的往返次数，直接决定首字节时间：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：不同 TLS 版本与会话恢复方式下的握手往返次数">
<text class="th" x="380" y="28" text-anchor="middle">握手要几个往返，首字节就差多少</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">TLS 1.2 全握手</text>
<rect class="b4" x="190" y="62" width="400" height="28" rx="5"/>
<text class="ts" x="390" y="76" text-anchor="middle" dominant-baseline="middle">TCP 1 个加 TLS 2 个，共 3 个 RTT</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">TLS 1.3 全握手</text>
<rect class="b3" x="190" y="98" width="267" height="28" rx="5"/>
<text class="ts" x="323" y="112" text-anchor="middle" dominant-baseline="middle">TCP 1 个加 TLS 1 个，共 2 个 RTT</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">TLS 1.3 会话恢复</text>
<rect class="b2" x="190" y="134" width="267" height="28" rx="5"/>
<text class="ts" x="323" y="148" text-anchor="middle" dominant-baseline="middle">同样 2 个 RTT，但省掉了证书传输</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">0-RTT 恢复</text>
<rect class="b2" x="190" y="170" width="134" height="28" rx="5"/>
<text class="ts" x="336" y="184" dominant-baseline="middle">1 个 RTT，数据跟着第一个包就走</text>
<text class="ta" x="380" y="220" text-anchor="middle">RTT 100 毫秒时，从 300 降到 100，首字节快两百毫秒</text>
<rect class="bg" x="40" y="234" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="251" text-anchor="middle" dominant-baseline="middle">但 0-RTT 的数据可以被重放，这是协议层面无法消除的</text>
</svg>
<figcaption>图 3：最后一行省下的那个 RTT，是用一条安全性让步换来的</figcaption>
</figure>

**0-RTT 的重放风险是设计上的，不是实现 bug。** 攻击者录下那个 0-RTT 的包，之后原样重发，服务器无法区分它是不是重复——因为还没有建立任何新的随机性。

所以规则很明确：

```text
可以放进 0-RTT 的：GET 这类幂等请求
绝对不能放的：下单、转账、任何会改变状态的操作
```

Nginx 的配置里这是两个独立开关：

```nginx
ssl_early_data on;          # 允许 0-RTT
proxy_set_header Early-Data $ssl_early_data;   # 把标记传给后端
```

**第二行是关键**：后端必须知道「这个请求来自 0-RTT」，才能对非幂等操作返回 425 让客户端用正常握手重试。只开第一行不传标记，等于把重放风险直接暴露给了业务。

另外两个相关的点：

- **会话票据也要轮换。** 票据密钥如果长期不变，拿到它就能解密所有历史会话——**前向保密就没了**。Nginx 默认每小时轮换，多机部署时要共享密钥，否则命中率会很低。
- **恢复握手省的主要是证书传输**。一条证书链两三 KB，在移动网络上这部分的传输时间有时比那个 RTT 还长。所以即使 RTT 数一样，恢复握手也明显更快。

## 常见坑

1. 缺中间证书导致部分浏览器报错
2. 证书过期未监控
3. 忽略域名不匹配告警
4. HSTS 配错 max-age
5. 用自签名证书对外服务

## 自测题

> [!QUESTION] HTTPS 提供哪些保障？
> 身份认证（证书）、机密性（加密）与完整性（MAC/AEAD）。

> [!QUESTION] 证书校验失败常见原因有哪些？
> 域名不匹配、链不完整、过期、自签名或系统时间错误。

> [!QUESTION] SNI 的作用是什么？
> 客户端在握手初期告知域名，让服务器选择对应证书，支持同 IP 多域名。

> [!QUESTION] HSTS 的作用与风险是什么？
> 强制浏览器只使用 HTTPS，防止降级；配置错误会导致域名在很长时间内无法用 HTTP 访问。
