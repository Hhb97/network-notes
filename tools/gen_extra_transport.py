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
 example=('观察 HTTP/3', r'''
```bash
# 确认协商上了 HTTP/3
curl -v --http3 https://example.com/ 2>&1 | grep -E 'ALPN|HTTP/3'

# 看服务端有没有广告 HTTP/3
curl -sI https://example.com/ | grep -i alt-svc
# alt-svc: h3=":443"; ma=86400
```

**`Alt-Svc` 是 HTTP/3 的发现机制**：第一次仍然走 HTTP/2，服务端在响应头里说「我也支持 h3，端口 443，记住 24 小时」，浏览器下次才用 QUIC 连。所以**第一次访问永远不是 HTTP/3**。

抓包看到的样子和 TCP 完全不同：

```text
IP A.51234 > B.443: UDP, length 1252      ← Initial 包，里面是 TLS ClientHello
IP B.443 > A.51234: UDP, length 1252      ← 服务端的握手
IP A.51234 > B.443: UDP, length 1200      ← 已经可以带数据了
```

**没有三次握手，因为传输层握手和 TLS 握手合并了。** 这就是 QUIC 比「TCP + TLS 1.3」少一个 RTT 的来源。

那个 1252 字节也不是随便定的：

```text
IPv6 最小 MTU 1280
减 IPv6 头 40 + UDP 头 8 = 1232
QUIC 规范要求 Initial 包至少 1200 字节（防放大攻击）
实现上常见 1200 到 1252
```

**「至少 1200」是为了防反射放大**：要求客户端的第一个包足够大，服务端的响应就不会比请求大太多，攻击者没法拿它当放大器。**这是把安全要求直接写进了包大小**，很少见但很有效。
'''),
 advanced=('丢包恢复的差异', r'''
QUIC 相对 TCP 最实在的改进，是队头阻塞的范围：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：一个包丢失时 TCP 与 QUIC 受影响的流数量不同">
<text class="th" x="380" y="28" text-anchor="middle">丢一个包，卡住几条流</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">HTTP/2 跑在 TCP 上</text>
<text class="ts" x="195" y="104" text-anchor="middle">多条流复用一个 TCP 字节流</text>
<text class="ts" x="195" y="128" text-anchor="middle">丢一个包，TCP 要按序交付</text>
<text class="ts" x="195" y="152" text-anchor="middle">所有流一起等那次重传</text>
<text class="ta" x="195" y="180" text-anchor="middle">50 条流全卡一个 RTT</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">HTTP/3 跑在 QUIC 上</text>
<text class="ts" x="565" y="104" text-anchor="middle">每条流独立编号和确认</text>
<text class="ts" x="565" y="128" text-anchor="middle">丢的包只属于某一条流</text>
<text class="ts" x="565" y="152" text-anchor="middle">其余流照常交付</text>
<text class="ta" x="565" y="180" text-anchor="middle">只有 1 条流卡住</text>
<text class="ta" x="380" y="226" text-anchor="middle">丢包率越高，这个差别越明显，弱网下尤其</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">TCP 的「按序交付」是优点，但在多路复用下变成了负担</text>
</svg>
<figcaption>图 3：问题不在 TCP 做错了什么，在于它的保证比 HTTP/2 需要的更强</figcaption>
</figure>

**这是一个很典型的「抽象泄漏」**：HTTP/2 想要的是「多条独立的流」，而 TCP 提供的是「一条有序的字节流」。把前者架在后者上，TCP 的有序性就变成了跨流的强制同步。

算一下影响有多大：

```text
丢包率 1%，一个页面 50 个资源
HTTP/2：任何一个包丢了，全部 50 条流等一个 RTT
        50 个资源平均分 100 个包，丢 1 个的概率很高
HTTP/3：只有那一条流的那个资源晚到
```

弱网（丢包 2% 到 5%）下，实测首屏时间能差三四成。而在丢包接近 0 的内网里，两者几乎没区别——**这也是 HTTP/3 在公网 CDN 上收益明显、在机房内部收益很小的原因**。

QUIC 还顺带解决了另外两件事：

- **连接迁移。** 连接身份是 Connection ID 而不是五元组，手机从 WiFi 切蜂窝、IP 变了，连接不断。TCP 做不到这一点。
- **拥塞控制在用户态。** 换算法不用等内核升级，服务端自己就能部署新算法。代价是 CPU 开销比内核态 TCP 高一截——**这是 QUIC 目前最主要的成本**。
''')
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
 example=('Linux 开启 MPTCP', r'''
```bash
# 1 内核支持检查（需要 5.6 以上）
sysctl net.mptcp.enabled                 # 应为 1

# 2 把两条链路都标成可用
ip mptcp endpoint add 192.168.1.100 dev eth0 signal
ip mptcp endpoint add 10.20.0.50  dev wwan0 subflow

# 3 允许建立几条子流
ip mptcp limits set subflow 2 add_addr_accepted 2

# 4 应用要显式用 MPTCP 协议号
# socket(AF_INET, SOCK_STREAM, IPPROTO_MPTCP)
# 或者用 mptcpize 包装现有程序
mptcpize run curl https://example.com/bigfile
```

第四步是最容易卡住的地方：**MPTCP 不是透明的**，普通 TCP 程序不会自动用上。要么改代码，要么用 `mptcpize` 做 LD_PRELOAD 劫持。

验证有没有真的用上多条链路：

```bash
ss -M                     # 看 MPTCP 连接
nstat | grep -i mptcp     # 看子流建立计数
```

**吞吐上的实际效果：**

```text
WiFi 50 Mbps + 蜂窝 30 Mbps
理想聚合      80 Mbps
实测约        70 Mbps      有调度和重排开销
```

**但聚合吞吐往往不是真正的目的。** 两条链路的 RTT 差别很大时（WiFi 10 ms、蜂窝 40 ms），调度器要决定每个包走哪条——走错了会造成乱序，接收端要缓存等待，反而更慢。

所以 MPTCP 最成熟的用法其实是**无缝切换**而不是带宽聚合：

```text
主用 WiFi，蜂窝做备份子流（backup 标记）
WiFi 断了 → 流量自动切到蜂窝，TCP 连接不断
```

苹果在 iOS 上用它做 Siri 和地图的链路保活，就是这个模式——**用户感知到的是「地铁里进隧道，应用没断」，而不是「下载变快了」**。
'''),
 advanced=('与链路聚合的区别', r'''
MPTCP 和网卡 bonding 看起来都在「用多条链路」，但层次完全不同：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：链路聚合工作在二层而 MPTCP 工作在传输层">
<text class="th" x="380" y="28" text-anchor="middle">在哪一层做聚合，决定了能跨多远</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">链路聚合（bonding）</text>
<text class="ts" x="195" y="104" text-anchor="middle">工作在二层，对上层完全透明</text>
<text class="ts" x="195" y="128" text-anchor="middle">要求两端在同一个二层域</text>
<text class="ts" x="195" y="152" text-anchor="middle">通常还要交换机配合做 LACP</text>
<text class="ta" x="195" y="180" text-anchor="middle">只能在机房内部用</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">MPTCP</text>
<text class="ts" x="565" y="104" text-anchor="middle">工作在传输层，应用要配合</text>
<text class="ts" x="565" y="128" text-anchor="middle">两条链路可以完全无关</text>
<text class="ts" x="565" y="152" text-anchor="middle">WiFi 加蜂窝、电信加联通都行</text>
<text class="ta" x="565" y="180" text-anchor="middle">能跨运营商、跨网络</text>
<text class="ta" x="380" y="226" text-anchor="middle">聚合做得越高层，能跨越的差异越大，透明度越低</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">这和前面「分层」那一页的规律是一致的</text>
</svg>
<figcaption>图 3：bonding 的透明是用「必须同一个二层域」换来的</figcaption>
</figure>

还有第三种做法值得放进来对比——**应用层多连接**：

```text
下载工具开 8 条 TCP 连接，各下一段，最后拼起来
优点：完全不依赖内核和网络，任何环境都能用
缺点：只对「可分段的大文件」有效，对交互式请求毫无帮助
      而且多条连接会抢占更多带宽份额，对别人不公平
```

三者对照：

| | 层次 | 透明度 | 跨网络 | 适合 |
| --- | --- | --- | --- | --- |
| bonding | 二层 | 完全透明 | 不行 | 服务器到交换机 |
| MPTCP | 四层 | 要改应用 | **可以** | 移动设备、双 ISP |
| 应用层多连接 | 七层 | 应用自己实现 | 可以 | 大文件下载 |

**选哪个取决于「要跨越什么差异」**：同一个机架内的两根网线，bonding 最省事；手机的 WiFi 和蜂窝，只能 MPTCP；而如果你只是想把一个大文件下快点，应用层多连接最简单。

这三行恰好也说明了一个更一般的道理：**同一个目标在不同层都能实现，层越高越灵活、越不透明，层越低越透明、限制越多。**
''')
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
 example=('查看 gRPC 调用链', r'''
gRPC 跑在 HTTP/2 上，所以可以直接用 HTTP/2 的工具看：

```bash
# 列出服务（需要服务端开了反射）
grpcurl -plaintext localhost:50051 list

# 调一次，看完整的请求与响应
grpcurl -plaintext -d '{"id":"1024"}' \
  localhost:50051 order.OrderService/GetOrder

# 抓包看 HTTP/2 帧（明文时）
tcpdump -ni any port 50051 -X
```

一次 gRPC 调用在 HTTP/2 上的样子：

```text
HEADERS 帧
  :method POST
  :path /order.OrderService/GetOrder
  content-type application/grpc
DATA 帧
  [1 字节压缩标志][4 字节长度][protobuf 消息体]
HEADERS 帧（trailer）
  grpc-status: 0
  grpc-message:
```

**三个和普通 HTTP 不一样的地方：**

- **状态码在 trailer 里，不在 header 里。** HTTP 的 `:status` 永远是 200，真正的结果在最后那个 `grpc-status`。所以**只看 HTTP 状态码监控 gRPC，会把所有失败都统计成成功**——这是接入监控时最常见的错误。
- **消息体是 protobuf，不可读。** 要看内容必须有 `.proto` 文件，或者开服务端反射让 `grpcurl` 自己拉。
- **那 5 字节的前缀是 gRPC 自己加的分帧。** 因为 HTTP/2 的 DATA 帧边界和消息边界不一定对齐，需要显式长度。

流式调用在抓包里也很好认：

```text
一元调用     一个请求 HEADERS + 一个 DATA + trailer
服务端流式   一个请求，多个响应 DATA 帧，最后才 trailer
双向流式     两个方向的 DATA 帧交错出现，连接长期保持
```

**最后一种在排查时最麻烦**，因为一条连接上可能同时有几十个流在跑——`-X` 抓出来是混在一起的，要靠 HTTP/2 的 Stream ID 才能分开。
'''),
 advanced=('负载与连接管理', r'''
gRPC 用长连接 + 多路复用，这让四层负载均衡失效：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：四层负载均衡下 gRPC 长连接导致后端负载不均">
<text class="th" x="380" y="28" text-anchor="middle">连接只建一次，之后请求再多也不换后端</text>
<rect class="b1" x="30" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="86" text-anchor="middle" dominant-baseline="middle">客户端</text>
<line class="l" x1="170" y1="86" x2="198" y2="86" marker-end="url(#arr)"/>
<rect class="b3" x="200" y="66" width="160" height="40" rx="8"/>
<text class="ts" x="280" y="86" text-anchor="middle" dominant-baseline="middle">四层负载均衡</text>
<line class="la" x1="360" y1="86" x2="458" y2="76" marker-end="url(#arr-a)"/>
<rect class="b4" x="460" y="56" width="140" height="40" rx="8"/>
<text class="ts" x="530" y="76" text-anchor="middle" dominant-baseline="middle">后端 1</text>
<text class="ta" x="660" y="76" text-anchor="middle">全部流量</text>
<rect class="bg" x="460" y="106" width="140" height="36" rx="8"/>
<text class="ts" x="530" y="124" text-anchor="middle" dominant-baseline="middle">后端 2</text>
<text class="ts" x="650" y="124" text-anchor="middle">闲着</text>
<rect class="bg" x="460" y="150" width="140" height="36" rx="8"/>
<text class="ts" x="530" y="168" text-anchor="middle" dominant-baseline="middle">后端 3</text>
<text class="ts" x="650" y="168" text-anchor="middle">闲着</text>
<text class="ta" x="380" y="216" text-anchor="middle">四层只在建连时选一次后端，而这条连接可能跑一整天</text>
<rect class="bg" x="40" y="230" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">HTTP/1.1 短连接时四层够用，因为每个请求都是一次新选择</text>
<text class="ts" x="380" y="266" text-anchor="middle" dominant-baseline="middle">换成长连接多路复用，同一个机制就彻底失效了</text>
</svg>
<figcaption>图 3：问题不是负载均衡器坏了，是它的工作粒度和协议对不上了</figcaption>
</figure>

三种解法，复杂度递增：

**一、七层负载均衡。** 代理理解 HTTP/2，按**请求**而不是按连接分发。Envoy、Nginx（配 `grpc_pass`）都能做。代价是代理要解析和重组 HTTP/2 帧，CPU 开销明显，而且多一跳延迟。

**二、客户端负载均衡。** 客户端自己拿到后端列表（通过服务发现），和每个后端各建一条连接，自己按轮询或最少请求数挑。gRPC 官方的 `round_robin` 策略就是这个。

```text
优点：没有中间代理，延迟最低
缺点：客户端要能拿到后端列表，要处理后端上下线
      每个客户端都和所有后端建连，连接数是 M × N
```

**三、服务网格。** 本质是第二种的变体——把客户端负载均衡挪到 sidecar 里，应用无感知。

**还有一个常被忽略的兜底：连接最大存活时间。**

```text
服务端设置 MAX_CONNECTION_AGE，比如 30 分钟
到期后发 GOAWAY，客户端平滑重连
→ 每隔 30 分钟，负载就重新分布一次
```

**这一条很便宜，而且对扩容特别有用**：新加的后端不用等客户端重启，半小时内自然会分到流量。不配的话，扩容出来的实例可能永远是空的。
''')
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
 example=('服务身份示例', r'''
零信任里最基础的一步：**让服务有一个和 IP 无关的身份**。

SPIFFE 的身份格式：

```text
spiffe://example.com/ns/prod/sa/order-service
         ↑ 信任域      ↑ 命名空间  ↑ 服务账号
```

这个 ID 被写进证书的 SAN 扩展里：

```bash
# 看工作负载拿到的证书身份
openssl x509 -in /run/secrets/svid.pem -noout -text | grep -A2 'Subject Alternative Name'
# URI:spiffe://example.com/ns/prod/sa/order-service
```

**和传统做法的对比：**

| | 传统 | SPIFFE |
| --- | --- | --- |
| 身份是什么 | IP 地址或网段 | 一个和位置无关的 URI |
| 怎么验证 | 看源 IP 在不在白名单 | 验证 mTLS 证书 |
| 扩容时 | 要更新白名单 | 自动，新实例签发同样的 ID |
| 跨集群 | 要打通网络、规划地址 | 身份不变，网络怎么变都行 |

**第三行是实际收益最大的一条。** 基于 IP 的策略在 Kubernetes 里几乎无法维护——Pod IP 每次重建都变，一个 Deployment 滚动更新就能让白名单全部失效。

证书的生命周期很短，这是设计使然：

```text
典型有效期：1 小时到 24 小时
自动轮换：工作负载 API 在过期前推送新证书
```

**短有效期替代了吊销机制。** 传统 PKI 要维护 CRL 或 OCSP，而那套东西在大规模下很难用好（吊销列表会很大、OCSP 查询会成为单点）。**证书一小时就过期，被盗用的窗口也只有一小时**——用「自动续期」换掉了「吊销」这个难题。

代价是签发系统必须高可用：**它挂了，一小时之后所有服务之间的调用全断**。
'''),
 advanced=('策略决策与执行分离', r'''
零信任落地时最重要的一个架构选择，是把「判断」和「执行」拆开：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：策略执行点与策略决策点分离的架构">
<text class="th" x="380" y="28" text-anchor="middle">谁来拦，和谁来判断，不是同一个组件</text>
<rect class="b1" x="30" y="66" width="140" height="44" rx="8"/>
<text class="ts" x="100" y="88" text-anchor="middle" dominant-baseline="middle">调用方</text>
<line class="l" x1="170" y1="88" x2="198" y2="88" marker-end="url(#arr)"/>
<rect class="b3" x="200" y="66" width="180" height="44" rx="8"/>
<text class="ts" x="290" y="82" text-anchor="middle" dominant-baseline="middle">执行点 PEP</text>
<text class="ts" x="290" y="100" text-anchor="middle" dominant-baseline="middle">在数据路径上</text>
<line class="la" x1="290" y1="110" x2="290" y2="138" marker-end="url(#arr-a)"/>
<rect class="b5" x="200" y="142" width="180" height="44" rx="8"/>
<text class="ts" x="290" y="158" text-anchor="middle" dominant-baseline="middle">决策点 PDP</text>
<text class="ts" x="290" y="176" text-anchor="middle" dominant-baseline="middle">不在数据路径上</text>
<line class="l" x1="380" y1="88" x2="408" y2="88" marker-end="url(#arr)"/>
<rect class="b2" x="410" y="66" width="140" height="44" rx="8"/>
<text class="ts" x="480" y="88" text-anchor="middle" dominant-baseline="middle">被调方</text>
<text class="ta" x="640" y="88" text-anchor="middle">放行才到这里</text>
<text class="ta" x="380" y="216" text-anchor="middle">分开之后，策略可以集中管理，而执行分散在每一跳</text>
<rect class="bg" x="40" y="230" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="247" text-anchor="middle" dominant-baseline="middle">但每次调用都问一次决策点，延迟和可用性都扛不住</text>
</svg>
<figcaption>图 3：最后那句决定了实现方式——决策结果必须能缓存或下发</figcaption>
</figure>

**解决「每次都问」的两种做法：**

```text
缓存决策结果     执行点缓存一段时间，策略变更有延迟
下发策略到本地   决策点把编译好的策略推给每个执行点，本地直接判断
```

第二种是主流（Istio、OPA 的典型部署都是这样）。它把「决策」提前到了策略下发时，运行时只是在本地查表——**延迟从一次 RPC 降到几微秒**。

代价是**策略变更的生效时间**：改一条策略，要等它推到所有执行点。这个窗口通常是秒级，但在「紧急封禁某个服务」这类场景下要特别注意——**你以为封了，其实还有几秒的窗口**。

另外两个实践要点：

- **失败时该放行还是拒绝。** 决策点挂了、或者策略推不下来时，执行点怎么办？「失败放行」保可用性但有安全风险，「失败拒绝」保安全但一个组件挂了全站不可用。**多数系统选的是「用上一份有效策略继续工作」**——这是第三条路，前提是策略要在本地持久化。
- **审计日志从执行点出，不从决策点出。** 决策点只知道「有人问了一次」，执行点才知道「这次调用最终怎么样了」。两边的日志对不上时，以执行点为准。
''')
)

print('extra transport done')
