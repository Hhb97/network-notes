---
level: 进阶
tags: [tcpdump, Wireshark, 抓包, 过滤器, 故障定位]
summary: 用 tcpdump 与 Wireshark 定位网络问题：过滤语法、握手分析、重传与 RST 识别、以及抓包本身的影响。
---

# 抓包与故障定位

> [!ABSTRACT] 一句话版本
> - 抓包前先明确要验证的假设，否则会被海量数据包淹没。
> - 过滤器越早生效越好：抓包时用 BPF 过滤，显示时再用 Wireshark 表达式。
> - 重点看：握手是否完成、谁先发 RST、是否有重传与零窗口。

## 一、常用过滤

```bash
tcpdump -i eth0 -nn -s 0 -w cap.pcap host 10.0.0.5
tcpdump -i any -nn port 443
tcpdump -i any -nn 'tcp[tcpflags] & tcp-syn != 0'
```

`-nn` 禁用反向解析，避免抓包工具自己产生 DNS 流量。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从假设到证据的抓包流程">
<text class="ts" x="380" y="24" text-anchor="middle">抓包是取证，不是碰运气</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">明确假设</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">要验证什么</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">BPF 过滤</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">缩小范围</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">抓包文件</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">pcap</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">Wireshark</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">显示过滤</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">定位</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">重传/RST/窗口</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">先过滤再看 · 先握手再重传 · 注意抓包影响</text>
</svg>
<figcaption>图 1：从假设到证据的抓包流程</figcaption>
</figure>

## 二、Wireshark 显示过滤

```text
ip.addr == 10.0.0.5
tcp.flags.reset == 1
tcp.analysis.retransmission
http.request.method == "GET"
tls.handshake.type == 1
```

Wireshark 的 `tcp.analysis.*` 系列能快速标出重传、乱序与零窗口。

## 三、典型症状

| 现象 | 可能原因 |
| --- | --- |
| SYN 无响应 | 防火墙丢弃或主机不可达 |
| SYN-ACK 后 RST | 端口未监听或应用拒绝 |
| 大量重传 | 丢包或乱序 |
| 零窗口持续 | 接收方处理慢 |
| TLS 握手未完成 | 证书/SNI/协议不匹配 |

## 四、抓包的影响

抓包会占 CPU 与磁盘；高频场景要用 `-C`/`-W` 限制单文件大小与轮转数量，并用 `-s` 限制每包截取长度。

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：tcpdump 的抓包点在内核协议栈，看到的是加密后的密文">
<text class="th" x="380" y="34" text-anchor="middle">tcpdump 抓的是内核，不是网线</text>
<rect class="b1" x="40" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="115" y="86" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="115" y="106" text-anchor="middle" dominant-baseline="middle">明文</text>
<line class="l" x1="190" y1="93" x2="210" y2="93" marker-end="url(#arr)"/>
<rect class="b5" x="210" y="70" width="160" height="46" rx="9"/>
<text class="tb" x="290" y="86" text-anchor="middle" dominant-baseline="middle">TLS 加密</text>
<text class="ts" x="290" y="106" text-anchor="middle" dominant-baseline="middle">这之后是密文</text>
<line class="l" x1="370" y1="93" x2="390" y2="93" marker-end="url(#arr)"/>
<rect class="b3" x="390" y="70" width="160" height="46" rx="9"/>
<text class="tb" x="470" y="86" text-anchor="middle" dominant-baseline="middle">内核 TCP/IP</text>
<text class="ts" x="470" y="106" text-anchor="middle" dominant-baseline="middle">tcpdump 在这</text>
<line class="l" x1="550" y1="93" x2="570" y2="93" marker-end="url(#arr)"/>
<rect class="b" x="570" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="645" y="86" text-anchor="middle" dominant-baseline="middle">网卡</text>
<text class="ts" x="645" y="106" text-anchor="middle" dominant-baseline="middle">可能有卸载</text>
<line class="la" x1="470" y1="116" x2="470" y2="140" marker-end="url(#arr-a)"/>
<text class="ta" x="470" y="156" text-anchor="middle">抓包点</text>
<rect class="bg" x="40" y="172" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">所以抓到的 HTTPS 是密文；要看明文得在应用侧或导出会话密钥</text>
<text class="ts" x="380" y="210" text-anchor="middle" dominant-baseline="middle">网卡的 TSO/GRO 卸载会让抓到的包大小与线上实际不符</text>
</svg>
<figcaption>图 2：抓包位置决定了你能看到什么，也决定了你看不到什么</figcaption>
</figure>

抓包点在**内核协议栈**，这决定了两件事：

- **HTTPS 抓到的是密文**。要看明文得在应用侧打日志，或让客户端导出 `SSLKEYLOGFILE` 再给 Wireshark 解密；
- **本机抓包的包大小可能"失真"**。网卡的 TSO/GRO 卸载会把多个包合并后再交给内核，于是你会看到一个 60 KB 的"巨包"——线上实际发出的仍是一堆 MSS 大小的包。查 MTU 和分片问题时要注意这点，必要时临时关掉卸载：`ethtool -K eth0 gro off tso off`。

> [!CAUTION] 抓包本身可能改变时序
> 抓包和加日志都会让应用变慢，偶发竞态问题可能因此消失。必要时用交换机镜像端口或 tap 设备旁路抓，不干扰被测主机。

## 例子：判断连接为何失败

连接失败有三种包特征，抓一次就能分清：

```bash
sudo tcpdump -ni any host 10.0.0.5 and port 8080 -c 20
```

**情况一：收到 RST**

```text
10:00:01 IP A.51234 > B.8080: Flags [S], seq 100
10:00:01 IP B.8080 > A.51234: Flags [R.], seq 0, ack 101
```

