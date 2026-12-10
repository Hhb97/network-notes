---
level: 基础
tags: [NAT, 防火墙, 端口转发, conntrack, 状态检测]
summary: NAT 与防火墙：地址转换如何影响连接、conntrack 表与超时，以及为什么"内网能出去、外网进不来"。
---

# NAT 与防火墙

> [!ABSTRACT] 一句话版本
> - NAT 改写源/目的地址或端口，让多台内网主机共享公网 IP。
> - 有状态防火墙按连接跟踪表放行回包；无状态规则只看单个包。
> - conntrack 表满或超时过短，会导致新建连接失败或长连接中断。

## 一、SNAT 与 DNAT

- **SNAT**：改源地址，常见于内网出网；
- **DNAT**：改目的地址，常用于端口转发与负载均衡；
- **MASQUERADE**：动态获取出口 IP 的 SNAT 特例。

转换时端口也可能改变（NAPT），这是最常见的家用路由模式。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：NAT 映射与防火墙状态检查通常发生在同一台网关上">
<text class="ts" x="380" y="24" text-anchor="middle">NAT 让内网可出网，防火墙让回包有依据</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">内网主机</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">私网 IP:Port</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">NAT 网关</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">改写地址/端口</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">conntrack</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">记录映射</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">防火墙</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">按状态放行</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">公网</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">目标服务</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">conntrack 表满 · 超时过短 · 对称 NAT 难穿透</text>
</svg>
<figcaption>图 1：NAT 映射与防火墙状态检查通常发生在同一台网关上</figcaption>
</figure>

## 二、conntrack

Linux 的 `nf_conntrack` 记录连接的五元组与状态：

```bash
conntrack -L | head
cat /proc/sys/net/netfilter/nf_conntrack_max
```

表满时新连接会被丢弃，日志出现 `table full, dropping packet`。

## 三、防火墙状态

| 状态 | 含义 |
| --- | --- |
| NEW | 首包，不属于已有连接 |
| ESTABLISHED | 属于已有连接 |
| RELATED | 关联连接（如 FTP 数据通道） |
| INVALID | 无法归类，通常丢弃 |

> [!NOTE] 回包为什么能进来
> 因为 conntrack 已记录这条连接，回包匹配 ESTABLISHED 被放行。

## 四、对称 NAT 与打洞

**锥形 NAT** 对同一个内网端口只分配一个外部端口，无论发往哪个目的地；**对称 NAT** 则为每个目的地址分配不同的外部端口。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：锥形 NAT 对所有目的地复用同一外部端口，对称 NAT 每个目的地换一个">
<text class="th" x="380" y="34" text-anchor="middle">锥形 NAT 能打洞，对称 NAT 不能</text>
<text class="ts" x="40" y="74" dominant-baseline="middle">锥形 NAT</text>
<rect class="b1" x="150" y="56" width="130" height="36" rx="8"/>
<text class="ts" x="215" y="74" text-anchor="middle" dominant-baseline="middle">内网 A:5000</text>
<line class="l" x1="280" y1="74" x2="320" y2="74" marker-end="url(#arr)"/>
<rect class="b2" x="320" y="56" width="160" height="36" rx="8"/>
<text class="tm" x="400" y="74" text-anchor="middle" dominant-baseline="middle">1.2.3.4:40001</text>
<text class="ts" x="500" y="74" dominant-baseline="middle">对任何目的地都用同一个端口</text>
<text class="ts" x="40" y="152" dominant-baseline="middle">对称 NAT</text>
<rect class="b1" x="150" y="134" width="130" height="36" rx="8"/>
<text class="ts" x="215" y="152" text-anchor="middle" dominant-baseline="middle">内网 A:5000</text>
<line class="la" x1="280" y1="146" x2="320" y2="130" marker-end="url(#arr-a)"/>
<line class="la" x1="280" y1="158" x2="320" y2="174" marker-end="url(#arr-a)"/>
<rect class="b4" x="320" y="112" width="160" height="36" rx="8"/>
<text class="tm" x="400" y="130" text-anchor="middle" dominant-baseline="middle">发给 X 用 40001</text>
<rect class="b4" x="320" y="156" width="160" height="36" rx="8"/>
<text class="tm" x="400" y="174" text-anchor="middle" dominant-baseline="middle">发给 Y 用 40002</text>
<text class="ts" x="500" y="152" dominant-baseline="middle">每个目的地一个新端口</text>
<rect class="bg" x="40" y="206" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="223" text-anchor="middle" dominant-baseline="middle">打洞要先从第三方得知对方的外部端口；对称 NAT 下这个端口对别人无效</text>
</svg>
<figcaption>图 2：能不能打洞，取决于外部端口是否对所有目的地一致</figcaption>
</figure>

