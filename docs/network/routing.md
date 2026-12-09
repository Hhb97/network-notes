---
level: 进阶
tags: [路由, 转发, 路由表, 下一跳, 最长前缀匹配]
summary: 路由与转发：路由表项的来源、最长前缀匹配、默认路由与策略路由，以及为什么「有路由」不等于「回得来」。
---

# 路由与转发：从路由表到下一跳

> [!ABSTRACT] 一句话版本
> - 转发查的是路由表：目的 IP 与掩码匹配后，选**最长前缀**的条目。
> - 路由来源包括直连、静态与动态协议；管理距离决定谁优先进入路由表。
> - 双向通信要有回程路由；只配单向路由是常见故障。

## 一、查路由表

```bash
ip route show
# 默认路由
default via 192.168.1.1 dev eth0
# 直连路由
192.168.1.0/24 dev eth0 proto kernel scope link
```

查找顺序：先最长前缀匹配；相同前缀再比较管理距离与度量值。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：三条路由都匹配目的地址，最长前缀的那条胜出">
<text class="th" x="380" y="34" text-anchor="middle">目的地址 10.1.2.3 命中哪一条？</text>
<rect class="b" x="60" y="60" width="300" height="34" rx="8"/>
<text class="tm" x="210" y="77" text-anchor="middle" dominant-baseline="middle">0.0.0.0/0 → 网关 A</text>
<text class="ts" x="380" y="77" dominant-baseline="middle">匹配，但前缀最短</text>
<rect class="b" x="60" y="102" width="300" height="34" rx="8"/>
<text class="tm" x="210" y="119" text-anchor="middle" dominant-baseline="middle">10.0.0.0/8 → 网关 B</text>
<text class="ts" x="380" y="119" dominant-baseline="middle">匹配，前缀 8</text>
<rect class="b2" x="60" y="144" width="300" height="34" rx="8"/>
<text class="tm" x="210" y="161" text-anchor="middle" dominant-baseline="middle">10.1.0.0/16 → 网关 C</text>
<text class="ta" x="380" y="161" dominant-baseline="middle">匹配，前缀 16 ← 选它</text>
<rect class="bg" x="40" y="188" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">三条都匹配，但路由表永远选前缀最长的那条</text>
<text class="ts" x="380" y="226" text-anchor="middle" dominant-baseline="middle">所以加一条更具体的路由，就能覆盖默认路由</text>
</svg>
<figcaption>图 2：最长前缀匹配——"更具体"永远赢过"更通用"</figcaption>
</figure>

**最长前缀匹配**意味着路由表里的条目不是互斥的——一个目的地址通常会同时匹配好几条，谁更具体谁赢。这条规则有个很实用的推论：想让某个网段走特殊路径，不必去动默认路由，加一条更长前缀的条目就能覆盖它。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：转发决策链路，IP 不变而 MAC 每跳更新">
<text class="ts" x="380" y="24" text-anchor="middle">有去路还要有回路</text>
<rect class="b1" x="25" y="68" width="135" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="135" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="135" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="630" y="68" width="105" height="46" rx="9"/>
<line class="l" x1="160" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="485" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="605" y1="91" x2="630" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="92" y="82" text-anchor="middle" dominant-baseline="middle">目的 IP</text>
<text class="ts" x="92" y="101" text-anchor="middle" dominant-baseline="middle">查路由表</text>
<text class="ts" x="252" y="82" text-anchor="middle" dominant-baseline="middle">最长前缀</text>
<text class="ts" x="252" y="101" text-anchor="middle" dominant-baseline="middle">选条目</text>
<text class="ts" x="412" y="82" text-anchor="middle" dominant-baseline="middle">下一跳</text>
<text class="ts" x="412" y="101" text-anchor="middle" dominant-baseline="middle">解析 ARP</text>
<text class="ts" x="555" y="82" text-anchor="middle" dominant-baseline="middle">封装帧</text>
<text class="ts" x="555" y="101" text-anchor="middle" dominant-baseline="middle">改 MAC</text>
<text class="ts" x="682" y="82" text-anchor="middle" dominant-baseline="middle">下一跳</text>
<text class="ts" x="682" y="101" text-anchor="middle" dominant-baseline="middle">TTL-1</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">最长前缀匹配 · 直连/静态/动态 · 非对称路由</text>
</svg>
<figcaption>图 1：转发决策链路，IP 不变而 MAC 每跳更新</figcaption>
</figure>

