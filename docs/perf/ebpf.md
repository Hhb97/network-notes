---
level: 深入
tags: [eBPF, 可观测, tcpdump, 内核, 追踪]
summary: eBPF 与网络观测：在内核里安全地采集连接、重传与延迟数据，弥补抓包与日志的盲区。
---

# eBPF 与网络观测

> [!ABSTRACT] 一句话版本
> - eBPF 让自定义程序在内核指定钩子安全运行，无需改内核源码。
> - 网络观测常用 hook：socket、kprobe、tracepoint 与 XDP。
> - 它补的是「全量、低开销、带上下文」的观测，而不是替代抓包。

## 一、能看什么

- 连接建立/关闭与失败原因；
- 重传、乱序、RTT、丢包位置；
- 每个 socket 的字节数与延迟；
- DNS 查询耗时与错误。

这些指标可按进程、容器、服务标签聚合，这是传统 tcpdump 很难做到的。

<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 1：eBPF 可以挂在多个层次，而 tcpdump 只能在协议栈一处抓包">
<text class="th" x="380" y="34" text-anchor="middle">eBPF 能挂在哪，tcpdump 只能看一处</text>
<rect class="b1" x="40" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="105" y="86" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="105" y="106" text-anchor="middle" dominant-baseline="middle">syscall</text>
<rect class="b2" x="190" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="265" y="86" text-anchor="middle" dominant-baseline="middle">socket 层</text>
<text class="ts" x="265" y="106" text-anchor="middle" dominant-baseline="middle">按进程聚合</text>
<text class="ts" x="435" y="60" text-anchor="middle">tcpdump 只在这里</text>
<rect class="b3" x="360" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="435" y="86" text-anchor="middle" dominant-baseline="middle">TCP/IP 栈</text>
<text class="ts" x="435" y="106" text-anchor="middle" dominant-baseline="middle">重传 / RTT</text>
<rect class="b5" x="530" y="70" width="190" height="46" rx="9"/>
<text class="tb" x="625" y="86" text-anchor="middle" dominant-baseline="middle">网卡驱动 XDP</text>
<text class="ts" x="625" y="106" text-anchor="middle" dominant-baseline="middle">最早的丢弃点</text>
<line class="la" x1="265" y1="116" x2="265" y2="140" marker-end="url(#arr-a)"/>
<line class="la" x1="435" y1="116" x2="435" y2="140" marker-end="url(#arr-a)"/>
<line class="la" x1="625" y1="116" x2="625" y2="140" marker-end="url(#arr-a)"/>
<text class="ta" x="435" y="158" text-anchor="middle">eBPF 这三处都能挂</text>
<rect class="bg" x="40" y="172" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">eBPF 能按进程、容器、服务标签聚合，tcpdump 只有五元组</text>
<text class="ts" x="380" y="210" text-anchor="middle" dominant-baseline="middle">代价是需要较新内核；先用 bcc / bpftrace 的现成工具，别一上来自己写</text>
</svg>
<figcaption>图 1：挂载点越靠上，越知道"是谁"；越靠下，越知道"丢在哪"</figcaption>
</figure>

差别的根源是**挂载位置**：tcpdump 只能在协议栈一处抓包，拿到的是五元组；eBPF 可以挂在 socket 层（知道是哪个进程、哪个容器）、协议栈（看重传和 RTT）、乃至网卡驱动的 XDP（在最早的位置丢弃）。

所以它能回答 tcpdump 回答不了的问题，比如「**哪个容器**在疯狂重连」——这在共享宿主机、几百个容器的环境里几乎是唯一可行的办法。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：eBPF 从内核事件到可观测指标的链路">
<text class="ts" x="380" y="24" text-anchor="middle">eBPF 让网络观测进入进程上下文</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">内核 Hook</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">socket/kprobe</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">eBPF 程序</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">安全沙箱</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">聚合</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">按进程/服务</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">指标/事件</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">低开销输出</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">诊断</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">重连/重传</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">内核 Hook · 沙箱程序 · 聚合输出 · 权限控制</text>
</svg>
<figcaption>图 2：eBPF 从内核事件到可观测指标的链路</figcaption>
</figure>

## 二、常用工具

