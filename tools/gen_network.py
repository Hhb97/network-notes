#!/usr/bin/env python3
"""生成「网络层」4 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_SUBNET = '''<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：把 /24 切成四个 /26，前两位变成网络位">
<text class="th" x="380" y="34" text-anchor="middle">192.168.10.0/24 切成 4 个 /26</text>
<text class="ta" x="250" y="74" text-anchor="middle">新增网络位</text>
<text class="ts" x="345" y="74" text-anchor="middle">主机位</text>
<rect class="b3" x="220" y="84" width="60" height="28" rx="7"/>
<text class="tm" x="250" y="98" text-anchor="middle" dominant-baseline="middle">00</text>
<rect class="b1" x="285" y="84" width="120" height="28" rx="7"/>
<text class="tm" x="345" y="98" text-anchor="middle" dominant-baseline="middle">000000</text>
<text class="ts" x="210" y="98" text-anchor="end" dominant-baseline="middle">子网 1</text>
<text class="ts" x="420" y="98" dominant-baseline="middle">192.168.10.0/26 → .1 ~ .62</text>
<rect class="b3" x="220" y="118" width="60" height="28" rx="7"/>
<text class="tm" x="250" y="132" text-anchor="middle" dominant-baseline="middle">01</text>
<rect class="b1" x="285" y="118" width="120" height="28" rx="7"/>
<text class="tm" x="345" y="132" text-anchor="middle" dominant-baseline="middle">000000</text>
<text class="ts" x="210" y="132" text-anchor="end" dominant-baseline="middle">子网 2</text>
<text class="ts" x="420" y="132" dominant-baseline="middle">192.168.10.64/26 → .65 ~ .126</text>
<rect class="b3" x="220" y="152" width="60" height="28" rx="7"/>
<text class="tm" x="250" y="166" text-anchor="middle" dominant-baseline="middle">10</text>
<rect class="b1" x="285" y="152" width="120" height="28" rx="7"/>
<text class="tm" x="345" y="166" text-anchor="middle" dominant-baseline="middle">000000</text>
<text class="ts" x="210" y="166" text-anchor="end" dominant-baseline="middle">子网 3</text>
<text class="ts" x="420" y="166" dominant-baseline="middle">192.168.10.128/26 → .129 ~ .190</text>
<rect class="b3" x="220" y="186" width="60" height="28" rx="7"/>
<text class="tm" x="250" y="200" text-anchor="middle" dominant-baseline="middle">11</text>
<rect class="b1" x="285" y="186" width="120" height="28" rx="7"/>
<text class="tm" x="345" y="200" text-anchor="middle" dominant-baseline="middle">000000</text>
<text class="ts" x="210" y="200" text-anchor="end" dominant-baseline="middle">子网 4</text>
<text class="ts" x="420" y="200" dominant-baseline="middle">192.168.10.192/26 → .193 ~ .254</text>
<rect class="bg" x="40" y="216" width="680" height="28" rx="9"/>
<text class="ts" x="380" y="230" text-anchor="middle" dominant-baseline="middle">借 2 位做网络位，剩 6 位做主机位：2^6 - 2 = 62 个可用地址</text>
</svg>
<figcaption>图 2：子网划分就是从主机位里借几位当网络位</figcaption>
</figure>'''

FIG_LPM = '''<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：三条路由都匹配目的地址，最长前缀的那条胜出">
<text class="th" x="380" y="34" text-anchor="middle">目的地址 10.1.2.3 命中哪一条？</text>
<rect class="b" x="60" y="60" width="300" height="34" rx="8"/>
<text class="tm" x="210" y="77" text-anchor="middle" dominant-baseline="middle">0.0.0.0/0 → 网关 A</text>
<text class="ts" x="380" y="77" dominant-baseline="middle">匹配，但前缀最短</text>
<rect class="b" x="60" y="102" width="300" height="34" rx="8"/>
<text class="tm" x="210" y="119" text-anchor="middle" dominant-baseline="middle">10.0.0.0/8 → 网关 B</text>
<text class="ts" x="380" y="119" dominant-baseline="middle">匹配，前缀 8</text>
<rect class="b2" x="60" y="144" width="300" height="34" rx="8"/>
<text class="tm" x="210" y="161" text-anchor="middle" dominant-baseline="middle">10.1.0.0/16 → 网关 C</text>
<text class="ta" x="380" y="161" dominant-baseline="middle">匹配，前缀 16 ← 选它</text>
<rect class="bg" x="40" y="188" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">三条都匹配，但路由表永远选前缀最长的那条</text>
<text class="ts" x="380" y="226" text-anchor="middle" dominant-baseline="middle">所以加一条更具体的路由，就能覆盖默认路由</text>
</svg>
<figcaption>图 2：最长前缀匹配——"更具体"永远赢过"更通用"</figcaption>
</figure>'''

FIG_TRACEROUTE = '''<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 2：traceroute 递增 TTL，让每一跳分别回 Time Exceeded">
<text class="th" x="380" y="34" text-anchor="middle">traceroute：靠 TTL 归零换取每跳身份</text>
<rect class="b1" x="30" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="85" y="90" text-anchor="middle" dominant-baseline="middle">本机</text>
<line class="l" x1="140" y1="90" x2="180" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="180" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="235" y="90" text-anchor="middle" dominant-baseline="middle">R1</text>
<line class="l" x1="290" y1="90" x2="330" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="330" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="385" y="90" text-anchor="middle" dominant-baseline="middle">R2</text>
<line class="l" x1="440" y1="90" x2="480" y2="90" marker-end="url(#arr)"/>
<rect class="b2" x="480" y="70" width="110" height="40" rx="9"/>
<text class="ts" x="535" y="90" text-anchor="middle" dominant-baseline="middle">R3</text>
<line class="l" x1="590" y1="90" x2="630" y2="90" marker-end="url(#arr)"/>
<rect class="b3" x="630" y="70" width="105" height="40" rx="9"/>
<text class="ts" x="682" y="90" text-anchor="middle" dominant-baseline="middle">目标</text>
<text class="tm" x="40" y="146" dominant-baseline="middle">TTL=1</text>
<line class="la" x1="95" y1="146" x2="235" y2="146" marker-end="url(#arr-a)"/>
<text class="ts" x="245" y="146" dominant-baseline="middle">R1 回 Time Exceeded</text>
<text class="tm" x="40" y="176" dominant-baseline="middle">TTL=2</text>
<line class="la" x1="95" y1="176" x2="385" y2="176" marker-end="url(#arr-a)"/>
<text class="ts" x="395" y="176" dominant-baseline="middle">R2 回 Time Exceeded</text>
<text class="tm" x="40" y="206" dominant-baseline="middle">TTL=3</text>
<line class="la" x1="95" y1="206" x2="535" y2="206" marker-end="url(#arr-a)"/>
<text class="ts" x="545" y="206" dominant-baseline="middle">R3 回 Time Exceeded</text>
<rect class="bg" x="30" y="222" width="705" height="30" rx="9"/>
<text class="ts" x="380" y="237" text-anchor="middle" dominant-baseline="middle">中间设备不回 ICMP 或被限速，就显示 * —— 不代表链路故障</text>
</svg>
<figcaption>图 2：每一跳的身份，是用一个"注定失败"的包换来的</figcaption>
</figure>'''

FIG_IPV6_ADDR = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：IPv6 地址的两步压缩，去前导零与合并连续全零段">
<text class="th" x="380" y="34" text-anchor="middle">IPv6 地址压缩：:: 只能用一次</text>
<text class="ts" x="40" y="70" dominant-baseline="middle">完整</text>
<text class="tm" x="130" y="70" dominant-baseline="middle">2001:0db8:85a3:0000:0000:8a2e:0370:7334</text>
<text class="ts" x="40" y="104" dominant-baseline="middle">去前导 0</text>
<text class="tm" x="130" y="104" dominant-baseline="middle">2001:db8:85a3:0:0:8a2e:370:7334</text>
<text class="ts" x="40" y="138" dominant-baseline="middle">压缩连续 0</text>
<text class="ta" x="130" y="138" dominant-baseline="middle">2001:db8:85a3::8a2e:370:7334</text>
<rect class="bg" x="40" y="156" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="176" text-anchor="middle" dominant-baseline="middle">每段前导 0 可省；一段或多段连续的全 0 可用 :: 代替一次</text>
<text class="ts" x="380" y="198" text-anchor="middle" dominant-baseline="middle">用两次 :: 会让地址有歧义，解析器无法确定每个 :: 代表几段</text>
</svg>
<figcaption>图 2：两步压缩，但 :: 全地址只能出现一次</figcaption>
</figure>'''

write(
 'network/ip-subnet','基础',['IP','子网划分','CIDR','掩码','VLSM'],
 'IP 地址、CIDR 与子网划分：从掩码算网络号、广播地址和可用主机数，理解为什么地址规划影响路由表规模。',
 'IP 协议与子网划分',
 ['IPv4 地址 32 位，CIDR 用「前缀长度」表示网络位；掩码只是前缀长度的另一种写法。',
  '网络号 = IP & 掩码；广播地址 = 网络号 | ~掩码；可用主机数 = 2^(32-前缀) - 2。',
  '子网划分的核心是在「地址数量」与「路由条目数」之间取平衡。'],
 [
  ('## 一、IP 首部关键字段',
   '```text\n版本(4) | IHL(4) | DSCP/ECN | 总长度 | ID | 标志 | 片偏移 | TTL | 协议 | 校验和 | 源IP | 目的IP\n```\n\n'
   '- **TTL**：每过一跳减 1，为 0 时丢弃并回 ICMP Time Exceeded；\n'
   '- **协议号**：6=TCP，17=UDP，1=ICMP；\n'
   '- **DF 位**：禁止分片，配合 PMTUD 使用。'),
  ('## 二、CIDR 与掩码',
   '| 前缀 | 掩码 | 每个子网主机数 |\n| --- | --- | --- |\n'
   '| /24 | 255.255.255.0 | 254 |\n'
   '| /25 | 255.255.255.128 | 126 |\n'
   '| /26 | 255.255.255.192 | 62 |\n'
   '| /30 | 255.255.255.252 | 2（常用于点对点） |\n\n'
   '`/31` 有时用于点对点链路（RFC 3021），不再保留网络号与广播号。'),
  ('## 三、子网划分例子',
   '把 `192.168.10.0/24` 分成 4 个 /26：\n\n'
   '```text\n192.168.10.0/26   范围 .1 - .62    广播 .63\n192.168.10.64/26  范围 .65 - .126  广播 .127\n192.168.10.128/26 范围 .129 - .190 广播 .191\n192.168.10.192/26 范围 .193 - .254 广播 .255\n```\n\n'
   + FIG_SUBNET + '\n\n'
   '看二进制就很清楚：`/24` 的最后一段原本 8 位全是主机位，切成 `/26` 相当于**从主机位里借 2 位当网络位**，'
   '2 位能表示 4 个子网，剩下 6 位做主机位，每个子网 `2^6 - 2 = 62` 个可用地址。\n\n'
   '> [!TIP] 别把网络号或广播地址配给主机\n> 这是最常被忽略的低级错误，会导致部分设备无法通信。'),
  ('## 四、私有地址与 NAT',
   'RFC 1918 私有段：`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`。\n\n'
   '私有地址在公网不可路由，出网要经过 NAT。地址规划时给每段留出余量，避免后期重新编号。'),
 ],
 fig([(25,68,135,46,'IP 地址','32 bit','b1'),(185,68,135,46,'& 掩码','提取网络位','b2'),
      (345,68,135,46,'网络号','标识网段','b3'),(505,68,100,46,'主机位','标识主机','b5'),
      (630,68,105,46,'广播地址','主机位全 1','b1')],
     [(160,91,185,91,'l'),(320,91,345,91,'l'),(480,91,505,91,'l'),(605,91,630,91,'l')],
     '图 1：掩码把地址切成网络位与主机位',
     head='CIDR 的前缀长度就是网络位个数',foot='网络号 = IP & 掩码 · 广播 = 网络号 | 反掩码'),
 ('VLSM 的价值',
  ['不同部门主机数不同，用不同长度的网段能减少地址浪费。',
   '规划时先分大块再分小块，避免地址重叠与路由无法聚合。',
   '地址连续才能做路由聚合，减少核心路由表条目。'],
 ('地址规划是长期资产', '网段一旦分配，改起来牵动 DHCP、防火墙、监控和文档；宁可先留余量。')),
 ['把网络号当主机地址', '掩码写反导致跨网段误判', '私有地址直接出现在公网路由',
  '地址不连续导致无法聚合', '忽略 IPv4 地址耗尽问题'],
 [('CIDR 中 /26 的掩码和可用主机数是多少？',
   '掩码 255.255.255.192，可用主机 62 个（2^6 - 2）。'),
  ('网络号与广播地址怎么算？',
   '网络号 = IP & 掩码；广播地址 = 网络号 | (~掩码)。'),
  ('TTL 字段的作用是什么？',
   '每经过一跳减一，到 0 时丢弃并回 ICMP 超时，防止路由环路中的包无限转发。'),
  ('RFC 1918 私有地址段有哪些？',
   '10.0.0.0/8、172.16.0.0/12、192.168.0.0/16；公网不可路由，需 NAT。')],
 example=('快速手算', '''```text
IP: 192.168.10.130/26

/26 → 掩码最后一段 192 = 11000000
130 = 10000010
网络号 = 130 & 192 = 10000000 = 128 → 192.168.10.128/26
广播   = 128 | 63  = 191
可用主机范围 = .129 ~ .190（共 62 个）
```'''),
 advanced=('路由聚合的条件', '''只有当多个网段**连续**且对齐到边界时，才能聚合成一条路由。

例如 `192.168.0.0/24` 到 `192.168.3.0/24` 连续且对齐，可聚合为 `192.168.0.0/22`；若中间夹了别的网段，聚合就会把不属于自己的流量也吸过来。

地址规划阶段就该考虑聚合边界，否则后期路由表膨胀很难修复。''')
)

write(
 'network/routing','进阶',['路由','转发','路由表','下一跳','最长前缀匹配'],
 '路由与转发：路由表项的来源、最长前缀匹配、默认路由与策略路由，以及为什么「有路由」不等于「回得来」。',
 '路由与转发：从路由表到下一跳',
 ['转发查的是路由表：目的 IP 与掩码匹配后，选**最长前缀**的条目。',
  '路由来源包括直连、静态与动态协议；管理距离决定谁优先进入路由表。',
  '双向通信要有回程路由；只配单向路由是常见故障。'],
 [
  ('## 一、查路由表',
   '```bash\nip route show\n# 默认路由\ndefault via 192.168.1.1 dev eth0\n# 直连路由\n192.168.1.0/24 dev eth0 proto kernel scope link\n```\n\n'
   '查找顺序：先最长前缀匹配；相同前缀再比较管理距离与度量值。\n\n'
   + FIG_LPM + '\n\n'
   '**最长前缀匹配**意味着路由表里的条目不是互斥的——一个目的地址通常会同时匹配好几条，谁更具体谁赢。'
   '这条规则有个很实用的推论：想让某个网段走特殊路径，不必去动默认路由，'
   '加一条更长前缀的条目就能覆盖它。'),
  ('## 二、路由从哪里来',
   '| 来源 | 特点 |\n| --- | --- |\n'
   '| 直连 | 接口 up 自动生成 |\n'
   '| 静态 | 人工配置，可控但不会自动收敛 |\n'
   '| 动态（OSPF/BGP） | 自动发现与收敛，配置复杂 |\n\n'
   '> [!NOTE] 管理距离不是度量值\n> 管理距离用于比较不同来源的可信度；度量值用于同一协议内选路。'),
  ('## 三、转发过程',
   '主机 A 发包给远端 B：\n\n'
   '1. 查路由，确定出接口与下一跳；\n'
   '2. 用 ARP 解析下一跳的 MAC；\n'
   '3. 封装以太网帧发出；\n'
   '4. 每跳重复，TTL 递减。\n\n'
   '注意：MAC 地址每跳都会变，IP 源/目的地址默认不变。'),
  ('## 四、回程路由与非对称路径',
   '**"有路由"只保证包能过去，不保证能回来。** TCP 三次握手需要双向可达，所以单向路由的典型现象是：'
   '`ping` 通（ICMP 可能走了另一条路）、但 `telnet`/`curl` 卡住直到超时。\n\n'
   '更隐蔽的是**非对称路由**——去程和回程走不同路径，本身在纯路由环境下是合法的，'
   '但只要路径上有**状态防火墙**或 NAT 就会断：\n\n'
   '```text\n'
   '客户端 → 路径 A → 防火墙 A（记录了连接状态）→ 服务端\n'
   '服务端 → 路径 B → 防火墙 B（没见过这条连接）→ 直接丢弃\n'
   '```\n\n'
   '防火墙 B 看到一个"凭空出现的 SYN-ACK"，按状态表判定非法而丢弃。现象是连接建不起来，'
   '两端的路由表却都挑不出毛病。\n\n'
   '> [!TIP] 怀疑非对称路由时怎么确认\n'
   '> 在两端同时抓包：如果客户端发出了 SYN、服务端也收到了并回了 SYN-ACK，'
   '但客户端始终收不到，基本就是回程被丢了。再用 `ip route get <客户端IP>` 在服务端看回程选的哪条路。'),
 ],
 fig([(25,68,135,46,'目的 IP','查路由表','b1'),(185,68,135,46,'最长前缀','选条目','b2'),
      (345,68,135,46,'下一跳','解析 ARP','b3'),(505,68,100,46,'封装帧','改 MAC','b5'),
      (630,68,105,46,'下一跳','TTL-1','b1')],
     [(160,91,185,91,'l'),(320,91,345,91,'l'),(485,91,505,91,'l'),(605,91,630,91,'l')],
     '图 1：转发决策链路，IP 不变而 MAC 每跳更新',
     head='有去路还要有回路',foot='最长前缀匹配 · 直连/静态/动态 · 非对称路由'),
 ('默认路由很方便也很危险',
  ['默认路由兜底，但会掩盖「没有明确路由」的错误。',
   '多出口环境要靠策略路由或源地址路由避免流量走错。',
   '排查时用 `ip route get <目的IP>` 看实际选路结果。'],
 ('别把路由与交换混为一谈', '路由基于 IP 且跨广播域；交换基于 MAC 且在同一广播域内。')),
 ['只配单向路由', '路由表前缀重叠却不理解最长匹配', '把管理距离当度量值调',
  '防火墙不识别非对称路径', '默认路由指向不存在的下一跳'],
 [('路由表查找遵循什么原则？',
   '最长前缀匹配；相同前缀再按管理距离和度量值决定。'),
  ('转发过程中 MAC 地址如何变化？',
   '每跳重新封装，源/目的 MAC 变为本跳与下一跳；IP 源/目的默认不变。'),
  ('为什么 ping 通但 TCP 连接建不起来？',
   '可能是回程路由或防火墙问题；TCP 需要双向可达，非对称路由常被拦截。'),
  ('管理距离与度量值的区别是什么？',
   '管理距离比较不同路由来源的可信度；度量值用于同一路由协议内选择更优路径。')],
 example=('查看实际选路', '''```bash
ip route get 8.8.8.8
# 8.8.8.8 via 192.168.1.1 dev eth0 src 192.168.1.23 uid 1000

ip route get 10.0.0.5
# 10.0.0.5 dev tun0 src 10.8.0.2
```

第一条走默认网关，第二条走 VPN 接口。出现「访问某服务时快时慢」，先看两端选路是否一致。'''),
 advanced=('策略路由与多出口', '''传统路由只按目的地址选路；多出口环境常需要按源地址、协议或端口选路，这就是策略路由（policy routing）。

Linux 通过多个路由表加 `ip rule` 实现：

```bash
ip rule add from 10.0.0.0/8 table 100
ip route add default via 203.0.113.1 table 100
```

注意连接跟踪与 NAT 状态：同一条 TCP 连接的往返必须走同一出口，否则状态防火墙会丢包。''')
)

write(
 'network/diagnostics','基础',['ICMP','ARP','ping','traceroute','网络诊断'],
 'ICMP 与 ARP 的工作方式，以及用 ping、traceroute、arp -a 定位连通性问题的标准流程。',
 'ICMP、ARP 与网络诊断',
 ['ARP 把下一跳 IP 解析成 MAC，只在本地链路有效。',
  'ICMP 用于差错报告与诊断：ping 用 Echo，traceroute 用 TTL 超时。',
  '诊断要分层：先看链路与 ARP，再看 IP 路由，最后看端口与应用。'],
 [
  ('## 一、ARP',
   '主机广播「谁的 IP 是 192.168.1.1？请告诉我 MAC」，对应主机单播回应。结果缓存一段时间。\n\n'
   '```bash\narp -a\nip neigh show\n```\n\n'
   '> [!WARNING] ARP 没有认证\n> 同一广播域内任何主机都可以声称自己拥有某个 IP，这是 ARP 欺骗的基础。'),
  ('## 二、ICMP',
   '| 类型 | 用途 |\n| --- | --- |\n'
   '| Echo Request / Reply | ping |\n'
   '| Time Exceeded | TTL 归零，traceroute |\n'
   '| Destination Unreachable | 不可达、需分片等 |\n'
   '| Redirect | 有更优下一跳 |\n\n'
   '很多防火墙会限速或丢弃 ICMP，因此「ping 不通」不一定代表服务不可达。'),
  ('## 三、标准排查流程',
   '1. `ip addr`：本机地址与掩码是否正确；\n'
   '2. `ip route`：有无到目标的路由；\n'
   '3. `arp -a`：网关 MAC 是否解析到；\n'
   '4. `ping 网关`：链路是否通；\n'
   '5. `ping 目标`：网络层是否通；\n'
   '6. `nc -vz host port`：传输层是否通；\n'
   '7. `curl -v`：应用协议是否正常。'),
  ('## 四、traceroute 的局限',
   'traceroute 通过递增 TTL 让每跳回 ICMP Time Exceeded——**每个探测包都是故意让它死在路上的**，'
   '死亡地点就是那一跳的身份。\n\n'
   + FIG_TRACEROUTE + '\n\n'
   '两个必须知道的局限：\n\n'
   '- **出现 `*` 不代表故障**。中间设备可能配置为不回 ICMP，或对 ICMP 限速。只要最终跳可达，中间丢星通常无害；\n'
   '- **延迟值只能参考**。回包路径可能与去程不同，而且路由器处理 ICMP 的优先级低于正常转发，'
   '某一跳延迟高不代表它真的慢——要看的是**从这一跳起，后面所有跳是不是都变高了**。'),
 ],
 fig([(25,66,125,44,'ARP','IP→MAC','b1'),(175,66,125,44,'ping','ICMP Echo','b2'),
      (325,66,125,44,'路由','ip route','b3'),(475,66,125,44,'端口','nc -vz','b5'),
      (625,66,110,44,'应用','curl -v','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：从链路到应用的排查顺序，逐层缩小范围',
     head='ping 不通只是现象，不是结论',foot='ARP → 路由 → ICMP → 端口 → 应用'),
 ('ICMP 被限速很常见',
  ['运营商与云厂商常对 ICMP 限速，traceroute 丢星不代表链路故障。',
   '安全检查不要只依赖 ping；用真实业务端口验证。',
   'PMTUD 依赖 ICMP Too Big，拦截它会造成大包不通。'],
 ('ARP 表也会过期', '长期不通信的邻居条目会被清除；重新解析造成的短暂丢包是正常的。')),
 ['只 ping 不测端口就判断服务宕机', '忽略 ICMP 被限速', '把 traceroute 的星号当成故障',
  '不检查网关 ARP', '防火墙拦截所有 ICMP 却期待 PMTUD 正常'],
 [('ARP 的作用是什么？',
   '把本地链路上的下一跳 IP 解析为 MAC 地址；结果缓存在 ARP 表中。'),
  ('traceroute 的工作原理是什么？',
   '递增 IP 包的 TTL，让沿途路由器回 ICMP Time Exceeded，从而得到每跳地址与延迟。'),
  ('为什么 ping 不通不一定代表服务不可达？',
   '防火墙可能限速或丢弃 ICMP；真实服务还要看端口与应用层。'),
  ('标准网络排查顺序是什么？',
   '本机地址 → 路由 → ARP → ping 网关 → ping 目标 → 测端口 → 测应用协议。')],
 example=('一次排查记录', '''```bash
ip addr show eth0        # 192.168.1.23/24
ip route get 10.0.0.5    # via 192.168.1.1
arp -a | grep 192.168.1.1  # 有 MAC
ping -c 3 192.168.1.1    # 通
ping -c 3 10.0.0.5       # 不通
nc -vz 10.0.0.5 8080     # 超时
```

结论：链路与网关正常，问题在远端主机、路由或防火墙。'''),
 advanced=('ARP 欺骗与防护', '''ARP 协议无认证，攻击者可以发送伪造的 ARP Reply，让受害主机把流量发到攻击者机器（中间人）。

防护手段：

- 交换机开启 DHCP Snooping 与动态 ARP 检测（DAI）；
- 关键主机配置静态 ARP 条目；
- 使用 802.1X 或网络访问控制。

在云虚拟网络中，底层已替代了传统 ARP 广播，但同理的「邻居解析」机制仍存在。''')
)

write(
 'network/ipv6','进阶',['IPv6','地址类型','NDP','过渡技术','双栈'],
 'IPv6 地址结构、无状态自动配置、NDP 与常见过渡技术，理解为什么 IPv6 不只是「更长的地址」。',
 'IPv6 与过渡技术',
 ['IPv6 地址 128 位，写法可压缩连续的 0；链路本地地址以 `fe80::` 开头。',
  'NDP 取代 ARP，用 ICMPv6 完成邻居发现、地址解析与路由器通告。',
  '过渡技术主要有双栈、隧道（6in4、6to4）与 NAT64/DNS64。'],
 [
  ('## 一、地址类型',
   '| 类型 | 前缀 | 用途 |\n| --- | --- | --- |\n'
   '| 链路本地 | `fe80::/10` | 同一链路通信 |\n'
   '| 唯一本地 | `fc00::/7` | 类似私有地址 |\n'
   '| 全球单播 | `2000::/3` | 公网可路由 |\n'
   '| 组播 | `ff00::/8` | 一对多 |\n\n'
   'IPv6 没有广播地址，用组播替代。'),
  ('## 二、地址写法',
   FIG_IPV6_ADDR + '\n\n'
   '规则只有两条：每段的**前导 0 可省**；**一段或多段连续的全 0 可用 `::` 代替，但整个地址只能用一次**。\n\n'
   '为什么只能用一次：`::` 代表「若干段 0」，到底几段要靠「总共 8 段」倒推。'
   '出现两次就无法确定每个 `::` 各代表几段，地址有歧义。'),
  ('## 三、NDP 与自动配置',
   'NDP（Neighbor Discovery Protocol）用 ICMPv6 实现：\n\n'
   '- 路由器通告（RA）：下发前缀与默认网关；\n'
   '- 邻居请求/通告：解析链路层地址（替代 ARP）；\n'
   '- 重复地址检测（DAD）：确认地址未被占用。\n\n'
   'SLAAC 让主机根据 RA 下发的前缀自行拼出全球地址，无需 DHCP 服务器。\n\n'
   '**关键区别**：IPv4 里 ARP 是独立的二层协议，防火墙管不着；IPv6 把邻居发现建在 **ICMPv6** 上，'
   '于是它变成了**防火墙能过滤的东西**。一刀切禁掉 ICMPv6，后果不是"少了 ping"，'
   '而是**地址解析直接失效、整个网络不通**。\n\n'
   '```bash\n'
   '# 看邻居表（相当于 IPv4 的 arp -a）\n'
   'ip -6 neigh show\n'
   '# 看收到的路由器通告\n'
   'rdisc6 eth0\n'
   '```\n\n'
   '> [!CAUTION] ICMPv6 必须放行的几类\n'
   '> 邻居请求/通告（135/136）、路由器请求/通告（133/134）、Packet Too Big（2，PMTUD 依赖它）。'
   '把这几类当成"基础设施流量"，不能按 IPv4 的 ICMP 习惯处理。'),
  ('## 四、过渡技术',
   '- **双栈**：同时跑 IPv4 与 IPv6，最常见；\n'
   '- **隧道**：把 IPv6 包封装在 IPv4 中穿过旧网络；\n'
   '- **NAT64/DNS64**：让纯 IPv6 客户端访问 IPv4 服务。\n\n'
   '> [!NOTE] 不要在 IPv6 上照搬 IPv4 思维\n> IPv6 强调地址端到端可达，过度使用 NAT 会抵消其设计优势。'),
 ],
 fig([(25,66,135,46,'IPv6 地址','128 bit','b1'),(185,66,135,46,'NDP','邻居发现','b2'),
      (345,66,135,46,'SLAAC','自动生成地址','b3'),(505,66,100,46,'双栈','v4+v6','b5'),
      (630,66,105,46,'NAT64','协议转换','b1')],
     [(160,89,185,89,'l'),(320,89,345,89,'l'),(480,89,505,89,'l'),(605,89,630,89,'l')],
     '图 1：IPv6 的地址发现与过渡路径',
     head='IPv6 不只是地址变长，邻居发现机制也换了',
     foot='NDP 替 ARP · SLAAC 自动配置 · 双栈最稳妥'),
 ('防火墙策略要同步',
  ['IPv6 启用后，防火墙与 ACL 也要写 IPv6 规则，否则等于开了一个未管控通道。',
   'ICMPv6 是 NDP 的基础，不能像 ICMPv4 那样一刀切禁止。',
   '日志、监控与资产清单也要覆盖 IPv6 地址。'],
 ('过渡期以双栈为主', '隧道与 NAT64 复杂度高，适合特定场景而非通用方案。')),
 ['把 ICMPv6 全部禁掉导致 NDP 失效', '给 IPv6 配 IPv4 风格的 ACL 却漏掉新协议',
  '以为 IPv6 不需要安全策略', '混淆链路本地与全球单播地址',
  '压缩地址时用了两次 ::'],
 [('IPv6 地址长度与主要类型有哪些？',
   '128 位；常见类型有链路本地 fe80::/10、唯一本地 fc00::/7、全球单播 2000::/3 与组播 ff00::/8。'),
  ('NDP 取代了 IPv4 的什么协议？',
   '主要取代 ARP，同时承担路由器通告、地址配置与重复地址检测。'),
  ('SLAAC 是什么？',
   '无状态地址自动配置：主机根据路由器通告的前缀自行生成全球地址，无需 DHCP。'),
  ('常见 IPv6 过渡技术有哪些？',
   '双栈、隧道（如 6in4）与 NAT64/DNS64；双栈最常用。')],
 example=('常用命令', '''```bash
ip -6 addr show
ip -6 route show
ping6 2001:4860:4860::8888
dig AAAA example.com

# 链路本地地址必须指定接口
ping6 fe80::1%eth0
```'''),
 advanced=('IPv6 的安全模型变化', '''IPv6 地址空间巨大，端口扫描变得不现实，但这不等于更安全：

- 全球单播地址暴露在互联网上，需要主机防火墙；
- 扩展头可能被用于规避防火墙规则，需支持完整解析；
- RA 欺骗可让主机把流量发到伪造路由器，需 RA Guard 防护。

把 IPv6 当成「另一套需要同等防护的网络」，而不是天然安全的网络。''')
)

print('network done')
