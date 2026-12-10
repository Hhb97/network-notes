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

traceroute 通过递增 TTL 让每跳回 ICMP Time Exceeded——**每个探测包都是故意让它死在路上的**，死亡地点就是那一跳的身份。

<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 2：traceroute 递增 TTL，让每一跳分别回 Time Exceeded">
<text class="th" x="380" y="34" text-anchor="middle">traceroute：靠 TTL 归零换取每跳身份</text>
<rect class="b1" x="30" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="85" y="90" text-anchor="middle" dominant-baseline="middle">本机</text>
<line class="l" x1="140" y1="90" x2="180" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="180" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="235" y="90" text-anchor="middle" dominant-baseline="middle">R1</text>
<line class="l" x1="290" y1="90" x2="330" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="330" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="385" y="90" text-anchor="middle" dominant-baseline="middle">R2</text>
<line class="l" x1="440" y1="90" x2="480" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="480" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="535" y="90" text-anchor="middle" dominant-baseline="middle">R3</text>
<line class="l" x1="590" y1="90" x2="630" y2="90" marker-end="url(#arr)"/>
<rect class="b3" x="630" y="70" width="105" height="40" rx="9"/>
<text class="ts" x="682" y="90" text-anchor="middle" dominant-baseline="middle">目标</text>
<text class="tm" x="40" y="146" dominant-baseline="middle">TTL=1</text>
<line class="la" x1="95" y1="146" x2="235" y2="146" marker-end="url(#arr-a)"/>
<text class="ts" x="245" y="146" dominant-baseline="middle">R1 回 Time Exceeded</text>
<text class="tm" x="40" y="176" dominant-baseline="middle">TTL=2</text>
<line class="la" x1="95" y1="176" x2="385" y2="176" marker-end="url(#arr-a)"/>
<text class="ts" x="395" y="176" dominant-baseline="middle">R2 回 Time Exceeded</text>
<text class="tm" x="40" y="206" dominant-baseline="middle">TTL=3</text>
<line class="la" x1="95" y1="206" x2="535" y2="206" marker-end="url(#arr-a)"/>
<text class="ts" x="545" y="206" dominant-baseline="middle">R3 回 Time Exceeded</text>
<rect class="bg" x="30" y="222" width="705" height="30" rx="9"/>
<text class="ts" x="380" y="237" text-anchor="middle" dominant-baseline="middle">中间设备不回 ICMP 或被限速，就显示 * —— 不代表链路故障</text>
</svg>
<figcaption>图 2：每一跳的身份，是用一个"注定失败"的包换来的</figcaption>
</figure>

两个必须知道的局限：

- **出现 `*` 不代表故障**。中间设备可能配置为不回 ICMP，或对 ICMP 限速。只要最终跳可达，中间丢星通常无害；
- **延迟值只能参考**。回包路径可能与去程不同，而且路由器处理 ICMP 的优先级低于正常转发，某一跳延迟高不代表它真的慢——要看的是**从这一跳起，后面所有跳是不是都变高了**。

## 例子：一次排查记录

现象：从 A 机访问 B 机的 8080 端口超时，但 ping 得通。按层往上走：

```bash
# 三层通不通
ping -c3 10.0.0.5                     # 通，0% 丢包，RTT 0.3 ms

# 四层通不通
nc -vz 10.0.0.5 8080                  # 超时
nc -vz 10.0.0.5 22                    # 成功

# 对端在不在听
ssh 10.0.0.5 'ss -tlnp | grep 8080'
# LISTEN 0 128 127.0.0.1:8080          ← 找到了
```

**根因是服务绑在 `127.0.0.1` 而不是 `0.0.0.0`**，外部根本连不上。

整个过程四条命令，每条排除一类可能：

| 命令 | 排除了什么 |
| --- | --- |
| `ping` | 三层不通、路由问题、物理链路 |
| `nc -vz 8080` | 确认问题出在四层以上 |
| `nc -vz 22` | 排除「防火墙把整台机器挡了」 |
| `ss -tlnp` | 区分「没监听」「监听在别的地址」「被防火墙挡」 |

