#!/usr/bin/env python3
"""生成「传输层」4 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图，画不了时序图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_TIME_WAIT = '''<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：最后一个 ACK 丢失时，B 会重发 FIN，A 必须还在 TIME_WAIT 才能响应">
<rect class="b1" x="70" y="36" width="180" height="34" rx="9"/>
<text class="tb" x="160" y="53" text-anchor="middle" dominant-baseline="middle">主动关闭方 A</text>
<rect class="b2" x="510" y="36" width="180" height="34" rx="9"/>
<text class="tb" x="600" y="53" text-anchor="middle" dominant-baseline="middle">被动关闭方 B</text>
<line class="ld" x1="160" y1="70" x2="160" y2="255"/>
<line class="ld" x1="600" y1="70" x2="600" y2="255"/>
<text class="ts" x="380" y="92" text-anchor="middle">FIN</text>
<line class="l" x1="160" y1="100" x2="600" y2="100" marker-end="url(#arr)"/>
<text class="ts" x="150" y="118" text-anchor="end">FIN_WAIT_1</text>
<text class="ts" x="380" y="132" text-anchor="middle">ACK</text>
<line class="l" x1="600" y1="140" x2="160" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="150" y="158" text-anchor="end">FIN_WAIT_2</text>
<text class="ts" x="380" y="172" text-anchor="middle">FIN</text>
<line class="l" x1="600" y1="180" x2="160" y2="180" marker-end="url(#arr)"/>
<text class="ts" x="610" y="172">LAST_ACK</text>
<text class="ta" x="380" y="212" text-anchor="middle">ACK（如果这个丢了）</text>
<line class="la" x1="160" y1="220" x2="600" y2="220" marker-end="url(#arr-a)"/>
<text class="ts" x="150" y="238" text-anchor="end">TIME_WAIT 2MSL</text>
<rect class="bg" x="40" y="252" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="268" text-anchor="middle" dominant-baseline="middle">B 会重发 FIN，A 必须还在才能再回一次 ACK，否则 B 收到的是 RST</text>
</svg>
<figcaption>图 2：TIME_WAIT 不是浪费，它是最后一个 ACK 的保险</figcaption>
</figure>'''

FIG_CWND = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：拥塞窗口随时间的变化，慢启动、拥塞避免、快速恢复与超时重置">
<text class="ts" x="40" y="48">cwnd</text>
<line class="l" x1="70" y1="230" x2="720" y2="230"/>
<line class="l" x1="70" y1="230" x2="70" y2="50"/>
<line class="ld" x1="70" y1="120" x2="720" y2="120"/>
<text class="ts" x="76" y="112">ssthresh</text>
<line class="la" x1="70" y1="230" x2="130" y2="200"/>
<line class="la" x1="130" y1="200" x2="170" y2="150"/>
<line class="la" x1="170" y1="150" x2="200" y2="120"/>
<line class="la" x1="200" y1="120" x2="360" y2="80"/>
<line class="la" x1="360" y1="80" x2="360" y2="155"/>
<line class="la" x1="360" y1="155" x2="560" y2="105"/>
<line class="la" x1="560" y1="105" x2="560" y2="228"/>
<line class="la" x1="560" y1="228" x2="620" y2="200"/>
<line class="la" x1="620" y1="200" x2="700" y2="140"/>
<text class="ta" x="400" y="66" text-anchor="middle">3 个重复 ACK → cwnd 减半</text>
<text class="ta" x="610" y="92" text-anchor="middle">超时 → cwnd 回到 1</text>
<text class="ts" x="135" y="248" text-anchor="middle">慢启动</text>
<text class="ts" x="280" y="248" text-anchor="middle">拥塞避免</text>
<text class="ts" x="460" y="248" text-anchor="middle">快速恢复</text>
<text class="ts" x="650" y="248" text-anchor="middle">重新慢启动</text>
<text class="ts" x="700" y="248">时间</text>
<rect class="bg" x="40" y="262" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="277" text-anchor="middle" dominant-baseline="middle">丢包是信号不是目的——Cubic 看丢包，BBR 看带宽与最小 RTT</text>
</svg>
<figcaption>图 2：超时比三个重复 ACK 严重得多——前者把窗口打回 1，后者只是减半</figcaption>
</figure>'''

FIG_FRAGMENT = '''<figure class="fig">
<svg viewBox="0 0 760 244" class="dg" role="img" aria-label="图 2：UDP 数据报被 IP 分片后，任一分片丢失会导致整个数据报作废">
<text class="th" x="380" y="34" text-anchor="middle">IP 分片：丢一片，整个数据报作废</text>
<rect class="b2" x="40" y="56" width="180" height="44" rx="9"/>
<text class="ts" x="130" y="78" text-anchor="middle" dominant-baseline="middle">UDP 3000 字节</text>
<line class="l" x1="220" y1="78" x2="260" y2="78" marker-end="url(#arr)"/>
<rect class="b1" x="260" y="56" width="140" height="44" rx="9"/>
<text class="tm" x="330" y="78" text-anchor="middle" dominant-baseline="middle">片 1  1480B</text>
<rect class="b1" x="410" y="56" width="140" height="44" rx="9"/>
<text class="tm" x="480" y="78" text-anchor="middle" dominant-baseline="middle">片 2  1480B</text>
<rect class="b4" x="560" y="56" width="140" height="44" rx="9"/>
<text class="tm" x="630" y="78" text-anchor="middle" dominant-baseline="middle">片 3  丢失</text>
<line class="l" x1="330" y1="100" x2="400" y2="128" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="100" x2="480" y2="128" marker-end="url(#arr)"/>
<line class="la" x1="630" y1="100" x2="560" y2="128" marker-end="url(#arr-a)"/>
<rect class="b4" x="260" y="130" width="440" height="44" rx="9"/>
<text class="tb" x="480" y="152" text-anchor="middle" dominant-baseline="middle">重组失败，3000 字节全部丢弃</text>
<text class="ts" x="380" y="192" text-anchor="middle">丢包率 1% 的链路，分 3 片后整包丢失率升到约 3%</text>
<rect class="bg" x="40" y="204" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="219" text-anchor="middle" dominant-baseline="middle">所以 QUIC 把初始包控制在 1200 字节内，避开分片</text>
</svg>
<figcaption>图 2：分片放大了丢包的影响——片数越多，整包存活率越低</figcaption>
</figure>'''

FIG_SOCKET_BUF = '''<figure class="fig">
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
</figure>'''

write(
 'transport/udp','基础',['UDP','端口','校验和','DNS','QUIC'],
 'UDP 的首部、校验和与无连接语义：为什么 DNS、音视频与 QUIC 选择 UDP，以及应用层需要自己补什么。',
 'UDP：简单与适用场景',
 ['UDP 只提供端口复用与可选的校验和，不保证送达、顺序与不重复。',
  '首部仅 8 字节：源端口、目的端口、长度、校验和。',
  '低延迟和可自定义可靠策略，是 DNS、RTP、QUIC 选择 UDP 的原因。'],
 [
  ('## 一、UDP 首部',
   '```text\n源端口(2) | 目的端口(2) | 长度(2) | 校验和(2)\n```\n\n'
   '长度包括首部与数据，最小 8。校验和在 IPv4 中可选、在 IPv6 中必须计算。\n\n'
   '> [!NOTE] UDP 不是「不可靠到不能用」\n> 它只是把可靠性的决定权交给应用：要重传自己加，要顺序自己排。'),
  ('## 二、为什么需要 UDP',
   '- **低延迟**：没有握手、没有队头阻塞；\n'
   '- **多播/广播**：DNS 查询、服务发现；\n'
   '- **可定制可靠**：QUIC 在 UDP 上实现自己的拥塞与重传；\n'
   '- **容忍丢包**：实时音视频丢一帧比延迟上升更好。'),
  ('## 三、应用层要补什么',
   '| 需求 | 应用层做法 |\n| --- | --- |\n'
   '| 可靠送达 | 序号 + ACK + 重传 |\n'
   '| 顺序 | 缓冲区按序号排序 |\n'
   '| 去重 | 序号窗口 |\n'
   '| 拥塞控制 | 限制发送速率 |\n\n'
   'QUIC 正是在用户态实现了这一整套机制。'),
  ('## 四、UDP 的坑：分片放大丢包',
   '最容易被低估的一条是**分片**。以太网 MTU 1500，去掉 IP 首部 20 字节，'
   '一个 UDP 数据报超过约 1472 字节就会被 IP 分片。\n\n'
   + FIG_FRAGMENT + '\n\n'
   '**分片丢失不会单独重传**——IP 层没有重传机制，任何一片丢了，整个数据报都重组不出来，'
   '上层应用**什么都收不到**，连"收到一半"都没有。所以链路丢包率 1% 时，分成 3 片的数据报'
   '实际丢失率接近 3%。\n\n'
   '另外两条：\n\n'
   '- **没有拥塞控制**，滥用会加剧网络拥塞，也更容易被运营商限速；\n'
   '- **NAT 映射超时短**（常见 30 秒～2 分钟，远短于 TCP），长连接必须定期发保活包。'),
 ],
 fig([(25,66,130,44,'应用数据','DNS/RTP','b1'),(180,66,130,44,'UDP 首部','8 字节','b2'),
      (335,66,130,44,'IP 包','无连接发送','b3'),(490,66,120,44,'网络','可能丢/乱序','b5'),
      (635,66,100,44,'应用处理','自定策略','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：UDP 只做最小封装，可靠性由应用决定',
     head='UDP 是「便宜的传输管道」',foot='8 字节首部 · 无握手 · 无重传 · 无拥塞控制'),
 ('什么时候别用 UDP',
  ['需要严格可靠且顺序的文件传输，TCP 更省事。',
   '企业防火墙可能限制 UDP，部署前要验证。',
   '大数据报触发 IP 分片，丢包率会明显上升。'],
 ('MTU 与 UDP', '控制单个 UDP 数据报小于路径 MTU，避免分片；QUIC 通常把初始包控制在 1200 字节内。')),
 ['以为 UDP 不需要校验和', '用 UDP 传大文件却不做分片控制', '在受限网络里默认 UDP 可用',
  '认为 QUIC 等于「裸 UDP」', '忽略 NAT 超时导致长连接中断'],
 [('UDP 首部包含哪些字段？',
   '源端口、目的端口、长度与校验和，共 8 字节。'),
  ('为什么 QUIC 基于 UDP？',
   'UDP 无握手与队头阻塞，QUIC 可以在用户态自定义重传、拥塞控制与加密策略。'),
  ('UDP 应用需要自己解决哪些问题？',
   '可靠送达、顺序、去重与拥塞控制，视业务需求选择实现。'),
  ('为什么大 UDP 数据报风险高？',
   '会被 IP 分片，任一分片丢失整包作废；应控制数据报小于路径 MTU。')],
 example=('DNS 查询的 UDP 包', '''```text
UDP src port 53124, dst port 53, len 37, checksum 0xabcd
DNS ID 0x1234, flags 0x0100 (标准查询), QNAME example.com, QTYPE A
```

服务器用 53 端口回响应；若响应超过 512 字节且客户端不支持 EDNS0，会改用 TCP。'''),
 advanced=('UDP 负载均衡与 NAT', '''UDP 没有连接状态，但 NAT 与负载均衡仍会维护「五元组 → 外部映射」的会话表：

- 超时通常短于 TCP，长连接要定期发保活包；
- 负载均衡按五元组哈希选择后端，客户端端口变化会导致路由到不同实例；
- QUIC 用 Connection ID 而非五元组标识连接，正是为了解决网络切换与 NAT 重绑定问题。''')
)

write(
 'transport/tcp-connection','进阶',['TCP','三次握手','四次挥手','状态机','TIME_WAIT'],
 'TCP 连接管理与状态机：三次握手、四次挥手、TIME_WAIT 的意义，以及 SYN 洪泛与半开连接。',
 'TCP 连接管理与状态机',
 ['三次握手交换初始序号并确认双方收发能力；四次挥手是因为 TCP 是全双工的。',
  'TIME_WAIT 主动关闭方等待 2MSL，确保最后一个 ACK 到达并让旧报文失效。',
  'SYN 洪泛利用半开连接占满 backlog；SYN Cookie 是常见防护。'],
 [
  ('## 一、三次握手',
   '```text\nClient → SYN(seq=x)          → Server\nClient ← SYN-ACK(seq=y, ack=x+1) ← Server\nClient → ACK(ack=y+1)        → Server\n```\n\n'
   '握手同时协商 MSS、窗口扩大因子、SACK  permitted 等选项。'),
  ('## 二、四次挥手',
   '```text\nA → FIN → B        A: FIN_WAIT_1\nB → ACK → A        A: FIN_WAIT_2\nB → FIN → A        B: LAST_ACK\nA → ACK → B        A: TIME_WAIT\n```\n\n'
   '因为每个方向要单独关闭，所以是四次而不是三次。'),
  ('## 三、TIME_WAIT 为什么必须有',
   'TIME_WAIT 出现在**主动关闭方**，要等 2MSL 才真正释放。它解决两个问题：\n\n'
   '**① 保证最后那个 ACK 能重传。** 如果 A 发完 ACK 就直接 CLOSED，而这个 ACK 在路上丢了，'
   'B 会重发 FIN——此时 A 已经不存在，只能回一个 RST，B 侧看到的就是异常关闭而不是正常关闭。\n\n'
   + FIG_TIME_WAIT + '\n\n'
   '**② 让本次连接的旧报文在网络中失效。** 2MSL 之后，这条四元组上的所有残留报文都已超时丢弃，'
   '新连接即使复用同一个四元组也不会收到上一条连接的数据。\n\n'
   '> [!NOTE] 大量 TIME_WAIT 不一定是故障\n'
   '> 短连接高并发服务天然会有很多 TIME_WAIT——每秒 1 万条短连接、MSL 30 秒的话，'
   '稳态就是 `10000 × 60 = 60 万` 条。先确认端口范围和内存是不是真的不够，再谈调优。'),
  ('## 四、半开与 SYN 洪泛',
   '服务端收到 SYN 后分配传输控制块并回 SYN-ACK，进入 SYN_RCVD（半开）。攻击者伪造源地址发大量 SYN，'
   '这些连接永远等不到第三次握手，会把半连接队列占满，正常用户的 SYN 就被丢弃。\n\n'
   '**SYN Cookie** 的思路是不提前分配资源：把连接信息编码进 SYN-ACK 的初始序号里，'
   '等客户端回 ACK 时再从序号反解出来重建状态。代价是放弃了一部分 TCP 选项协商。\n\n'
   '```bash\n'
   '# 半连接队列溢出会计数在这里\n'
   'netstat -s | grep -i "SYNs to LISTEN"\n'
   '# 开启 SYN Cookie（通常默认已开）\n'
   'sysctl net.ipv4.tcp_syncookies\n'
   '```\n\n'
   '> [!WARNING] SYN_RECV 暴涨不一定是攻击\n'
   '> 回程路径不通时，SYN-ACK 发得出去但 ACK 回不来，现象和 SYN 洪泛一模一样。'
   '先看源 IP 是否分散——攻击通常源地址高度随机，而路由问题的源地址是真实客户端。'),
 ],
 fig([(25,62,140,44,'CLOSED','初始','b1'),(185,62,145,44,'SYN_SENT','发 SYN','b2'),
      (350,62,150,44,'ESTABLISHED','收发数据','b3'),(520,62,100,44,'FIN_WAIT','主动关闭','b5'),
      (640,62,95,44,'TIME_WAIT','2MSL','b1')],
     [(165,84,185,84,'l'),(330,84,350,84,'l'),(500,84,520,84,'l'),(620,84,640,84,'l')],
     '图 1：TCP 连接状态主干，TIME_WAIT 出现在主动关闭侧',
     head='全双工决定了关闭要四次',foot='2MSL 保证 ACK 可达 · SYN Cookie 防半开耗尽'),
 ('四种异常状态各指向什么问题',
  ['**CLOSE_WAIT 堆积**：本端收到 FIN 却没调用 close，是**应用代码 bug**，不是调优问题——通常是异常路径上漏了关闭。',
   '**SYN_RECV 堆积**：SYN 洪泛，或回程路径不通导致 ACK 回不来。看源 IP 是否分散能区分两者。',
   '**TIME_WAIT 堆积**：短连接负载的正常现象。只有在端口耗尽（`Cannot assign requested address`）时才需要处理。',
   '**FIN_WAIT_2 堆积**：对端收到 FIN 后迟迟不发自己的 FIN，通常是对端应用卡住了。'],
 ('先问是哪一侧主动关闭', 'TIME_WAIT 永远落在主动关闭方。短连接服务让客户端主动关闭，TIME_WAIT 就分散到了客户端。')),
 ['**CLOSE_WAIT 当成正常状态不管** —— 它是应用没 close，调内核参数没有任何用',
  '**盲目调小 TIME_WAIT** —— 先确认是不是真的端口耗尽；`tcp_tw_reuse` 在 NAT 环境有副作用',
  '**认为四次挥手能合并成三次** —— 只有被动方没有待发数据时才可能合并 ACK 与 FIN',
  '**只看 backlog 不看溢出计数** —— `netstat -s` 里的 SYN 丢弃计数才是实锤',
  '**SYN_RECV 一涨就判定被攻击** —— 回程不通的现象完全一样'],
 [('三次握手交换了什么？',
   '双方的初始序号，以及 MSS、窗口扩大因子、SACK permitted、时间戳等选项，同时确认两个方向都能收发。'),
  ('为什么挥手需要四次？什么时候可能是三次？',
   'TCP 全双工，每个方向要单独关闭。被动方收到 FIN 时如果已经没有待发数据，可以把 ACK 和自己的 FIN 合并成一个包，这时就是三次。'),
  ('TIME_WAIT 的两个作用是什么？出现在哪一侧？',
   '保证最后一个 ACK 能重传（否则对端重发 FIN 时本端已消失，只能回 RST），以及让旧报文在网络中超时失效。它只出现在主动关闭方。'),
  ('每秒 1 万条短连接、MSL 30 秒，稳态有多少 TIME_WAIT？',
   '约 60 万条（10000 × 2 × 30）。这是正常现象，只有在端口范围耗尽时才需要处理。'),
  ('大量 CLOSE_WAIT 说明什么？调内核参数有用吗？',
   '本端收到 FIN 后没有调用 close，是应用代码问题，通常在异常路径上漏了关闭。调任何内核参数都没用。'),
  ('怎么区分 SYN 洪泛和回程路径不通？',
   '两者都表现为 SYN_RECV 堆积。看源 IP 分布：攻击的源地址高度随机且分散，回程问题的源地址是真实客户端且相对集中。')],
 example=('用 ss 看状态', '''```bash
ss -tan state established | wc -l
ss -tan state time-wait | wc -l
ss -tan state close-wait | wc -l
ss -tan state syn-recv | wc -l
```

一台正常服务上 CLOSE_WAIT 应接近 0；SYN_RECV 突然暴涨要查攻击或回程路径。'''),
 advanced=('同时打开与同时关闭', '''TCP 支持双方同时发起 SYN（同时打开）与同时发送 FIN（同时关闭），状态转移路径与常规不同，最终都能到 ESTABLISHED 或 CLOSED。

理解这些边界情况的意义在于：状态机是**对称性设计**，不是为某一端写死的流程。排查工具里的异常状态（如 SYN_RECV 长期停留）往往就是某一侧没有按预期推进状态。''')
)

write(
 'transport/tcp-control','进阶',['TCP重传','流量控制','拥塞控制','滑动窗口','BBR'],
 'TCP 可靠传输机制：序号与确认、滑动窗口、快速重传、慢启动与拥塞避免，以及 Cubic/BBR 的差异。',
 'TCP 可靠传输、流量控制与拥塞控制',
 ['可靠传输靠序号、ACK、重传与校验；流量控制保护接收方，拥塞控制保护网络。',
  '滑动窗口决定在途未确认数据量；接收窗口来自对端，拥塞窗口由本端根据网络状况调整。',
  '发送窗口 = min(接收窗口, 拥塞窗口)。'],
 [
  ('## 一、序号与确认',
   '每个字节都有序号；ACK 表示「期望收到的下一个字节」。丢包靠重传恢复，乱序靠序号重组。\n\n'
   'SACK 选项允许接收方告知已收到的非连续块，避免重传整段窗口。'),
  ('## 二、滑动窗口',
   '```text\n发送窗口 = min(rwnd, cwnd)\n```\n\n'
   '- **rwnd**：接收方通告的剩余缓冲；\n'
   '- **cwnd**：发送方根据丢包/RTT 估计的网络容量。\n\n'
   '窗口为 0 时发送方停止，靠零窗口探测恢复。'),
  ('## 三、拥塞控制的四个阶段',
   '- **慢启动**：每收到一个 ACK，cwnd 加 1 个 MSS，效果是每个 RTT 翻一倍；\n'
   '- **拥塞避免**：到达 ssthresh 后改为每个 RTT 只加 1 个 MSS，线性增长；\n'
   '- **快速重传**：收到 3 个重复 ACK 就立刻重传，不等 RTO；\n'
   '- **快速恢复**：ssthresh 和 cwnd 都减半，从这里继续线性增长，不回到 1。\n\n'
   + FIG_CWND + '\n\n'
   '**两种丢包信号的严重程度差了一个数量级**：三个重复 ACK 说明后续的包还在到达，'
   '网络只是有点挤，所以窗口减半；而超时意味着连 ACK 都没了，网络可能已经断了，'
   '所以 cwnd 直接打回 1 重新慢启动。一次超时的吞吐代价远大于一次快速重传——'
   '这也是为什么 SACK 和时间戳选项值得开：它们能让发送方更准确地判断"到底丢了哪个包"，'
   '避免把乱序误判成丢包。\n\n'
   'Cubic 以**丢包**为主要信号，在深缓冲链路上会把缓冲填满才退避（bufferbloat）；'
   'BBR 则主动测量**带宽与最小 RTT**，不等丢包就控制发送速率。'),
  ('## 四、队头阻塞',
   'TCP 保证字节流**有序**交付：一个包丢失，后续已经到达的数据只能留在内核缓冲里，'
   '不能交给应用，直到空缺被重传补齐。\n\n'
   '```text\n'
   '收到：  [1][2][ ][4][5][6]       ← 3 号丢了\n'
   '交给应用：[1][2]                   ← 4/5/6 已在内核，但必须等\n'
   '重传补齐：[1][2][3][4][5][6]       ← 这时才一起交付\n'
   '```\n\n'
   '代价是**一次丢包的延迟惩罚是一个 RTT**（快速重传）或一个 RTO（超时），而且这段时间内'
   '后面所有数据都在等。\n\n'
   '> [!NOTE] HTTP/2 的队头阻塞在更高一层\n'
   '> HTTP/2 在应用层把多个流复用到一条 TCP 连接上，解决了 HTTP/1.1 的请求级队头阻塞。'
   '但 TCP 这一层的阻塞依然存在——某个流的一个包丢了，**其他流的数据也会被卡住**，'
   '因为它们在同一个字节流里。这正是 HTTP/3 改用 QUIC（基于 UDP、每个流独立重传）的核心动机。'),
 ],
 fig([(25,68,135,46,'序号/ACK','可靠交付','b1'),(185,68,135,46,'rwnd','接收方缓冲','b2'),
      (345,68,135,46,'cwnd','网络容量','b3'),(505,68,100,46,'发送窗口','取较小值','b5'),
      (630,68,105,46,'数据在途','滑动前进','b1')],
     [(160,91,185,91,'l'),(320,91,345,91,'l'),(480,91,505,91,'l'),(605,91,630,91,'l')],
     '图 1：发送窗口由接收能力与网络容量共同决定',
     head='流量控制管两端，拥塞控制管中间',
     foot='swnd = min(rwnd, cwnd) · SACK 减少无效重传'),
 ('重传不是越多越好',
  ['超时重传会触发慢启动，引起吞吐骤降。',
   '虚假重传（乱序导致）会浪费带宽；SACK 与时间戳能改善判断。',
   '监控重传率比看带宽利用率更能反映链路质量。'],
 ('BBR 不是万能药', '在高丢包或浅缓冲链路表现好；在数据中心短 RTT 场景要与 Cubic 实测对比。')),
 ['**把 rwnd 与 cwnd 混为一谈** —— 前者是对端告诉你的，后者是本端自己估的，一个在报文里一个在内存里',
  '**认为丢包一定意味着拥塞** —— 无线链路的丢包多数是误码，此时退避只会白白损失吞吐',
  '**不开 SACK 和时间戳** —— 没有它们，乱序很容易被误判成丢包，触发不必要的重传',
  '**窗口为 0 后不发零窗口探测** —— 对端的窗口更新通告如果丢了，连接会永久挂住',
  '**只看平均 RTT 不看重传率** —— 重传率才直接反映链路质量，平均 RTT 会被正常包稀释'],
 [('发送窗口由什么决定？这两个量的来源有什么不同？',
   'min(rwnd, cwnd)。rwnd 是对端在 TCP 首部里通告的剩余缓冲，是收到的；cwnd 是本端根据丢包和 RTT 自己估算的网络容量，只存在于本端内存里。'),
  ('流量控制与拥塞控制分别保护谁？',
   '流量控制保护**接收方**的缓冲不被淹没，靠 rwnd；拥塞控制保护**中间网络**不被塞满，靠 cwnd。'),
  ('三个重复 ACK 和超时，为什么处理方式差别这么大？',
   '三个重复 ACK 说明后续的包还在到达，网络只是有点挤，所以 cwnd 减半继续；超时说明连 ACK 都没了，网络可能已断，所以 cwnd 打回 1 重新慢启动。一次超时的吞吐代价远大于一次快速重传。'),
  ('TCP 队头阻塞指什么？HTTP/2 为什么没解决它？',
   '字节流必须按序交付，一个丢包会让后续已到达的数据滞留在内核缓冲里。HTTP/2 只在应用层把多个流复用到一条 TCP 连接上，TCP 层的阻塞依然存在——一个流丢包会卡住所有流，这是 HTTP/3 改用 QUIC 的核心动机。'),
  ('SACK 和时间戳选项解决什么问题？',
   '让发送方准确知道"到底丢了哪个包"而不只是"从哪里开始没收到"，从而避免重传整段窗口；时间戳还能改善 RTT 采样精度，减少虚假重传。'),
  ('Cubic 和 BBR 的信号有什么不同？',
   'Cubic 以丢包为主要信号，在深缓冲链路上会把缓冲填满才退避（bufferbloat）；BBR 主动测量带宽与最小 RTT，不等丢包就控制发送速率。')],
 example=('算一次发送窗口', '''```text
接收方通告 rwnd = 64 KB
本端 cwnd = 32 KB
MSS = 1460 B

发送窗口 = 32 KB → 最多约 22 个 MSS 在途未确认
若 ACK 正常返回，窗口向右滑动，可继续发送
```'''),
 advanced=('RTT 采样与重传超时', '''RTO 基于平滑 RTT 与抖动计算（Jacobson 算法），不能简单设成固定值。

- RTT 采样受延迟 ACK 影响，时间戳选项能改善；
- 重传报文的 RTT 样本不能与原始数据混算（Karn 算法）；
- RTO 太小会造成虚假重传，太大则丢包恢复慢。

BBR 的变化在于：它主动测量带宽与最小 RTT，用模型而不是丢包来驱动发送速率。''')
)

write(
 'transport/socket','进阶',['Socket','内核缓冲','backlog','SO_REUSEADDR','非阻塞IO'],
 'Socket 编程与内核缓冲：listen backlog、发送/接收缓冲、端口复用与非阻塞 IO 的真实行为。',
 'Socket 编程与内核缓冲',
 ['Socket 是应用与内核网络栈的接口；真正的数据收发由内核缓冲与协议状态机完成。',
  'listen backlog 决定待处理连接队列；溢出会导致客户端连接超时或被 RST。',
  'SO_SNDBUF/SO_RCVBUF 只是给内核的建议值，实际会翻倍并受系统上限约束。'],
 [
  ('## 一、连接建立相关',
   '```c\nint fd = socket(AF_INET, SOCK_STREAM, 0);\nsetsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));\nbind(fd, ...);\nlisten(fd, 128);\n```\n\n'
   '`listen()` 的 backlog 在不同系统上含义不同（未完成/已完成队列之和或已完成队列）。高并发服务要配合内核参数调优。'),
  ('## 二、缓冲区：write 成功到底意味着什么',
   FIG_SOCKET_BUF + '\n\n'
   '- `SO_SNDBUF`：内核发送缓冲。**写入成功只代表数据拷进了这块缓冲**，没发出去，更没被收到；\n'
   '- `SO_RCVBUF`：内核接收缓冲。它满了之后 TCP 会把通告窗口缩小，最终缩到 0 让对端停发；\n'
   '- 设置值通常被内核**加倍**（用于记账开销），并受 `rmem_max` / `wmem_max` 限制，'
   '所以 `getsockopt` 读回来的值和你设的往往不一样。\n\n'
   '> [!WARNING] 显式设置会关掉内核的自动调节\n'
   '> Linux 默认在 `tcp_rmem` / `tcp_wmem` 给的区间里动态伸缩缓冲。一旦调用 `setsockopt` 显式设定，'
   '这个 socket 的自动调节就关闭了——而你拍的值往往小于自动调节的上限，等于**封死了往上调的空间**。'
   '绝大多数情况下不要设，让内核自己调。\n\n'
   '> [!NOTE] 缓冲不是越大越好\n> 过大会增加排队延迟（bufferbloat）；先用 BDP 估算，再实测。'),
  ('## 三、阻塞与非阻塞',
   '| 模式 | 行为 |\n| --- | --- |\n'
   '| 阻塞 | read/write 等待直到完成 |\n'
   '| 非阻塞 | 立即返回 EAGAIN，需要事件通知 |\n'
   '| IO 多路复用 | select/poll/epoll 监听就绪事件 |\n\n'
   'epoll 的 ET 模式要求一次事件内读完所有数据，否则后续不再通知。'),
  ('## 四、常见选项',
   '- `TCP_NODELAY`：禁 Nagle，降低小包延迟；\n'
   '- `SO_KEEPALIVE`：小时级探测，不能替代应用心跳；\n'
   '- `SO_LINGER`：控制 close 时是否等待数据发送；\n'
   '- `SO_REUSEPORT`：多进程/线程绑定同一端口分担 accept。'),
 ],
 fig([(25,66,135,46,'应用进程','read/write','b1'),(185,66,135,46,'Socket 层','选项/语义','b2'),
      (345,66,135,46,'内核缓冲','sndbuf/rcvbuf','b3'),(505,66,100,46,'TCP 状态机','窗口/重传','b5'),
      (630,66,105,46,'网卡','发包/收包','b1')],
     [(160,89,185,89,'l'),(320,89,345,89,'l'),(480,89,505,89,'l'),(605,89,630,89,'l')],
     '图 1：Socket 只是入口，数据在内核缓冲与协议栈中流转',
     head='write 成功 ≠ 对端收到',foot='backlog · 缓冲区 · 非阻塞事件，是三个关键点'),
 ('close 不代表数据已送达',
  ['默认 close 会尝试把发送缓冲数据发完，但不等待对端确认。',
   'SO_LINGER 设置不当会强制 RST，导致对端看到连接重置。',
   '优雅关闭要靠应用层协议确认，而不是 Socket 选项。'],
 ('ET 模式要一次读完', '边缘触发下只读一部分数据会导致事件丢失，连接卡住。')),
 ['把 write 成功当成对端已收到', 'backlog 设置过小不监控溢出', '以为缓冲设置值就是实际值',
  'ET 模式只读一次就返回', '用 TCP_NODELAY 解决所有延迟问题'],
 [('listen 的 backlog 作用是什么？',
   '限制待处理连接队列长度；溢出会导致客户端连接超时或被 RST。'),
  ('SO_SNDBUF/SO_RCVBUF 的设置值等于实际值吗？',
   '不等于。内核通常会翻倍并受系统上限约束，应用需要通过 getsockopt 确认。'),
  ('阻塞与非阻塞 Socket 的区别是什么？',
   '阻塞调用会等到完成；非阻塞立即返回 EAGAIN，需要配合 epoll 等事件通知。'),
  ('epoll 的 ET 模式有什么要求？',
   '一次事件通知内必须把数据读完，否则后续数据到达不会再触发通知。')],
 example=('查看 Socket 缓冲', '''```c
int sz;
socklen_t len = sizeof(sz);
getsockopt(fd, SOL_SOCKET, SO_SNDBUF, &sz, &len);
printf("send buffer actual: %d\\n", sz);
```

Linux 上还可查看：

```bash
cat /proc/sys/net/ipv4/tcp_wmem
cat /proc/sys/net/core/wmem_max
```'''),
 advanced=('SO_REUSEPORT 与负载均衡', '''多个 Socket 绑定同一端口时，内核按五元组哈希把新连接分发到不同 Socket，避免单进程 accept 瓶颈。

注意：

- 每个 Socket 应有独立的事件循环，避免跨线程争用；
- 连接建立后固定归属某个 Socket，不能用它做请求级负载均衡；
- 配合 `SO_REUSEADDR` 才能快速重启服务。''')
)

print('transport done')
