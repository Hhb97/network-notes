#!/usr/bin/env python3
"""生成「网络安全」3 篇 +「性能与排障」3 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_NAT_TYPE = '''<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：锥形 NAT 对所有目的地复用同一外部端口，对称 NAT 每个目的地换一个">
<text class="th" x="380" y="34" text-anchor="middle">锥形 NAT 能打洞，对称 NAT 不能</text>
<text class="ts" x="40" y="74" dominant-baseline="middle">锥形 NAT</text>
<rect class="b1" x="150" y="56" width="130" height="36" rx="8"/>
<text class="ts" x="215" y="74" text-anchor="middle" dominant-baseline="middle">内网 A:5000</text>
<line class="l" x1="280" y1="74" x2="320" y2="74" marker-end="url(#arr)"/>
<rect class="b2" x="320" y="56" width="160" height="36" rx="8"/>
<text class="tm" x="400" y="74" text-anchor="middle" dominant-baseline="middle">1.2.3.4:40001</text>
<text class="ts" x="500" y="74" dominant-baseline="middle">对任何目的地都用同一个端口</text>
<text class="ts" x="40" y="152" dominant-baseline="middle">对称 NAT</text>
<rect class="b1" x="150" y="134" width="130" height="36" rx="8"/>
<text class="ts" x="215" y="152" text-anchor="middle" dominant-baseline="middle">内网 A:5000</text>
<line class="la" x1="280" y1="146" x2="320" y2="130" marker-end="url(#arr-a)"/>
<line class="la" x1="280" y1="158" x2="320" y2="174" marker-end="url(#arr-a)"/>
<rect class="b4" x="320" y="112" width="160" height="36" rx="8"/>
<text class="tm" x="400" y="130" text-anchor="middle" dominant-baseline="middle">发给 X 用 40001</text>
<rect class="b4" x="320" y="156" width="160" height="36" rx="8"/>
<text class="tm" x="400" y="174" text-anchor="middle" dominant-baseline="middle">发给 Y 用 40002</text>
<text class="ts" x="500" y="152" dominant-baseline="middle">每个目的地一个新端口</text>
<rect class="bg" x="40" y="206" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="223" text-anchor="middle" dominant-baseline="middle">打洞要先从第三方得知对方的外部端口；对称 NAT 下这个端口对别人无效</text>
</svg>
<figcaption>图 2：能不能打洞，取决于外部端口是否对所有目的地一致</figcaption>
</figure>'''

FIG_AMPLIFY = '''<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：反射放大攻击，伪造源地址让开放服务把大响应打向受害者">
<text class="th" x="380" y="34" text-anchor="middle">反射放大：小请求换大响应，源地址是伪造的</text>
<rect class="b4" x="40" y="60" width="150" height="46" rx="9"/>
<text class="tb" x="115" y="76" text-anchor="middle" dominant-baseline="middle">攻击者</text>
<text class="ts" x="115" y="96" text-anchor="middle" dominant-baseline="middle">伪造源 IP</text>
<text class="ts" x="235" y="72" text-anchor="middle">60 B 查询</text>
<line class="l" x1="190" y1="83" x2="280" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="280" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="370" y="76" text-anchor="middle" dominant-baseline="middle">开放 DNS/NTP</text>
<text class="ts" x="370" y="96" text-anchor="middle" dominant-baseline="middle">无辜的第三方</text>
<text class="ts" x="505" y="72" text-anchor="middle">3 KB 响应</text>
<line class="la" x1="460" y1="83" x2="550" y2="83" marker-end="url(#arr-a)"/>
<rect class="b4" x="550" y="60" width="150" height="46" rx="9"/>
<text class="tb" x="625" y="76" text-anchor="middle" dominant-baseline="middle">受害者</text>
<text class="ts" x="625" y="96" text-anchor="middle" dominant-baseline="middle">被放大 50 倍</text>
<rect class="bg" x="40" y="130" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="150" text-anchor="middle" dominant-baseline="middle">受害者从未发过请求，却收到海量响应——源头是伪造的源地址</text>
<text class="ts" x="380" y="172" text-anchor="middle" dominant-baseline="middle">根治靠上游入口过滤（BCP 38）：不转发源地址不属于本网的包</text>
</svg>
<figcaption>图 2：攻击流量是第三方发的，所以封攻击者 IP 没有用</figcaption>
</figure>'''

FIG_TUNNEL = '''<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：隧道把原始 IP 包整个封装进外层包的载荷">
<text class="th" x="380" y="34" text-anchor="middle">隧道：把原始包整个塞进新包的载荷里</text>
<rect class="b3" x="40" y="60" width="150" height="40" rx="8"/>
<text class="ts" x="115" y="74" text-anchor="middle" dominant-baseline="middle">外层 IP 头</text>
<text class="ts" x="115" y="90" text-anchor="middle" dominant-baseline="middle">公网地址</text>
<rect class="b3" x="200" y="60" width="150" height="40" rx="8"/>
<text class="ts" x="275" y="74" text-anchor="middle" dominant-baseline="middle">隧道头</text>
<text class="ts" x="275" y="90" text-anchor="middle" dominant-baseline="middle">WireGuard/ESP</text>
<rect class="b1" x="360" y="60" width="160" height="40" rx="8"/>
<text class="ts" x="440" y="74" text-anchor="middle" dominant-baseline="middle">原始 IP 头</text>
<text class="ts" x="440" y="90" text-anchor="middle" dominant-baseline="middle">私网地址</text>
<rect class="b2" x="530" y="60" width="190" height="40" rx="8"/>
<text class="ts" x="625" y="74" text-anchor="middle" dominant-baseline="middle">原始载荷</text>
<text class="ts" x="625" y="90" text-anchor="middle" dominant-baseline="middle">加密后不可见</text>
<rect class="bg" x="40" y="118" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="138" text-anchor="middle" dominant-baseline="middle">外层按公网路由转发，内层地址只在隧道两端可见</text>
<text class="ts" x="380" y="160" text-anchor="middle" dominant-baseline="middle">MTU 要减去隧道开销，否则大包被分片或直接丢弃</text>
</svg>
<figcaption>图 2：多出来的那几十字节，就是隧道 MTU 问题的根源</figcaption>
</figure>'''

FIG_LATENCY = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：延迟由传播、序列化、排队与处理四部分组成，只有排队随负载剧烈变化">
<text class="th" x="380" y="34" text-anchor="middle">一次请求的延迟由四部分组成</text>
<rect class="b1" x="40" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="120" y="76" text-anchor="middle" dominant-baseline="middle">传播延迟</text>
<text class="ts" x="120" y="96" text-anchor="middle" dominant-baseline="middle">距离/光速，改不了</text>
<rect class="b2" x="215" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="295" y="76" text-anchor="middle" dominant-baseline="middle">序列化延迟</text>
<text class="ts" x="295" y="96" text-anchor="middle" dominant-baseline="middle">包大小/带宽</text>
<rect class="b4" x="390" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="470" y="76" text-anchor="middle" dominant-baseline="middle">排队延迟</text>
<text class="ts" x="470" y="96" text-anchor="middle" dominant-baseline="middle">拥塞时暴涨</text>
<rect class="b5" x="565" y="60" width="155" height="46" rx="9"/>
<text class="tb" x="642" y="76" text-anchor="middle" dominant-baseline="middle">处理延迟</text>
<text class="ts" x="642" y="96" text-anchor="middle" dominant-baseline="middle">设备/应用</text>
<text class="ta" x="380" y="134" text-anchor="middle">只有排队延迟会随负载剧烈变化——p99 高通常就是它</text>
<rect class="bg" x="40" y="152" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="172" text-anchor="middle" dominant-baseline="middle">平均延迟看不出排队：少数请求排了很久，会被大量快请求稀释</text>
<text class="ts" x="380" y="194" text-anchor="middle" dominant-baseline="middle">所以要看 p99/p999，并和基线 RTT 对比</text>
</svg>
<figcaption>图 2：四项里只有一项会随负载变化，排障时先盯它</figcaption>
</figure>'''

FIG_BUFFERBLOAT = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：满速下载时 ping 从 20 毫秒涨到 500 毫秒，带宽正常但延迟崩溃">
<text class="th" x="380" y="34" text-anchor="middle">bufferbloat：带宽没问题，延迟塌了</text>
<text class="ts" x="40" y="77" dominant-baseline="middle">空闲时</text>
<rect class="b2" x="150" y="60" width="200" height="34" rx="8"/>
<text class="tm" x="250" y="77" text-anchor="middle" dominant-baseline="middle">ping 20 ms</text>
<text class="ts" x="370" y="77" dominant-baseline="middle">正常</text>
<text class="ts" x="40" y="137" dominant-baseline="middle">满速下载时</text>
<rect class="b4" x="150" y="120" width="440" height="34" rx="8"/>
<text class="tm" x="370" y="137" text-anchor="middle" dominant-baseline="middle">ping 500 ms</text>
<text class="ta" x="610" y="137" dominant-baseline="middle">涨了 25 倍</text>
<text class="ts" x="380" y="180" text-anchor="middle">带宽跑满了，但包在路由器队列里排了 480 ms</text>
<rect class="bg" x="40" y="196" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="212" text-anchor="middle" dominant-baseline="middle">用 AQM（fq_codel / CAKE），或把发送速率限到略低于链路带宽</text>
</svg>
<figcaption>图 2：队列很深不是好事——它把丢包换成了延迟</figcaption>
</figure>'''

FIG_CAPTURE_POINT = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：tcpdump 的抓包点在内核协议栈，看到的是加密后的密文">
<text class="th" x="380" y="34" text-anchor="middle">tcpdump 抓的是内核，不是网线</text>
<rect class="b1" x="40" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="115" y="86" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="115" y="106" text-anchor="middle" dominant-baseline="middle">明文</text>
<line class="l" x1="190" y1="93" x2="210" y2="93" marker-end="url(#arr)"/>
<rect class="b5" x="210" y="70" width="160" height="46" rx="9"/>
<text class="tb" x="290" y="86" text-anchor="middle" dominant-baseline="middle">TLS 加密</text>
<text class="ts" x="290" y="106" text-anchor="middle" dominant-baseline="middle">这之后是密文</text>
<line class="l" x1="370" y1="93" x2="390" y2="93" marker-end="url(#arr)"/>
<rect class="b3" x="390" y="70" width="160" height="46" rx="9"/>
<text class="tb" x="470" y="86" text-anchor="middle" dominant-baseline="middle">内核 TCP/IP</text>
<text class="ts" x="470" y="106" text-anchor="middle" dominant-baseline="middle">tcpdump 在这</text>
<line class="l" x1="550" y1="93" x2="570" y2="93" marker-end="url(#arr)"/>
<rect class="b" x="570" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="645" y="86" text-anchor="middle" dominant-baseline="middle">网卡</text>
<text class="ts" x="645" y="106" text-anchor="middle" dominant-baseline="middle">可能有卸载</text>
<line class="la" x1="470" y1="116" x2="470" y2="140" marker-end="url(#arr-a)"/>
<text class="ta" x="470" y="156" text-anchor="middle">抓包点</text>
<rect class="bg" x="40" y="172" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">所以抓到的 HTTPS 是密文；要看明文得在应用侧或导出会话密钥</text>
<text class="ts" x="380" y="210" text-anchor="middle" dominant-baseline="middle">网卡的 TSO/GRO 卸载会让抓到的包大小与线上实际不符</text>
</svg>
<figcaption>图 2：抓包位置决定了你能看到什么，也决定了你看不到什么</figcaption>
</figure>'''

write(
 'security/nat-firewall','基础',['NAT','防火墙','端口转发','conntrack','状态检测'],
 'NAT 与防火墙：地址转换如何影响连接、conntrack 表与超时，以及为什么"内网能出去、外网进不来"。',
 'NAT 与防火墙',
 ['NAT 改写源/目的地址或端口，让多台内网主机共享公网 IP。',
  '有状态防火墙按连接跟踪表放行回包；无状态规则只看单个包。',
  'conntrack 表满或超时过短，会导致新建连接失败或长连接中断。'],
 [
  ('## 一、SNAT 与 DNAT',
   '- **SNAT**：改源地址，常见于内网出网；\n'
   '- **DNAT**：改目的地址，常用于端口转发与负载均衡；\n'
   '- **MASQUERADE**：动态获取出口 IP 的 SNAT 特例。\n\n'
   '转换时端口也可能改变（NAPT），这是最常见的家用路由模式。'),
  ('## 二、conntrack',
   'Linux 的 `nf_conntrack` 记录连接的五元组与状态：\n\n'
   '```bash\nconntrack -L | head\ncat /proc/sys/net/netfilter/nf_conntrack_max\n```\n\n'
   '表满时新连接会被丢弃，日志出现 `table full, dropping packet`。'),
  ('## 三、防火墙状态',
   '| 状态 | 含义 |\n| --- | --- |\n'
   '| NEW | 首包，不属于已有连接 |\n'
   '| ESTABLISHED | 属于已有连接 |\n'
   '| RELATED | 关联连接（如 FTP 数据通道） |\n'
   '| INVALID | 无法归类，通常丢弃 |\n\n'
   '> [!NOTE] 回包为什么能进来\n> 因为 conntrack 已记录这条连接，回包匹配 ESTABLISHED 被放行。'),
  ('## 四、对称 NAT 与打洞',
   '**锥形 NAT** 对同一个内网端口只分配一个外部端口，无论发往哪个目的地；'
   '**对称 NAT** 则为每个目的地址分配不同的外部端口。\n\n'
   + FIG_NAT_TYPE + '\n\n'
   'UDP 打洞的前提是：A 通过第三方（STUN 服务器）得知 B 的外部地址端口，然后直接往那里发包。'
   '**对称 NAT 下这个前提不成立**——B 发给 STUN 时用的是端口 X，A 发给 B 时 B 的 NAT 会期待一个'
   '不同的端口，包直接被丢弃。\n\n'
   '所以 P2P 应用的标准做法是：用 **STUN** 探测 NAT 类型并尝试打洞，打不通时退回 **TURN 中继**。'
   '中继保证可用性，代价是全部流量都要过服务器。'),
 ],
 fig([(25,66,130,44,'内网主机','私网 IP:Port','b1'),(180,66,130,44,'NAT 网关','改写地址/端口','b2'),
      (335,66,130,44,'conntrack','记录映射','b3'),(490,66,120,44,'防火墙','按状态放行','b5'),
      (635,66,100,44,'公网','目标服务','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：NAT 映射与防火墙状态检查通常发生在同一台网关上',
     head='NAT 让内网可出网，防火墙让回包有依据',
     foot='conntrack 表满 · 超时过短 · 对称 NAT 难穿透'),
 ('conntrack 超时与长连接',
  ['TCP 默认超时较长，UDP 与 ICMP 很短。',
   'UDP 长连接必须定期发保活包刷新映射。',
   '高并发短连接场景要检查 conntrack_max 与哈希桶大小。'],
 ('端口转发不等于暴露服务', 'DNAT 只解决可达性，认证与权限仍应在应用层做。')),
 ['conntrack 表满却只加带宽', 'UDP 保活间隔大于 NAT 超时',
  '防火墙放行所有 NEW 包', '以为内网地址能被公网直接访问',
  '忽略对称 NAT 对 P2P 的影响'],
 [('SNAT 与 DNAT 的区别是什么？',
   'SNAT 改源地址，常用于内网出网；DNAT 改目的地址，常用于端口转发。'),
  ('为什么内网能主动访问外网，外网却不能直接进来？',
   'NAT 建立映射并配合有状态防火墙，只有匹配已有连接的回包被放行。'),
  ('conntrack 表满会怎样？',
   '新连接被丢弃，日志出现 table full；需要调大上限或缩短超时。'),
  ('对称 NAT 为什么难打洞？',
   '它为不同目的地址分配不同外部端口，双方无法预测对方映射后的地址端口。')],
 example=('查看 NAT 映射', r'''
```bash
# 看当前连接跟踪表
conntrack -L | head
# 看表项数和上限
cat /proc/sys/net/netfilter/nf_conntrack_count
cat /proc/sys/net/netfilter/nf_conntrack_max
```

```text
tcp 6 431999 ESTABLISHED src=10.0.0.5 dst=1.1.1.1 sport=51234 dport=443 \
    [UNREPLIED] src=1.1.1.1 dst=203.0.113.9 sport=443 dport=51234 mark=0 use=1
    ↑ 第一组是原始方向，第二组是回包要匹配的方向
```

**表项数是有上限的，而且撞上去的症状很突然：**

```text
nf_conntrack_max 默认 262144（随内存大小变）
每个表项约 300 字节 → 满表约 75 MB

表满之后：新连接被直接丢弃
dmesg 里出现 "nf_conntrack: table full, dropping packet"
```

**现象是「新连接建不上，已有连接正常」**——这个特征很有辨识度，因为大多数网络故障是两者一起坏。

算一下什么时候会满：

```text
每秒 5000 个新连接，TCP ESTABLISHED 超时 5 天（默认 432000 秒）
显然撑不住，但多数连接会正常关闭，进入 TIME_WAIT 只留 120 秒
实际占用 ≈ 5000 × 120 = 60 万
```

**60 万超过了默认的 26 万。** 两个方向处理：

```bash
# 加大上限（内存够的话）
sysctl -w net.netfilter.nf_conntrack_max=1048576

# 缩短已关闭连接的跟踪时间
sysctl -w net.netfilter.nf_conntrack_tcp_timeout_time_wait=30
```

更根本的做法是**让不需要跟踪的流量绕过 conntrack**：

```bash
# 对某些流量打 NOTRACK，比如纯转发的内网流量
iptables -t raw -A PREROUTING -s 10.0.0.0/8 -d 10.0.0.0/8 -j NOTRACK
```

**这条在高流量网关上收益很大**——conntrack 的开销不只是内存，每个包都要查表。
'''),
 advanced=('NAT 对应用协议的影响', r'''
NAT 改的是地址和端口，但有些协议把地址写在了载荷里：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：协议把地址写进载荷时 NAT 会改不全">
<text class="th" x="380" y="28" text-anchor="middle">NAT 只改包头，改不到载荷里的地址</text>
<rect class="b2" x="30" y="66" width="200" height="44" rx="8"/>
<text class="ts" x="130" y="82" text-anchor="middle" dominant-baseline="middle">内网主机</text>
<text class="ts" x="130" y="100" text-anchor="middle" dominant-baseline="middle">10.0.0.5</text>
<line class="l" x1="230" y1="88" x2="258" y2="88" marker-end="url(#arr)"/>
<rect class="b3" x="260" y="66" width="200" height="44" rx="8"/>
<text class="ts" x="360" y="82" text-anchor="middle" dominant-baseline="middle">NAT 网关</text>
<text class="ts" x="360" y="100" text-anchor="middle" dominant-baseline="middle">包头改成 203.0.113.9</text>
<line class="l" x1="460" y1="88" x2="488" y2="88" marker-end="url(#arr)"/>
<rect class="b4" x="490" y="66" width="240" height="44" rx="8"/>
<text class="ts" x="610" y="82" text-anchor="middle" dominant-baseline="middle">对端收到</text>
<text class="ts" x="610" y="100" text-anchor="middle" dominant-baseline="middle">载荷里还写着 10.0.0.5</text>
<text class="ta" x="380" y="146" text-anchor="middle">对端按载荷里的地址回连，当然连不上</text>
<rect class="bg" x="40" y="162" width="680" height="100" rx="9"/>
<text class="th" x="380" y="182" text-anchor="middle">受影响的典型协议</text>
<text class="ts" x="380" y="206" text-anchor="middle">FTP 主动模式：PORT 命令里带的是内网地址和端口</text>
<text class="ts" x="380" y="228" text-anchor="middle">SIP 与 RTP：信令里协商的媒体地址同样是内网的</text>
<text class="ts" x="380" y="250" text-anchor="middle">所以要靠 ALG 去改载荷，或者让应用自己处理</text>
</svg>
<figcaption>图 3：把地址写进载荷的协议，都是在 NAT 普及之前设计的</figcaption>
</figure>

两类解法，各有各的问题：

**一、ALG（应用层网关）。** 让 NAT 设备认识这些协议，连载荷一起改。`nf_conntrack_ftp`、`nf_conntrack_sip` 就是干这个的。

```text
优点：应用无感知
缺点：加密之后就失效了（看不到载荷）
      而且 ALG 本身是常见的漏洞来源，很多环境干脆禁用
```

**二、让应用自己发现公网地址。** STUN 协议就是为此而生：客户端问一个外部服务器「你看到的我的地址是什么」，然后把那个地址写进信令。

```text
优点：不依赖中间设备，加密下也能用
缺点：对称型 NAT 下失效（不同目标用不同映射），要退回 TURN 中继
```

**WebRTC 的 ICE 框架把这两条路都走了一遍**：先试直连，不行试 STUN 打洞，再不行走 TURN 中继。三级降级，每一级成功率更高但成本也更高——**而这一整套复杂度，根源就是上图那个「载荷里的地址改不了」**。
''')
)

write(
 'security/attacks','进阶',['网络攻击','DDoS','ARP 欺骗','SYN 洪泛','DNS 劫持'],
 '常见网络攻击原理与防护：SYN 洪泛、ARP 欺骗、DNS 劫持、反射放大与 DDoS 的分层缓解。',
 '常见网络攻击与防护',
 ['攻击面覆盖各层：ARP（链路）、SYN/IP 欺骗（网络与传输）、DNS/HTTP（应用）。',
  '防护思路是减小攻击面、验证身份、限制速率并准备降级方案。',
  'DDoS 不能靠单机防火墙硬扛，要在网络边界与上游分流。'],
 [
  ('## 一、分层攻击面',
   '| 层 | 攻击 | 防护 |\n| --- | --- | --- |\n'
   '| 链路 | ARP 欺骗 | DAI、静态 ARP |\n'
   '| 网络 | IP 欺骗、反射放大 | 入口过滤、限速 |\n'
   '| 传输 | SYN 洪泛 | SYN Cookie、backlog |\n'
   '| 应用 | DNS 劫持、HTTP 洪泛 | DNSSEC、WAF、限流 |'),
  ('## 二、SYN 洪泛',
   '攻击者发送大量伪造源地址的 SYN，服务端为半开连接分配资源，backlog 耗尽后正常用户无法连接。\n\n'
   '防护：SYN Cookie 不在收到 SYN 时分配传输控制块；配合限速与 SYN proxy。'),
  ('## 三、反射放大',
   '攻击者伪造受害者的源地址，向开放服务（DNS/NTP/SSDP/memcached）发小请求，'
   '这些服务把**大得多的响应**发给受害者。\n\n'
   + FIG_AMPLIFY + '\n\n'
   '这类攻击之所以难防，有两个原因：\n\n'
   '- **攻击流量来自正常的第三方服务器**，封攻击者的 IP 完全没用——你根本看不到攻击者的地址；\n'
   '- **放大倍数很高**，DNS 约几十倍，memcached 曾出现过上万倍，少量上行带宽就能打出巨大流量。\n\n'
   '防护分三层：**上游入口过滤**（BCP 38，不转发源地址不属于本网的包）是治本但需要全网配合；'
   '**关闭不必要的 UDP 服务**、给必要的服务限速，是作为"反射源"的责任；'
   '**CDN / Anycast 吸收流量**，是作为受害者的自保。'),
  ('## 四、DDoS 的分层缓解',
   '- 网络层：Anycast 分流、黑洞路由；\n'
   '- 传输层：SYN Cookie、连接限速；\n'
   '- 应用层：验证码、WAF、业务级限流；\n'
   '- 架构：弹性扩容与降级预案。\n\n'
   '> [!CAUTION] 不要只靠应用限流\n> 带宽被打满时应用层根本没有机会执行限流。'),
 ],
 fig([(25,66,130,44,'攻击源','伪造/僵尸网络','b1'),(180,66,130,44,'网络层','Anycast/过滤','b2'),
      (335,66,130,44,'传输层','SYN Cookie','b3'),(490,66,120,44,'应用层','限流/WAF','b5'),
      (635,66,100,44,'业务','降级预案','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：DDoS 缓解要分层，越靠上游越能保住应用机会',
     head='攻击发生在哪层，防护就要落在哪层',
     foot='入口过滤 · SYN Cookie · 应用限流 · 降级预案'),
 ('安全是链式防守',
  ['单层防护失效不代表全盘失守，但每层都依赖同一道防线就很危险。',
   '监控异常流量基线，比固定阈值更容易发现攻击。',
   '演练时包含"被限速"场景，避免真正攻击时手忙脚乱。'],
 ('合法流量也会造成拥塞', '促销活动带来的流量洪峰与 DDoS 表象相似，需要靠来源分布与行为特征区分。')),
 ['只在应用层限流应对带宽攻击', '关闭入口源地址过滤',
  '开放不必要的 UDP 服务', '忽略 SYN backlog 监控', '没有降级预案'],
 [('SYN 洪泛的原理是什么？',
   '伪造大量 SYN 让服务端分配半开连接资源，耗尽 backlog 阻止正常连接。'),
  ('SYN Cookie 如何防护？',
   '在收到 SYN 时不立即分配资源，而是把状态编码进 SYN-ACK 的序号，确认后再建连。'),
  ('反射放大攻击为什么有效？',
   '伪造受害者源地址向开放服务发小请求，服务把大响应发给受害者，放大流量。'),
  ('为什么 DDoS 不能只靠应用限流？',
   '带宽被打满时请求到不了应用；需要在网络与传输层上游分流和过滤。')],
 example=('观察 SYN 洪泛', r'''
```bash
# 看半连接队列溢出计数
netstat -s | grep -i -E 'listen|syn'
# 看当前 SYN_RECV 数量
ss -tan state syn-recv | wc -l
```

正常情况下 `SYN_RECV` 只有个位数。被攻击时：

```text
ss -tan state syn-recv | wc -l
  1024                          ← 刚好等于 backlog 上限

netstat -s | grep -i listen
  48291 SYNs to LISTEN sockets dropped      ← 这个数在飞涨
```

**两个数一起看才能确认**：队列满 + 丢弃计数上涨 = 半连接队列被打满。

算一下攻击成本有多低：

```text
一个 SYN 包 74 字节
攻击者用 10 Mbps 上行 → 每秒约 16900 个 SYN
服务端半连接队列 1024，每个表项保留 63 秒（重试 5 次）
→ 不到 0.1 秒就能打满
```

**攻击者花 10 Mbps，就能让服务端完全无法接受新连接。** 这就是 SYN 洪泛的不对称性——代价差了几个数量级。

防护的核心是 SYN Cookie：

```bash
sysctl -w net.ipv4.tcp_syncookies=1     # 默认就是开的
```

它的原理很巧妙：**队列满时不再保存半连接状态，而是把状态编码进序号里发回去**。

```text
正常流程：收到 SYN → 分配表项记住它 → 等 ACK
Cookie：  收到 SYN → 算一个带时间戳和哈希的序号发回 → 什么都不存
          收到 ACK → 验证 ack-1 是不是自己算出来的那个序号
          验证通过才建立连接
```

**不存状态，就没有状态可被耗尽。** 代价是丢掉了 SYN 包里的一些选项（窗口缩放、SACK 要靠额外编码），所以只在队列满时才启用——**这也是为什么它是「兜底」而不是「默认走」**。
'''),
 advanced=('零信任与网络边界的消解', r'''
SYN 洪泛这类攻击能成立，依赖一个假设：**攻击者在边界之外**。而这个假设正在失效：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：传统边界模型与零信任模型的信任假设对比">
<text class="th" x="380" y="28" text-anchor="middle">信任的边界画在哪</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">传统边界模型</text>
<text class="ts" x="195" y="104" text-anchor="middle">外网不可信，内网可信</text>
<text class="ts" x="195" y="128" text-anchor="middle">防护集中在边界那一道</text>
<text class="ts" x="195" y="152" text-anchor="middle">进来之后基本畅通</text>
<text class="ta" x="195" y="180" text-anchor="middle">一旦被突破，横向移动无阻</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">零信任</text>
<text class="ts" x="565" y="104" text-anchor="middle">不存在「可信的网络位置」</text>
<text class="ts" x="565" y="128" text-anchor="middle">每次访问都验证身份与授权</text>
<text class="ts" x="565" y="152" text-anchor="middle">服务之间也要双向认证</text>
<text class="ta" x="565" y="180" text-anchor="middle">被突破一点，影响面也有限</text>
<text class="ta" x="380" y="226" text-anchor="middle">推动这个转变的不是理念，是远程办公和云把边界变没了</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">员工在家、服务在云上，「内网」这个概念本身就不存在了</text>
</svg>
<figcaption>图 3：不是边界模型变差了，是它赖以成立的那个「内外」没有了</figcaption>
</figure>

落地时三件事缺一不可：

```text
身份      每个服务有自己的证书，不靠 IP 判断是谁
授权      每次调用都查策略，而不是「在内网就放行」
加密      服务之间的流量默认 mTLS，网络被监听也拿不到内容
```

**服务网格做的就是把这三件事从应用里抽出来**，放进 sidecar：应用照常发明文 HTTP，sidecar 负责加 mTLS、查策略、记审计。应用代码不用改，这是它能推广的关键。

但有两个常被忽略的代价：

- **证书的生命周期管理变成核心基础设施。** 几千个服务、证书有效期几小时，签发、轮换、吊销全部要自动化。这套东西挂了，整个集群的服务间调用全断——**它的可用性要求比业务系统还高**。
- **调试变难。** 原来 tcpdump 抓一下就能看到请求，现在全是加密流量。要看内容只能在 sidecar 的访问日志里找，或者在应用侧打点。**可观测性要重新建一遍**，这部分工作量常常被低估。

所以零信任的现实路径通常是渐进的：**先做身份和加密（技术上明确），再慢慢收紧授权策略（要和业务对齐，最费时间）**。一上来就想把所有策略都定死的项目，大多卡在第二步。
''')
)

write(
 'security/vpn','进阶',['VPN','零信任','隧道','加密','WireGuard'],
 'VPN 与零信任基础：隧道封装、加密与身份认证，WireGuard/IPSec 的差异，以及为什么 VPN 不等于内网安全。',
 '零信任与 VPN 基础',
 ['VPN 在不安全网络上建立加密隧道，把远端主机逻辑上接入私有网络。',
  'IPSec 工作在网络层，WireGuard 更轻量，TLS VPN 则基于应用/传输层。',
  '零信任不信任网络位置，每次访问都验证身份与设备状态。'],
 [
  ('## 一、隧道与加密',
   '隧道 = 把原包封装进另一个包。常见模式：\n\n'
   '- **传输模式**：只加密载荷；\n'
   '- **隧道模式**：加密整个 IP 包，再加新 IP 头。\n\n'
   '加密提供机密性与完整性，身份认证决定「谁可以接入」。\n\n'
   + FIG_TUNNEL + '\n\n'
   '> [!WARNING] 隧道一定要重算 MTU\n'
   '> 外层头占掉几十字节，内层能用的就少了那么多。WireGuard 约 60 字节、IPSec 约 50～70 字节，'
   '所以隧道内接口常配 1420 或更小。不改的后果很典型：**小包都通，大包不通**——'
   'ping 正常、SSH 能登但敲命令卡住、网页打开一半。\n'
   '> 更糟的是如果路径上的 ICMP "Packet Too Big" 被防火墙拦了，PMTUD 失效，连报错都没有。'),
  ('## 二、常见方案',
   '| 方案 | 层次 | 特点 |\n| --- | --- | --- |\n'
   '| IPSec | 网络层 | 功能全、配置复杂 |\n'
   '| WireGuard | 网络层 | 代码小、握手快、密钥明确 |\n'
   '| OpenVPN | 传输/应用层 | 穿透性好、部署灵活 |\n'
   '| TLS VPN | 应用层 | 借 HTTPS 端口穿透 |'),
  ('## 三、零信任的核心变化',
   '- 从「内网可信」变成「默认不信任」；\n'
   '- 从「一次登录长期有效」变成「持续评估」；\n'
   '- 从「网段级授权」变成「应用级最小权限」。\n\n'
   '> [!NOTE] VPN 不是零信任\n> VPN 只解决加密接入；接入后仍可横向访问内网，这是零信任要消除的问题。'),
  ('## 四、部署注意',
   '- MTU：封装会减小可用 MTU，需调 MSS 或开启 PMTUD；\n'
   '- DNS：防止 DNS 泄漏，确保查询也走隧道；\n'
   '- 密钥轮换：长期静态密钥风险高，要有轮换机制。'),
 ],
 fig([(25,66,130,44,'客户端','身份认证','b1'),(180,66,130,44,'隧道封装','加密/完整性','b2'),
      (335,66,130,44,'网关','策略检查','b3'),(490,66,120,44,'微分段','最小权限','b5'),
      (635,66,100,44,'应用','持续评估','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：VPN 解决接入加密，零信任继续管访问授权',
     head='连上 VPN 不等于可信',foot='隧道加密 · 身份认证 · 微分段 · 持续评估'),
 ('MTU 是最常见的坑',
  ['隧道封装后可用 MTU 变小，表现是网页小包通、大包卡住。',
   '降低隧道接口 MTU 或启用 MSS Clamping。',
   '同时检查 ICMP Too Big 是否被防火墙拦截。'],
 ('密钥管理比算法更重要', '再强的算法也挡不住泄露的长期密钥。')),
 ['认为 VPN 等于零信任', '忽略封装后的 MTU 变化', 'DNS 查询泄漏到公网',
  '长期不轮换密钥', '接入后允许无限制横向访问'],
 [('VPN 隧道解决了什么？',
   '在不安全网络上提供加密与完整性保护，并把远端主机逻辑接入私有网络。'),
  ('WireGuard 与 IPSec 的主要差异是什么？',
   'WireGuard 代码更精简、握手更快、密钥模型明确；IPSec 功能更全但配置复杂。'),
  ('零信任与传统 VPN 的核心区别是什么？',
   '零信任不信任网络位置，每次访问都验证身份与设备并做最小权限授权；VPN 只负责加密接入。'),
  ('VPN 环境为什么容易大包不通？',
   '隧道封装减小有效 MTU；若 PMTUD 的 ICMP Too Big 被拦截，就会出现小包通大包卡。')],
 example=('检测 MTU 问题', r'''
隧道一层层套下来，MTU 是递减的：

```text
物理链路                           1500
减 IP 头 20 + UDP 头 8             1472
减 WireGuard 头 32                 1440   ← 隧道内的 MTU
再跑一层 TCP（IP 20 + TCP 20）     1400   ← 应用能用的 MSS
```

IPsec 更狠，ESP 加上认证和填充通常要 50 到 70 字节，隧道内 MTU 只剩 1400 左右。

**检测方法还是二分 ping，但要在隧道内做：**

```bash
# 隧道接口上测，-M do 禁止分片
ping -M do -s 1412 -I wg0 10.8.0.1    # 1412 + 28 = 1440，应该通
ping -M do -s 1413 -I wg0 10.8.0.1    # 应该报 Frag needed
```

**典型症状和前面物理层那一页说的一样**，但在 VPN 场景下更常见：

```text
ping 通、SSH 登录正常、小网页能打开
但 git clone 卡住、大文件下载到几 MB 就停、HTTPS 握手偶尔失败
```

**修法有三个层次，从治标到治本：**

```bash
# 1 直接把隧道接口 MTU 调对
ip link set wg0 mtu 1420

# 2 在网关上钳制 MSS（最通用，对所有经过的 TCP 流量生效）
iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN \
  -o wg0 -j TCPMSS --clamp-mss-to-pmtu

# 3 确保 ICMP「需要分片」能通过（让 PMTUD 自己工作）
iptables -A INPUT -p icmp --icmp-type fragmentation-needed -j ACCEPT
```

**第三条最该做但最常被漏。** 很多人为了「安全」把 ICMP 全禁了，结果 PMTUD 彻底失灵——**而 PMTUD 失灵的表现恰恰是「大包静默消失」，查起来极其费劲**。
'''),
 advanced=('密钥轮换与前向保密', r'''
前向保密的意思很具体：**今天的密钥泄露，不能解开昨天的流量**。

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：有无前向保密时长期密钥泄露的影响范围">
<text class="th" x="380" y="28" text-anchor="middle">长期密钥泄露，能解开多少历史流量</text>
<rect class="b4" x="30" y="56" width="330" height="128" rx="10"/>
<text class="th" x="195" y="78" text-anchor="middle">没有前向保密</text>
<text class="ts" x="195" y="106" text-anchor="middle">会话密钥用服务器私钥加密传输</text>
<text class="ts" x="195" y="130" text-anchor="middle">拿到私钥就能解开录下来的一切</text>
<text class="ta" x="195" y="160" text-anchor="middle">影响范围：全部历史流量</text>
<rect class="b2" x="400" y="56" width="330" height="128" rx="10"/>
<text class="th" x="565" y="78" text-anchor="middle">有前向保密</text>
<text class="ts" x="565" y="106" text-anchor="middle">每次握手临时协商一对密钥</text>
<text class="ts" x="565" y="130" text-anchor="middle">用完即弃，私钥解不开</text>
<text class="ta" x="565" y="160" text-anchor="middle">影响范围：只有未来的新连接</text>
<text class="ta" x="380" y="206" text-anchor="middle">代价是每次握手多一次密钥交换计算</text>
<rect class="bg" x="40" y="220" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">TLS 1.3 干脆删掉了所有不提供前向保密的密钥交换方式</text>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">所以用上 1.3 就自动有了，不需要额外配置</text>
</svg>
<figcaption>图 3：攻击者可以先录下流量，等几年后再拿到私钥——这才是威胁模型</figcaption>
</figure>

**「先录后解」这个威胁模型听起来遥远，但它正在变得现实**：量子计算对现有公钥算法的威胁，意味着今天录下的流量可能在十年后被解开。这也是后量子密码迁移被推动的直接原因。

前向保密只解决了一半问题，另一半是**会话票据**：

```text
TLS 会话恢复用的票据，是用一个长期的「票据密钥」加密的
这个密钥如果几个月不换，拿到它就能解开这段时间所有恢复的会话
→ 前向保密被票据破坏了
```

所以要配轮换：

```nginx
ssl_session_ticket_key /etc/nginx/ticket.key;   # 多机共享
# 并用定时任务每小时生成新的、保留两三份旧的
```

**多机部署时这件事特别容易做错**：每台机器各自生成票据密钥，结果客户端在机器 A 拿的票据到机器 B 用不了，恢复率接近零，全部退回完整握手。**现象是「TLS 握手比预期慢很多」，而监控上一切正常。**

VPN 这边同理。WireGuard 每两分钟重新协商一次会话密钥，IPsec 靠 IKE 的重协商周期——**这个周期要和「一次泄露能影响多久」直接对应着来设**。
''')
)

write(
 'perf/metrics','进阶',['网络指标','延迟','吞吐','丢包','抖动'],
 '网络性能指标：带宽、吞吐、延迟、抖动、丢包与可用性，以及如何用 iperf3、ping 与应用指标交叉验证。',
 '网络性能指标与测量',
 ['带宽是链路能力，吞吐是实际达成的速率；两者常被混为一谈。',
  '延迟看分布而非平均值；抖动对实时业务的影响常大于平均延迟。',
  '丢包、重传与错误率要分层看：链路层、IP 层、TCP 层与应用层。'],
 [
  ('## 一、六个核心指标',
   '| 指标 | 含义 | 常见误区 |\n| --- | --- | --- |\n'
   '| 带宽 | 链路最大速率 | 当成实际吞吐 |\n'
   '| 吞吐 | 单位时间成功传输量 | 只看瞬时值 |\n'
   '| 延迟 | 单包或请求耗时 | 只看平均 |\n'
   '| 抖动 | 延迟变化 | 忽略实时业务影响 |\n'
   '| 丢包率 | 丢失包比例 | 不看丢在哪个环节 |\n'
   '| 可用性 | 服务可达比例 | 不等于体验好 |\n\n'
   + FIG_LATENCY + '\n\n'
   '把延迟拆成四部分，排障时就知道该动哪里：传播延迟由物理距离决定，**改不了**，只能换机房或上 CDN；'
   '序列化延迟由包大小和带宽决定，调帧大小有用；处理延迟是设备和应用自己的事；'
   '**只有排队延迟会随负载剧烈变化**，所以 p99 突然变差时，先怀疑它。'),
  ('## 二、测量工具',
   '```bash\niperf3 -s                      # 服务端\niperf3 -c host -t 10 -P 4      # 4 条并发流\nping -c 100 host               # 延迟与丢包\ncurl -w "%{time_connect} %{time_total}\\n" https://host\n```\n\n'
   'iperf3 测的是 TCP/UDP 承载能力；curl 的时间分解更贴近用户体验。'),
  ('## 三、应用层指标',
   '- 首字节时间（TTFB）；\n'
   '- 请求完成时间的 P50/P95/P99；\n'
   '- 错误率与重试率；\n'
   '- 连接建立失败率。\n\n'
   '> [!TIP] 网络指标要与应用指标对齐\n> 网络 P99 正常但业务 P99 高，说明瓶颈在应用或下游。'),
  ('## 四、测量误差',
   '测量工具本身会占 CPU；跨公网测量受路径与拥塞影响；短时突发无法用平均值描述。\n\n'
   '每次测量记录时间、并发数、包大小与路径，结果才可比较。'),
 ],
 fig([(25,66,125,44,'链路层','错误/丢包','b1'),(175,66,125,44,'IP 层','TTL/分片','b2'),
      (325,66,125,44,'TCP 层','重传/窗口','b3'),(475,66,125,44,'应用层','TTFB/P99','b5'),
      (625,66,110,44,'用户体验','可用性','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：指标分层采集，用户体感是最终检验',
     head='网络慢要拆成可测的量',foot='带宽≠吞吐 · 延迟看 P99 · 丢包分层看'),
 ('不要只信一个工具',
  ['ping 的 ICMP 可能被限速；iperf3 测的是路径上限；curl 才接近真实请求。',
   '多工具结果不一致时，先确认测试路径和时间点是否一致。',
   '生产指标与压测指标要分开，压测环境通常过于理想。'],
 ('平均值会骗人', '把 P99 和最大值一起看，才能发现偶发长尾。')),
 ['把带宽当吞吐', '只看平均延迟', '忽略抖动对实时业务影响',
  '公网测量不做多次取分布', '网络指标正常就断言应用没问题'],
 [('带宽与吞吐的区别是什么？',
   '带宽是链路理论能力，吞吐是实际成功传输速率；后者受协议、拥塞与应用影响。'),
  ('为什么延迟要看 P99？',
   '平均值会被大量快速请求稀释，尾部延迟才决定超时率与用户体验。'),
  ('iperf3 与 curl 测量的差异是什么？',
   'iperf3 测路径承载上限，curl 的 time_connect/time_total 更接近真实业务请求体验。'),
  ('为什么指标要分层采集？',
   '只有分层才能定位丢包、重传或应用处理各自的问题，避免把锅甩给网络。')],
 example=('一次综合测量', r'''
四个指标要分开测，因为它们的病因完全不同：

```bash
# 延迟与抖动：连续 ping，看最小、平均、最大和标准差
ping -c 100 -i 0.2 target
# rtt min/avg/max/mdev = 12.1/13.4/98.2/8.3 ms
#                             ↑ 最大值远大于平均，说明有抖动

# 带宽：双向各测一次
iperf3 -c target -t 30          # 上行
iperf3 -c target -t 30 -R       # 下行

# 丢包：ping 的统计行，或者 mtr 按跳看
mtr -r -c 100 target

# 路径与每跳延迟
mtr -r -c 100 target
```

**`mtr` 的输出要会读，这是最容易误判的地方：**

```text
HOST                 Loss%   Snt   Last   Avg  Best  Wrst StDev
1. 192.168.1.1        0.0%   100    0.5   0.6   0.4   1.2   0.1
2. 10.254.0.1        30.0%   100   12.1  12.4  11.8  15.2   0.6   ← 看起来丢 30%
3. 1.1.1.1            0.0%   100   13.0  13.2  12.9  14.1   0.3   ← 但这里 0%
```

**第 2 跳显示 30% 丢包，第 3 跳却是 0%——这说明第 2 跳没有真的丢包。**

原因是中间路由器对 ICMP TTL 超时响应做了限速（这是很常见的保护措施），它只是不愿意回复那么多探测包，但转发业务流量毫无问题。

**判读规则只有一条：只看最后一跳的丢包率。** 中间某一跳丢包而后面不丢，一律是限速；只有「从某一跳开始，后面全都丢」才是真的有问题。

四个指标和常见病因的对应：

| 指标异常 | 典型原因 |
| --- | --- |
| 延迟高但稳定 | 物理距离、绕路 |
| **延迟抖动大** | **队列排队，见下一页的 bufferbloat** |
| 带宽低但延迟正常 | 窗口太小、限速、单流限制 |
| 丢包 | 链路质量、拥塞、中间设备丢弃 |
'''),
 advanced=('主动测量与被动观测', r'''
两类测量回答的是不同问题，互相替代不了：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：主动探测与被动观测各自能回答和不能回答的问题">
<text class="th" x="380" y="28" text-anchor="middle">自己发包测，还是看真实流量</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">主动测量</text>
<text class="ts" x="195" y="104" text-anchor="middle">自己发探测包，比如 ping 和 iperf</text>
<text class="ts" x="195" y="128" text-anchor="middle">随时能测，基线清楚</text>
<text class="ts" x="195" y="152" text-anchor="middle">但测的是探测流量，不是业务流量</text>
<text class="ta" x="195" y="180" text-anchor="middle">回答「链路现在好不好」</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">被动观测</text>
<text class="ts" x="565" y="104" text-anchor="middle">统计真实流量，比如抓包和流日志</text>
<text class="ts" x="565" y="128" text-anchor="middle">反映用户真实体验</text>
<text class="ts" x="565" y="152" text-anchor="middle">但没有流量时测不到任何东西</text>
<text class="ta" x="565" y="180" text-anchor="middle">回答「用户现在体验如何」</text>
<text class="ta" x="380" y="226" text-anchor="middle">ping 很好而用户说卡，几乎总是因为两者测的不是同一件事</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">小 ICMP 包走的是空队列，大 TCP 流会把队列排满</text>
</svg>
<figcaption>图 3：最后那句解释了八成的「监控全绿但用户在抱怨」</figcaption>
</figure>

**最后那句值得展开。** `ping` 发的是 64 字节的 ICMP，优先级可能还更高；而用户在下载大文件，把中间设备的队列填满了。两者走的是同一条链路，但**体验到的队列深度完全不同**。

所以要测到用户的真实延迟，办法是**在有负载的时候测**：

```bash
# 一边跑满带宽，一边 ping，这才是用户的真实体感
iperf3 -c target -t 60 &
ping -c 60 target
```

对比空载和满载的延迟，差值就是排队延迟——**这个数才是 bufferbloat 的直接度量**。

两类测量的分工：

```text
主动测量  → 做基线和告警。固定间隔探测，有历史曲线可比
被动观测  → 做归因。出了问题去看真实流量的分布和异常
```

**只有主动没有被动，会出现「指标全绿但投诉不断」**；只有被动没有主动，流量低谷时的问题会被完全漏掉，而且没有基线可比。两者都要有，而且**要用同一套标识串起来**，这样才能把「某个探测异常」和「某批真实请求变慢」对应上。
''')
)

write(
 'perf/bdp','进阶',['BDP','缓冲膨胀','带宽时延积','队列','延迟'],
 '带宽时延积与缓冲膨胀：为什么大缓冲会带来高延迟，如何估算合理窗口与队列长度。',
 '带宽时延积与缓冲膨胀',
 ['BDP = 带宽 × RTT，表示「在等 ACK 之前需要填满管道的数据量」。',
  '发送窗口小于 BDP 时吞吐上不去；缓冲过大则形成 bufferbloat，延迟飙升。',
  '解决办法是合理缓冲 + AQM（如 CoDel/fq_codel）+ BBR 等拥塞控制。'],
 [
  ('## 一、算一个 BDP',
   '```text\n带宽 100 Mbps = 12.5 MB/s\nRTT 50 ms = 0.05 s\nBDP = 12.5 MB/s × 0.05 s ≈ 0.625 MB\n```\n\n'
   '发送窗口至少要能达到 0.625 MB 才能填满管道。这也是高带宽长距离链路需要窗口扩大因子的原因。'),
  ('## 二、bufferbloat',
   '路由器缓冲为了吸收突发而做大，但在**持续**拥塞时队列长期不空，包在队列里一等就是几百毫秒。\n\n'
   + FIG_BUFFERBLOAT + '\n\n'
   '**带宽测出来很好看，体验却很差**——这正是 bufferbloat 的典型特征。'
   '深队列把本该发生的丢包变成了延迟，而 TCP 靠丢包判断拥塞，于是发送方迟迟不降速，队列越积越长。\n\n'
   '判断方法很简单：**一边满速下载，一边 ping 网关**。延迟涨到基线的数倍就基本可以确认。'),
  ('## 三、缓解手段',
   '- **AQM**：主动丢标记，让发送方尽早降速（CoDel / fq_codel）；\n'
   '- **CAKE**：结合排队与调度，家用路由器效果好；\n'
   '- **BBR**：基于带宽与 RTT 建模，不把队列填满作为探测手段；\n'
   '- **限速整形**：把发送速率限制在略低于链路带宽。'),
  ('## 四、判断方法',
   '在持续下载时测 ping：若延迟涨幅超过基线的数倍，基本可判定 bufferbloat。\n\n'
   '> [!NOTE] 不是所有高延迟都是缓冲问题\n> 无线链路重传、路由绕行与服务处理慢也会抬高延迟，先抓包定位。'),
 ],
 fig([(25,68,130,46,'链路带宽','100 Mbps','b1'),(185,68,130,46,'RTT','50 ms','b2'),
      (345,68,130,46,'BDP','625 KB','b3'),(505,68,100,46,'窗口偏小','吞吐受限','b5'),
      (630,68,105,46,'缓冲过大','延迟上升','b1')],
     [(155,91,185,91,'l'),(320,91,345,91,'l'),(480,91,505,91,'l'),(605,91,630,91,'l')],
     '图 1：BDP 决定窗口需求，缓冲大小决定延迟上限',
     head='管道要填满，但队列不能排满',
     foot='BDP=带宽×RTT · AQM 控队列 · BBR 建模发送'),
 ('数据中心里的 BDP',
  ['短 RTT（<1 ms）下 BDP 很小，瓶颈更可能是 CPU 与系统调用。',
   '跨地域（RTT 30～200 ms）时 BDP 很大，窗口与丢包恢复成为关键。',
   '同一条链路在不同 RTT 下需要不同调参。'],
 ('调大缓冲不是万能的', '缓冲只能吸收短突发，持续过载最终仍要降速。')),
 ['把带宽当成唯一指标', '持续下载时不测 ping 延迟', '盲目调大路由器缓冲',
  '窗口小于 BDP 却怪服务器慢', '用公网 BDP 推算数据中心链路'],
 [('BDP 如何计算？',
   '带宽 × RTT；100 Mbps、50 ms RTT 的 BDP 约 625 KB。'),
  ('bufferbloat 的表现是什么？',
   '持续下载时延迟大幅上升，带宽看起来很高但交互卡顿。'),
  ('缓解 bufferbloat 的手段有哪些？',
   'AQM（CoDel/fq_codel）、CAKE、BBR 拥塞控制与适当限速整形。'),
  ('为什么数据中心短 RTT 场景 BDP 很小？',
   'RTT 极低时带宽×RTT 很小，瓶颈通常在 CPU 与系统调用而不是窗口。')],
 example=('验证 bufferbloat', r'''
一条命令就能看出有没有 bufferbloat：

```bash
# 窗口 1：先测空载延迟
ping -c 20 8.8.8.8
# rtt min/avg/max = 12.1/12.4/13.0 ms

# 窗口 2：打满上行
iperf3 -c speedtest-server -t 60

# 窗口 1：同时再测一次
ping -c 20 8.8.8.8
# rtt min/avg/max = 12.2/420.6/1180.3 ms      ← 涨了三十多倍
```

**空载 12 ms，满载 420 ms——多出来的 400 ms 全是排队。**

这个数算得出来：

```text
上行带宽 10 Mbps，设备缓冲区 500 KB
排空整个缓冲 = 500 KB × 8 / 10e6 = 0.4 秒
```

**缓冲区越大，延迟越糟。** 这就是「bloat」这个词的由来——厂商为了「不丢包」把缓冲做得很大，结果换来了巨大的排队延迟。

**为什么大缓冲是错的？** 因为 TCP 靠丢包判断拥塞：

```text
缓冲小 → 队列一满就丢包 → TCP 立刻降速 → 队列保持短 → 延迟低
缓冲大 → 队列堆了几百 KB 也不丢 → TCP 以为还能发 → 继续加速
        → 队列更长，延迟暴涨，直到终于丢包才降速
```

**大缓冲把「拥塞信号」延迟了，于是 TCP 一直在过量发送。**

解法是主动队列管理：

```bash
# 查看当前排队规则
tc qdisc show dev eth0
# 换成 fq_codel（多数新内核已是默认）
tc qdisc replace dev eth0 root fq_codel
```

`fq_codel` 做两件事：**公平排队**（每条流一个队列，大流量不会挤死小流量）和 **CoDel**（监控包在队列里待了多久，超过 5 ms 就开始丢，主动给 TCP 发信号）。

**它丢包丢得更早，但整体延迟低得多**——这是个很反直觉但正确的取舍。
'''),
 advanced=('队列管理与公平性', r'''
队列算法要同时解决两个问题，而它们并不是一回事：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：单队列与公平队列在混合流量下的延迟表现">
<text class="th" x="380" y="28" text-anchor="middle">一条下载流，能不能卡住所有人</text>
<rect class="bg" x="30" y="52" width="330" height="146" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">单队列先进先出</text>
<text class="ts" x="195" y="104" text-anchor="middle">下载流塞了 300 个包进队列</text>
<text class="ts" x="195" y="128" text-anchor="middle">一个交互请求排在它们后面</text>
<text class="ts" x="195" y="152" text-anchor="middle">要等 300 个包发完才轮到</text>
<text class="ta" x="195" y="178" text-anchor="middle">延迟几百毫秒</text>
<rect class="bg" x="400" y="52" width="330" height="146" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">公平队列</text>
<text class="ts" x="565" y="104" text-anchor="middle">每条流各有一个队列</text>
<text class="ts" x="565" y="128" text-anchor="middle">调度器在各队列之间轮转</text>
<text class="ts" x="565" y="152" text-anchor="middle">交互请求只等自己队列里的</text>
<text class="ta" x="565" y="178" text-anchor="middle">延迟几毫秒</text>
<text class="ta" x="380" y="222" text-anchor="middle">公平队列解决「谁挤谁」，CoDel 解决「队列该多长」</text>
<rect class="bg" x="40" y="236" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="253" text-anchor="middle" dominant-baseline="middle">fq_codel 把两者合在一起，所以它成了默认选择</text>
</svg>
<figcaption>图 3：两个问题正交，只解决一个都不够</figcaption>
</figure>

**两个问题是正交的，这一点很关键：**

```text
只做公平队列，不控队列长度
  → 每条流都有自己的队列，但每个队列都排了几百个包
  → 流之间公平了，但每条流的延迟都很糟

只做 CoDel，不分队列
  → 队列长度控制住了，延迟降下来
  → 但下载流仍然和交互流挤在一个队列里，大流量照样影响小流量
```

所以 `fq_codel` 两件一起做，这也是它名字的由来。

更新一些的 CAKE 在此基础上还加了：**整形**（可以设定一个略低于实际带宽的速率，把队列从运营商设备里拉回到自己可控的设备上）和**按主机公平**（不只按流公平，还按内网主机公平，防止一台机器开几百条连接抢光带宽）。

**「略低于实际带宽」这一条很反直觉，但是整个家用网络优化的核心技巧**：

```text
实际上行 10 Mbps，整形设成 9.5 Mbps
→ 瓶颈从运营商的大缓冲设备，挪到了自己的路由器上
→ 现在队列在自己手里，可以用 fq_codel 管
→ 牺牲 5% 带宽，换来延迟从几百毫秒降到十几毫秒
```

**这是一笔非常划算的交易**，而它成立的前提正是上一页那条：**缓冲区在谁手里，延迟就由谁决定。**
''')
)

write(
 'perf/tcpdump','进阶',['tcpdump','Wireshark','抓包','过滤器','故障定位'],
 '用 tcpdump 与 Wireshark 定位网络问题：过滤语法、握手分析、重传与 RST 识别、以及抓包本身的影响。',
 '抓包与故障定位',
 ['抓包前先明确要验证的假设，否则会被海量数据包淹没。',
  '过滤器越早生效越好：抓包时用 BPF 过滤，显示时再用 Wireshark 表达式。',
  '重点看：握手是否完成、谁先发 RST、是否有重传与零窗口。'],
 [
  ('## 一、常用过滤',
   '```bash\ntcpdump -i eth0 -nn -s 0 -w cap.pcap host 10.0.0.5\ntcpdump -i any -nn port 443\ntcpdump -i any -nn \'tcp[tcpflags] & tcp-syn != 0\'\n```\n\n'
   '`-nn` 禁用反向解析，避免抓包工具自己产生 DNS 流量。'),
  ('## 二、Wireshark 显示过滤',
   '```text\nip.addr == 10.0.0.5\ntcp.flags.reset == 1\ntcp.analysis.retransmission\nhttp.request.method == "GET"\ntls.handshake.type == 1\n```\n\n'
   'Wireshark 的 `tcp.analysis.*` 系列能快速标出重传、乱序与零窗口。'),
  ('## 三、典型症状',
   '| 现象 | 可能原因 |\n| --- | --- |\n'
   '| SYN 无响应 | 防火墙丢弃或主机不可达 |\n'
   '| SYN-ACK 后 RST | 端口未监听或应用拒绝 |\n'
   '| 大量重传 | 丢包或乱序 |\n'
   '| 零窗口持续 | 接收方处理慢 |\n'
   '| TLS 握手未完成 | 证书/SNI/协议不匹配 |'),
  ('## 四、抓包的影响',
   '抓包会占 CPU 与磁盘；高频场景要用 `-C`/`-W` 限制单文件大小与轮转数量，并用 `-s` 限制每包截取长度。\n\n'
   + FIG_CAPTURE_POINT + '\n\n'
   '抓包点在**内核协议栈**，这决定了两件事：\n\n'
   '- **HTTPS 抓到的是密文**。要看明文得在应用侧打日志，或让客户端导出 `SSLKEYLOGFILE` 再给 Wireshark 解密；\n'
   '- **本机抓包的包大小可能"失真"**。网卡的 TSO/GRO 卸载会把多个包合并后再交给内核，'
   '于是你会看到一个 60 KB 的"巨包"——线上实际发出的仍是一堆 MSS 大小的包。查 MTU 和分片问题时要注意这点，'
   '必要时临时关掉卸载：`ethtool -K eth0 gro off tso off`。\n\n'
   '> [!CAUTION] 抓包本身可能改变时序\n'
   '> 抓包和加日志都会让应用变慢，偶发竞态问题可能因此消失。必要时用交换机镜像端口或 tap 设备旁路抓，不干扰被测主机。'),
 ],
 fig([(25,66,125,44,'明确假设','要验证什么','b1'),(175,66,125,44,'BPF 过滤','缩小范围','b2'),
      (325,66,125,44,'抓包文件','pcap','b3'),(475,66,125,44,'Wireshark','显示过滤','b5'),
      (625,66,110,44,'定位','重传/RST/窗口','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：从假设到证据的抓包流程',
     head='抓包是取证，不是碰运气',foot='先过滤再看 · 先握手再重传 · 注意抓包影响'),
 ('保留上下文',
  ['记录抓包时间点、对端 IP、端口与相关日志。',
   '用 `tcpdump -C 100 -W 10` 做滚动文件，防止磁盘打满。',
   '生产抓包注意隐私：载荷里可能有用户数据。'],
 ('学会看序号', '用 Relative Sequence Number 更容易看出重传与缺口。')),
 ['全量抓包再慢慢找', '把 ping 不通都归为防火墙', '忽略零窗口的意义',
  '在生产长时间不限制地抓包', '忘记抓包会改变时序'],
 [('为什么抓包要先设过滤条件？',
   '减少无关流量与磁盘占用，让关键包更容易定位；BPF 过滤在内核层生效，效率最高。'),
  ('SYN-ACK 后收到 RST 通常说明什么？',
   '目标端口未监听、应用主动拒绝，或负载均衡认为连接不合法。'),
  ('大量重传说明什么？',
   '链路丢包、乱序或接收端处理慢；需结合时间戳与序号判断。'),
  ('抓包本身会带来什么影响？',
   '占用 CPU 与磁盘，并可能改变时序，使偶发问题难以复现。')],
 example=('判断连接为何失败', r'''
连接失败有三种包特征，抓一次就能分清：

```bash
sudo tcpdump -ni any host 10.0.0.5 and port 8080 -c 20
```

**情况一：收到 RST**

```text
10:00:01 IP A.51234 > B.8080: Flags [S], seq 100
10:00:01 IP B.8080 > A.51234: Flags [R.], seq 0, ack 101
```

对端明确拒绝：**端口没人监听**，或者有防火墙规则是 `REJECT`。失败很快，毫秒级。

**情况二：SYN 发出去没有任何回应**

```text
10:00:01 IP A.51234 > B.8080: Flags [S], seq 100
10:00:02 IP A.51234 > B.8080: Flags [S], seq 100      ← 重传
10:00:04 IP A.51234 > B.8080: Flags [S], seq 100      ← 再重传
```

包被**静默丢弃**：防火墙 `DROP`、路由不通、或者对端半连接队列满了。失败很慢，要等几次重传超时（默认约 130 秒）。

**情况三：收到 ICMP 不可达**

```text
10:00:01 IP A.51234 > B.8080: Flags [S], seq 100
10:00:01 IP R > A: ICMP host 10.0.0.5 unreachable - admin prohibited
```

路径上某台设备明确告知不通，通常是路由器的 ACL。

三者对照：

| 现象 | 原因 | 失败速度 |
| --- | --- | --- |
| RST | 端口没监听，或 REJECT | 立即 |
| 无响应，SYN 重传 | DROP，或路由不通 | 很慢，上百秒 |
| ICMP 不可达 | 路径上被 ACL 挡 | 立即 |

**「失败得快还是慢」本身就是一条线索**：秒级失败说明有人明确拒绝，长时间超时说明包掉进了黑洞——**后者更难查，因为没有任何一方留下记录**。
'''),
 advanced=('旁路抓包与时间戳', r'''
抓包的位置和时间戳精度，决定了能测出什么：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：在不同位置抓包所能观察到的延迟段不同">
<text class="th" x="380" y="28" text-anchor="middle">在哪里抓，决定了能看见哪一段</text>
<rect class="b1" x="30" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="86" text-anchor="middle" dominant-baseline="middle">应用</text>
<rect class="b2" x="190" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="260" y="86" text-anchor="middle" dominant-baseline="middle">内核协议栈</text>
<rect class="b3" x="350" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="420" y="86" text-anchor="middle" dominant-baseline="middle">网卡</text>
<rect class="b5" x="510" y="66" width="220" height="40" rx="8"/>
<text class="ts" x="620" y="86" text-anchor="middle" dominant-baseline="middle">交换机镜像口</text>
<line class="ld" x1="260" y1="106" x2="260" y2="132"/>
<text class="ts" x="260" y="148" text-anchor="middle">tcpdump 在这里</text>
<line class="ld" x1="620" y1="106" x2="620" y2="132"/>
<text class="ts" x="620" y="148" text-anchor="middle">旁路抓包在这里</text>
<text class="ta" x="380" y="186" text-anchor="middle">tcpdump 看不到网卡排队和驱动里的延迟，旁路看不到应用处理</text>
<rect class="bg" x="40" y="200" width="680" height="62" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">tcpdump 的时间戳是内核打的，受软中断调度影响，精度到微秒</text>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">网卡硬件时间戳精度到纳秒，但要网卡和驱动都支持</text>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">两边抓的包对不上时，先怀疑时钟不同步而不是丢包</text>
</svg>
<figcaption>图 3：抓包点选错，测出来的延迟里会混进你不关心的那一段</figcaption>
</figure>

**「两边抓的包对不上」这件事值得单独说。** 在客户端和服务端各抓一次，想算单向延迟，但两台机器的时钟差了几毫秒——算出来的单向延迟可能是负数。

```bash
# 先确认时钟同步状态
chronyc tracking      # 看 System time 的偏差
# 或
timedatectl status
```

**没有 PTP 级别的时钟同步，就不要试图算单向延迟**，只算 RTT（同一台机器上的两个时间戳相减，不受时钟偏差影响）。

抓包本身的几个实用技巧：

```bash
# 1 只抓包头，省磁盘也省 CPU（默认会抓整包）
tcpdump -ni eth0 -s 128 -w out.pcap

# 2 环形文件，长时间抓不撑爆磁盘
tcpdump -ni eth0 -C 100 -W 10 -w out.pcap      # 10 个 100 MB 文件轮转

# 3 复杂过滤尽量写在 BPF 里，别抓下来再过滤
tcpdump -ni eth0 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'
```

**第三条在高流量机器上是必须的。** BPF 过滤在内核里做，不匹配的包根本不会拷到用户态；抓下来再用 Wireshark 过滤，等于让机器多承担几个 Gbps 的拷贝——**而这本身就可能让你要查的那个性能问题变得更严重**。
''')
)

print('security + perf done')