| 工具 | 用途 |
| --- | --- |
| bpftrace | 单行脚本快速观测 |
| bcc | Python 工具集（tcpconnect、tcpretrans） |
| cilium/ebpf | Go 生态库 |
| pixie/parca | 平台化观测 |

> [!NOTE] 需要权限与内核支持
> 通常需要 CAP_BPF/CAP_PERFMON 或 root，且内核版本要足够新。

## 三、典型用法

```bash
tcpconnect.bt       # 追踪 connect 调用与失败
tcpretrans.bt       # 追踪 TCP 重传
tcplife.bt          # 连接生命周期与字节数
```

输出可以直接关联 PID 与进程名，适合定位「哪个服务在疯狂重连」。

## 四、成本与风险

- eBPF 程序有指令与内存限制，但仍有 CPU 开销；
- 高频事件要采样或聚合后再输出；
- 生产环境先短时验证，再长期常驻。

## 例子：定位疯狂重连

现象：某服务的连接数曲线锯齿状抖动，但日志里什么都没有。用 bcc 工具直接看谁在建连：

```bash
# 每建立一条 TCP 连接打一行，带进程名
tcpconnect -t
```

```text
TIME     PID    COMM        SADDR          DADDR          DPORT
0.000    8821   java        10.0.1.5       10.0.2.9       6379
0.021    8821   java        10.0.1.5       10.0.2.9       6379
0.043    8821   java        10.0.1.5       10.0.2.9       6379
...
```

**每 20 毫秒一条，也就是每秒 50 次新连接——而目标是 Redis，本该用连接池。**

顺着查下去：

```bash
# 看是不是对端在断
tcpaccept -t                # 对端视角：谁在连进来
tcpretrans                  # 有没有重传
tcplife                     # 每条连接活了多久
```

`tcplife` 给出了决定性证据：

```text
PID   COMM  LADDR     LPORT RADDR     RPORT TX_KB RX_KB MS
8821  java  10.0.1.5  51234 10.0.2.9  6379     0     0  1.2
8821  java  10.0.1.5  51236 10.0.2.9  6379     0     0  1.1
```

**连接只活了 1 毫秒，而且一个字节都没传。** 这排除了「连上去发完就关」，指向连接池配置——池子大小是 0 或者校验逻辑每次都新建连接。

**eBPF 工具在这里的价值，是它看到了应用日志里没有的东西。** 应用层只知道「我调用了 Redis」，不知道底下建了多少条连接。而 `netstat` 这类工具只能看到某个瞬间的快照，这种毫秒级建连关连的模式根本抓不到。

几个常用工具的分工：

| 工具 | 回答什么 |
| --- | --- |
| `tcpconnect` | 谁在主动建连，建到哪 |
| `tcpaccept` | 谁在连进来 |
| **`tcplife`** | **每条连接活了多久、传了多少** |
| `tcpretrans` | 哪些连接在重传 |
| `tcpdrop` | 内核在哪一行代码丢了包 |

## 深化：观测与抓包互补

- 抓包看到线上的字节，eBPF 看到本机进程与内核发生了什么。
- 跨设备问题仍要抓包；本机问题优先 eBPF。
- 两者时间要同步，才能串起完整链路。

> [!TIP] 生产要克制
> 长期常驻的 eBPF 程序要做开销评估与开关，避免影响业务。

## 进阶：XDP 与包处理

