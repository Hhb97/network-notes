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
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：eBPF 可以挂在多个层次，而 tcpdump 只能在协议栈一处抓包">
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
<figcaption>图 2：挂载点越靠上，越知道"是谁"；越靠下，越知道"丢在哪"</figcaption>
</figure>

差别的根源是**挂载位置**：tcpdump 只能在协议栈一处抓包，拿到的是五元组；eBPF 可以挂在 socket 层（知道是哪个进程、哪个容器）、协议栈（看重传和 RTT）、乃至网卡驱动的 XDP（在最早的位置丢弃）。

所以它能回答 tcpdump 回答不了的问题，比如「**哪个容器**在疯狂重连」——这在共享宿主机、几百个容器的环境里几乎是唯一可行的办法。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：eBPF 从内核事件到可观测指标的链路">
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
<figcaption>图 1：eBPF 从内核事件到可观测指标的链路</figcaption>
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

```bash
tcpconnect.bt
# PID   COMM        SRC   DST           PORT  RESULT
# 12345 java        10.0.0.5  10.0.0.9  5432  -110 (ETIMEDOUT)
```

按 PID 聚合后发现某个服务实例贡献了 90% 的失败 connect，问题定位到该实例的连接池配置。

## 深化：观测与抓包互补

- 抓包看到线上的字节，eBPF 看到本机进程与内核发生了什么。
- 跨设备问题仍要抓包；本机问题优先 eBPF。
- 两者时间要同步，才能串起完整链路。

> [!TIP] 生产要克制
> 长期常驻的 eBPF 程序要做开销评估与开关，避免影响业务。

## 进阶：XDP 与包处理

XDP 在网络驱动收到包的最早阶段运行 eBPF 程序，可以：

- 高速丢包（DDoS 防护）；
- 负载均衡与转发；
- 采集流量统计。

因为发生在内核网络栈之前，性能极高，但能访问的信息也有限。复杂协议分析仍要在 socket/TCP 层做。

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
