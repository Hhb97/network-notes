---
level: 进阶
tags: [IPv6, 地址类型, NDP, 过渡技术, 双栈]
summary: IPv6 地址结构、无状态自动配置、NDP 与常见过渡技术，理解为什么 IPv6 不只是「更长的地址」。
---

# IPv6 与过渡技术

> [!ABSTRACT] 一句话版本
> - IPv6 地址 128 位，写法可压缩连续的 0；链路本地地址以 `fe80::` 开头。
> - NDP 取代 ARP，用 ICMPv6 完成邻居发现、地址解析与路由器通告。
> - 过渡技术主要有双栈、隧道（6in4、6to4）与 NAT64/DNS64。

## 一、地址类型

| 类型 | 前缀 | 用途 |
| --- | --- | --- |
| 链路本地 | `fe80::/10` | 同一链路通信 |
| 唯一本地 | `fc00::/7` | 类似私有地址 |
| 全球单播 | `2000::/3` | 公网可路由 |
| 组播 | `ff00::/8` | 一对多 |

IPv6 没有广播地址，用组播替代。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：IPv6 的地址发现与过渡路径">
<text class="ts" x="380" y="24" text-anchor="middle">IPv6 不只是地址变长，邻居发现机制也换了</text>
<rect class="b1" x="25" y="66" width="135" height="46" rx="9"/>
<rect class="b2" x="185" y="66" width="135" height="46" rx="9"/>
<rect class="b3" x="345" y="66" width="135" height="46" rx="9"/>
<rect class="b5" x="505" y="66" width="100" height="46" rx="9"/>
<rect class="b1" x="630" y="66" width="105" height="46" rx="9"/>
<line class="l" x1="160" y1="89" x2="185" y2="89" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="89" x2="345" y2="89" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="89" x2="505" y2="89" marker-end="url(#arr)"/>
<line class="l" x1="605" y1="89" x2="630" y2="89" marker-end="url(#arr)"/>
<text class="ts" x="92" y="80" text-anchor="middle" dominant-baseline="middle">IPv6 地址</text>
<text class="ts" x="92" y="99" text-anchor="middle" dominant-baseline="middle">128 bit</text>
<text class="ts" x="252" y="80" text-anchor="middle" dominant-baseline="middle">NDP</text>
<text class="ts" x="252" y="99" text-anchor="middle" dominant-baseline="middle">邻居发现</text>
<text class="ts" x="412" y="80" text-anchor="middle" dominant-baseline="middle">SLAAC</text>
<text class="ts" x="412" y="99" text-anchor="middle" dominant-baseline="middle">自动生成地址</text>
<text class="ts" x="555" y="80" text-anchor="middle" dominant-baseline="middle">双栈</text>
<text class="ts" x="555" y="99" text-anchor="middle" dominant-baseline="middle">v4+v6</text>
<text class="ts" x="682" y="80" text-anchor="middle" dominant-baseline="middle">NAT64</text>
<text class="ts" x="682" y="99" text-anchor="middle" dominant-baseline="middle">协议转换</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">NDP 替 ARP · SLAAC 自动配置 · 双栈最稳妥</text>
</svg>
<figcaption>图 1：IPv6 的地址发现与过渡路径</figcaption>
</figure>

## 二、地址写法

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：IPv6 地址的两步压缩，去前导零与合并连续全零段">
<text class="th" x="380" y="34" text-anchor="middle">IPv6 地址压缩：:: 只能用一次</text>
<text class="ts" x="40" y="70" dominant-baseline="middle">完整</text>
<text class="tm" x="130" y="70" dominant-baseline="middle">2001:0db8:85a3:0000:0000:8a2e:0370:7334</text>
<text class="ts" x="40" y="104" dominant-baseline="middle">去前导 0</text>
<text class="tm" x="130" y="104" dominant-baseline="middle">2001:db8:85a3:0:0:8a2e:370:7334</text>
<text class="ts" x="40" y="138" dominant-baseline="middle">压缩连续 0</text>
<text class="ta" x="130" y="138" dominant-baseline="middle">2001:db8:85a3::8a2e:370:7334</text>
<rect class="bg" x="40" y="156" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="176" text-anchor="middle" dominant-baseline="middle">每段前导 0 可省；一段或多段连续的全 0 可用 :: 代替一次</text>
<text class="ts" x="380" y="198" text-anchor="middle" dominant-baseline="middle">用两次 :: 会让地址有歧义，解析器无法确定每个 :: 代表几段</text>
</svg>
<figcaption>图 2：两步压缩，但 :: 全地址只能出现一次</figcaption>
</figure>

