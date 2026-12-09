---
level: 进阶
tags: [Socket, 内核缓冲, backlog, SO_REUSEADDR, 非阻塞IO]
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

```c
int sz;
socklen_t len = sizeof(sz);
getsockopt(fd, SOL_SOCKET, SO_SNDBUF, &sz, &len);
printf("send buffer actual: %d\n", sz);
```

Linux 上还可查看：

```bash
cat /proc/sys/net/ipv4/tcp_wmem
cat /proc/sys/net/core/wmem_max
```

## 深化：close 不代表数据已送达

- 默认 close 会尝试把发送缓冲数据发完，但不等待对端确认。
- SO_LINGER 设置不当会强制 RST，导致对端看到连接重置。
- 优雅关闭要靠应用层协议确认，而不是 Socket 选项。

> [!TIP] ET 模式要一次读完
> 边缘触发下只读一部分数据会导致事件丢失，连接卡住。

## 进阶：SO_REUSEPORT 与负载均衡

多个 Socket 绑定同一端口时，内核按五元组哈希把新连接分发到不同 Socket，避免单进程 accept 瓶颈。

注意：

- 每个 Socket 应有独立的事件循环，避免跨线程争用；
- 连接建立后固定归属某个 Socket，不能用它做请求级负载均衡；
- 配合 `SO_REUSEADDR` 才能快速重启服务。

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
