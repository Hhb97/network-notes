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
 example=('查看 NAT 映射', '''```bash
conntrack -L -n | grep 192.168.1.23
# tcp 6 431999 ESTABLISHED src=192.168.1.23 dst=8.8.8.8 sport=51234 dport=443 \
# src=8.8.8.8 dst=203.0.113.5 dport=51234 sport=443

cat /proc/sys/net/netfilter/nf_conntrack_count
cat /proc/sys/net/netfilter/nf_conntrack_max
```'''),
 advanced=('NAT 对应用协议的影响', '''有些协议在载荷里携带 IP 与端口（如 FTP、SIP），普通 NAT 改了首部却没改载荷，导致连接失败。

需要应用层网关（ALG）帮忙改写，但 ALG 常引入安全问题。现代协议更倾向：

- 用 STUN/TURN/ICE 明确处理 NAT 穿透；
- 用 TLS 加密后由代理统一处理；
- 避免把地址信息写进载荷。''')
)

write(
 'security/attacks','进阶',['网络攻击','DDoS','ARP欺骗','SYN洪泛','DNS劫持'],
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
 example=('观察 SYN 洪泛', '''```bash
ss -tan state syn-recv | wc -l
netstat -s | grep -i "SYNs to LISTEN"
dmesg | grep -i "possible SYN flooding"
```

若 SYN_RECV 快速上升且来源分散，先开启 SYN Cookie 并联系上游清洗。'''),
 advanced=('零信任与网络边界的消解', '''传统安全模型信任「内网」；现代环境中分支、云与远程办公让边界模糊。

零信任的原则：

- 默认不信任任何网络位置；
- 每次访问都验证身份、设备与上下文；
- 最小权限与持续评估。

网络层仍重要（微分段、加密），但身份与策略成为新的边界。''')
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
 example=('检测 MTU 问题', '''```bash
ip link show wg0 | grep mtu
ping -M do -s 1372 10.0.0.1     # 逐步试探
sudo tcpdump -i wg0 icmp        # 看是否有 fragment needed
```

隧道接口 MTU 设为 1420 并启用 MSS Clamping 常能解决 TLS 握手卡住。'''),
 advanced=('密钥轮换与前向保密', '''前向保密（PFS）保证长期密钥泄露后，过去的会话仍不可解密。WireGuard 与 TLS 1.3 都提供 PFS。

轮换要点：

- 预共享密钥要有明确有效期；
- 轮换期间新旧密钥并存一小段时间；
- 配置变更要可审计，避免"谁改了对端公钥"无从追溯。''')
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
 example=('一次综合测量', '''```bash
# 1. 路径吞吐
iperf3 -c 10.0.0.5 -t 10 -P 4

# 2. 延迟分布（看 min/avg/max/mdev）
ping -c 100 10.0.0.5

# 3. 应用耗时分解
curl -w 'dns=%{time_namelookup} connect=%{time_connect} ttfb=%{time_starttransfer} total=%{time_total}\\n' \\
     -o /dev/null -s https://example.com
```'''),
 advanced=('主动测量与被动观测', '''iperf3/ping 是主动测量，会往网络注入流量；被动观测（抓包、连接跟踪、应用日志）不打扰系统但覆盖面有限。

成熟方案是两者结合：

- 被动指标发现异常；
- 主动测量复现和定位；
- 合成监控（synthetic monitoring）从用户视角定期探测关键链路。''')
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
 example=('验证 bufferbloat', '''```bash
# 终端 1：打满上行/下行
iperf3 -c server -t 30

# 终端 2：同时看延迟
ping -c 30 8.8.8.8
```

若空闲 RTT 20 ms，负载期间升到 300 ms 以上，说明队列管理需要优化。'''),
 advanced=('队列管理与公平性', '''单一 FIFO 队列会让大流挤占小流。fq_codel 等方案先按流分类，再对每流用 CoDel 控制延迟：

- 短流（DNS、ACK）不会被长流拖住；
- 延迟超阈值时主动丢包，促使发送方降速；
- 对交互式业务体验提升明显。

这也是现代路由器默认启用 SQM/fq_codel 的原因。''')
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
 example=('判断连接为何失败', '''```text
1. 客户端发 SYN → 是否有 SYN-ACK？
   没有：防火墙/路由/主机问题
2. 有 SYN-ACK → 客户端是否回 ACK？
   没有：客户端应用或内核问题
3. 服务端是否回 RST？
   是：端口未监听或应用拒绝
4. TLS 阶段是否完成 ClientHello/ServerHello？
   否：证书、SNI、协议版本问题
```'''),
 advanced=('旁路抓包与时间戳', '''在高速链路直连抓包会丢包，影响判断。可以用交换机端口镜像（SPAN）或网络分路器（TAP）旁路抓包。

另外，确保抓包主机时间同步（NTP/PTP），否则跨设备关联日志会出现时间错位。分析双向流时，以包内序号和 ACK 为主，不要只依赖时间戳。''')
)

print('security + perf done')
