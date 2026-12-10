---
level: 进阶
tags: [网络攻击, DDoS, ARP 欺骗, SYN 洪泛, DNS 劫持]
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
# 看半连接队列溢出计数
netstat -s | grep -i -E 'listen|syn'
# 看当前 SYN_RECV 数量
ss -tan state syn-recv | wc -l
```

正常情况下 `SYN_RECV` 只有个位数。被攻击时：

```text
ss -tan state syn-recv | wc -l
  1024                          ← 刚好等于 backlog 上限

netstat -s | grep -i listen
  48291 SYNs to LISTEN sockets dropped      ← 这个数在飞涨
```

**两个数一起看才能确认**：队列满 + 丢弃计数上涨 = 半连接队列被打满。

算一下攻击成本有多低：

```text
一个 SYN 包 74 字节
攻击者用 10 Mbps 上行 → 每秒约 16900 个 SYN
服务端半连接队列 1024，每个表项保留 63 秒（重试 5 次）
→ 不到 0.1 秒就能打满
```

**攻击者花 10 Mbps，就能让服务端完全无法接受新连接。** 这就是 SYN 洪泛的不对称性——代价差了几个数量级。

防护的核心是 SYN Cookie：

```bash
sysctl -w net.ipv4.tcp_syncookies=1     # 默认就是开的
```

它的原理很巧妙：**队列满时不再保存半连接状态，而是把状态编码进序号里发回去**。

```text
正常流程：收到 SYN → 分配表项记住它 → 等 ACK
Cookie：  收到 SYN → 算一个带时间戳和哈希的序号发回 → 什么都不存
          收到 ACK → 验证 ack-1 是不是自己算出来的那个序号
          验证通过才建立连接
```

**不存状态，就没有状态可被耗尽。** 代价是丢掉了 SYN 包里的一些选项（窗口缩放、SACK 要靠额外编码），所以只在队列满时才启用——**这也是为什么它是「兜底」而不是「默认走」**。

## 深化：安全是链式防守

- 单层防护失效不代表全盘失守，但每层都依赖同一道防线就很危险。
- 监控异常流量基线，比固定阈值更容易发现攻击。
- 演练时包含"被限速"场景，避免真正攻击时手忙脚乱。

> [!TIP] 合法流量也会造成拥塞
> 促销活动带来的流量洪峰与 DDoS 表象相似，需要靠来源分布与行为特征区分。

## 进阶：零信任与网络边界的消解

SYN 洪泛这类攻击能成立，依赖一个假设：**攻击者在边界之外**。而这个假设正在失效：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：传统边界模型与零信任模型的信任假设对比">
<text class="th" x="380" y="28" text-anchor="middle">信任的边界画在哪</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">传统边界模型</text>
<text class="ts" x="195" y="104" text-anchor="middle">外网不可信，内网可信</text>
<text class="ts" x="195" y="128" text-anchor="middle">防护集中在边界那一道</text>
<text class="ts" x="195" y="152" text-anchor="middle">进来之后基本畅通</text>
<text class="ta" x="195" y="180" text-anchor="middle">一旦被突破，横向移动无阻</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">零信任</text>
<text class="ts" x="565" y="104" text-anchor="middle">不存在「可信的网络位置」</text>
<text class="ts" x="565" y="128" text-anchor="middle">每次访问都验证身份与授权</text>
<text class="ts" x="565" y="152" text-anchor="middle">服务之间也要双向认证</text>
<text class="ta" x="565" y="180" text-anchor="middle">被突破一点，影响面也有限</text>
<text class="ta" x="380" y="226" text-anchor="middle">推动这个转变的不是理念，是远程办公和云把边界变没了</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">员工在家、服务在云上，「内网」这个概念本身就不存在了</text>
</svg>
<figcaption>图 3：不是边界模型变差了，是它赖以成立的那个「内外」没有了</figcaption>
</figure>

落地时三件事缺一不可：

```text
身份      每个服务有自己的证书，不靠 IP 判断是谁
授权      每次调用都查策略，而不是「在内网就放行」
加密      服务之间的流量默认 mTLS，网络被监听也拿不到内容
```

**服务网格做的就是把这三件事从应用里抽出来**，放进 sidecar：应用照常发明文 HTTP，sidecar 负责加 mTLS、查策略、记审计。应用代码不用改，这是它能推广的关键。

但有两个常被忽略的代价：

- **证书的生命周期管理变成核心基础设施。** 几千个服务、证书有效期几小时，签发、轮换、吊销全部要自动化。这套东西挂了，整个集群的服务间调用全断——**它的可用性要求比业务系统还高**。
- **调试变难。** 原来 tcpdump 抓一下就能看到请求，现在全是加密流量。要看内容只能在 sidecar 的访问日志里找，或者在应用侧打点。**可观测性要重新建一遍**，这部分工作量常常被低估。

所以零信任的现实路径通常是渐进的：**先做身份和加密（技术上明确），再慢慢收紧授权策略（要和业务对齐，最费时间）**。一上来就想把所有策略都定死的项目，大多卡在第二步。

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
