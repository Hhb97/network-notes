---
level: 基础
tags: [学习路线, 工具, ping, traceroute, Wireshark]
summary: 计算机网络学习路线与工具箱：先建立分层模型，再用 ping、traceroute、ss、tcpdump 和 Wireshark 把协议变成可见现象。
---

# 学习路线与工具准备

> [!ABSTRACT] 一句话版本
> - 学网络最有效的方式是「先看现象，再读协议」：抓一个包，比背十遍首部字段有用。
> - 路线按分层走：链路 → 网络 → 传输 → 应用 → 安全与排障，每层都配一个可观察的实验。
> - 常用工具分为三类：连通性（ping/traceroute）、状态（ss/ip）、抓包（tcpdump/Wireshark）。

## 一、五个阶段

| 阶段 | 主题 | 实验 |
| --- | --- | --- |
| ① 链路 | 以太网、MAC、交换 | `arp -a` 看邻居表 |
| ② 网络 | IP、子网、路由 | `ip route` 看路由表 |
| ③ 传输 | TCP/UDP、状态机 | `ss -tanp` 看连接状态 |
| ④ 应用 | DNS、HTTP、TLS | `dig` + `curl -v` |
| ⑤ 工程 | 抓包、性能、安全 | `tcpdump` + Wireshark |

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：五个阶段，每阶段都配一个可观察实验">
<text class="ts" x="380" y="24" text-anchor="middle">先观察现象，再解释协议</text>
<rect class="b1" x="25" y="64" width="135" height="46" rx="9"/>
<rect class="b2" x="185" y="64" width="135" height="46" rx="9"/>
<rect class="b3" x="345" y="64" width="135" height="46" rx="9"/>
<rect class="b5" x="505" y="64" width="110" height="46" rx="9"/>
<rect class="b1" x="640" y="64" width="95" height="46" rx="9"/>
<line class="l" x1="160" y1="87" x2="185" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="87" x2="345" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="87" x2="505" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="615" y1="87" x2="640" y2="87" marker-end="url(#arr)"/>
<text class="ts" x="92" y="78" text-anchor="middle" dominant-baseline="middle">① 链路</text>
<text class="ts" x="92" y="97" text-anchor="middle" dominant-baseline="middle">MAC / 交换</text>
<text class="ts" x="252" y="78" text-anchor="middle" dominant-baseline="middle">② 网络</text>
<text class="ts" x="252" y="97" text-anchor="middle" dominant-baseline="middle">IP / 路由</text>
<text class="ts" x="412" y="78" text-anchor="middle" dominant-baseline="middle">③ 传输</text>
<text class="ts" x="412" y="97" text-anchor="middle" dominant-baseline="middle">TCP / UDP</text>
<text class="ts" x="560" y="78" text-anchor="middle" dominant-baseline="middle">④ 应用</text>
<text class="ts" x="560" y="97" text-anchor="middle" dominant-baseline="middle">DNS / HTTP</text>
<text class="ts" x="687" y="78" text-anchor="middle" dominant-baseline="middle">⑤ 工程</text>
<text class="ts" x="687" y="97" text-anchor="middle" dominant-baseline="middle">抓包 / 安全</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">连通性 · 状态 · 抓包，三类工具缺一不可</text>
</svg>
<figcaption>图 1：五个阶段，每阶段都配一个可观察实验</figcaption>
</figure>

## 二、工具箱

- **连通性**：`ping`（ICMP）、`traceroute`（TTL 递增）；
- **地址与路由**：`ip addr`、`ip route`、`arp -a`；
- **连接状态**：`ss -tanp`（比 netstat 快）；
- **抓包**：`tcpdump -i any -nn` 或 Wireshark 图形界面。