规则只有两条：每段的**前导 0 可省**；**一段或多段连续的全 0 可用 `::` 代替，但整个地址只能用一次**。

为什么只能用一次：`::` 代表「若干段 0」，到底几段要靠「总共 8 段」倒推。出现两次就无法确定每个 `::` 各代表几段，地址有歧义。

## 三、NDP 与自动配置

NDP（Neighbor Discovery Protocol）用 ICMPv6 实现：

- 路由器通告（RA）：下发前缀与默认网关；
- 邻居请求/通告：解析链路层地址（替代 ARP）；
- 重复地址检测（DAD）：确认地址未被占用。

SLAAC 让主机根据 RA 下发的前缀自行拼出全球地址，无需 DHCP 服务器。

**关键区别**：IPv4 里 ARP 是独立的二层协议，防火墙管不着；IPv6 把邻居发现建在 **ICMPv6** 上，于是它变成了**防火墙能过滤的东西**。一刀切禁掉 ICMPv6，后果不是"少了 ping"，而是**地址解析直接失效、整个网络不通**。

```bash
# 看邻居表（相当于 IPv4 的 arp -a）
ip -6 neigh show
# 看收到的路由器通告
rdisc6 eth0
```

> [!CAUTION] ICMPv6 必须放行的几类
> 邻居请求/通告（135/136）、路由器请求/通告（133/134）、Packet Too Big（2，PMTUD 依赖它）。把这几类当成"基础设施流量"，不能按 IPv4 的 ICMP 习惯处理。

## 四、过渡技术

- **双栈**：同时跑 IPv4 与 IPv6，最常见；
- **隧道**：把 IPv6 包封装在 IPv4 中穿过旧网络；
- **NAT64/DNS64**：让纯 IPv6 客户端访问 IPv4 服务。

> [!NOTE] 不要在 IPv6 上照搬 IPv4 思维
> IPv6 强调地址端到端可达，过度使用 NAT 会抵消其设计优势。

## 例子：常用命令

IPv6 地址一眼认出属于哪一类：

```text
2001:db8::/32      全球单播（2000::/3 都是），相当于 IPv4 公网地址
fe80::/10          链路本地，每个接口自动有一个，只在本链路有效
fc00::/7           唯一本地地址 ULA，相当于 IPv4 的私网
ff00::/8           组播，IPv6 没有广播，全部用组播代替
::1/128            环回，相当于 127.0.0.1
```

常用命令：

```bash
ip -6 addr show                        # 看本机 IPv6 地址
ip -6 route show                       # 看 IPv6 路由
ping6 -c3 2001:4860:4860::8888         # 测连通
ip -6 neigh show                       # 邻居表，相当于 ARP 表
traceroute6 ipv6.google.com
```

**一个接口通常同时有好几个 IPv6 地址**，这和 IPv4 很不一样：

```text
inet6 2001:db8:1::a1b2/64 scope global dynamic        # SLAAC 自动配的
inet6 2001:db8:1::f00d/64 scope global temporary      # 隐私扩展临时地址
inet6 fe80::1234:5678/64 scope link                   # 链路本地，必有
```

**第二个「临时地址」是隐私扩展**（RFC 4941）：如果地址后 64 位总是由 MAC 推导出来，那么同一台设备换到任何网络都能被追踪。临时地址每隔一段时间（通常一天）换一个，用于主动发起的连接。

这带来一个很实际的运维影响：**服务端看到的客户端 IPv6 地址会变**，所以基于 IP 的限流、白名单、会话绑定在 IPv6 下不可靠。通常要退一步，**按 /64 前缀**来做——因为一个终端的所有临时地址都在同一个 /64 里。

## 深化：防火墙策略要同步

- IPv6 启用后，防火墙与 ACL 也要写 IPv6 规则，否则等于开了一个未管控通道。
- ICMPv6 是 NDP 的基础，不能像 ICMPv4 那样一刀切禁止。
- 日志、监控与资产清单也要覆盖 IPv6 地址。

