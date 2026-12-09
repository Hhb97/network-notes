#!/usr/bin/env python3
"""补充 4 篇网络层与路由专题。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_BGP_HIJACK = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：前缀劫持，更具体的 /25 宣告会吸走本属于 /24 的流量">
<text class="th" x="380" y="34" text-anchor="middle">前缀劫持：更具体的宣告会吸走流量</text>
<rect class="b2" x="40" y="60" width="200" height="46" rx="9"/>
<text class="tb" x="140" y="76" text-anchor="middle" dominant-baseline="middle">真实持有者 AS 100</text>
<text class="ts" x="140" y="96" text-anchor="middle" dominant-baseline="middle">宣告 203.0.113.0/24</text>
<rect class="b4" x="40" y="130" width="200" height="46" rx="9"/>
<text class="tb" x="140" y="146" text-anchor="middle" dominant-baseline="middle">劫持者 AS 666</text>
<text class="ts" x="140" y="166" text-anchor="middle" dominant-baseline="middle">宣告 203.0.113.0/25</text>
<line class="l" x1="240" y1="83" x2="300" y2="105" marker-end="url(#arr)"/>
<line class="la" x1="240" y1="153" x2="300" y2="131" marker-end="url(#arr-a)"/>
<rect class="b" x="300" y="95" width="160" height="46" rx="9"/>
<text class="tb" x="380" y="111" text-anchor="middle" dominant-baseline="middle">互联网路由</text>
<text class="ts" x="380" y="131" text-anchor="middle" dominant-baseline="middle">选更长前缀</text>
<line class="la" x1="460" y1="118" x2="520" y2="118" marker-end="url(#arr-a)"/>
<rect class="b4" x="520" y="95" width="200" height="46" rx="9"/>
<text class="tb" x="620" y="118" text-anchor="middle" dominant-baseline="middle">流量流向劫持者</text>
<rect class="bg" x="40" y="190" width="680" height="40" rx="9"/>
<text class="ts" x="380" y="204" text-anchor="middle" dominant-baseline="middle">/25 比 /24 更具体，按最长前缀匹配胜出，和 AS Path 长短无关</text>
<text class="ts" x="380" y="222" text-anchor="middle" dominant-baseline="middle">RPKI 能验证「这个 AS 有没有权宣告这个前缀」，是目前最有效的防护</text>
</svg>
<figcaption>图 2：劫持不需要伪造，只需要宣告一个更具体的前缀</figcaption>
</figure>'''

FIG_OSPF_FSM = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：OSPF 邻居状态机，卡在不同状态对应不同故障">
<text class="th" x="380" y="34" text-anchor="middle">OSPF 邻居状态机：卡在哪一步就知道问题在哪</text>
<rect class="b2" x="40" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="84" y="90" text-anchor="middle" dominant-baseline="middle">Down</text>
<line class="l" x1="128" y1="90" x2="140" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="140" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="184" y="90" text-anchor="middle" dominant-baseline="middle">Init</text>
<line class="l" x1="228" y1="90" x2="240" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="240" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="284" y="90" text-anchor="middle" dominant-baseline="middle">2-Way</text>
<line class="l" x1="328" y1="90" x2="340" y2="90" marker-end="url(#arr)"/>
<rect class="b4" x="340" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="384" y="90" text-anchor="middle" dominant-baseline="middle">ExStart</text>
<line class="l" x1="428" y1="90" x2="440" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="440" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="484" y="90" text-anchor="middle" dominant-baseline="middle">Exchange</text>
<line class="l" x1="528" y1="90" x2="540" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="540" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="584" y="90" text-anchor="middle" dominant-baseline="middle">Loading</text>
<line class="l" x1="628" y1="90" x2="640" y2="90" marker-end="url(#arr)"/>
<rect class="b3" x="640" y="70" width="88" height="40" rx="8"/>
<text class="tm" x="684" y="90" text-anchor="middle" dominant-baseline="middle">Full</text>
<line class="la" x1="384" y1="110" x2="384" y2="138" marker-end="url(#arr-a)"/>
<text class="ta" x="384" y="154" text-anchor="middle">MTU 不一致会卡在这里</text>
<rect class="bg" x="40" y="172" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">卡在 2-Way 是正常的：非 DR/BDR 之间本来就只到这一步</text>
<text class="ts" x="380" y="210" text-anchor="middle" dominant-baseline="middle">卡在 ExStart 查 MTU，卡在 Init 查单向可达或认证</text>
</svg>
<figcaption>图 2：邻居建不起来时，先看它停在哪个状态</figcaption>
</figure>'''

FIG_ANYCAST = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：多个节点宣告同一前缀，用户按 BGP 最短路径到达最近节点">
<text class="th" x="380" y="34" text-anchor="middle">同一个前缀，多地同时宣告</text>
<rect class="b1" x="40" y="86" width="160" height="34" rx="8"/>
<text class="ts" x="120" y="103" text-anchor="middle" dominant-baseline="middle">亚洲用户</text>
<rect class="b1" x="40" y="142" width="160" height="34" rx="8"/>
<text class="ts" x="120" y="159" text-anchor="middle" dominant-baseline="middle">欧洲用户</text>
<line class="la" x1="200" y1="103" x2="290" y2="107" marker-end="url(#arr-a)"/>
<line class="la" x1="200" y1="159" x2="290" y2="149" marker-end="url(#arr-a)"/>
<rect class="bg" x="280" y="56" width="200" height="120" rx="10"/>
<text class="th" x="380" y="76" text-anchor="middle">198.51.100.0/24</text>
<rect class="b2" x="296" y="90" width="168" height="34" rx="7"/>
<text class="ts" x="380" y="107" text-anchor="middle" dominant-baseline="middle">东京节点宣告</text>
<rect class="b2" x="296" y="132" width="168" height="34" rx="7"/>
<text class="ts" x="380" y="149" text-anchor="middle" dominant-baseline="middle">法兰克福宣告</text>
<text class="ts" x="500" y="107" dominant-baseline="middle">BGP 选最短 AS Path</text>
<text class="ts" x="500" y="149" dominant-baseline="middle">各自命中最近的节点</text>
<rect class="bg" x="40" y="190" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">同一个 IP，不同用户到达不同机房——靠路由而不是 DNS</text>
</svg>
<figcaption>图 2：调度发生在路由层，客户端完全无感</figcaption>
</figure>'''

FIG_SDWAN = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：SD-WAN 按应用类型把流量分配到不同质量的链路">
<text class="th" x="380" y="34" text-anchor="middle">按应用选链路，而不是按主备</text>
<rect class="b1" x="40" y="95" width="150" height="50" rx="9"/>
<text class="tb" x="115" y="111" text-anchor="middle" dominant-baseline="middle">分支 Edge</text>
<text class="ts" x="115" y="131" text-anchor="middle" dominant-baseline="middle">识别应用</text>
<line class="la" x1="190" y1="110" x2="260" y2="73" marker-end="url(#arr-a)"/>
<line class="l" x1="190" y1="120" x2="260" y2="115" marker-end="url(#arr)"/>
<line class="ld" x1="190" y1="130" x2="260" y2="157"/>
<rect class="b2" x="260" y="56" width="230" height="34" rx="8"/>
<text class="ts" x="375" y="73" text-anchor="middle" dominant-baseline="middle">MPLS 专线：低延迟贵</text>
<rect class="b3" x="260" y="98" width="230" height="34" rx="8"/>
<text class="ts" x="375" y="115" text-anchor="middle" dominant-baseline="middle">Internet 1：便宜</text>
<rect class="b5" x="260" y="140" width="230" height="34" rx="8"/>
<text class="ts" x="375" y="157" text-anchor="middle" dominant-baseline="middle">Internet 2：备份</text>
<text class="ts" x="510" y="73" dominant-baseline="middle">语音 / 视频</text>
<text class="ts" x="510" y="115" dominant-baseline="middle">大文件 / 备份</text>
<text class="ts" x="510" y="157" dominant-baseline="middle">故障时接管</text>
<rect class="bg" x="40" y="186" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="202" text-anchor="middle" dominant-baseline="middle">探针持续测延迟丢包，策略按应用而不是按接口</text>
</svg>
<figcaption>图 2：主备是浪费，按应用分流才用得上每条链路</figcaption>
</figure>'''

write(
 'network/bgp','深入',['BGP','AS','路由策略','前缀','对等体'],
 'BGP 与自治系统：路由如何跨运营商传播，Local Preference、MED、AS Path 与路由策略怎么影响选路。',
 'BGP 与自治系统',
 ['BGP 是自治系统之间的路由协议，交换的是「可达前缀 + 路径属性」，不只是下一跳。',
  'BGP 选路是策略驱动的：Local Preference 管出口，MED 管入口，AS Path 长度只是其中一环。',
  '路由泄露与劫持往往来自错误的策略配置，而不是协议 bug。'],
 [
  ('## 一、AS 与前缀',
   '互联网由 thousands 个自治系统（AS）组成。每个 AS 宣告自己的前缀（如 `203.0.113.0/24`），并通过 eBGP 传给邻居 AS。\n\n'
   'BGP 路由表条目包含：NLRI（前缀）与路径属性（AS_PATH、NEXT_HOP、LOCAL_PREF、MED、Community）。'),
  ('## 二、选路顺序（简化）',
   '1. NEXT_HOP 可达；\n'
   '2. Local Preference 高者优先（AS 内）；\n'
   '3. 本地起源优先；\n'
   '4. AS Path 短者优先；\n'
   '5. Origin 类型；\n'
   '6. MED 小者优先（同一邻居 AS）；\n'
   '7. eBGP 优于 iBGP；\n'
   '8. IGP metric 小者优先。\n\n'
   '> [!NOTE] 策略比算法重要\n> BGP 的「最优」由运营策略定义，不是最短路径那么简单。'),
  ('## 三、常见属性用途',
   '| 属性 | 方向 | 用途 |\n| --- | --- | --- |\n'
   '| Local Preference | 出方向 | 选择本 AS 的出口 |\n'
   '| MED | 入方向 | 影响对端进入本 AS 的路径 |\n'
   '| AS Path Prepend | 出方向 | 让路径看起来更长，降低优先级 |\n'
   '| Community | 双向 | 标记路由，统一应用策略 |'),
  ('## 四、路由泄露与劫持',
   '- **泄露**：把从 A 学来的路由宣告给 B，导致自己意外成为中转，流量暴涨甚至打满链路；\n'
   '- **劫持**：宣告不属于自己的前缀，把流量吸引过来。\n\n'
   + FIG_BGP_HIJACK + '\n\n'
   '劫持之所以有效，用的就是**最长前缀匹配**：宣告一个比真实持有者更具体的前缀（`/25` vs `/24`），'
   '全球路由器都会优先选它，和 AS Path 长短无关。这也解释了为什么很多运营商会**过滤掉过长的前缀**'
   '（常见阈值 /24），否则任何人都能用 /25 抢走别人的流量。\n\n'
   '防护按有效性排序：**RPKI**（验证某个 AS 是否有权宣告某前缀）、**前缀列表过滤**（只接受对方该有的前缀）、'
   '**Max Prefix 限制**（邻居宣告数量异常时自动断开，防泄露扩散）。'),
 ],
 fig([(25,66,125,44,'AS 100','宣告前缀','b1'),(175,66,125,44,'eBGP','交换路径','b2'),
      (325,66,125,44,'策略过滤','前缀/属性','b3'),(475,66,125,44,'选路','LocalPref/MED','b5'),
      (625,66,110,44,'路由表','安装最优','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：BGP 路由从宣告到进入路由表的链路',
     head='BGP 交换的是路径与策略',foot='LocalPref 管出口 · MED 管入口 · 前缀过滤是底线'),
 ('多线接入不是双活',
  ['两条运营商线路若没有策略与health check，故障切换可能依赖 BGP 收敛，耗时分钟级。',
   '出口流量可用 Local Preference 控制，入口流量要靠 MED/Prepend/Anycast。',
   '监控邻居状态与路由数量突变，比只看接口 up/down 更有效。'],
 ('RPKI 逐渐普及', '前缀来源验证能挡住大部分误宣告与劫持，部署时要确认上游支持。')),
 ['把 BGP 当 IGP 调', '不过滤前缀就直接重分发', '忽略 NEXT_HOP 可达性',
  '用 LocalPref 去影响对端入口', '不设 Max Prefix 上限'],
 [('BGP 交换的核心信息是什么？',
   '可达前缀（NLRI）与路径属性，如 AS_PATH、NEXT_HOP、LOCAL_PREF 与 MED。'),
  ('Local Preference 与 MED 分别影响什么方向？',
   'Local Preference 影响本 AS 选哪个出口；MED 影响对端 AS 进入本 AS 的入口。'),
  ('为什么 BGP 选路不是最简单的最短路径？',
   'BGP 是策略驱动，运营目标（成本、容量、合规）优先于路径长度。'),
  ('路由泄露与劫持怎么防护？',
   '使用前缀列表过滤、Max Prefix 限制、RPKI 验证来源，并监控路由数量突变。')],
 example=('一条策略示例', '''```text
route-map SET_LOCAL_PREF permit 10
  match community 100
  set local-preference 200
!
router bgp 65001
  neighbor 203.0.113.1 route-map SET_LOCAL_PREF in
```

给带有 Community 100 的路由提高本地优先级，使其成为首选出口。'''),
 advanced=('BGP 收敛与 GR', '''BGP 故障收敛可能很慢，因为要撤销并重新计算大量前缀。缓解手段：

- BFD 快速检测链路故障，避免等待 BGP hold timer；
- Graceful Restart 在控制面重启时保留转发；
- Add-Path 与多路广告提升路径多样性；
- 路由反射器分层减少 iBGP 全互联规模。

设计时要权衡收敛速度与路由表规模。''')
)

write(
 'network/ospf','深入',['OSPF','IGP','链路状态','区域','LSA'],
 'OSPF 的链路状态思想：邻居建立、LSA 泛洪、SPF 计算与区域划分，理解为什么Area 0 是骨干。',
 'OSPF 与链路状态路由',
 ['OSPF 让每台路由器掌握整个区域的链路状态，再本地运行 SPF 算出最短路径。',
  '邻居建立要经历 Down → Init → 2-Way → ExStart → Exchange → Loading → Full。',
  '区域划分减少 LSA 泛洪与路由表规模；所有非骨干区域必须连接 Area 0。'],
 [
  ('## 一、链路状态 vs 距离矢量',
   '距离矢量（RIP）只知道「到某网络距离多少、下一跳是谁」；链路状态（OSPF）知道「区域内每条链路的状态」，自己算路径。\n\n'
   '优势：收敛快、无环路（在区域内）；代价：协议复杂、资源消耗更大。'),
  ('## 二、邻居建立',
   'Hello 包发现邻居 → 协商参数（Area ID、Hello/Dead 时间、认证）→ 选举 DR/BDR → 数据库同步 → Full。\n\n'
   + FIG_OSPF_FSM + '\n\n'
   '**状态机最大的价值是定位**——邻居建不起来时，先看它停在哪一步：\n\n'
   '| 停在 | 通常原因 |\n| --- | --- |\n'
   '| Init | 只收到对方 Hello，对方收不到我的：单向可达、认证不匹配 |\n'
   '| 2-Way | **正常**。广播网里非 DR/BDR 的两台路由器本来就只到这一步 |\n'
   '| ExStart | **MTU 不一致**，DBD 报文交换卡住 |\n'
   '| Exchange / Loading | LSA 传输异常，查链路丢包 |\n\n'
   '> [!CAUTION] 卡在 2-Way 不一定是故障\n'
   '> 这是最容易误判的一个。广播网段上只有 DR 和 BDR 会与所有路由器建立 Full，'
   '其余路由器两两之间停在 2-Way 是设计如此。'),
  ('## 三、LSA 与区域',
   '| LSA 类型 | 产生者 | 作用 |\n| --- | --- | --- |\n'
   '| Type 1 | 每台路由器 | 区域内链路状态 |\n'
   '| Type 2 | DR | 广播网络 |\n'
   '| Type 3 | ABR | 区域间路由 |\n'
   '| Type 5 | ASBR | 外部路由 |\n\n'
   'ABR 连接多个区域，负责在区域间汇总与传递信息。'),
  ('## 四、Cost 与等价路由',
   'OSPF cost 默认基于接口带宽（参考带宽 / 实际带宽），可手工设置。多条相同 cost 的路径可做 ECMP。\n\n'
   '设计时要避免把 slow link 设为低 cost 导致流量绕行。'),
 ],
 fig([(25,66,125,44,'Hello','发现邻居','b1'),(175,66,125,44,'DBD','数据库摘要','b2'),
      (325,66,125,44,'LSA 泛洪','同步链路状态','b3'),(475,66,125,44,'SPF','计算最短路','b5'),
      (625,66,110,44,'路由表','安装条目','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：OSPF 从邻居建立到 SPF 计算的流程',
     head='每台路由器都有一张区域地图',foot='Area 0 是骨干 · MTU 一致 · LSA 决定规模'),
 ('区域设计很重要',
  ['单区域简单，但路由器多时 LSA 泛洪开销大。',
   '多区域要避免区域间路径绕行骨干；虚链路是补救不是常规设计。',
   'Stub/Totally Stubby 区域能显著减少 LSA 数量。'],
 ('收敛时间可测', '用 `show ip ospf neighbor` 与链路 down/up 事件测实际收敛，不要只看理论值。')),
 ['非骨干区域不连 Area 0', '邻居 MTU 不一致却期待 Full', '把所有接口 cost 设成相同',
  '不设认证', '区域划分过碎导致 ABR 压力过大'],
 [('OSPF 与距离矢量协议的核心区别是什么？',
   'OSPF 让每台路由器掌握完整链路状态并本地运行 SPF；距离矢量只知道距离与下一跳。'),
  ('邻居卡在 ExStart 常见原因是什么？',
   '接口 MTU 不一致导致 DBD 交换失败。'),
  ('Area 0 的作用是什么？',
   '作为骨干区域，负责在多个非骨干区域之间传递路由。'),
  ('OSPF cost 如何决定？',
   '默认由参考带宽除以接口带宽得出，也可手工设置；相同 cost 的路径可形成 ECMP。')],
 example=('查看邻居与路由', '''```bash
# Cisco 风格
show ip ospf neighbor
show ip route ospf

# FRR / Linux
vtysh -c 'show ip ospf neighbor'
vtysh -c 'show ip route ospf'
```

邻居状态长期不是 Full 时，先查 Hello 参数、MTU、区域号与认证。'''),
 advanced=('LSA 数量与网络稳定性', '''频繁 flap 的接口会产生大量 LSA，导致整个区域 SPF 重算，CPU 升高。

缓解手段：

- 接口 flap damping；
- 合理划分区域，限制 LSA 泛洪范围；
- 使用 Stub 区域减少外部 LSA；
- 监控 LSA 数量与 SPF 次数，而不是只看邻居状态。''')
)

write(
 'network/anycast','深入',['Anycast','CDN','BGP','DNS调度','就近接入'],
 'Anycast 与 CDN：同一个 IP 在多个位置宣告，BGP 如何把用户带到最近节点，以及故障切换的真实过程。',
 'Anycast、CDN 与 DNS 调度',
 ['Anycast 是「同一 IP 前缀在多个位置同时宣告」，网络层自动选择近的路径。',
  'DNS 调度在应用层按地域/延迟返回不同 IP；Anycast 在网络层完成就近接入。',
  'Anycast 的故障切换依赖 BGP 撤销宣告，通常比 DNS TTL 更快。'],
 [
  ('## 一、Anycast 原理',
   '多个数据中心宣告相同前缀（例如 `198.51.100.0/24`），互联网路由按最短 AS Path 选择最近节点。\n\n'
   '典型用途：DNS 根服务器、CDN 边缘、公共 DNS。\n\n'
   + FIG_ANYCAST + '\n\n'
   '和 DNS 调度最大的区别是**调度发生在路由层**：客户端拿到的始终是同一个 IP，'
   '到底落到哪个机房由 BGP 决定，客户端完全无感，也绕不开。这带来两个特性——'
   '**生效快**（路由收敛是秒级，不受 DNS 缓存影响）、**抗 DDoS**（攻击流量被天然分散到各节点）。'),
  ('## 二、与 DNS 调度比较',
   '| 维度 | Anycast | DNS 调度 |\n| --- | --- | --- |\n'
   '| 决策层 | 网络层 | 应用层 |\n'
   '| 粒度 | IP 前缀 | 域名解析结果 |\n'
   '| 故障切换 | BGP 撤销，秒级 | 受 TTL 限制 |\n'
   '| 会话保持 | 弱（路由变化会换节点） | 强（可固定解析结果） |\n\n'
   '> [!NOTE] TCP 长连接要小心\n> Anycast 路由变化时，同一 TCP 连接可能被送到另一个节点而中断。DNS/QUIC 短会话更合适。'),
  ('## 三、部署要点',
   '- 每个节点都要有健康检查和自动撤销宣告的能力；\n'
   '- 前缀粒度影响调度精度与路由表规模；\n'
   '- 状态服务要避免跨节点共享会话，或改用连接 ID 路由。'),
  ('## 四、CDN 的组合拳',
   '实际 CDN 常组合使用：DNS 做粗粒度调度 → Anycast 做就近接入 → 应用层再做缓存命中与负载决策。\n\n'
   '单一机制都无法兼顾精度、速度与可用性。'),
 ],
 fig([(25,66,130,44,'用户','解析/发包','b1'),(180,66,130,44,'DNS 调度','粗粒度地域','b2'),
      (335,66,130,44,'Anycast IP','多节点宣告','b3'),(490,66,120,44,'BGP','选近路径','b5'),
      (635,66,100,44,'边缘节点','缓存内容','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：DNS 调度与 Anycast 在 CDN 中分工协作',
     head='就近不是魔法，是路由与调度的结果',foot='Anycast 切换快 · DNS 保持强 · 长连接需谨慎'),
 ('Anycast 不是负载均衡',
  ['BGP 按路径选节点，不考虑节点当前负载。',
   '节点过载时需要主动撤销宣告或降低优先级。',
   '监控要按节点看，聚合指标会掩盖单点异常。'],
 ('健康检查是前提', '节点不健康却仍宣告前缀，会把用户引向故障点。')),
 ['把 Anycast 用于有状态长连接', '节点故障却继续宣告前缀',
  '以为 Anycast 会按负载分配', 'DNS TTL 与 Anycast 混用却不理解各自职责',
  '前缀宣告粒度太粗导致调度不准'],
 [('Anycast 的原理是什么？',
   '同一 IP 前缀在多个位置宣告，互联网路由自然选择路径最近或代价最低的节点。'),
  ('Anycast 与 DNS 调度的区别是什么？',
   'Anycast 在网络层就近接入、切换快；DNS 调度在应用层返回不同 IP、会话保持更强但受 TTL 限制。'),
  ('为什么 Anycast 对 TCP 长连接不友好？',
   '路由变化可能让同一连接的包被送到不同节点，导致连接中断。'),
  ('CDN 为什么组合使用多种调度？',
   'DNS 做粗粒度地域调度，Anycast 做就近接入，应用层再按缓存和负载决策，兼顾精度与可用性。')],
 example=('观察Anycast路径', '''```bash
dig +short one.one.one.one
traceroute 1.1.1.1
mtr --report 1.1.1.1
```

从不同地区执行，最后几跳会进入不同的边缘节点，但目的 IP 相同。'''),
 advanced=('BGP 撤销与收敛时间', '''Anycast 故障切换速度取决于：

- 健康检查检测时间；
- BGP WITHDRAW 传播时间；
- 上游路由重新收敛时间。

实际通常是秒级到十几秒，不是瞬时。对超低中断要求的服务，还需要连接迁移（QUIC Connection ID、边缘状态同步）配合。''')
)

write(
 'advanced/sdwan','深入',['SD-WAN','专线','组网','策略路由','分支互联'],
 'SD-WAN 与分支组网：用策略选择链路、Overlay 隧道与集中控制，理解它和传统专线/MPLS 的取舍。',
 'SD-WAN 与分支组网',
 ['SD-WAN 把链路选择从设备本地配置变成集中策略：按应用、延迟、成本选路径。',
  '底层仍依赖 Underlay（Internet/4G/专线）与 Overlay 隧道，不是新技术魔法。',
  '关键取舍是成本、可靠性与可观测性，而不是「能不能通」。'],
 [
  ('## 一、传统组网的痛点',
   '- MPLS 专线贵、开通慢；\n'
   '- 分支设备配置分散，策略变更要逐台改；\n'
   '- 多条链路常常主备浪费，无法按应用分流。'),
  ('## 二、SD-WAN 的组成',
   '- **Edge 设备**：建立隧道、测链路质量、执行策略；\n'
   '- **控制器**：统一下发策略与密钥；\n'
   '- **Orchestrator**：监控、报表与变更管理。\n\n'
   '应用识别通常基于五元组、DPI 或 SLA 探针。'),
  ('## 三、链路选择策略',
   '| 应用 | 策略 |\n| --- | --- |\n'
   '| 语音/视频 | 低延迟低丢包链路优先 |\n'
   '| 关键业务 | 专线优先，Internet 备份 |\n'
   '| 大文件/备份 | 廉价 Internet |\n\n'
   + FIG_SDWAN + '\n\n'
   '和传统主备最大的差别：**主备模式下备用链路平时完全闲置**，而 SD-WAN 按应用把流量分到各条链路上，'
   '每条都在干活。\n\n'
   '> [!WARNING] 探针准确性和切换抖动是实际难点\n'
   '> 探测周期太长，故障发现慢；太短，链路质量轻微波动就触发切换，反而造成抖动。'
   '实践中要加**滞后区间**——劣化到阈值才切走，恢复到明显更好才切回，和水位线是同一个道理。'),
  ('## 四、风险与边界',
   '> [!CAUTION] 别把 SD-WAN 当安全边界\n> 隧道加密解决传输安全，但分支本地的访问控制、终端安全仍需独立设计。\n\n'
   '控制器可用性也至关重要：它挂了不一定断网，但策略变更与新分支上线会受阻。'),
 ],
 fig([(25,66,130,44,'分支 Edge','应用识别','b1'),(180,66,130,44,'链路探测','延迟/丢包','b2'),
      (335,66,130,44,'控制器','下发策略','b3'),(490,66,120,44,'路径选择','专线/Internet','b5'),
      (635,66,100,44,'数据中心','汇聚出口','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：SD-WAN 把路径决策集中到策略层',
     head='SD-WAN 的价值在策略与运维',foot='应用识别 · 链路探测 · 集中控制 · 隧道加密'),
 ('链路探测要可信',
  ['探针目标要覆盖真实业务路径，不能只测公网任播地址。',
   '探测频率太高会增加流量，太低则故障发现慢。',
   '切换要有滞后与惩罚机制，避免链路抖动导致来回切换。'],
 ('专线仍不可替代', '对确定性要求极高的业务，MPLS/专线仍比 Internet 更可控。')),
 ['把 SD-WAN 当防火墙替代', '链路探针只测单一目标', '切换无滞后导致震荡',
  '忽略控制器高可用', '所有应用都走同一条链路'],
 [('SD-WAN 由哪些部分组成？',
   '分支 Edge 设备、集中控制器与编排/监控平台；底层依赖 Underlay 与 Overlay 隧道。'),
  ('链路选择策略通常按什么制定？',
   '按应用类型与 SLA（延迟、丢包、成本）选择不同链路。'),
  ('SD-WAN 能否替代安全边界？',
   '不能。隧道加密只保护传输；访问控制、终端与分支安全仍需独立设计。'),
  ('链路切换为什么要加滞后？',
   '避免探测抖动导致应用路径频繁切换，造成会话中断与体验波动。')],
 example=('策略示例', '''```text
应用=语音      → 首选 MPLS，丢包>1% 或延迟>150ms 切 Internet
应用=视频会议  → 低延迟链路优先，允许双链路并发
应用=备份      → 仅 Internet，低优先级
所有流量      → 隧道加密，集中日志
```'''),
 advanced=('SASE 与网络边界重构', '''SD-WAN 常与 SAFE/SASE 一起讨论：把网络与安全能力（SWG、CASB、ZTNA）放在云端边缘。

这意味着：

- 分支不再把流量全部回传总部；
- 身份与设备状态成为访问决策的核心；
- 网络团队与安全团队的职责边界重新划分。

理解 SD-WAN 是理解现代分支网络演化的第一步。''')
)

print('extra network done')