UDP 打洞的前提是：A 通过第三方（STUN 服务器）得知 B 的外部地址端口，然后直接往那里发包。**对称 NAT 下这个前提不成立**——B 发给 STUN 时用的是端口 X，A 发给 B 时 B 的 NAT 会期待一个不同的端口，包直接被丢弃。

所以 P2P 应用的标准做法是：用 **STUN** 探测 NAT 类型并尝试打洞，打不通时退回 **TURN 中继**。中继保证可用性，代价是全部流量都要过服务器。

## 例子：查看 NAT 映射

```bash
# 看当前连接跟踪表
conntrack -L | head
# 看表项数和上限
cat /proc/sys/net/netfilter/nf_conntrack_count
cat /proc/sys/net/netfilter/nf_conntrack_max
```

```text
tcp 6 431999 ESTABLISHED src=10.0.0.5 dst=1.1.1.1 sport=51234 dport=443 \
    [UNREPLIED] src=1.1.1.1 dst=203.0.113.9 sport=443 dport=51234 mark=0 use=1
    ↑ 第一组是原始方向，第二组是回包要匹配的方向
```

**表项数是有上限的，而且撞上去的症状很突然：**

```text
nf_conntrack_max 默认 262144（随内存大小变）
每个表项约 300 字节 → 满表约 75 MB

表满之后：新连接被直接丢弃
dmesg 里出现 "nf_conntrack: table full, dropping packet"
```

**现象是「新连接建不上，已有连接正常」**——这个特征很有辨识度，因为大多数网络故障是两者一起坏。

算一下什么时候会满：

```text
每秒 5000 个新连接，TCP ESTABLISHED 超时 5 天（默认 432000 秒）
显然撑不住，但多数连接会正常关闭，进入 TIME_WAIT 只留 120 秒
实际占用 ≈ 5000 × 120 = 60 万
```

**60 万超过了默认的 26 万。** 两个方向处理：

```bash
# 加大上限（内存够的话）
sysctl -w net.netfilter.nf_conntrack_max=1048576

# 缩短已关闭连接的跟踪时间
sysctl -w net.netfilter.nf_conntrack_tcp_timeout_time_wait=30
```

更根本的做法是**让不需要跟踪的流量绕过 conntrack**：

```bash
# 对某些流量打 NOTRACK，比如纯转发的内网流量
iptables -t raw -A PREROUTING -s 10.0.0.0/8 -d 10.0.0.0/8 -j NOTRACK
```

**这条在高流量网关上收益很大**——conntrack 的开销不只是内存，每个包都要查表。

## 深化：conntrack 超时与长连接

- TCP 默认超时较长，UDP 与 ICMP 很短。
- UDP 长连接必须定期发保活包刷新映射。
- 高并发短连接场景要检查 conntrack_max 与哈希桶大小。

> [!TIP] 端口转发不等于暴露服务
> DNAT 只解决可达性，认证与权限仍应在应用层做。

## 进阶：NAT 对应用协议的影响

