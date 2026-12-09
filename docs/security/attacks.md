---
level: 进阶
tags: [网络攻击, DDoS, ARP欺骗, SYN洪泛, DNS劫持]
summary: 常见网络攻击原理与防护：SYN 洪泛、ARP 欺骗、DNS 劫持、反射放大与 DDoS 的分层缓解。
---

# 常见网络攻击与防护

> [!ABSTRACT] 一句话版本
> - 攻击面覆盖各层：ARP（链路）、SYN/IP 欺骗（网络与传输）、DNS/HTTP（应用）。
> - 防护思路是减小攻击面、验证身份、限制速率并准备降级方案。
> - DDoS 不能靠单机防火墙硬扛，要在网络边界与上游分流。

## 一、分层攻击面

| 层 | 攻击 | 防护 |
| --- | --- | --- |
| 链路 | ARP 欺骗 | DAI、静态 ARP |
| 网络 | IP 欺骗、反射放大 | 入口过滤、限速 |
| 传输 | SYN 洪泛 | SYN Cookie、backlog |
| 应用 | DNS 劫持、HTTP 洪泛 | DNSSEC、WAF、限流 |

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：DDoS 缓解要分层，越靠上游越能保住应用机会">
<text class="ts" x="380" y="24" text-anchor="middle">攻击发生在哪层，防护就要落在哪层</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">攻击源</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">伪造/僵尸网络</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">网络层</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">Anycast/过滤</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">传输层</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">SYN Cookie</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">应用层</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">限流/WAF</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">业务</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">降级预案</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">入口过滤 · SYN Cookie · 应用限流 · 降级预案</text>
</svg>
<figcaption>图 1：DDoS 缓解要分层，越靠上游越能保住应用机会</figcaption>
</figure>

## 二、SYN 洪泛

攻击者发送大量伪造源地址的 SYN，服务端为半开连接分配资源，backlog 耗尽后正常用户无法连接。

防护：SYN Cookie 不在收到 SYN 时分配传输控制块；配合限速与 SYN proxy。

## 三、反射放大

攻击者伪造受害者的源地址，向开放服务（DNS/NTP/SSDP/memcached）发小请求，这些服务把**大得多的响应**发给受害者。

<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：反射放大攻击，伪造源地址让开放服务把大响应打向受害者">
<text class="th" x="380" y="34" text-anchor="middle">反射放大：小请求换大响应，源地址是伪造的</text>
<rect class="b4" x="40" y="60" width="150" height="46" rx="9"/>
<text class="tb" x="115" y="76" text-anchor="middle" dominant-baseline="middle">攻击者</text>
<text class="ts" x="115" y="96" text-anchor="middle" dominant-baseline="middle">伪造源 IP</text>
<text class="ts" x="235" y="72" text-anchor="middle">60 B 查询</text>
<line class="l" x1="190" y1="83" x2="280" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="280" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="370" y="76" text-anchor="middle" dominant-baseline="middle">开放 DNS/NTP</text>
<text class="ts" x="370" y="96" text-anchor="middle" dominant-baseline="middle">无辜的第三方</text>
<text class="ts" x="505" y="72" text-anchor="middle">3 KB 响应</text>
<line class="la" x1="460" y1="83" x2="550" y2="83" marker-end="url(#arr-a)"/>
<rect class="b4" x="550" y="60" width="150" height="46" rx="9"/>
<text class="tb" x="625" y="76" text-anchor="middle" dominant-baseline="middle">受害者</text>
<text class="ts" x="625" y="96" text-anchor="middle" dominant-baseline="middle">被放大 50 倍</text>
<rect class="bg" x="40" y="130" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="150" text-anchor="middle" dominant-baseline="middle">受害者从未发过请求，却收到海量响应——源头是伪造的源地址</text>
<text class="ts" x="380" y="172" text-anchor="middle" dominant-baseline="middle">根治靠上游入口过滤（BCP 38）：不转发源地址不属于本网的包</text>
</svg>
<figcaption>图 2：攻击流量是第三方发的，所以封攻击者 IP 没有用</figcaption>
</figure>

这类攻击之所以难防，有两个原因：

- **攻击流量来自正常的第三方服务器**，封攻击者的 IP 完全没用——你根本看不到攻击者的地址；
- **放大倍数很高**，DNS 约几十倍，memcached 曾出现过上万倍，少量上行带宽就能打出巨大流量。

防护分三层：**上游入口过滤**（BCP 38，不转发源地址不属于本网的包）是治本但需要全网配合；**关闭不必要的 UDP 服务**、给必要的服务限速，是作为"反射源"的责任；**CDN / Anycast 吸收流量**，是作为受害者的自保。

## 四、DDoS 的分层缓解

- 网络层：Anycast 分流、黑洞路由；
- 传输层：SYN Cookie、连接限速；
- 应用层：验证码、WAF、业务级限流；
- 架构：弹性扩容与降级预案。

> [!CAUTION] 不要只靠应用限流
> 带宽被打满时应用层根本没有机会执行限流。

## 例子：观察 SYN 洪泛

```bash
ss -tan state syn-recv | wc -l
netstat -s | grep -i "SYNs to LISTEN"
dmesg | grep -i "possible SYN flooding"
```

若 SYN_RECV 快速上升且来源分散，先开启 SYN Cookie 并联系上游清洗。

## 深化：安全是链式防守

- 单层防护失效不代表全盘失守，但每层都依赖同一道防线就很危险。
- 监控异常流量基线，比固定阈值更容易发现攻击。
- 演练时包含"被限速"场景，避免真正攻击时手忙脚乱。

> [!TIP] 合法流量也会造成拥塞
> 促销活动带来的流量洪峰与 DDoS 表象相似，需要靠来源分布与行为特征区分。

## 进阶：零信任与网络边界的消解

传统安全模型信任「内网」；现代环境中分支、云与远程办公让边界模糊。

零信任的原则：

- 默认不信任任何网络位置；
- 每次访问都验证身份、设备与上下文；
- 最小权限与持续评估。

网络层仍重要（微分段、加密），但身份与策略成为新的边界。

## 常见坑

1. 只在应用层限流应对带宽攻击
2. 关闭入口源地址过滤
3. 开放不必要的 UDP 服务
4. 忽略 SYN backlog 监控
5. 没有降级预案

## 自测题

> [!QUESTION] SYN 洪泛的原理是什么？
> 伪造大量 SYN 让服务端分配半开连接资源，耗尽 backlog 阻止正常连接。

> [!QUESTION] SYN Cookie 如何防护？
> 在收到 SYN 时不立即分配资源，而是把状态编码进 SYN-ACK 的序号，确认后再建连。

> [!QUESTION] 反射放大攻击为什么有效？
> 伪造受害者源地址向开放服务发小请求，服务把大响应发给受害者，放大流量。

> [!QUESTION] 为什么 DDoS 不能只靠应用限流？
> 带宽被打满时请求到不了应用；需要在网络与传输层上游分流和过滤。