<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：常用排查工具按协议层次对应">
<text class="th" x="380" y="34" text-anchor="middle">工具按层次对号入座</text>
<rect class="b1" x="40" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="105" y="86" text-anchor="middle" dominant-baseline="middle">物理/链路</text>
<text class="ts" x="105" y="106" text-anchor="middle" dominant-baseline="middle">ip link, ethtool</text>
<rect class="b2" x="185" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="250" y="86" text-anchor="middle" dominant-baseline="middle">网络层</text>
<text class="ts" x="250" y="106" text-anchor="middle" dominant-baseline="middle">ping, traceroute</text>
<rect class="b3" x="330" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="395" y="86" text-anchor="middle" dominant-baseline="middle">传输层</text>
<text class="ts" x="395" y="106" text-anchor="middle" dominant-baseline="middle">ss, nc</text>
<rect class="b5" x="475" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="540" y="86" text-anchor="middle" dominant-baseline="middle">应用层</text>
<text class="ts" x="540" y="106" text-anchor="middle" dominant-baseline="middle">curl, dig</text>
<rect class="b4" x="620" y="70" width="110" height="46" rx="9"/>
<text class="tb" x="675" y="86" text-anchor="middle" dominant-baseline="middle">全栈</text>
<text class="ts" x="675" y="106" text-anchor="middle" dominant-baseline="middle">tcpdump</text>
<rect class="bg" x="40" y="140" width="680" height="66" rx="9"/>
<text class="ts" x="380" y="158" text-anchor="middle" dominant-baseline="middle">排查从下往上：先确认链路和路由，再看端口，最后看应用协议</text>
<text class="ts" x="380" y="180" text-anchor="middle" dominant-baseline="middle">跳着查最容易白费功夫——应用报错往往只是下层问题的表象</text>
<text class="ts" x="380" y="200" text-anchor="middle" dominant-baseline="middle">tcpdump 能看全栈，但它回答「发生了什么」，不回答「该从哪查」</text>
</svg>
<figcaption>图 2：先定位在哪一层，再选工具，比记一堆命令有用</figcaption>
</figure>

**工具不是越多越好，关键是知道每个工具看的是哪一层。** 排查顺序永远是从下往上：先确认链路和路由通，再看端口，最后才看应用协议。跳着查最容易白费功夫——应用报的错往往只是下层问题的表象。

> [!TIP] 先学过滤器
> `tcpdump host 1.1.1.1 and port 53` 比在全量包里翻找高效得多。

## 三、学习顺序建议

不要从 OSI 七层的背诵开始。先回答三个实际问题：

1. 数据怎么从一台机器到另一台（链路 + IP）；
2. 两条连接怎么互不干扰（端口 + TCP）；
3. 为什么有时慢、有时断（拥塞、超时、NAT）。

带着问题回头看分层，模型自然就记住了。

## 例子：一次最小实验

三条命令，把四层全部看一遍：

```bash
# 1 应用层：看请求和响应的头
curl -v https://example.com/ 2>&1 | head -30

# 2 传输层：看连接状态与重传
ss -tin dst example.com

# 3 网络层与链路层：看真实的包
sudo tcpdump -ni any host example.com -c 20 -v
```

一次完整请求在 tcpdump 里大致是这样：

```text
IP A.51234 > B.443: Flags [S],  seq 100        三次握手
IP B.443 > A.51234: Flags [S.], seq 300, ack 101
IP A.51234 > B.443: Flags [.],  ack 301
IP A.51234 > B.443: Flags [P.], length 517     TLS ClientHello
IP B.443 > A.51234: Flags [P.], length 2831    证书链
...
IP A.51234 > B.443: Flags [P.], length 230     加密后的 HTTP 请求
IP B.443 > A.51234: Flags [P.], length 1448    响应，被分成多个段
IP A.51234 > B.443: Flags [F.]                 四次挥手
```

**三个一眼就能看出来的事实：**

- **HTTP 在抓包里是看不见的**，因为它在 TLS 里面。能看见的只有「有一个 230 字节的加密载荷」。
- **一次 HTTPS 请求在真正发数据之前，已经来回了四五趟**：三次握手一趟，TLS 握手两趟。RTT 100 ms 的链路上，这就是 400 ms 还没开始传数据。
- **响应被切成 1448 字节一段**，这个数是 MTU 1500 减去 IP 头 20 和 TCP 头 32（带选项）算出来的。

