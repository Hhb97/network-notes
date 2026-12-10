---
level: 进阶
tags: [内核参数, tcp_tw_reuse, somaxconn, 网络调优, 系统限制]
summary: 网络编程调优与内核参数：连接队列、端口范围、TIME_WAIT 复用、缓冲区上限与文件描述符限制。
---

# 网络编程调优与内核参数

> [!ABSTRACT] 一句话版本
> - 内核参数不能盲抄：不同内核版本语义不同，先理解机制再改。
> - backlog、somaxconn、文件描述符与端口范围是高并发的四个常见硬限制。
> - TIME_WAIT 相关参数要谨慎，开启复用可能破坏 TCP 的时间戳语义。

## 一、连接建立相关

```bash
net.core.somaxconn = 4096
net.ipv4.ip_local_port_range = 1024 65000
net.ipv4.tcp_max_syn_backlog = 8192
```

- `somaxconn`：accept（全连接）队列上限；
- `ip_local_port_range`：客户端可用端口范围；
- `tcp_max_syn_backlog`：半连接队列上限。

<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 1：半连接队列与全连接队列，各自由不同参数控制">
<text class="th" x="380" y="34" text-anchor="middle">两个队列，两个参数</text>
<rect class="b1" x="40" y="95" width="130" height="46" rx="9"/>
<text class="ts" x="105" y="118" text-anchor="middle" dominant-baseline="middle">SYN 到达</text>
<line class="l" x1="170" y1="118" x2="220" y2="118" marker-end="url(#arr)"/>
<rect class="b3" x="220" y="70" width="230" height="46" rx="9"/>
<text class="tb" x="335" y="86" text-anchor="middle" dominant-baseline="middle">半连接队列 SYN_RECV</text>
<text class="tm" x="335" y="106" text-anchor="middle" dominant-baseline="middle">tcp_max_syn_backlog</text>
<line class="la" x1="335" y1="116" x2="335" y2="140" marker-end="url(#arr-a)"/>
<text class="ts" x="345" y="130" dominant-baseline="middle">握手完成</text>
<rect class="b2" x="220" y="140" width="230" height="46" rx="9"/>
<text class="tb" x="335" y="156" text-anchor="middle" dominant-baseline="middle">全连接队列 ESTABLISHED</text>
<text class="tm" x="335" y="176" text-anchor="middle" dominant-baseline="middle">min(backlog, somaxconn)</text>
<line class="l" x1="450" y1="163" x2="510" y2="140" marker-end="url(#arr)"/>
<rect class="b" x="510" y="95" width="210" height="46" rx="9"/>
<text class="ts" x="615" y="118" text-anchor="middle" dominant-baseline="middle">应用 accept()</text>
<rect class="bg" x="40" y="200" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">两个队列任一满了都丢包，但 netstat -s 的计数不同</text>
</svg>
<figcaption>图 1：调 backlog 之前，先搞清楚满的是哪一个队列</figcaption>
</figure>

**两个队列对应两个参数，别搞混**：半连接队列装的是收到 SYN、还没完成握手的连接，由 `tcp_max_syn_backlog` 限制；全连接队列装的是握手已完成、等应用 `accept()` 的连接，上限是 `min(应用传的 backlog, somaxconn)`。

所以应用里写 `listen(fd, 4096)` 而内核 `somaxconn` 是 128 的话，**实际生效的是 128**。两边要一起改。

```bash
# 实际生效的 backlog：Send-Q；当前积压：Recv-Q
ss -lnt | grep :8080
# 队列溢出的计数
netstat -s | grep -iE "SYNs to LISTEN|overflow"
```

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：高并发的五个内核边界，缺一项都可能成为瓶颈">
<text class="ts" x="380" y="24" text-anchor="middle">调参前先确认指标，改完要能回滚</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">accept 队列</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">somaxconn</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">半开队列</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">syn_backlog</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">端口范围</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">local_port_range</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">文件描述符</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">ulimit</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">缓冲</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">rmem/wmem</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">队列 · 端口 · fd · 缓冲 · 版本差异</text>
</svg>
<figcaption>图 2：高并发的五个内核边界，缺一项都可能成为瓶颈</figcaption>
</figure>

