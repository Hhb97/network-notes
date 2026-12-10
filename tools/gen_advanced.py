#!/usr/bin/env python3
"""生成「深入与工程」2 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_CLOS = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：Spine-Leaf 架构，每台 Leaf 连接所有 Spine">
<text class="th" x="380" y="34" text-anchor="middle">Spine-Leaf：任意两台 Leaf 之间跳数相同</text>
<rect class="b3" x="220" y="60" width="140" height="38" rx="8"/>
<text class="ts" x="290" y="79" text-anchor="middle" dominant-baseline="middle">Spine 1</text>
<rect class="b3" x="420" y="60" width="140" height="38" rx="8"/>
<text class="ts" x="490" y="79" text-anchor="middle" dominant-baseline="middle">Spine 2</text>
<line class="l" x1="165" y1="150" x2="290" y2="98"/>
<line class="l" x1="165" y1="150" x2="490" y2="98"/>
<line class="l" x1="380" y1="150" x2="290" y2="98"/>
<line class="l" x1="380" y1="150" x2="490" y2="98"/>
<line class="l" x1="595" y1="150" x2="290" y2="98"/>
<line class="l" x1="595" y1="150" x2="490" y2="98"/>
<rect class="b2" x="100" y="150" width="130" height="38" rx="8"/>
<text class="ts" x="165" y="169" text-anchor="middle" dominant-baseline="middle">Leaf 1</text>
<rect class="b2" x="315" y="150" width="130" height="38" rx="8"/>
<text class="ts" x="380" y="169" text-anchor="middle" dominant-baseline="middle">Leaf 2</text>
<rect class="b2" x="530" y="150" width="130" height="38" rx="8"/>
<text class="ts" x="595" y="169" text-anchor="middle" dominant-baseline="middle">Leaf 3</text>
<rect class="bg" x="40" y="196" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="211" text-anchor="middle" dominant-baseline="middle">任意 Leaf 到 Leaf 都是 2 跳，配合 ECMP 所有链路同时在用</text>
</svg>
<figcaption>图 2：没有"核心—汇聚—接入"的层级，东西向流量跳数恒定</figcaption>
</figure>'''

FIG_BACKLOG_QUEUES = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：半连接队列与全连接队列，各自由不同参数控制">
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
<figcaption>图 2：调 backlog 之前，先搞清楚满的是哪一个队列</figcaption>
</figure>'''

write(
 'advanced/datacenter','进阶',['数据中心','Overlay','VXLAN','Clos','RDMA'],
 '数据中心网络：Clos 架构、VLAN 的规模瓶颈、VXLAN Overlay 与 Underlay 的分工，以及 RDMA 对网络的新要求。',
 '数据中心网络与 Overlay',
 ['数据中心网络要解决的是横向流量与多租户隔离，不是简单的「能连通」。',
  'Underlay 负责物理可达与快速收敛，Overlay 负责租户隔离与灵活编排。',
  'VXLAN 用 UDP 封装二层帧，代价是头部开销与 MTU 下降。'],
 [
  ('## 一、为什么 VLAN 不够',
   '- VLAN 数量上限约 4096，多租户场景不够用；\n'
   '- VLAN 依赖 STP 阻塞链路，链路利用率低；\n'
   '- 虚拟机迁移受二层域边界限制。\n\n'
   '这些问题推动了 Overlay 方案。'),
  ('## 二、Clos 与 Underlay',
   '现代数据中心常用 Spine-Leaf（Clos）架构：每台 Leaf 连接所有 Spine，任意两台 Leaf 之间跳数一致。\n\n'
   '配合 ECMP 与路由协议（如 BGP），链路利用率高、故障收敛快。\n\n'
   'Underlay 只关心 IP 可达，不承载租户 MAC 与 VLAN。\n\n'
   + FIG_CLOS + '\n\n'
   '和传统「核心—汇聚—接入」三层架构的关键差别是**跳数恒定**：任意两台 Leaf 之间永远是 2 跳，'
   '所以东西向流量的延迟可预期。配合 ECMP，所有上行链路**同时在用**，不像 STP 那样把一半链路阻塞掉。\n\n'
   '扩容方式也变了：加 Spine 就能等比例提升跨 Leaf 带宽，加 Leaf 就能接入更多服务器，'
   '两个维度互相独立。'),
  ('## 三、VXLAN 封装',
   '```text\n外层以太网 | 外层 IP | UDP(4789) | VXLAN 头(VNI) | 内层以太网帧\n```\n\n'
   'VNI 24 位，支持约 1600 万个逻辑网络。VTEP 负责封装与解封装。\n\n'
   '> [!CAUTION] MTU 要算进去\n> VXLAN 增加约 50 字节开销，Underlay MTU 通常要设为 1600 或 9000（jumbo frame）。'),
  ('## 四、RDMA 的新要求',
   'RDMA（RoCEv2）把网络协议栈卸载到网卡，实现低延迟与低 CPU 占用。\n\n'
   '它要求网络近乎无损：需要 PFC（优先级流控）、ECN 与精细的队列调度。配置不当会造成死锁或拥塞扩散。'),
 ],
 fig([(25,66,130,44,'租户 A','VNI 100','b1'),(180,66,130,44,'VTEP','封装 VXLAN','b2'),
      (335,66,130,44,'Underlay','Spine-Leaf','b3'),(490,66,120,44,'ECMP','多路径转发','b5'),
      (635,66,100,44,'VTEP','解封装','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：Overlay 负责租户隔离，Underlay 负责物理多路径转发',
     head='Underlay 求稳，Overlay 求灵活',foot='VNI 24 位 · UDP 4789 · MTU 要预留封装开销'),
 ('故障域不同',
  ['Underlay 故障影响所有租户，排查优先级最高。',
   'Overlay 故障通常只影响单个 VNI，先查 VTEP 与映射表。',
   '封装丢失时内外层都要看，不能只看租户 IP。'],
 ('MTU 是基础项', '上线前把 Underlay、Overlay 与虚机接口 MTU 一起规划，避免大包在隧道里被丢。')),
 ['Underlay MTU 仍用 1500', '把 VNI 当 VLAN ID 配', '认为 VXLAN 加密',
  'RDMA 网络不配流控', 'Overlay 故障却先查应用代码'],
 [('为什么数据中心需要 Overlay？',
   'VLAN 数量有限、STP 链路利用率低、虚机迁移受限；Overlay 用封装实现大规模多租户隔离。'),
  ('VXLAN 的 VNI 有多少位？',
   '24 位，支持约 1600 万个逻辑网络。'),
  ('VXLAN 对 MTU 有什么影响？',
   '封装增加约 50 字节开销，Underlay 需设置更大 MTU 或 jumbo frame。'),
  ('RDMA/RoCEv2 对网络有什么特殊要求？',
   '需要近乎无损的网络，通常依赖 PFC、ECN 与精细队列调度。')],
 example=('封装开销估算', r'''
VXLAN 在原始以太帧外面再套一层，开销是固定的 50 字节：

```text
外层以太头      14
外层 IP 头      20
外层 UDP 头      8
VXLAN 头         8
                --
合计            50
```

所以物理 MTU 1500 时，虚拟机里能用的 MTU 只剩 1450：

```text
物理 MTU               1500
减 VXLAN 封装           -50
虚拟机 MTU             1450
再减 IP 20 + TCP 20     -40
应用可用 MSS           1410
```

**很多云环境的虚拟机默认 MTU 是 1450 而不是 1500，原因就在这里。**

有效载荷比例随包大小变化很剧烈：

| 内层包大小 | 加封装后 | 开销占比 |
| --- | --- | --- |
| 1450 字节（大包） | 1500 | **3.3%** |
| 512 字节 | 562 | 8.9% |
| **64 字节（小包）** | 114 | **44%** |

**小包场景下封装开销接近一半**——这就是 overlay 网络在「大量小包」的负载（高频 RPC、游戏服务器、监控上报）上表现明显变差的原因。

**两个解决方向：**

```bash
# 一、底层网络用巨帧，让内层能跑满 1500
ip link set eth0 mtu 9000       # 物理网卡
# 虚拟机里就可以用标准 1500，封装后 1550，底层撑得住

# 二、确认网卡卸载开着，让硬件做封装解封装
ethtool -k eth0 | grep -E 'tx-udp_tnl|rx-udp_tnl'
# tx-udp_tnl-segmentation: on      ← 要是 off，CPU 开销高很多
```

**第二条经常被忽略。** 卸载没开的话，每个包的封装都由 CPU 做，10G 以上的流量会吃掉好几个核——**而症状只是「软中断 CPU 莫名其妙很高」，很难联想到 overlay 封装。**
'''),
 advanced=('ECMP 与哈希极化', r'''
多路径的流量分布，可能因为哈希函数的选择而完全失衡：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：多级 ECMP 使用相同哈希函数导致流量集中">
<text class="th" x="380" y="28" text-anchor="middle">两级都用同一个哈希，第二级就失效了</text>
<rect class="b1" x="30" y="70" width="120" height="40" rx="8"/>
<text class="ts" x="90" y="90" text-anchor="middle" dominant-baseline="middle">入口</text>
<line class="l" x1="150" y1="84" x2="188" y2="70" marker-end="url(#arr)"/>
<line class="l" x1="150" y1="96" x2="188" y2="124" marker-end="url(#arr)"/>
<rect class="b2" x="190" y="50" width="130" height="38" rx="8"/>
<text class="ts" x="255" y="69" text-anchor="middle" dominant-baseline="middle">一级 A</text>
<rect class="b2" x="190" y="106" width="130" height="38" rx="8"/>
<text class="ts" x="255" y="125" text-anchor="middle" dominant-baseline="middle">一级 B</text>
<line class="l" x1="320" y1="69" x2="388" y2="69" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="125" x2="388" y2="125" marker-end="url(#arr)"/>
<rect class="b4" x="390" y="50" width="130" height="38" rx="8"/>
<text class="ts" x="455" y="69" text-anchor="middle" dominant-baseline="middle">二级 C 全满</text>
<rect class="bg" x="390" y="106" width="130" height="38" rx="8"/>
<text class="ts" x="455" y="125" text-anchor="middle" dominant-baseline="middle">二级 D 全空</text>
<text class="ta" x="620" y="69" text-anchor="middle">同一批流再算一次</text>
<text class="ts" x="620" y="93" text-anchor="middle">哈希结果和上一级一样</text>
<text class="ts" x="620" y="125" text-anchor="middle">于是全挤到同一条</text>
<text class="ta" x="380" y="186" text-anchor="middle">每一级单独看都是均匀的，叠在一起就极化了</text>
<rect class="bg" x="40" y="200" width="680" height="76" rx="9"/>
<text class="th" x="380" y="220" text-anchor="middle">两个解法</text>
<text class="ts" x="380" y="244" text-anchor="middle">每一级用不同的哈希种子，让同一批流在下一级重新打散</text>
<text class="ts" x="380" y="266" text-anchor="middle">或者扩大哈希输入，比如把隧道外层源端口也算进去</text>
</svg>
<figcaption>图 3：这是个纯粹的数学问题，排查时很容易误判成链路故障</figcaption>
</figure>

**ECMP 的第二个问题是大象流。** 哈希按流做，一条流无论多大都只走一条路径：

```text
10 条流，其中 1 条占了 80% 的流量
ECMP 分到 4 条链路 → 那条大流独占一条并把它打满
                     另外 3 条基本空闲
整体带宽利用率约 30%，但已经有一条在丢包
```

症状是「总带宽没跑满，却在丢包」——**和哈希极化的症状很像，但原因完全不同**。区分办法是看流量分布：极化是所有流挤在一条，大象流是一条流占满一条。

几种改进：

| 做法 | 粒度 | 代价 |
| --- | --- | --- |
| 标准 ECMP | 按流 | 有大象流问题 |
| 动态负载均衡 | 按流，但会重新分配 | 要交换机支持，可能乱序 |
| **flowlet 交换** | **按流内的突发间隙** | **乱序风险很小** |
| 逐包轮询 | 按包 | 乱序严重，TCP 性能反而下降 |

**flowlet 是其中最巧妙的。** TCP 发送天然一阵一阵，两阵之间有间隙；如果间隙大于两条路径的延迟差，就可以在间隙处切换而不造成乱序。**它拿到了接近逐包的均衡度，又几乎没有乱序代价**——前提是路径间延迟差足够小，这在数据中心内部成立，在广域网上就不成立了。
''')
)

write(
 'advanced/tuning','进阶',['内核参数','tcp_tw_reuse','somaxconn','网络调优','系统限制'],
 '网络编程调优与内核参数：连接队列、端口范围、TIME_WAIT 复用、缓冲区上限与文件描述符限制。',
 '网络编程调优与内核参数',
 ['内核参数不能盲抄：不同内核版本语义不同，先理解机制再改。',
  'backlog、somaxconn、文件描述符与端口范围是高并发的四个常见硬限制。',
  'TIME_WAIT 相关参数要谨慎，开启复用可能破坏 TCP 的时间戳语义。'],
 [
  ('## 一、连接建立相关',
   '```bash\nnet.core.somaxconn = 4096\nnet.ipv4.ip_local_port_range = 1024 65000\nnet.ipv4.tcp_max_syn_backlog = 8192\n```\n\n'
   '- `somaxconn`：accept（全连接）队列上限；\n'
   '- `ip_local_port_range`：客户端可用端口范围；\n'
   '- `tcp_max_syn_backlog`：半连接队列上限。\n\n'
   + FIG_BACKLOG_QUEUES + '\n\n'
   '**两个队列对应两个参数，别搞混**：半连接队列装的是收到 SYN、还没完成握手的连接，'
   '由 `tcp_max_syn_backlog` 限制；全连接队列装的是握手已完成、等应用 `accept()` 的连接，'
   '上限是 `min(应用传的 backlog, somaxconn)`。\n\n'
   '所以应用里写 `listen(fd, 4096)` 而内核 `somaxconn` 是 128 的话，**实际生效的是 128**。'
   '两边要一起改。\n\n'
   '```bash\n'
   '# 实际生效的 backlog：Send-Q；当前积压：Recv-Q\n'
   'ss -lnt | grep :8080\n'
   '# 队列溢出的计数\n'
   'netstat -s | grep -iE "SYNs to LISTEN|overflow"\n'
   '```'),
  ('## 二、缓冲区',
   '```bash\nnet.core.rmem_max / wmem_max\nnet.ipv4.tcp_rmem / tcp_wmem\nnet.core.netdev_max_backlog\n```\n\n'
   '先看 BDP 与实际队列，再决定是否调大。盲目调大会增加内存与延迟。'),
  ('## 三、TIME_WAIT 与复用',
   '| 参数 | 作用 | 风险 |\n| --- | --- | --- |\n'
   '| `tcp_tw_reuse` | 复用 TIME_WAIT 连接 | 需时间戳支持，NAT 环境要小心 |\n'
   '| `tcp_fin_timeout` | FIN_WAIT_2 超时 | 影响资源释放速度 |\n'
   '| `tcp_tw_recycle` | 快速回收 | 新版内核已移除，NAT 下有害 |\n\n'
   '> [!WARNING] 不要抄旧博客\n> `tcp_tw_recycle` 在新内核已删除；很多「万能优化清单」已经过时。'),
  ('## 四、文件描述符',
   '```bash\nulimit -n\ncat /proc/sys/fs/file-max\n```\n\n'
   '每个连接至少占用一个 fd；百万连接要同时调整进程限制、systemd LimitNOFILE 与内核上限。'),
 ],
 fig([(25,66,125,44,'accept 队列','somaxconn','b1'),(175,66,125,44,'半开队列','syn_backlog','b2'),
      (325,66,125,44,'端口范围','local_port_range','b3'),(475,66,125,44,'文件描述符','ulimit','b5'),
      (625,66,110,44,'缓冲','rmem/wmem','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：高并发的五个内核边界，缺一项都可能成为瓶颈',
     head='调参前先确认指标，改完要能回滚',
     foot='队列 · 端口 · fd · 缓冲 · 版本差异'),
 ('用指标驱动调参',
  ['连接超时先看 accept 队列溢出计数。',
   '新建连接失败先看端口范围与 fd 上限。',
   '延迟高先测 BDP 与队列，再考虑缓冲。'],
 ('记录基线', '改参数前保存 `sysctl -a` 快照，方便回滚与对比。')),
 ['照抄网上万能 sysctl 清单', '启用已废弃的 tcp_tw_recycle',
  '把缓冲调得越大越好', '只看 ulimit 不看 systemd 限制',
  '改完参数不记录不回滚'],
 [('somaxconn 影响什么？',
   '系统级 accept 队列上限；应用的 listen backlog 也参与限制，两者取较小有效值。'),
  ('客户端可用端口由什么参数控制？',
   'net.ipv4.ip_local_port_range；大量短连接时容易耗尽。'),
  ('为什么不建议启用 tcp_tw_recycle？',
   '新版内核已移除，且在 NAT 环境下会导致连接异常。'),
  ('百万连接需要检查哪些限制？',
   '进程 fd 限制、systemd LimitNOFILE、内核 file-max、端口范围与内存。')],
 example=('检查连接队列溢出', r'''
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
'''),
 advanced=('参数作用的层次', r'''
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
''')
)

print('advanced done')