NAT 改的是地址和端口，但有些协议把地址写在了载荷里：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：协议把地址写进载荷时 NAT 会改不全">
<text class="th" x="380" y="28" text-anchor="middle">NAT 只改包头，改不到载荷里的地址</text>
<rect class="b2" x="30" y="66" width="200" height="44" rx="8"/>
<text class="ts" x="130" y="82" text-anchor="middle" dominant-baseline="middle">内网主机</text>
<text class="ts" x="130" y="100" text-anchor="middle" dominant-baseline="middle">10.0.0.5</text>
<line class="l" x1="230" y1="88" x2="258" y2="88" marker-end="url(#arr)"/>
<rect class="b3" x="260" y="66" width="200" height="44" rx="8"/>
<text class="ts" x="360" y="82" text-anchor="middle" dominant-baseline="middle">NAT 网关</text>
<text class="ts" x="360" y="100" text-anchor="middle" dominant-baseline="middle">包头改成 203.0.113.9</text>
<line class="l" x1="460" y1="88" x2="488" y2="88" marker-end="url(#arr)"/>
<rect class="b4" x="490" y="66" width="240" height="44" rx="8"/>
<text class="ts" x="610" y="82" text-anchor="middle" dominant-baseline="middle">对端收到</text>
<text class="ts" x="610" y="100" text-anchor="middle" dominant-baseline="middle">载荷里还写着 10.0.0.5</text>
<text class="ta" x="380" y="146" text-anchor="middle">对端按载荷里的地址回连，当然连不上</text>
<rect class="bg" x="40" y="162" width="680" height="100" rx="9"/>
<text class="th" x="380" y="182" text-anchor="middle">受影响的典型协议</text>
<text class="ts" x="380" y="206" text-anchor="middle">FTP 主动模式：PORT 命令里带的是内网地址和端口</text>
<text class="ts" x="380" y="228" text-anchor="middle">SIP 与 RTP：信令里协商的媒体地址同样是内网的</text>
<text class="ts" x="380" y="250" text-anchor="middle">所以要靠 ALG 去改载荷，或者让应用自己处理</text>
</svg>
<figcaption>图 3：把地址写进载荷的协议，都是在 NAT 普及之前设计的</figcaption>
</figure>

两类解法，各有各的问题：

**一、ALG（应用层网关）。** 让 NAT 设备认识这些协议，连载荷一起改。`nf_conntrack_ftp`、`nf_conntrack_sip` 就是干这个的。

```text
优点：应用无感知
缺点：加密之后就失效了（看不到载荷）
      而且 ALG 本身是常见的漏洞来源，很多环境干脆禁用
```

**二、让应用自己发现公网地址。** STUN 协议就是为此而生：客户端问一个外部服务器「你看到的我的地址是什么」，然后把那个地址写进信令。

```text
优点：不依赖中间设备，加密下也能用
缺点：对称型 NAT 下失效（不同目标用不同映射），要退回 TURN 中继
```

**WebRTC 的 ICE 框架把这两条路都走了一遍**：先试直连，不行试 STUN 打洞，再不行走 TURN 中继。三级降级，每一级成功率更高但成本也更高——**而这一整套复杂度，根源就是上图那个「载荷里的地址改不了」**。

## 常见坑

1. conntrack 表满却只加带宽
2. UDP 保活间隔大于 NAT 超时
3. 防火墙放行所有 NEW 包
4. 以为内网地址能被公网直接访问
5. 忽略对称 NAT 对 P2P 的影响

## 自测题

> [!QUESTION] SNAT 与 DNAT 的区别是什么？
> SNAT 改源地址，常用于内网出网；DNAT 改目的地址，常用于端口转发。

> [!QUESTION] 为什么内网能主动访问外网，外网却不能直接进来？
> NAT 建立映射并配合有状态防火墙，只有匹配已有连接的回包被放行。

> [!QUESTION] conntrack 表满会怎样？
> 新连接被丢弃，日志出现 table full；需要调大上限或缩短超时。

> [!QUESTION] 对称 NAT 为什么难打洞？
> 它为不同目的地址分配不同外部端口，双方无法预测对方映射后的地址端口。
