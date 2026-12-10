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
  ['两条运营商线路若没有策略与 health check，故障切换可能依赖 BGP 收敛，耗时分钟级。',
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
 example=('一条策略示例', r'''
BGP 选路有一套固定的优先级顺序，背下来就不会猜：

```text
1. 权重 Weight          思科私有，只在本路由器内有效，越大越好
2. 本地优先级 LOCAL_PREF  AS 内部传递，越大越好 —— 控制出流量
3. 本地始发的路由        自己宣告的优先
4. AS_PATH 长度         越短越好
5. 起源类型             IGP < EGP < Incomplete
6. MED                  越小越好 —— 建议别人怎么进来
7. eBGP 优于 iBGP
8. 到下一跳的 IGP 度量   越小越好
```

**第 2 条和第 6 条最常用，而且方向相反：**

```text
LOCAL_PREF  我说了算，决定「我的流量从哪出去」
MED         建议对方，决定「对方的流量从哪进来」
            但对方可以无视它，所以只是建议
```

一个双出口的典型配置：

```text
主线路：进来的路由打 LOCAL_PREF 200
备线路：进来的路由打 LOCAL_PREF 100
→ 出流量全部走主线路，主线路断了自动切备用
```

想控制入流量就麻烦得多：

```text
手段一：对备线路宣告时把 AS_PATH 做长（AS-PATH prepending）
        自己的 AS 号重复三次，让别人觉得这条路远
手段二：设 MED，但只对直连的同一个邻居 AS 有效
手段三：宣告更具体的前缀（/24 比 /23 优先）—— 最有效也最招人烦
```

**「控制入流量比出流量难得多」是 BGP 的基本事实**，因为路由怎么选最终是对方决定的。手段一和手段三都属于「影响」而不是「控制」，对方完全可以用 LOCAL_PREF 覆盖掉你的所有努力。
'''),
 advanced=('BGP 收敛与 GR', r'''
BGP 的收敛慢是设计出来的，不是缺陷：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：BGP 收敛过程中各段耗时">
<text class="th" x="380" y="28" text-anchor="middle">一条路由撤销，传遍全网要多久</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">① 发现邻居挂了</text>
<rect class="b4" x="200" y="62" width="300" height="26" rx="5"/>
<text class="ts" x="512" y="76" dominant-baseline="middle">保活超时默认 180 秒</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">② 本地重新选路</text>
<rect class="b2" x="200" y="98" width="20" height="26" rx="5"/>
<text class="ts" x="232" y="112" dominant-baseline="middle">很快</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">③ 向邻居通告变化</text>
<rect class="b3" x="200" y="134" width="60" height="26" rx="5"/>
<text class="ts" x="272" y="148" dominant-baseline="middle">受最小通告间隔限制，约 30 秒</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">④ 一跳跳传遍全球</text>
<rect class="b3" x="200" y="170" width="150" height="26" rx="5"/>
<text class="ts" x="362" y="184" dominant-baseline="middle">每跳都有这个间隔，累积起来几分钟</text>
<text class="ta" x="380" y="220" text-anchor="middle">最大的一段是第一步，而它可以靠 BFD 压到毫秒级</text>
<rect class="bg" x="40" y="234" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="251" text-anchor="middle" dominant-baseline="middle">那些间隔是为了抑制震荡，收敛慢换来的是全网稳定</text>
</svg>
<figcaption>图 3：互联网级的路由协议，宁可慢也不能抖</figcaption>
</figure>

**为什么不能快？** 因为 BGP 管的是全球几十万条路由。如果每次链路抖动都立刻传播，一条不稳定的线路能让全网路由器持续重算——这叫路由震荡，历史上真的让互联网局部瘫痪过。

所以 BGP 有一整套抑制机制：最小通告间隔、路由衰减（flap damping，反复变化的路由会被临时忽略）、以及上面那个很长的保活超时。

**但「发现得慢」这一段是可以单独加速的**：

```text
BFD（双向转发检测）：毫秒级心跳，专门用来快速发现链路故障
配置之后，BGP 不再等 180 秒，BFD 一报故障就立刻切
→ 第一段从 180 秒压到几十毫秒
```

**这是个很漂亮的分工**：用一个轻量协议专门负责「快速发现」，让 BGP 专心做「稳定选路」。两件事的最优参数本来就不同，拆开各自优化。

GR（优雅重启）解决的是另一个场景：

```text
路由器软件重启（比如升级），控制面断了但转发面还在工作
不做处理：邻居发现 BGP 断了，撤销所有路由，流量中断
做了 GR： 邻居保留路由一段时间，等它重启回来
→ 控制面重启对数据面透明
```

**前提是转发面真的还能转发**——这要求设备的控制面和转发面是分离的。所以 GR 在硬件路由器上有效，在软件路由（整个进程重启）上就没意义了。
''')
)