> [!TIP] 过渡期以双栈为主
> 隧道与 NAT64 复杂度高，适合特定场景而非通用方案。

## 进阶：IPv6 的安全模型变化

IPv6 最大的安全变化不是协议本身，是没有了 NAT：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：IPv4 的 NAT 隐式防火墙在 IPv6 下不再存在">
<text class="th" x="380" y="28" text-anchor="middle">NAT 曾经顺便当了一道墙</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">IPv4 加 NAT</text>
<text class="ts" x="195" y="104" text-anchor="middle">内网地址外部不可达</text>
<text class="ts" x="195" y="128" text-anchor="middle">没有映射表项就进不来</text>
<text class="ts" x="195" y="152" text-anchor="middle">入站默认被挡</text>
<text class="ta" x="195" y="180" text-anchor="middle">安全是副作用，不是设计目标</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">IPv6 端到端</text>
<text class="ts" x="565" y="104" text-anchor="middle">每台设备都有全球可达地址</text>
<text class="ts" x="565" y="128" text-anchor="middle">没有映射表这一层</text>
<text class="ts" x="565" y="152" text-anchor="middle">入站默认可达</text>
<text class="ta" x="565" y="180" text-anchor="middle">必须显式配防火墙</text>
<text class="ta" x="380" y="226" text-anchor="middle">很多人以为「内网地址」本身就是保护，换到 IPv6 就裸奔了</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">所以 IPv6 部署的第一件事是配入站默认拒绝，而不是配地址</text>
</svg>
<figcaption>图 3：失去的不是安全机制，是一个一直被误当成安全机制的副作用</figcaption>
</figure>

**「NAT 不是防火墙」这句话在 IPv4 时代是学术争论，到 IPv6 就变成了实际事故。** 一台配置里写着 `0.0.0.0` 只绑内网的服务，开了 IPv6 之后可能监听在 `::`，于是直接暴露在公网上——而管理员完全不知道。

几个具体的检查项：

```bash
# 1 看有没有服务意外监听在 IPv6 全地址
ss -tlnp | grep ':::'

# 2 确认 IPv6 防火墙规则存在（很多人只配了 iptables，忘了 ip6tables）
ip6tables -L INPUT -n -v

# 3 看默认策略
ip6tables -P INPUT DROP
```

**第二条是最常见的疏漏。** `iptables` 和 `ip6tables` 是两套独立的规则，配了前者不等于配了后者。用 `nftables` 或 `firewalld` 能统一管理，但老系统上这两套分开的情况很普遍。

另外两个变化也值得知道：

- **扫描变难了。** 一个 /64 子网有 1.8e19 个地址，暴力扫描不现实。所以攻击者转向别的途径：DNS 枚举、证书透明日志、NDP 组播。**「扫不到」不等于「找不到」。**
- **ICMPv6 不能全禁。** IPv4 时代很多人直接丢弃所有 ICMP，在 IPv6 下这会直接断网——邻居发现、路由器通告、PMTUD 全靠它。**必须按类型放行**，这是迁移时最常踩的一脚。

## 常见坑

1. 把 ICMPv6 全部禁掉导致 NDP 失效
2. 给 IPv6 配 IPv4 风格的 ACL 却漏掉新协议
3. 以为 IPv6 不需要安全策略
4. 混淆链路本地与全球单播地址
5. 压缩地址时用了两次 ::

## 自测题

> [!QUESTION] IPv6 地址长度与主要类型有哪些？
> 128 位；常见类型有链路本地 fe80::/10、唯一本地 fc00::/7、全球单播 2000::/3 与组播 ff00::/8。

> [!QUESTION] NDP 取代了 IPv4 的什么协议？
> 主要取代 ARP，同时承担路由器通告、地址配置与重复地址检测。

> [!QUESTION] SLAAC 是什么？
> 无状态地址自动配置：主机根据路由器通告的前缀自行生成全球地址，无需 DHCP。

> [!QUESTION] 常见 IPv6 过渡技术有哪些？
> 双栈、隧道（如 6in4）与 NAT64/DNS64；双栈最常用。
