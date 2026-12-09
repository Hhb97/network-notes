#!/usr/bin/env python3
"""补充 4 篇传输与应用/安全专题。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_QUIC_RTT = '''<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：建连往返次数对比，QUIC 把传输握手与 TLS 握手合并">
<text class="th" x="380" y="34" text-anchor="middle">建连要几个 RTT</text>
<text class="ts" x="40" y="69" dominant-baseline="middle">TCP + TLS 1.2</text>
<rect class="b4" x="190" y="56" width="330" height="26" rx="7"/>
<text class="tm" x="355" y="69" text-anchor="middle" dominant-baseline="middle">3 RTT</text>
<text class="ts" x="40" y="107" dominant-baseline="middle">TCP + TLS 1.3</text>
<rect class="b3" x="190" y="94" width="220" height="26" rx="7"/>
<text class="tm" x="300" y="107" text-anchor="middle" dominant-baseline="middle">2 RTT</text>
<text class="ts" x="40" y="145" dominant-baseline="middle">QUIC 首次</text>
<rect class="b2" x="190" y="132" width="110" height="26" rx="7"/>
<text class="tm" x="245" y="145" text-anchor="middle" dominant-baseline="middle">1 RTT</text>
<text class="ts" x="40" y="183" dominant-baseline="middle">QUIC 0-RTT</text>
<rect class="b2" x="190" y="170" width="30" height="26" rx="7"/>
<text class="ta" x="235" y="183" dominant-baseline="middle">0 RTT（但可被重放）</text>
<rect class="bg" x="40" y="210" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="225" text-anchor="middle" dominant-baseline="middle">QUIC 把传输握手与 TLS 握手合并成一次往返</text>
</svg>
<figcaption>图 2：省下的 RTT 在高延迟链路上最明显，跨地域尤其值</figcaption>
</figure>'''

FIG_MPTCP = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：一条 MPTCP 连接由 Wi-Fi 与蜂窝两条子流同时承载">
<text class="th" x="380" y="34" text-anchor="middle">一条连接，多条子流</text>
<rect class="b1" x="40" y="80" width="140" height="50" rx="9"/>
<text class="tb" x="110" y="96" text-anchor="middle" dominant-baseline="middle">手机</text>
<text class="ts" x="110" y="116" text-anchor="middle" dominant-baseline="middle">应用看到 1 条连接</text>
<line class="l" x1="180" y1="95" x2="240" y2="75" marker-end="url(#arr)"/>
<line class="l" x1="180" y1="115" x2="240" y2="135" marker-end="url(#arr)"/>
<rect class="b2" x="240" y="56" width="180" height="38" rx="8"/>
<text class="ts" x="330" y="75" text-anchor="middle" dominant-baseline="middle">子流 1：Wi-Fi</text>
<rect class="b3" x="240" y="116" width="180" height="38" rx="8"/>
<text class="ts" x="330" y="135" text-anchor="middle" dominant-baseline="middle">子流 2：5G</text>
<line class="l" x1="420" y1="75" x2="480" y2="95" marker-end="url(#arr)"/>
<line class="l" x1="420" y1="135" x2="480" y2="115" marker-end="url(#arr)"/>
<rect class="b1" x="480" y="80" width="160" height="50" rx="9"/>
<text class="tb" x="560" y="96" text-anchor="middle" dominant-baseline="middle">服务器</text>
<text class="ts" x="560" y="116" text-anchor="middle" dominant-baseline="middle">同一条连接</text>
<rect class="bg" x="40" y="166" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="184" text-anchor="middle" dominant-baseline="middle">Wi-Fi 断了，流量自动切到 5G，应用层的连接不断</text>
<text class="ts" x="380" y="204" text-anchor="middle" dominant-baseline="middle">代价：中间设备可能不认识 MPTCP 选项，直接剥掉或丢弃</text>
</svg>
<figcaption>图 2：切换网络时连接不断，代价是对中间设备的兼容性要求</figcaption>
</figure>'''

FIG_GRPC_MODES = '''<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：gRPC 的四种调用模式，都承载在 HTTP/2 的流上">
<text class="th" x="380" y="34" text-anchor="middle">四种调用模式，都跑在 HTTP/2 的流上</text>
<rect class="b1" x="40" y="56" width="330" height="60" rx="9"/>
<text class="tb" x="205" y="76" text-anchor="middle" dominant-baseline="middle">一元 Unary</text>
<text class="ts" x="205" y="96" text-anchor="middle" dominant-baseline="middle">请求 1 → 响应 1</text>
<rect class="b2" x="390" y="56" width="330" height="60" rx="9"/>
<text class="tb" x="555" y="76" text-anchor="middle" dominant-baseline="middle">服务端流</text>
<text class="ts" x="555" y="96" text-anchor="middle" dominant-baseline="middle">请求 1 → 响应 N</text>
<rect class="b3" x="40" y="128" width="330" height="60" rx="9"/>
<text class="tb" x="205" y="148" text-anchor="middle" dominant-baseline="middle">客户端流</text>
<text class="ts" x="205" y="168" text-anchor="middle" dominant-baseline="middle">请求 N → 响应 1</text>
<rect class="b5" x="390" y="128" width="330" height="60" rx="9"/>
<text class="tb" x="555" y="148" text-anchor="middle" dominant-baseline="middle">双向流</text>
<text class="ts" x="555" y="168" text-anchor="middle" dominant-baseline="middle">请求 N ↔ 响应 N，互不等待</text>
<rect class="bg" x="40" y="200" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="217" text-anchor="middle" dominant-baseline="middle">每次调用占用一个 HTTP/2 流，所以并发不受 TCP 连接数限制</text>
</svg>
<figcaption>图 2：四种模式的差别只在"哪一侧可以发多条消息"</figcaption>
</figure>'''

FIG_ZERO_TRUST = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：边界模型与零信任的差别在于信任的依据是位置还是身份">
<text class="th" x="380" y="34" text-anchor="middle">边界模型 vs 零信任</text>
<rect class="bg" x="40" y="56" width="330" height="110" rx="10"/>
<text class="th" x="205" y="76" text-anchor="middle">传统边界</text>
<rect class="b3" x="60" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="105" text-anchor="middle" dominant-baseline="middle">防火墙：进来就信任</text>
<rect class="b4" x="60" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="143" text-anchor="middle" dominant-baseline="middle">内网横向移动无阻拦</text>
<rect class="bg" x="390" y="56" width="330" height="110" rx="10"/>
<text class="th" x="555" y="76" text-anchor="middle">零信任</text>
<rect class="b2" x="410" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="105" text-anchor="middle" dominant-baseline="middle">每次请求都验身份</text>
<rect class="b2" x="410" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="143" text-anchor="middle" dominant-baseline="middle">按身份微分段，默认拒绝</text>
<rect class="bg" x="40" y="178" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="196" text-anchor="middle" dominant-baseline="middle">边界模型假设内网可信，一旦攻破就畅通无阻</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">零信任把信任从「位置」移到「身份」，mTLS 是最常见的落地手段</text>
</svg>
<figcaption>图 2：信任的依据从"你在哪"换成"你是谁"</figcaption>
</figure>'''

write(
 'transport/quic','深入',['QUIC','HTTP3','连接迁移','0RTT','丢包恢复'],
 'QUIC 与 HTTP/3：基于 UDP 的可靠传输、连接 ID 与独立流控，解决 TCP 队头阻塞和连接迁移问题。',
 'QUIC 与 HTTP/3',
 ['QUIC 在 UDP 上实现可靠传输、加密与多路复用，把 TCP+TLS 的能力搬到用户态。',
  '连接由 Connection ID 标识，不依赖五元组，网络切换后可以迁移。',
  '每个流独立控制，丢包只影响本流，不再有 TCP 字节流的全局队头阻塞。'],
 [
  ('## 一、为什么需要 QUIC',
   'HTTP/2 复用一条 TCP 连接，TCP 保证字节流有序：一个丢包会阻塞所有流。QUIC 把流做成独立可靠通道，丢包只影响对应流。\n\n'
   '另外 TCP 握手 + TLS 握手需要多个 RTT，QUIC 把两者合并，1-RTT 甚至 0-RTT 建连。\n\n'
   + FIG_QUIC_RTT + '\n\n'
   '跨地域场景收益最明显：RTT 50 ms 时，TCP + TLS 1.2 光握手就要 150 ms，而 QUIC 只要 50 ms。'
   '对首屏加载这种"一次性"开销，省下的 100 ms 是实打实的。\n\n'
   '> [!NOTE] 同机房场景收益很小\n'
   '> RTT 只有零点几毫秒时，省两个 RTT 等于省 1 ms，完全看不出来。QUIC 的价值随 RTT 线性放大，'
   '所以它是**面向公网和移动网络**的优化，不是通用加速。'),
  ('## 二、核心机制',
   '- **Connection ID**：连接身份与地址解耦；\n'
   '- **独立流控**：每流与连接级双层窗口；\n'
   '- **Packet Number 单调递增**：重传包用新编号，避免 TCP 重传歧义；\n'
   '- **内置 TLS 1.3**：握手与传输层结合；\n'
   '- **连接迁移**：换网络后继续用同一连接。'),
  ('## 三、0-RTT 与重放',
   '会话恢复时客户端可在握手完成前发送数据，降低延迟。但 0-RTT 数据可能被重放，只适合幂等请求。\n\n'
   '> [!CAUTION] 不要对非幂等操作启用 0-RTT\n> 支付、下单类请求被重放会造成重复副作用。'),
  ('## 四、部署现实',
   '- UDP 443 可能被防火墙限制；\n'
   '- 运营商可能对 UDP 限速；\n'
   '- 负载均衡要识别 Connection ID 而不是五元组；\n'
   '- 观测工具需要支持 QUIC 解密或依赖服务端指标。'),
 ],
 fig([(25,66,125,44,'应用数据','多个流','b1'),(175,66,125,44,'QUIC 帧','流 ID + PN','b2'),
      (325,66,125,44,'UDP','无连接传输','b3'),(475,66,125,44,'TLS 1.3','内置握手','b5'),
      (625,66,110,44,'对端','独立流控','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：QUIC 把可靠流、加密与连接管理放在 UDP 之上',
     head='QUIC 是传输层重构，不是 HTTP 小改动',foot='连接 ID · 独立流控 · 单调包号 · 0-RTT 有风险'),
 ('观测是新挑战',
  ['传统中间设备看不到 TLS 内部，QUIC 加密范围更大。',
   '服务端指标（RTT、丢包、流数）比抓包更实用。',
   'Wireshark 可用 SSLKEYLOGFILE 解密调试，但生产要谨慎处理密钥。'],
 ('回退机制很重要', '企业网络若封 UDP，客户端应回退 HTTP/2 over TCP。')),
 ['对非幂等请求使用 0-RTT', '按五元组做 QUIC 负载均衡',
  '认为 QUIC 不需要拥塞控制', '忽略 UDP 被限速的风险',
  '用 TCP 重传逻辑理解 QUIC 包号'],
 [('QUIC 如何解决 TCP 队头阻塞？',
   '每个流独立可靠传输与流控，一个流丢包不会阻塞同一连接上的其他流。'),
  ('Connection ID 的作用是什么？',
   '把连接身份与 IP/端口解耦，使网络切换后连接仍能迁移。'),
  ('0-RTT 的风险是什么？',
   '握手前的数据可能被攻击者重放，因此只适合幂等请求。'),
  ('QUIC 部署中常见的网络问题是什么？',
   'UDP 443 被防火墙限制、运营商对 UDP 限速，以及负载均衡不识别 Connection ID。')],
 example=('观察 HTTP/3', r'''```bash
curl --http3 -v https://example.com 2>&1 | grep -i "quic\|http/3"
# 或浏览器 DevTools Network 列查看 Protocol: h3
```

若看不到 h3，先确认服务端开启 QUIC、客户端支持，并确认 UDP 443 可达。'''),
 advanced=('丢包恢复的差异', '''TCP 用序号标识数据，重传包的序号与原始包相同，于是产生「重传歧义」：收到 ACK 时无法判断它确认的是原始包还是重传包，RTT 样本因此不可靠（TCP 的应对是 Karn 算法——直接丢弃重传报文的 RTT 样本）。

QUIC 使用单调递增的 Packet Number，重传数据放在新包里，并保留原 Frame 的流偏移。这样接收端能准确区分原始传输与重传，RTT 估计更可靠。''')
)

write(
 'transport/multipath','深入',['MPTCP','多路径','无线','链路聚合','调度'],
 'MPTCP 与多路径传输：同时使用 Wi-Fi 和蜂窝网络，子流调度、拥塞控制耦合与切换体验。',
 'MPTCP 与多路径传输',
 ['MPTCP 允许一条 TCP 连接使用多条子流，把带宽聚合与链路切换对应用透明。',
  '子流有独立拥塞控制，但必须耦合，否则会不公平地抢占带宽。',
  '调度器决定包走哪条子流：低延迟优先、聚合带宽或冗余重传。'],
 [
  ('## 一、为什么需要多路径',
   '手机同时有 Wi-Fi 与 4G/5G，数据中心有多条等价路径。单路径 TCP 只能选一条，切换时连接断开。\n\n'
   'MPTCP 让多条路径同时服务一条连接，切换时可平滑迁移。\n\n'
   + FIG_MPTCP + '\n\n'
   '关键在于**应用完全无感**：它看到的还是一个普通的 socket，子流的建立、调度和失效都在内核里完成。'
   '这也是 MPTCP 和应用层多连接方案最大的区别——后者要应用自己管理多条连接和数据分配。'),
  ('## 二、子流与调度',
   '- 连接建立时协商 `MP_CAPABLE`；\n'
   '- 后续子流用 `MP_JOIN` 加入；\n'
   '- 数据按调度器分配到子流；\n'
   '- 每条子流有独立序号与确认。\n\n'
   '调度策略：minRTT（低延迟优先）、round-robin（聚合带宽）、redundant（关键数据多发）。'),
  ('## 三、拥塞控制耦合',
   '若每条子流各自独立按 TCP Cubic 增长，多子流会比单流更激进，抢占更多带宽。\n\n'
   '耦合拥塞控制（如 LIA、OLIA、Balia）保证总吞吐不超过同等条件下单流 TCP 的公平份额。'),
  ('## 四、部署限制',
   '- 需要内核与应用支持；\n'
   '- 中间设备可能误判 TCP 选项；\n'
   '- NAT/防火墙对多子流支持不一；\n'
   '- 服务器侧要能处理多地址。'),
 ],
 fig([(25,66,130,44,'应用连接','MPTCP','b1'),(180,66,130,44,'子流 1','Wi-Fi','b2'),
      (335,66,130,44,'子流 2','5G','b3'),(490,66,120,44,'调度器','RTT/带宽','b5'),
      (635,66,100,44,'服务端','重组数据','b1')],
     [(155,88,180,88,'l'),(155,88,335,88,'l'),(310,88,490,88,'l'),(465,88,635,88,'l')],
     '图 1：MPTCP 把一条连接拆成多条子流，调度器决定包去哪条路',
     head='多路径不是简单地开两条 TCP',foot='子流独立序号 · 耦合拥塞控制 · 调度策略'),
 ('切换体验是关键价值',
  ['Wi-Fi 断开后，流量可继续走蜂窝子流，应用层不感知。',
   '切换瞬间仍可能有丢包与延迟抖动，关键业务要做冗余。',
   '移动端省电策略可能限制多子流同时使用。'],
 ('公平性不能忘', '不耦合的拥塞控制会让多路径用户占便宜，损害单路径用户。')),
 ['把多子流当多条独立 TCP 调优', '忽略拥塞控制耦合',
  '所有包都走最低 RTT 子流导致其他链路闲置', '中间设备不支持 MPTCP 却不回退',
  '忽略移动端电量消耗'],
 [('MPTCP 的核心价值是什么？',
   '把一条连接拆成多条子流，实现带宽聚合与网络切换时的连接保持。'),
  ('为什么要做耦合拥塞控制？',
   '避免多条子流各自激进增长，占用超过公平份额的带宽。'),
  ('常见子流调度策略有哪些？',
   'minRTT（低延迟优先）、round-robin（带宽聚合）与 redundant（冗余重传）。'),
  ('MPTCP 部署的主要限制是什么？',
   '需要内核与应用支持，中间设备与 NAT 可能不兼容，移动端还有电量限制。')],
 example=('Linux 开启 MPTCP', '''```bash
sysctl net.mptcp.enabled=1
ip mptcp limits set subflows 2 add_addr_accepted 2
ip mptcp endpoint add 192.168.1.20 dev wlan0 signal
ip mptcp endpoint add 10.0.0.5 dev cellular0 subflow
ss -M
```'''),
 advanced=('与链路聚合的区别', '''链路聚合（LACP）在二层把多条物理链路绑成一条逻辑链路，哈希通常按流进行，单条流不会跨链路拆分。

MPTCP 在传输层拆分**同一条流**，能更细粒度利用多路径，但也更复杂。两者可共存：数据中心内部用 LACP，终端多网卡场景用 MPTCP。''')
)

write(
 'application/grpc','深入',['gRPC','HTTP2','Protobuf','流控','截止时间'],
 'gRPC 的传输基础：HTTP/2 流与帧、Protobuf 序列化、截止时间与取消传播，以及为什么重试必须幂等。',
 'gRPC 与 HTTP/2 流控',
 ['gRPC 把 RPC 映射到 HTTP/2 流：一元调用占用一个流，流式调用长期占用流。',
  'HTTP/2 有连接级与流级窗口，接收慢会反压发送方。',
  'Deadline 与 Cancel 必须端到端传播，否则服务端会继续做无用功。'],
 [
  ('## 一、调用映射',
   '| 调用类型 | HTTP/2 表现 |\n| --- | --- |\n'
   '| Unary | 一个请求帧 + 一个响应帧 |\n'
   '| Server streaming | 一个请求，多个响应帧 |\n'
   '| Client streaming | 多个请求帧，一个响应 |\n'
   '| Bidirectional | 双方持续发送帧 |\n\n'
   '路径形如 `/package.Service/Method`，metadata 对应 HTTP/2 header。\n\n'
   + FIG_GRPC_MODES + '\n\n'
   '四种模式的差别只在「哪一侧可以发多条消息」。**每次调用占用一个 HTTP/2 流**，'
   '所以并发数不受 TCP 连接数限制——这正是 gRPC 不需要像 HTTP/1.1 那样开连接池的原因。\n\n'
   '> [!NOTE] 一条连接也有上限\n'
   '> HTTP/2 的 `SETTINGS_MAX_CONCURRENT_STREAMS` 限制了同时活跃的流数（服务端常见 100～250）。'
   '高并发客户端仍需要多条连接，只是数量级比 HTTP/1.1 小得多。'),
  ('## 二、流控与背压',
   'HTTP/2 的 `WINDOW_UPDATE` 控制发送窗口。gRPC 客户端接收慢时，窗口不更新，服务端发送会被阻塞。\n\n'
   '> [!NOTE] 应用级背压\n> gRPC 库通常会把流控映射到应用层背压；业务 handler 要正确处理取消，否则消息会在缓冲区堆积。'),
  ('## 三、Deadline 与取消',
   'Deadline 随 metadata 传播到服务端；超时后客户端取消流，服务端应收到 cancel 信号并停止处理。\n\n'
   '如果服务端忽略取消，计算与数据库查询仍会继续，浪费资源。'),
  ('## 四、重试与幂等',
   'gRPC 的重试策略由 service config 定义。安全重试需要：\n\n'
   '- 请求带幂等键；\n'
   '- 服务端去重；\n'
   '- 服务端明确声明哪些状态码可重试。\n\n'
   '不能对所有非幂等方法盲目重试。'),
 ],
 fig([(25,66,125,44,'客户端 Stub','生成请求','b1'),(175,66,125,44,'HTTP/2 流','帧与窗口','b2'),
      (325,66,125,44,'服务端','处理 RPC','b3'),(475,66,125,44,'Deadline','取消传播','b5'),
      (625,66,110,44,'响应','流式/一元','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：gRPC 调用映射为 HTTP/2 流，Deadline 贯穿两端',
     head='gRPC 依赖 HTTP/2，不只是 Protobuf',foot='流级窗口 · 取消传播 · 幂等重试'),
 ('流式调用的状态管理',
  ['长流要处理半关闭与错误终止；任一端异常都会结束整个流。',
   '心跳或 keepalive 防止空闲连接被代理断开。',
   '背压处理不当会导致内存暴涨，应监控队列长度。'],
 ('Protobuf 兼容性', '字段编号不可复用，删除字段要 reserved；这与协议设计中的字段编号兼容原则一致。')),
 ['忽略 Deadline 传播', '对所有 RPC 盲目重试', '流式 handler 不处理背压',
  '把 HTTP/1.1 代理直接接 gRPC', '复用已删除的 Protobuf 字段编号'],
 [('gRPC 如何映射到 HTTP/2？',
   'RPC 映射为 HTTP/2 流，metadata 是 header，一元/流式调用决定帧的数量与方向。'),
  ('HTTP/2 流控对 gRPC 有什么影响？',
   '窗口不足会阻塞发送，形成背压；应用要正确处理取消，避免消息堆积。'),
  ('Deadline 为什么要传播到服务端？',
   '让服务端在客户端放弃后停止计算与查询，避免资源浪费。'),
  ('gRPC 重试的前提是什么？',
   '请求幂等、服务端去重，且只对明确可重试的状态码重试。')],
 example=('查看 gRPC 调用链', '''```bash
grpcurl -plaintext -d '{"name":"world"}' localhost:50051 helloworld.Greeter/SayHello

# 开启 Envoy gRPC 访问日志后可见：
# duration=35ms status=OK method=/helloworld.Greeter/SayHello
```'''),
 advanced=('负载与连接管理', '''gRPC 客户端通常维护长连接与连接池，HTTP/2 多路复用让单连接承载大量并发流。

注意：

- 单个连接的流上限要与应用并发匹配；
- 负载均衡若按连接分发，会导致流量倾斜，最好按请求或流感知；
- 连接漂移时，长流会中断，需要客户端重连与续传策略。''')
)

write(
 'security/zero-trust-deep','深入',['零信任','微分段','mTLS','身份','策略引擎'],
 '零信任落地：服务身份、mTLS、微分段与策略引擎，理解为什么「内网可信」假设不再成立。',
 '零信任架构落地',
 ['零信任不是某个产品，而是一组原则：默认不信任、显式验证、最小权限、持续评估。',
  '服务身份取代网络位置成为授权依据；mTLS 是常见实现方式。',
  '微分段把网络切成细粒度边界，限制横向移动。'],
 [
  ('## 一、从网络位置到身份',
   '传统模型：内网 IP 可信 → 防火墙放行整个网段。\n零信任模型：每次访问验证「谁在访问、访问什么、设备状态如何」，与来源 IP 无关。\n\n'
   '服务身份通常来自证书、SPIFFE ID 或平台签发的令牌。'),
  ('## 二、mTLS 的作用',
   '- 双向证书验证：客户端和服务端互相证明身份；\n'
   '- 加密传输：防止窃听与篡改；\n'
   '- 与策略结合：证书中的身份决定能访问哪些服务。\n\n'
   '服务网格（Istio/Linkerd）常把 mTLS 做成基础设施能力。\n\n'
   + FIG_ZERO_TRUST + '\n\n'
   '核心变化是**信任的依据**：边界模型信任「位置」——只要在内网就放行；零信任信任「身份」——'
   '每次请求都要证明你是谁、有没有权限。\n\n'
   '这个区别在横向移动时体现得最清楚：攻破一台内网机器后，边界模型下攻击者可以随意访问其他服务；'
   '零信任下他拿不到对应服务的身份凭证，依然进不去。'),
  ('## 三、微分段',
   '微分段把数据中心网络细分到工作负载级别：\n\n'
   '| 层级 | 控制粒度 |\n| --- | --- |\n'
   '| 传统防火墙 | 网段 |\n'
   '| 安全组 | VM/实例 |\n'
   '| 微分段 | 单个工作负载/服务 |\n\n'
   '> [!CAUTION] 策略爆炸\n> 规则数量会快速增长，必须从身份与标签自动生成，而不是人工逐条配。'),
  ('## 四、实施路径',
   '1. 梳理服务身份与依赖；\n'
   '2. 先观测后拦截（audit 模式）；\n'
   '3. 从关键服务开始启用 mTLS；\n'
   '4. 逐步收紧默认策略；\n'
   '5. 建立例外与回滚流程。'),
 ],
 fig([(25,66,125,44,'工作负载','身份证书','b1'),(175,66,125,44,'mTLS','双向认证','b2'),
      (325,66,125,44,'策略引擎','最小权限','b3'),(475,66,125,44,'微分段','横向隔离','b5'),
      (625,66,110,44,'目标服务','持续评估','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：零信任把授权依据从 IP 换成身份与策略',
     head='零信任不是不信任网络，而是不依赖网络',foot='身份 · mTLS · 微分段 · 持续评估'),
 ('先观测再拦截',
  ['直接开启拒绝策略会打断现有业务，先在审计模式收集依赖。',
   '证书生命周期与轮换是基础设施的一部分，不能靠人工。',
   '例外要有过期时间，避免永久白名单。'],
 ('零信任不等于无边界', '边界从网段变成策略与身份，依然需要明确设计。')),
 ['只买产品不改流程', '直接全量拦截不做观测', '证书长期不轮换',
  '人工维护大量静态白名单', '认为 VPN 就是零信任'],
 [('零信任的核心原则是什么？',
   '默认不信任、显式验证、最小权限与持续评估；授权依据是身份与上下文，而非网络位置。'),
  ('mTLS 在零信任中的作用是什么？',
   '双向证书验证服务身份，同时加密传输，并把身份交给策略引擎做授权。'),
  ('微分段解决什么问题？',
   '把网络边界细化到工作负载/服务级，限制攻击者在内网的横向移动。'),
  ('零信任落地为什么要先观测后拦截？',
   '直接拒绝会打断未知依赖；审计模式能先梳理真实调用关系，再逐步收紧策略。')],
 example=('服务身份示例', '''```text
SPIFFE ID: spiffe://example.com/ns/prod/sa/payment
证书 SAN 中携带该 ID
策略：payment 可访问 db-orders:5432，不可访问 db-users
```

授权时不再看 source IP 是否属于内网，而是看证书中的服务身份。'''),
 advanced=('策略决策与执行分离', '''零信任架构通常分为：

- PDP（策略决策点）：根据身份、设备与上下文决定是否允许；
- PEP（策略执行点）：在请求路径上执行决策（Sidecar、网关、主机防火墙）；
- 控制平面：分发策略与收集遥测。

这种分离让策略集中一致、执行点可以分布 everywhere。''')
)

print('extra transport done')