## 二、缓冲区

```bash
net.core.rmem_max / wmem_max
net.ipv4.tcp_rmem / tcp_wmem
net.core.netdev_max_backlog
```

先看 BDP 与实际队列，再决定是否调大。盲目调大会增加内存与延迟。

## 三、TIME_WAIT 与复用

| 参数 | 作用 | 风险 |
| --- | --- | --- |
| `tcp_tw_reuse` | 复用 TIME_WAIT 连接 | 需时间戳支持，NAT 环境要小心 |
| `tcp_fin_timeout` | FIN_WAIT_2 超时 | 影响资源释放速度 |
| `tcp_tw_recycle` | 快速回收 | 新版内核已移除，NAT 下有害 |

> [!WARNING] 不要抄旧博客
> `tcp_tw_recycle` 在新内核已删除；很多「万能优化清单」已经过时。

## 四、文件描述符

```bash
ulimit -n
cat /proc/sys/fs/file-max
```

每个连接至少占用一个 fd；百万连接要同时调整进程限制、systemd LimitNOFILE 与内核上限。

## 例子：检查连接队列溢出

TCP 建连有两个队列，溢出的表现和排查方式不同：

```bash
# 半连接队列（SYN 队列）溢出
netstat -s | grep -i 'SYNs to LISTEN'
#  48291 SYNs to LISTEN sockets dropped

# 全连接队列（accept 队列）溢出
netstat -s | grep -i 'listen queue'
#  1823 times the listen queue of a socket overflowed

# 看每个监听端口的队列水位
ss -tln
```

```text
State   Recv-Q  Send-Q  Local Address:Port
LISTEN  129     128     0.0.0.0:8080
        ↑ 当前积压  ↑ 队列上限
```

**监听状态下这两列的含义和已建立连接时完全不同**：`Recv-Q` 是全连接队列里等待 accept 的连接数，`Send-Q` 是这个队列的上限。**`Recv-Q` 持续贴着 `Send-Q`，就是应用 accept 不过来。**

两个队列对应两组参数：

```bash
# 半连接队列
sysctl net.ipv4.tcp_max_syn_backlog

# 全连接队列：取 somaxconn 和应用 listen() 第二个参数的较小值
sysctl net.core.somaxconn
# 应用侧：Nginx 的 backlog、Java 的 ServerSocket(port, backlog)
```

**「取较小值」这一点最容易踩。** 把 `somaxconn` 调到 65535，但应用 `listen()` 传的是 128，实际上限还是 128——**调了内核参数却没效果，多半就是这个原因**。

溢出之后内核怎么处理，也是可配的：

```bash
sysctl net.ipv4.tcp_abort_on_overflow
# 0（默认）：静默丢弃客户端的 ACK，客户端重传后可能恢复
# 1：直接发 RST，客户端立刻收到「连接被重置」
```

**默认的 0 更友好但更难排查**：客户端看到的是「连接偶尔特别慢」（在等重传），而不是明确的错误。**排查时临时设成 1 能让问题立刻暴露**，确认之后再改回去。

## 深化：用指标驱动调参

- 连接超时先看 accept 队列溢出计数。
- 新建连接失败先看端口范围与 fd 上限。
- 延迟高先测 BDP 与队列，再考虑缓冲。

> [!TIP] 记录基线
> 改参数前保存 `sysctl -a` 快照，方便回滚与对比。

## 进阶：参数作用的层次

调优参数散落在不同层次，改之前要先知道它管的是哪一段：

