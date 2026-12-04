---
level: 基础
tags: [ICMP, ARP, ping, traceroute, 网络诊断]
summary: ICMP 与 ARP 的工作方式，以及用 ping、traceroute、arp -a 定位连通性问题的标准流程。
---

# ICMP、ARP 与网络诊断

> [!ABSTRACT] 一句话版本
> - ARP 把下一跳 IP 解析成 MAC，只在本地链路有效。
> - ICMP 用于差错报告与诊断：ping 用 Echo，traceroute 用 TTL 超时。
> - 诊断要分层：先看链路与 ARP，再看 IP 路由，最后看端口与应用。

## 一、ARP

主机广播「谁的 IP 是 192.168.1.1？请告诉我 MAC」，对应主机单播回应。结果缓存一段时间。

```bash
arp -a
ip neigh show
```

> [!WARNING] ARP 没有认证
> 同一广播域内任何主机都可以声称自己拥有某个 IP，这是 ARP 欺骗的基础。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从链路到应用的排查顺序，逐层缩小范围">
<text class="ts" x="380" y="24" text-anchor="middle">ping 不通只是现象，不是结论</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">ARP</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">IP→MAC</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">ping</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">ICMP Echo</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">路由</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">ip route</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">端口</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">nc -vz</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">curl -v</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">ARP → 路由 → ICMP → 端口 → 应用</text>
</svg>
<figcaption>图 1：从链路到应用的排查顺序，逐层缩小范围</figcaption>
</figure>

## 二、ICMP

| 类型 | 用途 |
| --- | --- |
| Echo Request / Reply | ping |
| Time Exceeded | TTL 归零，traceroute |
| Destination Unreachable | 不可达、需分片等 |
| Redirect | 有更优下一跳 |

很多防火墙会限速或丢弃 ICMP，因此「ping 不通」不一定代表服务不可达。

## 三、标准排查流程

1. `ip addr`：本机地址与掩码是否正确；
2. `ip route`：有无到目标的路由；
3. `arp -a`：网关 MAC 是否解析到；
4. `ping 网关`：链路是否通；
5. `ping 目标`：网络层是否通；
6. `nc -vz host port`：传输层是否通；
7. `curl -v`：应用协议是否正常。

## 四、traceroute 的局限

traceroute 通过递增 TTL 让每跳回 ICMP Time Exceeded。但中间设备可能不回 ICMP 或限速，所以出现 `*` 不一定代表故障。

另外，回包路径可能与去程不同，延迟值只能作为参考。

## 例子：一次排查记录

```bash
ip addr show eth0        # 192.168.1.23/24
ip route get 10.0.0.5    # via 192.168.1.1
arp -a | grep 192.168.1.1  # 有 MAC
ping -c 3 192.168.1.1    # 通
ping -c 3 10.0.0.5       # 不通
nc -vz 10.0.0.5 8080     # 超时
```

结论：链路与网关正常，问题在远端主机、路由或防火墙。

## 深化：ICMP 被限速很常见

- 运营商与云厂商常对 ICMP 限速，traceroute 丢星不代表链路故障。
- 安全检查不要只依赖 ping；用真实业务端口验证。
- PMTUD 依赖 ICMP Too Big，拦截它会造成大包不通。

> [!TIP] ARP 表也会过期
> 长期不通信的邻居条目会被清除；重新解析造成的短暂丢包是正常的。

## 进阶：ARP 欺骗与防护

ARP 协议无认证，攻击者可以发送伪造的 ARP Reply，让受害主机把流量发到攻击者机器（中间人）。

防护手段：

- 交换机开启 DHCP Snooping 与动态 ARP 检测（DAI）；
- 关键主机配置静态 ARP 条目；
- 使用 802.1X 或网络访问控制。

在云虚拟网络中，底层已替代了传统 ARP 广播，但同理的「邻居解析」机制仍存在。

## 常见坑

1. 只 ping 不测端口就判断服务宕机
2. 忽略 ICMP 被限速
3. 把 traceroute 的星号当成故障
4. 不检查网关 ARP
5. 防火墙拦截所有 ICMP 却期待 PMTUD 正常

## 自测题

> [!QUESTION] ARP 的作用是什么？
> 把本地链路上的下一跳 IP 解析为 MAC 地址；结果缓存在 ARP 表中。

> [!QUESTION] traceroute 的工作原理是什么？
> 递增 IP 包的 TTL，让沿途路由器回 ICMP Time Exceeded，从而得到每跳地址与延迟。

> [!QUESTION] 为什么 ping 不通不一定代表服务不可达？
> 防火墙可能限速或丢弃 ICMP；真实服务还要看端口与应用层。

> [!QUESTION] 标准网络排查顺序是什么？
> 本机地址 → 路由 → ARP → ping 网关 → ping 目标 → 测端口 → 测应用协议。
