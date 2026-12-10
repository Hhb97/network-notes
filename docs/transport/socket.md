---
level: 进阶
tags: [Socket, 内核缓冲, backlog, SO_REUSEADDR, 非阻塞 IO]
summary: Socket 编程与内核缓冲：listen backlog、发送/接收缓冲、端口复用与非阻塞 IO 的真实行为。
---

# Socket 编程与内核缓冲

> [!ABSTRACT] 一句话版本
> - Socket 是应用与内核网络栈的接口；真正的数据收发由内核缓冲与协议状态机完成。
> - listen backlog 决定待处理连接队列；溢出会导致客户端连接超时或被 RST。
> - SO_SNDBUF/SO_RCVBUF 只是给内核的建议值，实际会翻倍并受系统上限约束。

## 一、连接建立相关

```c
int fd = socket(AF_INET, SOCK_STREAM, 0);
setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
bind(fd, ...);
listen(fd, 128);
```

`listen()` 的 backlog 在不同系统上含义不同（未完成/已完成队列之和或已完成队列）。高并发服务要配合内核参数调优。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：Socket 只是入口，数据在内核缓冲与协议栈中流转">
<text class="ts" x="380" y="24" text-anchor="middle">write 成功 ≠ 对端收到</text>
<rect class="b1" x="25" y="66" width="135" height="46" rx="9"/>
<rect class="b2" x="185" y="66" width="135" height="46" rx="9"/>
<rect class="b3" x="345" y="66" width="135" height="46" rx="9"/>
<rect class="b5" x="505" y="66" width="100" height="46" rx="9"/>
<rect class="b1" x="630" y="66" width="105" height="46" rx="9"/>
<line class="l" x1="160" y1="89" x2="185" y2="89" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="89" x2="345" y2="89" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="89" x2="505" y2="89" marker-end="url(#arr)"/>
<line class="l" x1="605" y1="89" x2="630" y2="89" marker-end="url(#arr)"/>
<text class="ts" x="92" y="80" text-anchor="middle" dominant-baseline="middle">应用进程</text>
<text class="ts" x="92" y="99" text-anchor="middle" dominant-baseline="middle">read/write</text>
<text class="ts" x="252" y="80" text-anchor="middle" dominant-baseline="middle">Socket 层</text>
<text class="ts" x="252" y="99" text-anchor="middle" dominant-baseline="middle">选项/语义</text>
<text class="ts" x="412" y="80" text-anchor="middle" dominant-baseline="middle">内核缓冲</text>
<text class="ts" x="412" y="99" text-anchor="middle" dominant-baseline="middle">sndbuf/rcvbuf</text>
<text class="ts" x="555" y="80" text-anchor="middle" dominant-baseline="middle">TCP 状态机</text>
<text class="ts" x="555" y="99" text-anchor="middle" dominant-baseline="middle">窗口/重传</text>
<text class="ts" x="682" y="80" text-anchor="middle" dominant-baseline="middle">网卡</text>
<text class="ts" x="682" y="99" text-anchor="middle" dominant-baseline="middle">发包/收包</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">backlog · 缓冲区 · 非阻塞事件，是三个关键点</text>
</svg>
<figcaption>图 1：Socket 只是入口，数据在内核缓冲与协议栈中流转</figcaption>
</figure>

