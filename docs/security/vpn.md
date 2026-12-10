---
level: 进阶
tags: [VPN, 零信任, 隧道, 加密, WireGuard]
summary: VPN 与零信任基础：隧道封装、加密与身份认证，WireGuard/IPSec 的差异，以及为什么 VPN 不等于内网安全。
---

# 零信任与 VPN 基础

> [!ABSTRACT] 一句话版本
> - VPN 在不安全网络上建立加密隧道，把远端主机逻辑上接入私有网络。
> - IPSec 工作在网络层，WireGuard 更轻量，TLS VPN 则基于应用/传输层。
> - 零信任不信任网络位置，每次访问都验证身份与设备状态。

## 一、隧道与加密

隧道 = 把原包封装进另一个包。常见模式：

- **传输模式**：只加密载荷；
- **隧道模式**：加密整个 IP 包，再加新 IP 头。

加密提供机密性与完整性，身份认证决定「谁可以接入」。

<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 1：隧道把原始 IP 包整个封装进外层包的载荷">
<text class="th" x="380" y="34" text-anchor="middle">隧道：把原始包整个塞进新包的载荷里</text>
<rect class="b3" x="40" y="60" width="150" height="40" rx="8"/>
<text class="ts" x="115" y="74" text-anchor="middle" dominant-baseline="middle">外层 IP 头</text>
<text class="ts" x="115" y="90" text-anchor="middle" dominant-baseline="middle">公网地址</text>
<rect class="b3" x="200" y="60" width="150" height="40" rx="8"/>
<text class="ts" x="275" y="74" text-anchor="middle" dominant-baseline="middle">隧道头</text>
<text class="ts" x="275" y="90" text-anchor="middle" dominant-baseline="middle">WireGuard/ESP</text>
<rect class="b1" x="360" y="60" width="160" height="40" rx="8"/>
<text class="ts" x="440" y="74" text-anchor="middle" dominant-baseline="middle">原始 IP 头</text>
<text class="ts" x="440" y="90" text-anchor="middle" dominant-baseline="middle">私网地址</text>
<rect class="b2" x="530" y="60" width="190" height="40" rx="8"/>
<text class="ts" x="625" y="74" text-anchor="middle" dominant-baseline="middle">原始载荷</text>
<text class="ts" x="625" y="90" text-anchor="middle" dominant-baseline="middle">加密后不可见</text>
<rect class="bg" x="40" y="118" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="138" text-anchor="middle" dominant-baseline="middle">外层按公网路由转发，内层地址只在隧道两端可见</text>
<text class="ts" x="380" y="160" text-anchor="middle" dominant-baseline="middle">MTU 要减去隧道开销，否则大包被分片或直接丢弃</text>
</svg>
<figcaption>图 1：多出来的那几十字节，就是隧道 MTU 问题的根源</figcaption>
</figure>

> [!WARNING] 隧道一定要重算 MTU
> 外层头占掉几十字节，内层能用的就少了那么多。WireGuard 约 60 字节、IPSec 约 50～70 字节，所以隧道内接口常配 1420 或更小。不改的后果很典型：**小包都通，大包不通**——ping 正常、SSH 能登但敲命令卡住、网页打开一半。
> 更糟的是如果路径上的 ICMP "Packet Too Big" 被防火墙拦了，PMTUD 失效，连报错都没有。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：VPN 解决接入加密，零信任继续管访问授权">
<text class="ts" x="380" y="24" text-anchor="middle">连上 VPN 不等于可信</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">客户端</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">身份认证</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">隧道封装</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">加密/完整性</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">网关</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">策略检查</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">微分段</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">最小权限</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">持续评估</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">隧道加密 · 身份认证 · 微分段 · 持续评估</text>
</svg>
<figcaption>图 2：VPN 解决接入加密，零信任继续管访问授权</figcaption>
</figure>

## 二、常见方案

| 方案 | 层次 | 特点 |
| --- | --- | --- |
| IPSec | 网络层 | 功能全、配置复杂 |
| WireGuard | 网络层 | 代码小、握手快、密钥明确 |
| OpenVPN | 传输/应用层 | 穿透性好、部署灵活 |
| TLS VPN | 应用层 | 借 HTTPS 端口穿透 |

## 三、零信任的核心变化

- 从「内网可信」变成「默认不信任」；
- 从「一次登录长期有效」变成「持续评估」；
- 从「网段级授权」变成「应用级最小权限」。

> [!NOTE] VPN 不是零信任
> VPN 只解决加密接入；接入后仍可横向访问内网，这是零信任要消除的问题。

## 四、部署注意

- MTU：封装会减小可用 MTU，需调 MSS 或开启 PMTUD；
- DNS：防止 DNS 泄漏，确保查询也走隧道；
- 密钥轮换：长期静态密钥风险高，要有轮换机制。

## 例子：检测 MTU 问题

隧道一层层套下来，MTU 是递减的：

```text
物理链路                           1500
减 IP 头 20 + UDP 头 8             1472
减 WireGuard 头 32                 1440   ← 隧道内的 MTU
再跑一层 TCP（IP 20 + TCP 20）     1400   ← 应用能用的 MSS
```

IPsec 更狠，ESP 加上认证和填充通常要 50 到 70 字节，隧道内 MTU 只剩 1400 左右。

**检测方法还是二分 ping，但要在隧道内做：**