**这三件事后面每一章都会再碰到**，所以第一次就该亲手看一遍，而不是只看图。

## 深化：把每条命令的输出存成笔记

- 把 `ip route`、`ss -tanp`、一次抓包结果贴进笔记，复习时比文字描述直观。
- 抓包时先记时间点和过滤条件，否则事后无法复现。
- 实验环境用容器或虚拟机，避免在自己主力机上乱改网络配置。

> [!TIP] 工具不是目的
> 能解释 `ping` 通但 HTTP 打不开的原因，才算真正理解分层。

## 进阶：分层模型的局限

七层模型是教学工具，真实协议栈对不上它：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：OSI 七层模型与真实协议栈的对应关系并不整齐">
<text class="th" x="380" y="28" text-anchor="middle">模型很整齐，真实协议并不</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">模型里</text>
<text class="ts" x="195" y="104" text-anchor="middle">每层只和相邻层说话</text>
<text class="ts" x="195" y="128" text-anchor="middle">每层职责互不重叠</text>
<text class="ts" x="195" y="152" text-anchor="middle">换一层不影响别层</text>
<text class="ta" x="195" y="180" text-anchor="middle">便于教学和讨论</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">现实中</text>
<text class="ts" x="565" y="104" text-anchor="middle">TLS 卡在四层和七层之间</text>
<text class="ts" x="565" y="128" text-anchor="middle">QUIC 把传输层搬进了用户态</text>
<text class="ts" x="565" y="152" text-anchor="middle">NAT 改四层端口，却在三层设备上</text>
<text class="ta" x="565" y="180" text-anchor="middle">跨层是常态，不是例外</text>
<text class="ta" x="380" y="226" text-anchor="middle">所以「这属于第几层」这个问题，常常没有标准答案</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">分层的真正价值是「排查时能分段」，不是给协议归类</text>
</svg>
<figcaption>图 3：模型用来切分问题，不是用来给协议发身份证</figcaption>
</figure>

**分层在排查时的价值是实打实的**，因为它提供了一套二分法：

```text
能 ping 通吗         → 三层通不通
能 telnet 到端口吗   → 四层通不通
curl 返回什么        → 七层通不通
```

三步定位到哪一段出问题，比从头猜快得多。这才是该记住分层的理由。

但**把分层当成教条就会出错**，几个常见的例子：

- **「TLS 是第几层」没有意义。** 它既做握手协商（像会话层）又做加密（像表示层），还直接坐在 TCP 上（像应用层）。实际讨论时说「在 TCP 之上、HTTP 之下」就足够清楚。
- **QUIC 更彻底。** 它把可靠传输、拥塞控制、加密全都放进了 UDP 载荷里，跑在用户态。按模型它是应用层，按职责它是传输层——**而这个分歧完全不影响任何工程决策**。
- **中间盒子天天跨层。** NAT 网关改 IP 也改端口，负载均衡器读 HTTP 头来决定往哪转发。它们的存在本身就说明「每层只和相邻层说话」在现实中不成立。

## 常见坑

1. 只会背 OSI 七层名
2. 在主力机上随意改路由表
3. 抓包不设过滤条件直接淹没
4. 不记录实验时间与环境
5. 只看教程不做实验

## 自测题

> [!QUESTION] 学习计算机网络推荐的顺序是什么？
> 链路 → 网络 → 传输 → 应用 → 安全与排障；每阶段配一个可观察实验。

> [!QUESTION] 常用网络工具分哪三类？
> 连通性（ping/traceroute）、状态（ip/ss/arp）、抓包（tcpdump/Wireshark）。

> [!QUESTION] 为什么建议先抓包再读协议？
> 真实包里的字段、顺序与时序比静态定义更容易理解，也更容易记住。

> [!QUESTION] 做网络实验要注意什么？
> 在隔离环境（容器/虚拟机）进行，记录时间点、过滤条件和环境，便于复现。