## 二、缓冲区：write 成功到底意味着什么

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：write 返回只代表数据进了内核发送缓冲，离对端收到还有三步">
<text class="th" x="380" y="34" text-anchor="middle">write() 返回只代表数据进了发送缓冲</text>
<rect class="b1" x="30" y="56" width="125" height="44" rx="9"/>
<text class="ts" x="92" y="78" text-anchor="middle" dominant-baseline="middle">应用 write()</text>
<line class="l" x1="155" y1="78" x2="180" y2="78" marker-end="url(#arr)"/>
<rect class="b2" x="180" y="56" width="135" height="44" rx="9"/>
<text class="ts" x="247" y="78" text-anchor="middle" dominant-baseline="middle">内核 sndbuf</text>
<line class="l" x1="315" y1="78" x2="340" y2="78" marker-end="url(#arr)"/>
<rect class="b3" x="340" y="56" width="110" height="44" rx="9"/>
<text class="ts" x="395" y="78" text-anchor="middle" dominant-baseline="middle">网络</text>
<line class="l" x1="450" y1="78" x2="475" y2="78" marker-end="url(#arr)"/>
<rect class="b2" x="475" y="56" width="135" height="44" rx="9"/>
<text class="ts" x="542" y="78" text-anchor="middle" dominant-baseline="middle">内核 rcvbuf</text>
<line class="l" x1="610" y1="78" x2="635" y2="78" marker-end="url(#arr)"/>
<rect class="b1" x="635" y="56" width="100" height="44" rx="9"/>
<text class="ts" x="685" y="78" text-anchor="middle" dominant-baseline="middle">对端 read()</text>
<line class="la" x1="247" y1="100" x2="247" y2="126" marker-end="url(#arr-a)"/>
<text class="ta" x="247" y="142" text-anchor="middle">write() 在这里就返回了</text>
<rect class="bg" x="30" y="164" width="705" height="56" rx="9"/>
<text class="ts" x="380" y="184" text-anchor="middle" dominant-baseline="middle">所以 write 成功不代表对端收到，甚至不代表已经发出去</text>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">要确认送达只能靠应用层 ACK；SO_SNDBUF 大只是能多攒一点，不会更快</text>
</svg>
<figcaption>图 2：四个阶段里 write() 只覆盖第一步</figcaption>
</figure>

- `SO_SNDBUF`：内核发送缓冲。**写入成功只代表数据拷进了这块缓冲**，没发出去，更没被收到；
- `SO_RCVBUF`：内核接收缓冲。它满了之后 TCP 会把通告窗口缩小，最终缩到 0 让对端停发；
- 设置值通常被内核**加倍**（用于记账开销），并受 `rmem_max` / `wmem_max` 限制，所以 `getsockopt` 读回来的值和你设的往往不一样。

> [!WARNING] 显式设置会关掉内核的自动调节
> Linux 默认在 `tcp_rmem` / `tcp_wmem` 给的区间里动态伸缩缓冲。一旦调用 `setsockopt` 显式设定，这个 socket 的自动调节就关闭了——而你拍的值往往小于自动调节的上限，等于**封死了往上调的空间**。绝大多数情况下不要设，让内核自己调。

> [!NOTE] 缓冲不是越大越好
> 过大会增加排队延迟（bufferbloat）；先用 BDP 估算，再实测。

## 三、阻塞与非阻塞

| 模式 | 行为 |
| --- | --- |
| 阻塞 | read/write 等待直到完成 |
| 非阻塞 | 立即返回 EAGAIN，需要事件通知 |
| IO 多路复用 | select/poll/epoll 监听就绪事件 |

epoll 的 ET 模式要求一次事件内读完所有数据，否则后续不再通知。

## 四、常见选项

- `TCP_NODELAY`：禁 Nagle，降低小包延迟；
- `SO_KEEPALIVE`：小时级探测，不能替代应用心跳；
- `SO_LINGER`：控制 close 时是否等待数据发送；
- `SO_REUSEPORT`：多进程/线程绑定同一端口分担 accept。

## 例子：查看 Socket 缓冲

缓冲区大小直接决定了单连接吞吐上限：

```bash
# 看默认值和上限：最小 默认 最大
cat /proc/sys/net/ipv4/tcp_rmem      # 4096  131072  6291456
cat /proc/sys/net/ipv4/tcp_wmem      # 4096   16384  4194304

# 看某条连接实际用了多少
ss -tmi dst 10.0.0.5
```

`ss -tmi` 的输出里几个关键字段：

```text
skmem:(r0,rb131072,t0,tb16384,...)
         ↑ 接收缓冲已用  ↑ 接收缓冲大小  ↑ 发送缓冲已用  ↑ 发送缓冲大小
cwnd:10 ssthresh:7 rtt:103.5/2.1 send 1.1Mbps
```

**把上一页的 BDP 代进来看**：RTT 103.5 ms，接收缓冲 131072 字节：

```text
理论吞吐上限 = 131072 / 0.1035 ≈ 1.27 MB/s ≈ 10 Mbps
```

而 `send 1.1Mbps` 远低于这个——说明瓶颈不在缓冲区，在 `cwnd:10`（拥塞窗口只有 10 个段）。

**这两个窗口的关系要分清：**

| | 决定者 | 反映什么 |
| --- | --- | --- |
| 接收窗口 rwnd | 接收方的缓冲区 | 对方处理得过来吗 |
| 拥塞窗口 cwnd | 发送方根据丢包推测 | 网络扛得住吗 |
| 实际发送窗口 | **两者取小** | — |