对端明确拒绝：**端口没人监听**，或者有防火墙规则是 `REJECT`。失败很快，毫秒级。

**情况二：SYN 发出去没有任何回应**

```text
10:00:01 IP A.51234 > B.8080: Flags [S], seq 100
10:00:02 IP A.51234 > B.8080: Flags [S], seq 100      ← 重传
10:00:04 IP A.51234 > B.8080: Flags [S], seq 100      ← 再重传
```

包被**静默丢弃**：防火墙 `DROP`、路由不通、或者对端半连接队列满了。失败很慢，要等几次重传超时（默认约 130 秒）。

**情况三：收到 ICMP 不可达**

```text
10:00:01 IP A.51234 > B.8080: Flags [S], seq 100
10:00:01 IP R > A: ICMP host 10.0.0.5 unreachable - admin prohibited
```

路径上某台设备明确告知不通，通常是路由器的 ACL。

三者对照：

| 现象 | 原因 | 失败速度 |
| --- | --- | --- |
| RST | 端口没监听，或 REJECT | 立即 |
| 无响应，SYN 重传 | DROP，或路由不通 | 很慢，上百秒 |
| ICMP 不可达 | 路径上被 ACL 挡 | 立即 |

**「失败得快还是慢」本身就是一条线索**：秒级失败说明有人明确拒绝，长时间超时说明包掉进了黑洞——**后者更难查，因为没有任何一方留下记录**。

## 深化：保留上下文

- 记录抓包时间点、对端 IP、端口与相关日志。
- 用 `tcpdump -C 100 -W 10` 做滚动文件，防止磁盘打满。
- 生产抓包注意隐私：载荷里可能有用户数据。

> [!TIP] 学会看序号
> 用 Relative Sequence Number 更容易看出重传与缺口。

## 进阶：旁路抓包与时间戳

抓包的位置和时间戳精度，决定了能测出什么：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：在不同位置抓包所能观察到的延迟段不同">
<text class="th" x="380" y="28" text-anchor="middle">在哪里抓，决定了能看见哪一段</text>
<rect class="b1" x="30" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="86" text-anchor="middle" dominant-baseline="middle">应用</text>
<rect class="b2" x="190" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="260" y="86" text-anchor="middle" dominant-baseline="middle">内核协议栈</text>
<rect class="b3" x="350" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="420" y="86" text-anchor="middle" dominant-baseline="middle">网卡</text>
<rect class="b5" x="510" y="66" width="220" height="40" rx="8"/>
<text class="ts" x="620" y="86" text-anchor="middle" dominant-baseline="middle">交换机镜像口</text>
<line class="ld" x1="260" y1="106" x2="260" y2="132"/>
<text class="ts" x="260" y="148" text-anchor="middle">tcpdump 在这里</text>
<line class="ld" x1="620" y1="106" x2="620" y2="132"/>
<text class="ts" x="620" y="148" text-anchor="middle">旁路抓包在这里</text>
<text class="ta" x="380" y="186" text-anchor="middle">tcpdump 看不到网卡排队和驱动里的延迟，旁路看不到应用处理</text>
<rect class="bg" x="40" y="200" width="680" height="62" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">tcpdump 的时间戳是内核打的，受软中断调度影响，精度到微秒</text>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">网卡硬件时间戳精度到纳秒，但要网卡和驱动都支持</text>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">两边抓的包对不上时，先怀疑时钟不同步而不是丢包</text>
</svg>
<figcaption>图 3：抓包点选错，测出来的延迟里会混进你不关心的那一段</figcaption>
</figure>

**「两边抓的包对不上」这件事值得单独说。** 在客户端和服务端各抓一次，想算单向延迟，但两台机器的时钟差了几毫秒——算出来的单向延迟可能是负数。

```bash
# 先确认时钟同步状态
chronyc tracking      # 看 System time 的偏差
# 或
timedatectl status
```

**没有 PTP 级别的时钟同步，就不要试图算单向延迟**，只算 RTT（同一台机器上的两个时间戳相减，不受时钟偏差影响）。

抓包本身的几个实用技巧：

```bash
# 1 只抓包头，省磁盘也省 CPU（默认会抓整包）
tcpdump -ni eth0 -s 128 -w out.pcap

# 2 环形文件，长时间抓不撑爆磁盘
tcpdump -ni eth0 -C 100 -W 10 -w out.pcap      # 10 个 100 MB 文件轮转

# 3 复杂过滤尽量写在 BPF 里，别抓下来再过滤
tcpdump -ni eth0 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'
```

**第三条在高流量机器上是必须的。** BPF 过滤在内核里做，不匹配的包根本不会拷到用户态；抓下来再用 Wireshark 过滤，等于让机器多承担几个 Gbps 的拷贝——**而这本身就可能让你要查的那个性能问题变得更严重**。

## 常见坑

1. 全量抓包再慢慢找
2. 把 ping 不通都归为防火墙
3. 忽略零窗口的意义
4. 在生产长时间不限制地抓包
5. 忘记抓包会改变时序

## 自测题

> [!QUESTION] 为什么抓包要先设过滤条件？
> 减少无关流量与磁盘占用，让关键包更容易定位；BPF 过滤在内核层生效，效率最高。

> [!QUESTION] SYN-ACK 后收到 RST 通常说明什么？
> 目标端口未监听、应用主动拒绝，或负载均衡认为连接不合法。

> [!QUESTION] 大量重传说明什么？
> 链路丢包、乱序或接收端处理慢；需结合时间戳与序号判断。

> [!QUESTION] 抓包本身会带来什么影响？
> 占用 CPU 与磁盘，并可能改变时序，使偶发问题难以复现。