eBPF 能挂在内核网络路径的多个位置，挂得越早开销越小、能做的越少：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：eBPF 在网络路径上的几个挂载点及其能力差异">
<text class="th" x="380" y="28" text-anchor="middle">挂在哪一段，决定了开销和能力</text>
<rect class="b2" x="30" y="66" width="150" height="44" rx="8"/>
<text class="ts" x="105" y="82" text-anchor="middle" dominant-baseline="middle">XDP</text>
<text class="ts" x="105" y="100" text-anchor="middle" dominant-baseline="middle">驱动收包处</text>
<line class="l" x1="180" y1="88" x2="208" y2="88" marker-end="url(#arr)"/>
<rect class="b3" x="210" y="66" width="150" height="44" rx="8"/>
<text class="ts" x="285" y="82" text-anchor="middle" dominant-baseline="middle">TC</text>
<text class="ts" x="285" y="100" text-anchor="middle" dominant-baseline="middle">流量控制层</text>
<line class="l" x1="360" y1="88" x2="388" y2="88" marker-end="url(#arr)"/>
<rect class="b1" x="390" y="66" width="150" height="44" rx="8"/>
<text class="ts" x="465" y="82" text-anchor="middle" dominant-baseline="middle">协议栈</text>
<text class="ts" x="465" y="100" text-anchor="middle" dominant-baseline="middle">完整处理</text>
<line class="l" x1="540" y1="88" x2="568" y2="88" marker-end="url(#arr)"/>
<rect class="b5" x="570" y="66" width="160" height="44" rx="8"/>
<text class="ts" x="650" y="82" text-anchor="middle" dominant-baseline="middle">socket</text>
<text class="ts" x="650" y="100" text-anchor="middle" dominant-baseline="middle">应用可见</text>
<text class="ts" x="105" y="138" text-anchor="middle">最快，还没分配 skb</text>
<text class="ts" x="285" y="138" text-anchor="middle">有 skb，能改能重定向</text>
<text class="ts" x="465" y="138" text-anchor="middle">能看连接状态</text>
<text class="ts" x="650" y="138" text-anchor="middle">能看到应用上下文</text>
<text class="ta" x="380" y="180" text-anchor="middle">XDP 每秒能处理上千万包，但它连这个包属于哪条连接都不知道</text>
<rect class="bg" x="40" y="196" width="680" height="78" rx="9"/>
<text class="th" x="380" y="216" text-anchor="middle">所以用途是分开的</text>
<text class="ts" x="380" y="240" text-anchor="middle">XDP 做抗 DDoS 和负载均衡：按包头特征快速丢弃或转发</text>
<text class="ts" x="380" y="262" text-anchor="middle">TC 和 socket 层做策略与观测：需要连接状态和进程信息</text>
</svg>
<figcaption>图 3：性能和信息量成反比，这在整条路径上都成立</figcaption>
</figure>

**XDP 的性能来自「什么都还没做」**：包刚从网卡 DMA 进来，内核还没分配 `sk_buff`（那是每个包几百字节的内存分配加初始化）。在这里丢包，成本接近零。

```text
普通 iptables 丢包     约 1 到 2 Mpps
XDP 丢包               10 Mpps 以上，单核
```

抗 DDoS 时这个差距是决定性的——**用 iptables 扛不住的流量，XDP 能扛住**。

XDP 程序的返回值就是动作：

```text
XDP_DROP      丢弃，最快
XDP_PASS      交给协议栈正常处理
XDP_TX        从同一张网卡发回去（可以做简单的负载均衡）
XDP_REDIRECT  转发到另一张网卡或另一个 CPU
```

**但它的限制也很硬：** 没有连接跟踪、没有分片重组、看不到进程信息。想做「只允许已建立连接的回包」这种状态化规则，XDP 本身做不到，要么自己在 eBPF map 里维护状态，要么交给上层。

**所以实际部署常常是分层的**：XDP 先把明显的垃圾流量（源地址伪造、超大包、黑名单）丢掉，剩下的交给 TC 或协议栈做精细处理。**每一层处理它最擅长的那部分，而不是指望一层解决全部。**

## 常见坑

1. 在生产全量输出高频事件
2. 忽略权限与内核版本要求
3. 用 eBPF 替代所有抓包场景
4. 不按进程聚合导致数据无意义
5. 没有开关与回滚方案

## 自测题

> [!QUESTION] eBPF 解决了什么观测盲区？
> 能在内核事件中带上进程、容器与服务上下文，低开销地采集连接、重传与延迟数据。

> [!QUESTION] 常用网络观测 hook 有哪些？
> socket、kprobe、tracepoint 与 XDP。

> [!QUESTION] eBPF 与抓包的关系是什么？
> 互补：抓包看链路上的字节，eBPF 看本机进程与内核行为；跨设备问题仍需抓包。

> [!QUESTION] 生产使用 eBPF 要注意什么？
> 权限与内核版本、CPU 开销、事件采样与聚合，以及可回滚的开关。