## 二、路由从哪里来

| 来源 | 特点 |
| --- | --- |
| 直连 | 接口 up 自动生成 |
| 静态 | 人工配置，可控但不会自动收敛 |
| 动态（OSPF/BGP） | 自动发现与收敛，配置复杂 |

> [!NOTE] 管理距离不是度量值
> 管理距离用于比较不同来源的可信度；度量值用于同一协议内选路。

## 三、转发过程

主机 A 发包给远端 B：

1. 查路由，确定出接口与下一跳；
2. 用 ARP 解析下一跳的 MAC；
3. 封装以太网帧发出；
4. 每跳重复，TTL 递减。

注意：MAC 地址每跳都会变，IP 源/目的地址默认不变。

## 四、回程路由与非对称路径

**"有路由"只保证包能过去，不保证能回来。** TCP 三次握手需要双向可达，所以单向路由的典型现象是：`ping` 通（ICMP 可能走了另一条路）、但 `telnet`/`curl` 卡住直到超时。

更隐蔽的是**非对称路由**——去程和回程走不同路径，本身在纯路由环境下是合法的，但只要路径上有**状态防火墙**或 NAT 就会断：

```text
客户端 → 路径 A → 防火墙 A（记录了连接状态）→ 服务端
服务端 → 路径 B → 防火墙 B（没见过这条连接）→ 直接丢弃
```

防火墙 B 看到一个"凭空出现的 SYN-ACK"，按状态表判定非法而丢弃。现象是连接建不起来，两端的路由表却都挑不出毛病。

> [!TIP] 怀疑非对称路由时怎么确认
> 在两端同时抓包：如果客户端发出了 SYN、服务端也收到了并回了 SYN-ACK，但客户端始终收不到，基本就是回程被丢了。再用 `ip route get <客户端IP>` 在服务端看回程选的哪条路。

## 例子：查看实际选路

```bash
ip route get 8.8.8.8
# 8.8.8.8 via 192.168.1.1 dev eth0 src 192.168.1.23 uid 1000

ip route get 10.0.0.5
# 10.0.0.5 dev tun0 src 10.8.0.2
```

第一条走默认网关，第二条走 VPN 接口。出现「访问某服务时快时慢」，先看两端选路是否一致。

## 深化：默认路由很方便也很危险

- 默认路由兜底，但会掩盖「没有明确路由」的错误。
- 多出口环境要靠策略路由或源地址路由避免流量走错。
- 排查时用 `ip route get <目的IP>` 看实际选路结果。

> [!TIP] 别把路由与交换混为一谈
> 路由基于 IP 且跨广播域；交换基于 MAC 且在同一广播域内。

## 进阶：策略路由与多出口

传统路由只按目的地址选路；多出口环境常需要按源地址、协议或端口选路，这就是策略路由（policy routing）。

Linux 通过多个路由表加 `ip rule` 实现：

```bash
ip rule add from 10.0.0.0/8 table 100
ip route add default via 203.0.113.1 table 100
```

注意连接跟踪与 NAT 状态：同一条 TCP 连接的往返必须走同一出口，否则状态防火墙会丢包。

## 常见坑

1. 只配单向路由
2. 路由表前缀重叠却不理解最长匹配
3. 把管理距离当度量值调
4. 防火墙不识别非对称路径
5. 默认路由指向不存在的下一跳

## 自测题

> [!QUESTION] 路由表查找遵循什么原则？
> 最长前缀匹配；相同前缀再按管理距离和度量值决定。

> [!QUESTION] 转发过程中 MAC 地址如何变化？
> 每跳重新封装，源/目的 MAC 变为本跳与下一跳；IP 源/目的默认不变。

> [!QUESTION] 为什么 ping 通但 TCP 连接建不起来？
> 可能是回程路由或防火墙问题；TCP 需要双向可达，非对称路由常被拦截。

> [!QUESTION] 管理距离与度量值的区别是什么？
> 管理距离比较不同路由来源的可信度；度量值用于同一路由协议内选择更优路径。