```bash
# 隧道接口上测，-M do 禁止分片
ping -M do -s 1412 -I wg0 10.8.0.1    # 1412 + 28 = 1440，应该通
ping -M do -s 1413 -I wg0 10.8.0.1    # 应该报 Frag needed
```

**典型症状和前面物理层那一页说的一样**，但在 VPN 场景下更常见：

```text
ping 通、SSH 登录正常、小网页能打开
但 git clone 卡住、大文件下载到几 MB 就停、HTTPS 握手偶尔失败
```

**修法有三个层次，从治标到治本：**

```bash
# 1 直接把隧道接口 MTU 调对
ip link set wg0 mtu 1420

# 2 在网关上钳制 MSS（最通用，对所有经过的 TCP 流量生效）
iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN \
  -o wg0 -j TCPMSS --clamp-mss-to-pmtu

# 3 确保 ICMP「需要分片」能通过（让 PMTUD 自己工作）
iptables -A INPUT -p icmp --icmp-type fragmentation-needed -j ACCEPT
```

**第三条最该做但最常被漏。** 很多人为了「安全」把 ICMP 全禁了，结果 PMTUD 彻底失灵——**而 PMTUD 失灵的表现恰恰是「大包静默消失」，查起来极其费劲**。

## 深化：MTU 是最常见的坑

- 隧道封装后可用 MTU 变小，表现是网页小包通、大包卡住。
- 降低隧道接口 MTU 或启用 MSS Clamping。
- 同时检查 ICMP Too Big 是否被防火墙拦截。

> [!TIP] 密钥管理比算法更重要
> 再强的算法也挡不住泄露的长期密钥。

## 进阶：密钥轮换与前向保密

前向保密的意思很具体：**今天的密钥泄露，不能解开昨天的流量**。

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：有无前向保密时长期密钥泄露的影响范围">
<text class="th" x="380" y="28" text-anchor="middle">长期密钥泄露，能解开多少历史流量</text>
<rect class="b4" x="30" y="56" width="330" height="128" rx="10"/>
<text class="th" x="195" y="78" text-anchor="middle">没有前向保密</text>
<text class="ts" x="195" y="106" text-anchor="middle">会话密钥用服务器私钥加密传输</text>
<text class="ts" x="195" y="130" text-anchor="middle">拿到私钥就能解开录下来的一切</text>
<text class="ta" x="195" y="160" text-anchor="middle">影响范围：全部历史流量</text>
<rect class="b2" x="400" y="56" width="330" height="128" rx="10"/>
<text class="th" x="565" y="78" text-anchor="middle">有前向保密</text>
<text class="ts" x="565" y="106" text-anchor="middle">每次握手临时协商一对密钥</text>
<text class="ts" x="565" y="130" text-anchor="middle">用完即弃，私钥解不开</text>
<text class="ta" x="565" y="160" text-anchor="middle">影响范围：只有未来的新连接</text>
<text class="ta" x="380" y="206" text-anchor="middle">代价是每次握手多一次密钥交换计算</text>
<rect class="bg" x="40" y="220" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">TLS 1.3 干脆删掉了所有不提供前向保密的密钥交换方式</text>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">所以用上 1.3 就自动有了，不需要额外配置</text>
</svg>
<figcaption>图 3：攻击者可以先录下流量，等几年后再拿到私钥——这才是威胁模型</figcaption>
</figure>

**「先录后解」这个威胁模型听起来遥远，但它正在变得现实**：量子计算对现有公钥算法的威胁，意味着今天录下的流量可能在十年后被解开。这也是后量子密码迁移被推动的直接原因。

前向保密只解决了一半问题，另一半是**会话票据**：

```text
TLS 会话恢复用的票据，是用一个长期的「票据密钥」加密的
这个密钥如果几个月不换，拿到它就能解开这段时间所有恢复的会话
→ 前向保密被票据破坏了
```

所以要配轮换：

```nginx
ssl_session_ticket_key /etc/nginx/ticket.key;   # 多机共享
# 并用定时任务每小时生成新的、保留两三份旧的
```

**多机部署时这件事特别容易做错**：每台机器各自生成票据密钥，结果客户端在机器 A 拿的票据到机器 B 用不了，恢复率接近零，全部退回完整握手。**现象是「TLS 握手比预期慢很多」，而监控上一切正常。**

VPN 这边同理。WireGuard 每两分钟重新协商一次会话密钥，IPsec 靠 IKE 的重协商周期——**这个周期要和「一次泄露能影响多久」直接对应着来设**。

## 常见坑

1. 认为 VPN 等于零信任
2. 忽略封装后的 MTU 变化
3. DNS 查询泄漏到公网
4. 长期不轮换密钥
5. 接入后允许无限制横向访问

## 自测题

> [!QUESTION] VPN 隧道解决了什么？
> 在不安全网络上提供加密与完整性保护，并把远端主机逻辑接入私有网络。

> [!QUESTION] WireGuard 与 IPSec 的主要差异是什么？
> WireGuard 代码更精简、握手更快、密钥模型明确；IPSec 功能更全但配置复杂。

> [!QUESTION] 零信任与传统 VPN 的核心区别是什么？
> 零信任不信任网络位置，每次访问都验证身份与设备并做最小权限授权；VPN 只负责加密接入。

> [!QUESTION] VPN 环境为什么容易大包不通？
> 隧道封装减小有效 MTU；若 PMTUD 的 ICMP Too Big 被拦截，就会出现小包通大包卡。