write(
 'network/ospf','深入',['OSPF','IGP','链路状态','区域','LSA'],
 'OSPF 的链路状态思想：邻居建立、LSA 泛洪、SPF 计算与区域划分，理解为什么 Area 0 是骨干。',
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
 example=('查看邻居与路由', r'''
OSPF 排障的第一步永远是看邻居状态：

```bash
# 以 FRRouting 为例
vtysh -c 'show ip ospf neighbor'
```

```text
Neighbor ID  Pri State    Dead Time Address      Interface
10.0.0.2     1   Full/DR  00:00:35  10.1.1.2     eth0
10.0.0.3     1   2-Way/DROther 00:00:33 10.1.1.3  eth0
10.0.0.4     1   ExStart  00:00:30  10.1.2.2     eth1
```

**状态卡在哪一步，直接对应一类问题：**

| 状态 | 含义 | 卡住的原因 |
| --- | --- | --- |
| Down / Init | 收不到对方的 Hello，或对方收不到我的 | 链路、ACL、组播被挡 |
| **2-Way** | **正常状态**（非 DR/BDR 之间就停在这） | 不是问题 |
| ExStart | 在协商主从，卡住通常是 **MTU 不一致** | 两端 MTU 不同 |
| Loading | 在同步数据库 | LSA 太多或链路差 |
| Full | 完全邻接 | 正常 |

**第二行最容易误判**：广播网络上，只有 DR 和 BDR 会和所有人建立 Full，其他路由器之间停在 2-Way 是**正常的**。看到 2-Way 就以为出问题，是很常见的误诊。

**第三行是 OSPF 最经典的坑。** 一端 MTU 1500、一端 1400，Hello 包很小能通过，但数据库描述包（DD）大，发过去对方收不到，于是卡在 ExStart 来回重试。

```bash
# 确认两端 MTU
ip link show eth1 | grep mtu
# 实在改不了就让 OSPF 忽略 MTU 检查（治标）
vtysh -c 'conf t' -c 'interface eth1' -c 'ip ospf mtu-ignore'
```

查路由和数据库：

```bash
vtysh -c 'show ip route ospf'          # 最终选出来的路由
vtysh -c 'show ip ospf database'       # 完整的链路状态数据库
```

**同一个区域内所有路由器的数据库必须完全一致**，不一致就说明同步出了问题——这是 OSPF 和 BGP 最根本的区别：**它要求全局视图一致，而 BGP 只传递「我能到哪」。**
'''),
 advanced=('LSA 数量与网络稳定性', r'''
OSPF 的区域划分，本质是在控制「一次变化要惊动多少人」：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：单区域与多区域下一次链路变化影响的范围">
<text class="th" x="380" y="28" text-anchor="middle">一条链路抖动，要让多少台路由器重算</text>
<rect class="bg" x="30" y="52" width="330" height="140" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">单区域，100 台路由器</text>
<text class="ts" x="195" y="104" text-anchor="middle">任何一条链路变化</text>
<text class="ts" x="195" y="128" text-anchor="middle">LSA 泛洪到全部 100 台</text>
<text class="ts" x="195" y="152" text-anchor="middle">100 台同时跑最短路径算法</text>
<text class="ta" x="195" y="178" text-anchor="middle">规模越大越不稳</text>
<rect class="bg" x="400" y="52" width="330" height="140" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">划成 5 个区域</text>
<text class="ts" x="565" y="104" text-anchor="middle">区域内变化只在本区域泛洪</text>
<text class="ts" x="565" y="128" text-anchor="middle">只有 20 台重算</text>
<text class="ts" x="565" y="152" text-anchor="middle">跨区域只传汇总路由</text>
<text class="ta" x="565" y="178" text-anchor="middle">影响面缩到五分之一</text>
<text class="ta" x="380" y="216" text-anchor="middle">代价是跨区域看不到详细拓扑，只能按汇总路由走</text>
<rect class="bg" x="40" y="230" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="247" text-anchor="middle" dominant-baseline="middle">所以区域边界要划在「拓扑相对稳定、地址能聚合」的地方</text>
</svg>
<figcaption>图 3：区域划分是故障域隔离，不是为了好看</figcaption>
</figure>

**经验数字：单区域超过 50 到 100 台路由器就该考虑划分。** 具体阈值取决于链路稳定性和设备性能，但超过之后的症状很一致：

```text
CPU 周期性飙高         每次 LSA 泛洪都要重算
收敛变慢               数据库大，同步时间长
一条烂链路影响全网     它的抖动会不停触发全局重算
```

划分时的两条规则：

- **骨干区域（Area 0）必须存在，且所有其他区域都要直连它。** 这不是惯例，是协议要求——区域间路由必须经过骨干，否则可能形成环路。不能直连时要用虚链路，而虚链路是个应急手段，不该成为常态设计。
- **地址要能按区域聚合。** 这又回到前面「路由聚合的两个条件」：每个区域分一个连续且对齐的地址块，区域边界路由器才能把几十条明细聚合成一条通告出去。**地址规划没做好，划了区域也聚合不了，收益打对折。**

**和 BGP 对比着看更清楚：**

```text
OSPF  区域内全局一致视图，收敛快，但规模受限
BGP   只传「我能到哪」，不要求一致视图，能撑全球规模但收敛慢
```

**这是「要不要维护全局一致状态」这个取舍在路由协议上的体现**——和分布式系统里的同类问题是一回事。
''')
)

