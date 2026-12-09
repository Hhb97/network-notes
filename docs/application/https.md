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

```bash
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null | openssl x509 -noout -dates -subject -issuer

curl -v https://example.com 2>&1 | grep -E "subject:|issuer:|SSL certificate verify"
```

## 深化：证书自动化

- Let’s Encrypt 等 CA 让证书免费自动化，但要注意续期与 OCSP 状态。
- 证书过期导致全站不可用，是最常见的可预防事故。
- 监控证书剩余有效期，低于 30 天就告警。

> [!TIP] HTTPS 不等于安全
> 它保护传输链路，不保护应用层的越权、注入与逻辑漏洞。

## 进阶：会话恢复与 0-RTT

TLS 1.3 支持会话票据与 PSK 恢复，减少握手 RTT。0-RTT 可让客户端在握手完成前发送数据，但存在重放风险：

- 只有幂等请求适合 0-RTT；
- 服务端要做重放缓存或限制窗口；
- 多实例部署需共享票据密钥，否则恢复失败。

对延迟敏感的业务，先确认连接复用率，再考虑 0-RTT。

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