所以调优时要先看是哪一个在卡：

```text
rwnd 小 → 调接收方的 tcp_rmem，或者接收方读得太慢
cwnd 小 → 网络有丢包，调缓冲没用，要查链路
```

**「调大缓冲区没效果」十次有八次是因为卡在 cwnd 上**——而那是网络问题，不是配置问题。

## 深化：close 不代表数据已送达

- 默认 close 会尝试把发送缓冲数据发完，但不等待对端确认。
- SO_LINGER 设置不当会强制 RST，导致对端看到连接重置。
- 优雅关闭要靠应用层协议确认，而不是 Socket 选项。

> [!TIP] ET 模式要一次读完
> 边缘触发下只读一部分数据会导致事件丢失，连接卡住。

## 进阶：SO_REUSEPORT 与负载均衡

多进程监听同一个端口，两种做法差别很大：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：共享监听套接字与 SO_REUSEPORT 两种多进程监听方式">
<text class="th" x="380" y="28" text-anchor="middle">多个进程抢同一个端口，谁来分活</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">传统做法：共享一个监听套接字</text>
<text class="ts" x="195" y="104" text-anchor="middle">父进程 listen，子进程各自 accept</text>
<text class="ts" x="195" y="128" text-anchor="middle">一个新连接来了，所有进程被唤醒</text>
<text class="ts" x="195" y="152" text-anchor="middle">只有一个抢到，其余白醒一次</text>
<text class="ta" x="195" y="180" text-anchor="middle">惊群，而且分配不均</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">SO_REUSEPORT</text>
<text class="ts" x="565" y="104" text-anchor="middle">每个进程各有一个监听套接字</text>
<text class="ts" x="565" y="128" text-anchor="middle">内核按四元组哈希决定给谁</text>
<text class="ts" x="565" y="152" text-anchor="middle">只唤醒那一个进程</text>
<text class="ta" x="565" y="180" text-anchor="middle">没有惊群，分配也均匀</text>
<text class="ta" x="380" y="226" text-anchor="middle">相当于把负载均衡做进了内核，不需要前面再加一层</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">代价：进程重启时它那份连接会被重置，要配合优雅退出</text>
</svg>
<figcaption>图 3：右边那种分配是内核算哈希，所以长连接会一直落在同一个进程</figcaption>
</figure>

**最后那个代价要具体说。** 内核的哈希表在进程集合变化时会重算，所以：

```text
四个 worker 进程，杀掉一个
→ 哈希桶从 4 个变成 3 个
→ 已有连接的归属可能改变，而那个进程并没有这些连接的状态
→ 部分连接被重置
```

Nginx 在用 `reuseport` 时要靠「老进程先停止 accept、处理完存量连接再退出」来规避。**不做这一步，每次 reload 都会断一批连接**——而这在压测时看不出来，只有线上 reload 时才暴露。

另外两个实际注意点：

- **哈希是按四元组算的**，所以同一个客户端的多条连接可能分到不同进程，而同一条连接始终在一个进程。这正好是想要的性质。
- **进程数要和 CPU 核数对齐**，并且配上 CPU 亲和。否则内核分得很均匀，而进程在核之间来回迁移，前面讲过的缓存失效代价就全回来了。

**SO_REUSEPORT 的本质是把「连接分发」从用户态挪进内核**——和前面 I/O 那一章「把搬数据从 CPU 挪给 DMA」是同一类优化：**让更靠近数据的那一层来做决定**。

## 常见坑

1. 把 write 成功当成对端已收到
2. backlog 设置过小不监控溢出
3. 以为缓冲设置值就是实际值
4. ET 模式只读一次就返回
5. 用 TCP_NODELAY 解决所有延迟问题

## 自测题

> [!QUESTION] listen 的 backlog 作用是什么？
> 限制待处理连接队列长度；溢出会导致客户端连接超时或被 RST。

> [!QUESTION] SO_SNDBUF/SO_RCVBUF 的设置值等于实际值吗？
> 不等于。内核通常会翻倍并受系统上限约束，应用需要通过 getsockopt 确认。

> [!QUESTION] 阻塞与非阻塞 Socket 的区别是什么？
> 阻塞调用会等到完成；非阻塞立即返回 EAGAIN，需要配合 epoll 等事件通知。

> [!QUESTION] epoll 的 ET 模式有什么要求？
> 一次事件通知内必须把数据读完，否则后续数据到达不会再触发通知。