**第三条最容易被跳过，但它很关键**：如果 22 也连不上，说明是网络路径上的防火墙；只有 8080 连不上，才轮到查服务本身。

如果 `ss` 显示监听在 `0.0.0.0:8080` 却还是连不上，下一步是看防火墙：

```bash
# 对端的入站规则
ssh 10.0.0.5 'iptables -L INPUT -n -v --line-numbers'

# 还是不行就抓包，看 SYN 到没到
ssh 10.0.0.5 'tcpdump -ni any port 8080 -c 10'
```

**抓包是最后一步，也是最确定的一步**：SYN 到了但没有 SYN+ACK，是对端拒绝或丢弃；SYN 根本没到，问题在路径上。

## 深化：ICMP 被限速很常见

- 运营商与云厂商常对 ICMP 限速，traceroute 丢星不代表链路故障。
- 安全检查不要只依赖 ping；用真实业务端口验证。
- PMTUD 依赖 ICMP Too Big，拦截它会造成大包不通。

> [!TIP] ARP 表也会过期
> 长期不通信的邻居条目会被清除；重新解析造成的短暂丢包是正常的。

## 进阶：ARP 欺骗与防护

二层没有任何身份验证，这是 ARP 欺骗成立的全部原因：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：攻击者伪造 ARP 应答把流量引到自己这里">
<text class="th" x="380" y="28" text-anchor="middle">谁都可以说「网关的 MAC 是我」</text>
<rect class="b1" x="30" y="66" width="150" height="40" rx="8"/>
<text class="ts" x="105" y="86" text-anchor="middle" dominant-baseline="middle">主机 A</text>
<text class="ts" x="265" y="76" text-anchor="middle">谁是 10.0.0.1</text>
<line class="l" x1="180" y1="90" x2="348" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="350" y="66" width="150" height="40" rx="8"/>
<text class="ts" x="425" y="86" text-anchor="middle" dominant-baseline="middle">真网关</text>
<rect class="b4" x="350" y="126" width="150" height="40" rx="8"/>
<text class="ts" x="425" y="146" text-anchor="middle" dominant-baseline="middle">攻击者</text>
<line class="la" x1="350" y1="140" x2="182" y2="104" marker-end="url(#arr-a)"/>
<text class="ta" x="610" y="146" text-anchor="middle">抢先回一个假应答</text>
<text class="ta" x="380" y="202" text-anchor="middle">A 的 ARP 表被改写，之后所有出网流量都先到攻击者手里</text>
<rect class="bg" x="40" y="216" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="234" text-anchor="middle" dominant-baseline="middle">ARP 协议里没有任何签名或认证，收到就信，后到的覆盖先到的</text>
<text class="ts" x="380" y="254" text-anchor="middle" dominant-baseline="middle">甚至不用等请求，直接发免费 ARP 就能主动污染别人的表</text>
</svg>
<figcaption>图 3：这不是实现 bug，是协议设计年代就没考虑这件事</figcaption>
</figure>

**检测很简单，防护要靠别的层。**

检测：

```bash
# 看 ARP 表里有没有同一个 MAC 对应多个 IP，或者网关 MAC 变了
ip neigh show
arpwatch -i eth0        # 持续监控 MAC 变化并告警
```

防护手段按部署位置分三类：

| 位置 | 手段 | 实际效果 |
| --- | --- | --- |
| 主机 | 静态 ARP 绑定 | 有效，但运维成本高，设备一换就要改 |
| **交换机** | **DAI（动态 ARP 检测）** | **最有效**，在源头丢掉伪造的 ARP |
| 应用 | 全链路 TLS | 拦不住劫持，但能让劫持者看不到也改不了 |

**第二行是真正的解法。** 交换机配合 DHCP Snooping 建立「哪个端口对应哪个 IP 和 MAC」的绑定表，不符合的 ARP 直接丢弃。这从源头解决问题，而且对终端透明。

**第三行是现实中最可靠的兜底。** 即使流量被引到攻击者那里，全站 HTTPS 加上证书校验，攻击者既看不到内容也改不了——**他只能知道「A 在访问某个 IP」，这就是零信任思路的起点**：不假设网络内部是安全的，而是让每一跳都自己验证。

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