<figure class="fig">
<svg viewBox="0 0 760 286" class="dg" role="img" aria-label="图 3：常见网络调优参数分别作用在哪一层">
<text class="th" x="380" y="28" text-anchor="middle">参数管哪一段，决定了它能不能解决你的问题</text>
<rect class="b1" x="30" y="56" width="150" height="40" rx="8"/>
<text class="ts" x="105" y="76" text-anchor="middle" dominant-baseline="middle">网卡与驱动</text>
<text class="ts" x="200" y="76" dominant-baseline="middle">环形缓冲大小、中断合并、各类卸载开关</text>
<rect class="b2" x="30" y="104" width="150" height="40" rx="8"/>
<text class="ts" x="105" y="124" text-anchor="middle" dominant-baseline="middle">协议栈</text>
<text class="ts" x="200" y="124" dominant-baseline="middle">连接队列、缓冲区上限、拥塞控制算法</text>
<rect class="b3" x="30" y="152" width="150" height="40" rx="8"/>
<text class="ts" x="105" y="172" text-anchor="middle" dominant-baseline="middle">socket</text>
<text class="ts" x="200" y="172" dominant-baseline="middle">单连接收发缓冲、保活、延迟确认开关</text>
<rect class="b5" x="30" y="200" width="150" height="40" rx="8"/>
<text class="ts" x="105" y="220" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="200" y="220" dominant-baseline="middle">连接池、并发度、超时与重试策略</text>
<rect class="bg" x="40" y="252" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="267" text-anchor="middle" dominant-baseline="middle">瓶颈在哪一层就调哪一层，跨层乱调只会掩盖问题</text>
</svg>
<figcaption>图 3：绝大多数「调了参数没效果」，是因为调错了层</figcaption>
</figure>

**一个具体的例子说明「调错层」有多常见：**

```text
现象：吞吐上不去
做法：把 net.core.rmem_max 调到 128 MB
结果：毫无变化
原因：瓶颈在应用只开了一个线程处理，和缓冲区无关
```

反过来也一样：**应用开了 200 个线程，但 `somaxconn` 是 128，连接在内核队列里就被丢了，加线程毫无帮助。**

所以顺序应该是：**先定位瓶颈在哪一层，再调那一层。** 定位工具前面都讲过：

| 怀疑哪一层 | 用什么确认 |
| --- | --- |
| 网卡 | `ethtool -S` 看 drop 和 error 计数 |
| 协议栈 | `netstat -s` 看各类丢弃和重传计数 |
| socket | `ss -tmi` 看单连接的缓冲和窗口 |
| 应用 | 线程池水位、队列长度、GC 日志 |

**还有一条通用原则：一次只改一个参数，改完测一次。** 一口气改十个然后发现变好了，你既不知道是哪个起的作用，也不知道另外九个埋下了什么隐患。

**最后，默认值通常是对的。** 现代内核的网络参数默认值经过了大量调优，针对的是通用场景。**真正需要改的，是你的场景明显偏离通用假设的那几个**——长肥管道要调缓冲上限、高并发短连接要调队列和端口范围。**除此之外流传的那些「优化参数集」，大多在解决不存在的问题。**

## 常见坑

1. 照抄网上万能 sysctl 清单
2. 启用已废弃的 tcp_tw_recycle
3. 把缓冲调得越大越好
4. 只看 ulimit 不看 systemd 限制
5. 改完参数不记录不回滚

## 自测题

> [!QUESTION] somaxconn 影响什么？
> 系统级 accept 队列上限；应用的 listen backlog 也参与限制，两者取较小有效值。

> [!QUESTION] 客户端可用端口由什么参数控制？
> net.ipv4.ip_local_port_range；大量短连接时容易耗尽。

> [!QUESTION] 为什么不建议启用 tcp_tw_recycle？
> 新版内核已移除，且在 NAT 环境下会导致连接异常。

> [!QUESTION] 百万连接需要检查哪些限制？
> 进程 fd 限制、systemd LimitNOFILE、内核 file-max、端口范围与内存。
