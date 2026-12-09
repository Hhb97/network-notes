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

```text
1. 客户端发 SYN → 是否有 SYN-ACK？
   没有：防火墙/路由/主机问题
2. 有 SYN-ACK → 客户端是否回 ACK？
   没有：客户端应用或内核问题
3. 服务端是否回 RST？
   是：端口未监听或应用拒绝
4. TLS 阶段是否完成 ClientHello/ServerHello？
   否：证书、SNI、协议版本问题
```

## 深化：保留上下文

- 记录抓包时间点、对端 IP、端口与相关日志。
- 用 `tcpdump -C 100 -W 10` 做滚动文件，防止磁盘打满。
- 生产抓包注意隐私：载荷里可能有用户数据。

> [!TIP] 学会看序号
> 用 Relative Sequence Number 更容易看出重传与缺口。

## 进阶：旁路抓包与时间戳

在高速链路直连抓包会丢包，影响判断。可以用交换机端口镜像（SPAN）或网络分路器（TAP）旁路抓包。

另外，确保抓包主机时间同步（NTP/PTP），否则跨设备关联日志会出现时间错位。分析双向流时，以包内序号和 ACK 为主，不要只依赖时间戳。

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