write(
 'network/anycast','深入',['Anycast','CDN','BGP','DNS 调度','就近接入'],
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
 example=('观察 Anycast 路径', r'''
同一个 IP 在全球多地宣告，不同位置访问会落到不同节点：

```bash
# 从本地看走到哪
mtr -r -c 10 1.1.1.1 | tail -3

# 很多 Anycast 服务提供自报位置的接口
curl -s https://1.1.1.1/cdn-cgi/trace | grep -E 'colo|loc'
# colo=HKG      ← 落在香港节点
```

**换一个地方测，结果完全不同：**

```bash
# 借助公共探测点，从不同地区看同一个 IP
dig @1.1.1.1 +short id.server ch txt      # 有些服务直接返回节点标识
```

Anycast 的关键性质是**它不保证任何东西**：

| 性质 | 实际情况 |
| --- | --- |
| 会落到地理最近的节点吗 | **不一定**，落到 BGP 路径最短的，而 BGP 不懂地理 |
| 同一客户端总落同一节点吗 | **不一定**，路由一变就换 |
| 一条 TCP 连接中途会换节点吗 | **可能会**，如果路由在连接期间变了 |

**第三行是 Anycast 最大的限制。** 路由切换时，正在进行的 TCP 连接会突然被发到另一个节点，而那个节点上没有这条连接的状态——直接 RST。

所以 Anycast 的典型用法是有条件的：

```text
很适合：DNS（UDP、单次请求、无状态）
适合：  HTTP 短连接、CDN 边缘（连接断了重连代价小）
不适合：长连接、有状态会话、大文件下载
```

**要用在 TCP 上，通常配一个「落地后切换到单播 IP」的设计**：Anycast 只负责把用户引导到最近的入口，真正的长连接建在那个入口的单播地址上。这样路由抖动最多影响新连接的引导，不会打断已有连接。
'''),
 advanced=('BGP 撤销与收敛时间', r'''
Anycast 的故障转移靠撤销 BGP 宣告，而这个过程有个不短的窗口：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：Anycast 节点故障后流量切走所经历的各段时间">
<text class="th" x="380" y="28" text-anchor="middle">节点挂了，流量多久才不再发过来</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">① 健康检查发现</text>
<rect class="b1" x="200" y="62" width="60" height="26" rx="5"/>
<text class="ts" x="272" y="76" dominant-baseline="middle">几秒，本地检查可以很快</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">② 撤销 BGP 宣告</text>
<rect class="b2" x="200" y="98" width="25" height="26" rx="5"/>
<text class="ts" x="237" y="112" dominant-baseline="middle">立即</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">③ 撤销传遍上游</text>
<rect class="b4" x="200" y="134" width="420" height="26" rx="5"/>
<text class="ts" x="632" y="148" dominant-baseline="middle">几十秒到几分钟</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">④ 这期间的流量</text>
<rect class="b4" x="200" y="170" width="420" height="26" rx="5"/>
<text class="ts" x="632" y="184" dominant-baseline="middle">全部进黑洞</text>
<text class="ta" x="380" y="220" text-anchor="middle">第三段不受你控制，取决于上游各级路由器的通告节奏</text>
<rect class="bg" x="40" y="234" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="251" text-anchor="middle" dominant-baseline="middle">所以要做的不是「加快撤销」，是「让节点不要整个挂掉」</text>
</svg>
<figcaption>图 3：撤销很快，传播很慢——而黑洞发生在传播这段</figcaption>
</figure>

**「让节点不要整个挂掉」具体怎么做？** 三条，都是在避免触发撤销：

```text
一、节点内部多实例冗余
    一台服务器挂了，节点仍然健康，不撤销宣告
二、优雅降级而不是下线
    后端挂了就返回缓存内容或静态页，也比撤销宣告好
三、计划内维护提前撤销
    先撤销，等几分钟流量自然走空，再动手维护
```

**第三条是运维上最有价值的一条**：计划内的操作完全可以避开那个黑洞窗口，而很多团队直接「停服务再说」，白白制造了几分钟的不可用。

反过来，**也有需要快速撤销的场景**——节点被 DDoS 打瘫时，撤销宣告能把流量引到其他节点，相当于一个自动的流量调度。这时候那几分钟的传播时间反而显得太慢了。

**这两个需求是矛盾的，所以现实中的做法是分层：**

```text
Anycast 层   只做粗粒度的区域引导，变化很少
DNS 层       做中等粒度的调度，分钟级可调
应用层       做细粒度的故障转移，秒级甚至更快
```

每一层的调整频率和它的收敛速度匹配——**这和前面「DNS 不适合做秒级故障转移」是同一条原则：不要让一个慢机制去承担快需求。**
''')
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
 example=('策略示例', r'''
SD-WAN 的核心是**按应用选路**，而不是只按目的地址：

```text
策略一  视频会议      → 走延迟最低的链路，丢包超过 1% 就切
策略二  文件同步      → 走带宽最大的链路，延迟无所谓
策略三  访问总部 ERP  → 必须走 MPLS 专线
策略四  其他上网流量  → 走本地宽带直接出去
```

第四条是 SD-WAN 最常见的收益来源——**本地直接上网（local breakout）**：

```text
传统做法：分支的所有流量都回总部，再统一出公网
          访问一个公有云服务：分支 → 总部（绕 30 ms）→ 云
新做法：  非内网流量在分支直接出去
          分支 → 云（5 ms）
```

**省下的不只是延迟，还有专线带宽。** 一个 100 人的分支，视频会议和云办公占了七成流量，全回总部意味着专线要按这个量买。

链路质量的度量是持续做的：

```text
每条链路上跑探测，每秒若干个包
测三个指标：延迟、抖动、丢包
按策略定义的阈值实时切换
```

**切换的粒度是「会话」还是「包」，差别很大：**

| 粒度 | 做法 | 问题 |
| --- | --- | --- |
| 按会话 | 新会话走新链路，老会话不动 | 切换慢，但不会乱序 |
| 按包 | 逐包选最优链路 | 切换快，但会乱序，TCP 性能反而下降 |

**多数实现选按会话**，并对特别重要的流量（如视频）做**双发**：同一份数据在两条链路上各发一份，接收端去重。代价是带宽翻倍，换来的是丢包几乎为零——**这在实时音视频上是划算的，在文件传输上就不是。**
'''),
 advanced=('SASE 与网络边界重构', r'''
SD-WAN 解决了「分支怎么连」，但它假设用户在分支里：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：从以数据中心为中心到以用户为中心的网络结构变化">
<text class="th" x="380" y="28" text-anchor="middle">安全能力放在哪，跟着用户在哪走</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">以数据中心为中心</text>
<text class="ts" x="195" y="104" text-anchor="middle">所有流量回总部过安全设备</text>
<text class="ts" x="195" y="128" text-anchor="middle">远程用户要先拨 VPN 回来</text>
<text class="ts" x="195" y="152" text-anchor="middle">访问云服务要绕一大圈</text>
<text class="ta" x="195" y="180" text-anchor="middle">用户和资源都不在那里了</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">以用户为中心</text>
<text class="ts" x="565" y="104" text-anchor="middle">安全能力做成就近的云服务</text>
<text class="ts" x="565" y="128" text-anchor="middle">用户就近接入最近的节点</text>
<text class="ts" x="565" y="152" text-anchor="middle">在那里做身份验证与策略检查</text>
<text class="ta" x="565" y="180" text-anchor="middle">不用绕回总部</text>
<text class="ta" x="380" y="226" text-anchor="middle">推动这个变化的是「用户在家、应用在云」这个事实</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">总部既不是用户所在地，也不是资源所在地，再当枢纽就不合理</text>
</svg>
<figcaption>图 3：网络结构跟着「用户和资源在哪」走，这一直是条规律</figcaption>
</figure>

把这条规律放在更长的时间线上看，结构变过三次：

```text
一、所有东西都在总部     → 网络以总部为中心，合理
二、分支增多、应用上云   → SD-WAN，让分支能就近出网
三、用户也分散了        → 安全能力也要分散，变成就近的云服务
```

**每一次变化的驱动都是同一个问题：枢纽和实际流量走向对不上。**

落地时的几个现实约束：

- **延迟。** 就近节点的覆盖密度决定体验。节点少的话，「就近」可能还是几百公里外，不见得比回总部快。
- **可见性。** 流量不回总部了，原来部署在总部的审计和日志就看不到。这部分能力必须跟着挪到云侧，否则是在用可观测性换延迟。
- **合规。** 某些数据不能出境或不能离开特定区域，这会直接限制「就近」的范围——**有时候绕回总部不是技术选择，是法规要求**。

**最后一条也提醒了一件事**：这类架构演进的阻力通常不在技术，在合规和组织。技术上把安全能力挪到云端不难，难的是说服安全团队接受「检查点不在我们机房里」。
''')
)

print('extra network done')
