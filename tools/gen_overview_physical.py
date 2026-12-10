#!/usr/bin/env python3
"""生成「从这里开始」2 篇 +「链路与物理层」2 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_TOOL_LAYERS = '''<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：常用排查工具按协议层次对应">
<text class="th" x="380" y="34" text-anchor="middle">工具按层次对号入座</text>
<rect class="b1" x="40" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="105" y="86" text-anchor="middle" dominant-baseline="middle">物理/链路</text>
<text class="ts" x="105" y="106" text-anchor="middle" dominant-baseline="middle">ip link, ethtool</text>
<rect class="b2" x="185" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="250" y="86" text-anchor="middle" dominant-baseline="middle">网络层</text>
<text class="ts" x="250" y="106" text-anchor="middle" dominant-baseline="middle">ping, traceroute</text>
<rect class="b3" x="330" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="395" y="86" text-anchor="middle" dominant-baseline="middle">传输层</text>
<text class="ts" x="395" y="106" text-anchor="middle" dominant-baseline="middle">ss, nc</text>
<rect class="b5" x="475" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="540" y="86" text-anchor="middle" dominant-baseline="middle">应用层</text>
<text class="ts" x="540" y="106" text-anchor="middle" dominant-baseline="middle">curl, dig</text>
<rect class="b4" x="620" y="70" width="110" height="46" rx="9"/>
<text class="tb" x="675" y="86" text-anchor="middle" dominant-baseline="middle">全栈</text>
<text class="ts" x="675" y="106" text-anchor="middle" dominant-baseline="middle">tcpdump</text>
<rect class="bg" x="40" y="140" width="680" height="66" rx="9"/>
<text class="ts" x="380" y="158" text-anchor="middle" dominant-baseline="middle">排查从下往上：先确认链路和路由，再看端口，最后看应用协议</text>
<text class="ts" x="380" y="180" text-anchor="middle" dominant-baseline="middle">跳着查最容易白费功夫——应用报错往往只是下层问题的表象</text>
<text class="ts" x="380" y="200" text-anchor="middle" dominant-baseline="middle">tcpdump 能看全栈，但它回答「发生了什么」，不回答「该从哪查」</text>
</svg>
<figcaption>图 2：先定位在哪一层，再选工具，比记一堆命令有用</figcaption>
</figure>'''

FIG_ENCAP = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：数据从应用层到链路层逐层加头的封装过程">
<text class="th" x="380" y="34" text-anchor="middle">封装：每下一层加一个头</text>
<text class="ts" x="40" y="77" dominant-baseline="middle">应用层</text>
<rect class="b2" x="160" y="60" width="180" height="34" rx="7"/>
<text class="ts" x="250" y="77" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="40" y="119" dominant-baseline="middle">传输层</text>
<rect class="b3" x="160" y="102" width="120" height="34" rx="7"/>
<text class="ts" x="220" y="119" text-anchor="middle" dominant-baseline="middle">TCP 头</text>
<rect class="b2" x="285" y="102" width="180" height="34" rx="7"/>
<text class="ts" x="375" y="119" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="40" y="161" dominant-baseline="middle">网络层</text>
<rect class="b1" x="160" y="144" width="100" height="34" rx="7"/>
<text class="ts" x="210" y="161" text-anchor="middle" dominant-baseline="middle">IP 头</text>
<rect class="b3" x="265" y="144" width="120" height="34" rx="7"/>
<text class="ts" x="325" y="161" text-anchor="middle" dominant-baseline="middle">TCP 头</text>
<rect class="b2" x="390" y="144" width="180" height="34" rx="7"/>
<text class="ts" x="480" y="161" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="40" y="203" dominant-baseline="middle">链路层</text>
<rect class="b5" x="160" y="186" width="110" height="34" rx="7"/>
<text class="ts" x="215" y="203" text-anchor="middle" dominant-baseline="middle">以太网头</text>
<rect class="b1" x="275" y="186" width="100" height="34" rx="7"/>
<text class="ts" x="325" y="203" text-anchor="middle" dominant-baseline="middle">IP 头</text>
<rect class="b3" x="380" y="186" width="120" height="34" rx="7"/>
<text class="ts" x="440" y="203" text-anchor="middle" dominant-baseline="middle">TCP 头</text>
<rect class="b2" x="505" y="186" width="180" height="34" rx="7"/>
<text class="ts" x="595" y="203" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="380" y="233" text-anchor="middle">解封装是反过来：每上一层剥一个头，按字段决定交给谁</text>
</svg>
<figcaption>图 2：每层只关心自己那个头，载荷对它是不透明的</figcaption>
</figure>'''

FIG_SHANNON = '''<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：奈奎斯特与香农两个容量极限公式的分工">
<text class="th" x="380" y="34" text-anchor="middle">两个极限：一个管码元，一个管信噪比</text>
<rect class="bg" x="40" y="56" width="330" height="100" rx="10"/>
<text class="th" x="205" y="76" text-anchor="middle">奈奎斯特</text>
<text class="tm" x="205" y="104" text-anchor="middle" dominant-baseline="middle">C = 2 × B × log2(V)</text>
<text class="ts" x="205" y="132" text-anchor="middle" dominant-baseline="middle">无噪声，受码元级数限制</text>
<rect class="bg" x="390" y="56" width="330" height="100" rx="10"/>
<text class="th" x="555" y="76" text-anchor="middle">香农</text>
<text class="tm" x="555" y="104" text-anchor="middle" dominant-baseline="middle">C = B × log2(1 + S/N)</text>
<text class="ts" x="555" y="132" text-anchor="middle" dominant-baseline="middle">有噪声，受信噪比限制</text>
<rect class="bg" x="40" y="168" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="184" text-anchor="middle" dominant-baseline="middle">提高码元级数能突破奈奎斯特，但噪声会让误码率上升</text>
<text class="ts" x="380" y="202" text-anchor="middle" dominant-baseline="middle">所以实际速率由两者中更小的那个决定</text>
</svg>
<figcaption>图 2：一个给出理想上限，一个给出现实上限</figcaption>
</figure>'''

FIG_MAC_LEARN = '''<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：交换机先泛洪再学习 MAC 地址，之后改为单播转发">
<text class="th" x="380" y="34" text-anchor="middle">交换机的 MAC 学习：先泛洪，后单播</text>
<rect class="b1" x="40" y="70" width="210" height="50" rx="9"/>
<text class="tb" x="145" y="86" text-anchor="middle" dominant-baseline="middle">① A 发给 B</text>
<text class="ts" x="145" y="106" text-anchor="middle" dominant-baseline="middle">表里没有 B</text>
<line class="l" x1="250" y1="95" x2="280" y2="95" marker-end="url(#arr)"/>
<rect class="b3" x="280" y="70" width="200" height="50" rx="9"/>
<text class="tb" x="380" y="86" text-anchor="middle" dominant-baseline="middle">泛洪到所有端口</text>
<text class="ts" x="380" y="106" text-anchor="middle" dominant-baseline="middle">同时学到 A 的位置</text>
<line class="la" x1="480" y1="95" x2="510" y2="95" marker-end="url(#arr-a)"/>
<rect class="b2" x="510" y="70" width="210" height="50" rx="9"/>
<text class="tb" x="615" y="86" text-anchor="middle" dominant-baseline="middle">③ B 回包</text>
<text class="ts" x="615" y="106" text-anchor="middle" dominant-baseline="middle">学到 B，之后单播</text>
<rect class="bg" x="40" y="140" width="680" height="66" rx="9"/>
<text class="ts" x="380" y="158" text-anchor="middle" dominant-baseline="middle">MAC 表是靠「收到的帧」学的，不是靠「发出的帧」</text>
<text class="ts" x="380" y="180" text-anchor="middle" dominant-baseline="middle">所以单向通信的设备可能一直学不到，表现为持续泛洪</text>
<text class="ts" x="380" y="200" text-anchor="middle" dominant-baseline="middle">表项有老化时间（常见 300 秒），长时间不通信会被清掉</text>
</svg>
<figcaption>图 2：泛洪不是故障，是还没学到——但持续泛洪就是了</figcaption>
</figure>'''

write(
 'overview/roadmap','基础',['学习路线','工具','ping','traceroute','Wireshark'],
 '计算机网络学习路线与工具箱：先建立分层模型，再用 ping、traceroute、ss、tcpdump 和 Wireshark 把协议变成可见现象。',
 '学习路线与工具准备',
 ['学网络最有效的方式是「先看现象，再读协议」：抓一个包，比背十遍首部字段有用。',
  '路线按分层走：链路 → 网络 → 传输 → 应用 → 安全与排障，每层都配一个可观察的实验。',
  '常用工具分为三类：连通性（ping/traceroute）、状态（ss/ip）、抓包（tcpdump/Wireshark）。'],
 [
  ('## 一、五个阶段',
   '| 阶段 | 主题 | 实验 |\n| --- | --- | --- |\n'
   '| ① 链路 | 以太网、MAC、交换 | `arp -a` 看邻居表 |\n'
   '| ② 网络 | IP、子网、路由 | `ip route` 看路由表 |\n'
   '| ③ 传输 | TCP/UDP、状态机 | `ss -tanp` 看连接状态 |\n'
   '| ④ 应用 | DNS、HTTP、TLS | `dig` + `curl -v` |\n'
   '| ⑤ 工程 | 抓包、性能、安全 | `tcpdump` + Wireshark |'),
  ('## 二、工具箱',
   '- **连通性**：`ping`（ICMP）、`traceroute`（TTL 递增）；\n'
   '- **地址与路由**：`ip addr`、`ip route`、`arp -a`；\n'
   '- **连接状态**：`ss -tanp`（比 netstat 快）；\n'
   '- **抓包**：`tcpdump -i any -nn` 或 Wireshark 图形界面。\n\n'
   + FIG_TOOL_LAYERS + '\n\n'
   '**工具不是越多越好，关键是知道每个工具看的是哪一层。** 排查顺序永远是从下往上：'
   '先确认链路和路由通，再看端口，最后才看应用协议。跳着查最容易白费功夫——'
   '应用报的错往往只是下层问题的表象。\n\n'
   '> [!TIP] 先学过滤器\n> `tcpdump host 1.1.1.1 and port 53` 比在全量包里翻找高效得多。'),
  ('## 三、学习顺序建议',
   '不要从 OSI 七层的背诵开始。先回答三个实际问题：\n\n'
   '1. 数据怎么从一台机器到另一台（链路 + IP）；\n'
   '2. 两条连接怎么互不干扰（端口 + TCP）；\n'
   '3. 为什么有时慢、有时断（拥塞、超时、NAT）。\n\n'
   '带着问题回头看分层，模型自然就记住了。'),
 ],
 fig([(25,64,135,46,'① 链路','MAC / 交换','b1'),(185,64,135,46,'② 网络','IP / 路由','b2'),
      (345,64,135,46,'③ 传输','TCP / UDP','b3'),(505,64,110,46,'④ 应用','DNS / HTTP','b5'),
      (640,64,95,46,'⑤ 工程','抓包 / 安全','b1')],
     [(160,87,185,87,'l'),(320,87,345,87,'l'),(480,87,505,87,'l'),(615,87,640,87,'l')],
     '图 1：五个阶段，每阶段都配一个可观察实验',
     head='先观察现象，再解释协议',foot='连通性 · 状态 · 抓包，三类工具缺一不可'),
 ('把每条命令的输出存成笔记',
  ['把 `ip route`、`ss -tanp`、一次抓包结果贴进笔记，复习时比文字描述直观。',
   '抓包时先记时间点和过滤条件，否则事后无法复现。',
   '实验环境用容器或虚拟机，避免在自己主力机上乱改网络配置。'],
 ('工具不是目的', '能解释 `ping` 通但 HTTP 打不开的原因，才算真正理解分层。')),
 ['只会背 OSI 七层名', '在主力机上随意改路由表', '抓包不设过滤条件直接淹没',
  '不记录实验时间与环境', '只看教程不做实验'],
 [('学习计算机网络推荐的顺序是什么？',
   '链路 → 网络 → 传输 → 应用 → 安全与排障；每阶段配一个可观察实验。'),
  ('常用网络工具分哪三类？',
   '连通性（ping/traceroute）、状态（ip/ss/arp）、抓包（tcpdump/Wireshark）。'),
  ('为什么建议先抓包再读协议？',
   '真实包里的字段、顺序与时序比静态定义更容易理解，也更容易记住。'),
  ('做网络实验要注意什么？',
   '在隔离环境（容器/虚拟机）进行，记录时间点、过滤条件和环境，便于复现。')],
 example=('一次最小实验', r'''
三条命令，把四层全部看一遍：

```bash
# 1 应用层：看请求和响应的头
curl -v https://example.com/ 2>&1 | head -30

# 2 传输层：看连接状态与重传
ss -tin dst example.com

# 3 网络层与链路层：看真实的包
sudo tcpdump -ni any host example.com -c 20 -v
```

一次完整请求在 tcpdump 里大致是这样：

```text
IP A.51234 > B.443: Flags [S],  seq 100        三次握手
IP B.443 > A.51234: Flags [S.], seq 300, ack 101
IP A.51234 > B.443: Flags [.],  ack 301
IP A.51234 > B.443: Flags [P.], length 517     TLS ClientHello
IP B.443 > A.51234: Flags [P.], length 2831    证书链
...
IP A.51234 > B.443: Flags [P.], length 230     加密后的 HTTP 请求
IP B.443 > A.51234: Flags [P.], length 1448    响应，被分成多个段
IP A.51234 > B.443: Flags [F.]                 四次挥手
```

**三个一眼就能看出来的事实：**

- **HTTP 在抓包里是看不见的**，因为它在 TLS 里面。能看见的只有「有一个 230 字节的加密载荷」。
- **一次 HTTPS 请求在真正发数据之前，已经来回了四五趟**：三次握手一趟，TLS 握手两趟。RTT 100 ms 的链路上，这就是 400 ms 还没开始传数据。
- **响应被切成 1448 字节一段**，这个数是 MTU 1500 减去 IP 头 20 和 TCP 头 32（带选项）算出来的。

**这三件事后面每一章都会再碰到**，所以第一次就该亲手看一遍，而不是只看图。
'''),
 advanced=('分层模型的局限', r'''
七层模型是教学工具，真实协议栈对不上它：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：OSI 七层模型与真实协议栈的对应关系并不整齐">
<text class="th" x="380" y="28" text-anchor="middle">模型很整齐，真实协议并不</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">模型里</text>
<text class="ts" x="195" y="104" text-anchor="middle">每层只和相邻层说话</text>
<text class="ts" x="195" y="128" text-anchor="middle">每层职责互不重叠</text>
<text class="ts" x="195" y="152" text-anchor="middle">换一层不影响别层</text>
<text class="ta" x="195" y="180" text-anchor="middle">便于教学和讨论</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">现实中</text>
<text class="ts" x="565" y="104" text-anchor="middle">TLS 卡在四层和七层之间</text>
<text class="ts" x="565" y="128" text-anchor="middle">QUIC 把传输层搬进了用户态</text>
<text class="ts" x="565" y="152" text-anchor="middle">NAT 改四层端口，却在三层设备上</text>
<text class="ta" x="565" y="180" text-anchor="middle">跨层是常态，不是例外</text>
<text class="ta" x="380" y="226" text-anchor="middle">所以「这属于第几层」这个问题，常常没有标准答案</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">分层的真正价值是「排查时能分段」，不是给协议归类</text>
</svg>
<figcaption>图 3：模型用来切分问题，不是用来给协议发身份证</figcaption>
</figure>

**分层在排查时的价值是实打实的**，因为它提供了一套二分法：

```text
能 ping 通吗         → 三层通不通
能 telnet 到端口吗   → 四层通不通
curl 返回什么        → 七层通不通
```

三步定位到哪一段出问题，比从头猜快得多。这才是该记住分层的理由。

但**把分层当成教条就会出错**，几个常见的例子：

- **「TLS 是第几层」没有意义。** 它既做握手协商（像会话层）又做加密（像表示层），还直接坐在 TCP 上（像应用层）。实际讨论时说「在 TCP 之上、HTTP 之下」就足够清楚。
- **QUIC 更彻底。** 它把可靠传输、拥塞控制、加密全都放进了 UDP 载荷里，跑在用户态。按模型它是应用层，按职责它是传输层——**而这个分歧完全不影响任何工程决策**。
- **中间盒子天天跨层。** NAT 网关改 IP 也改端口，负载均衡器读 HTTP 头来决定往哪转发。它们的存在本身就说明「每层只和相邻层说话」在现实中不成立。
''')
)

write(
 'overview/layers','基础',['分层模型','OSI','TCP/IP','封装','解封装'],
 '用一次 HTTP 请求串起分层模型：数据怎样被逐层封装成帧，又怎样在接收端逐层解封装。',
 '计算机网络分层地图',
 ['分层的核心价值是**职责隔离**：每层只关心自己的任务，并通过明确接口与上下层交互。',
  '发送端逐层加头部（封装），接收端逐层去头部（解封装）。',
  'TCP/IP 四层是实用模型；OSI 七层用于教学与讨论术语。'],
 [
  ('## 一、两种模型对照',
   '| OSI | TCP/IP | 典型协议 |\n| --- | --- | --- |\n'
   '| 应用层 / 表示层 / 会话层 | 应用层 | HTTP、DNS、TLS |\n'
   '| 传输层 | 传输层 | TCP、UDP |\n'
   '| 网络层 | 网际层 | IP、ICMP、路由协议 |\n'
   '| 数据链路层 / 物理层 | 网络接口层 | 以太网、Wi-Fi |\n\n'
   '面试和文档里提到「L2 交换机」「L3 路由」时，用的是 OSI 术语。'),
  ('## 二、封装过程',
   '应用数据 → TCP 段（加端口）→ IP 包（加地址）→ 以太网帧（加 MAC）→ 比特流。\n\n'
   + FIG_ENCAP + '\n\n'
   '每一层都只读自己关心的头部，**载荷对它是不透明的**。这就是「分层」的工程价值：'
   '换一种应用协议不用动 TCP，换 IPv4 为 IPv6 不用动应用。\n\n'
   '这也解释了一个常见困惑——为什么 MTU 1500 能承载的应用数据不到 1500：'
   '以太网头 14、IP 头 20、TCP 头 20，加起来 54 字节的开销先被占掉，剩下约 1460 才是你的数据（即 MSS）。'),
  ('## 三、解封装与复用',
   '接收端根据以太网类型字段判断是 IPv4 还是 IPv6；根据 IP 协议号判断 TCP/UDP；根据端口号交给具体应用。\n\n'
   '> [!NOTE] 头部里的「下一层是谁」\n> 类型字段、协议号、端口号构成了逐层拆解的路标。'),
  ('## 四、用分层定位故障',
   '- 物理层：网线、链路灯、速率协商；\n'
   '- 链路层：MAC 地址、VLAN、ARP；\n'
   '- 网络层：IP、子网、路由；\n'
   '- 传输层：端口、状态、重传；\n'
   '- 应用层：DNS、证书、HTTP 状态码。\n\n'
   '排查时自下而上或自上而下，逐层缩小范围。'),
 ],
 fig([(25,64,130,46,'应用数据','HTTP 报文','b1'),(180,64,130,46,'TCP 段','源/目的端口','b2'),
      (335,64,130,46,'IP 包','源/目的 IP','b3'),(490,64,130,46,'以太网帧','源/目的 MAC','b5'),
      (645,64,90,46,'比特流','物理信号','b1')],
     [(155,87,180,87,'l'),(310,87,335,87,'l'),(465,87,490,87,'l'),(620,87,645,87,'l')],
     '图 1：发送端逐层封装，接收端按相反顺序解封装',
     head='每层加自己的头，也只拆自己的头',foot='类型字段 / 协议号 / 端口号，是逐层拆解的路标'),
 ('不要死记层数',
  ['理解「每层解决什么问题」比背七层名字重要。',
   '关注头部里的 demux 字段：以太网 Type、IP Protocol、TCP/UDP Port。',
   '抓包时看协议树，能直观看到分层结构。'],
 ('分层是排查地图', '故障定位时先确定是哪一层，再查该层的协议与配置。')),
 ['把 OSI 七层当物理事实', '忽略封装头部中的类型字段', '排障时不分层随机尝试',
  '认为 TLS 属于应用层就与 HTTP 无关', '混淆 MAC 地址与 IP 地址的作用范围'],
 [('TCP/IP 四层与 OSI 七层如何对应？',
   'OSI 的应用/表示/会话对应 TCP/IP 应用层，传输层对应传输层，网络层对应网际层，链路/物理对应网络接口层。'),
  ('封装与解封装分别是什么？',
   '发送端逐层添加头部；接收端按头部中的类型、协议号与端口号逐层拆解并交给上层。'),
  ('为什么需要分层？',
   '职责隔离、接口明确，每层独立演进；排查问题时也能逐层定位。'),
  ('如何用分层定位「能 ping 通但网页打不开」？',
   '网络层通，问题更可能在传输层端口、TLS 证书或应用层 HTTP/DNS，继续逐层查。')],
 example=('HTTP 请求的分层字段', r'''
一次 HTTP 请求在网线上的样子，从外到里剥开：

```text
以太网帧头      14 字节   目的 MAC、源 MAC、类型
IP 头           20 字节   源 IP、目的 IP、TTL、协议号
TCP 头          20 字节   源端口、目的端口、序号、确认号、窗口
                        （带时间戳等选项时是 32 字节）
HTTP 请求       约 400 字节  请求行 + 一堆头部
以太网帧尾       4 字节   FCS 校验
```

**算一下开销占比，结论很不一样：**

| 载荷大小 | 协议开销 | 开销占比 |
| --- | --- | --- |
| 一个 API 响应 100 字节 | 58 字节 | **37%** |
| 一个 HTTP 请求 400 字节 | 58 字节 | 13% |
| 一个满 MTU 的数据段 1460 字节 | 58 字节 | **4%** |

**小包是最亏的。** 加上以太网的前导码和帧间隙（20 字节），一个 100 字节载荷的包在线上要占 178 字节——**真正有用的只有 56%**。

这解释了几件常见的事：

- **为什么 API 要合并请求。** 十个 100 字节的请求是 1780 字节线上流量，合并成一个 1000 字节的批量请求只要 1078 字节，省了四成。
- **为什么高性能场景在意 PPS 而不只是带宽。** 一张万兆网卡跑满 1460 字节大包只要 81 万 PPS，跑满 64 字节小包要 1488 万 PPS——**后者是前者的 18 倍，而带宽是一样的**。CPU 是按包处理的，所以小包场景先撞到的是 PPS 上限。
- **为什么巨型帧（jumbo frame）在数据中心有用。** MTU 从 1500 提到 9000，同样的数据开销从 4% 降到 0.6%，而且包数降到六分之一。
'''),
 advanced=('跨层耦合的现实', r'''
「每层独立」这个假设，在性能问题上几乎总是不成立：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：协议开销占比随载荷大小急剧变化">
<text class="th" x="380" y="28" text-anchor="middle">同样 58 字节的头，占比差九倍</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">载荷 100 字节</text>
<rect class="b4" x="190" y="62" width="180" height="28" rx="5"/>
<rect class="b2" x="370" y="62" width="104" height="28" rx="5"/>
<text class="ts" x="490" y="76" dominant-baseline="middle">头部占 37%</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">载荷 400 字节</text>
<rect class="b4" x="190" y="98" width="60" height="28" rx="5"/>
<rect class="b2" x="250" y="98" width="413" height="28" rx="5"/>
<text class="ts" x="678" y="112" dominant-baseline="middle">13%</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">载荷 1460 字节</text>
<rect class="b4" x="190" y="134" width="19" height="28" rx="5"/>
<rect class="b2" x="209" y="134" width="470" height="28" rx="5"/>
<text class="ts" x="690" y="148" dominant-baseline="middle">4%</text>
<text class="ta" x="380" y="186" text-anchor="middle">红色是协议头，绿色是真正有用的数据</text>
<rect class="bg" x="40" y="200" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">万兆网卡跑满大包要 81 万 PPS，跑满 64 字节小包要 1488 万</text>
<text class="ts" x="380" y="240" text-anchor="middle" dominant-baseline="middle">带宽一样，但 CPU 是按包算的，小包先撞上处理能力的墙</text>
</svg>
<figcaption>图 3：带宽没打满但「已经跑不动了」，多半是撞上了 PPS</figcaption>
</figure>

跨层耦合的几个真实例子，每一个都让「换一层不影响别层」失效：

**一、MTU 变了，上层要跟着改。** 走 VPN 隧道时 MTU 从 1500 降到 1400 左右，如果应用层仍按 1460 发，包会被分片或被丢（DF 位置了的话）。表现是「小请求正常，大请求超时」——**这是跨层问题里最经典的一种**。

**二、TCP 的 Nagle 算法和应用的写模式打架。** 应用分两次写（先写头再写体），Nagle 会等第一个小包的 ACK 才发第二个，加上延迟确认就是 40 ms 的凭空延迟。解法要么开 `TCP_NODELAY`，要么应用层一次写完——**两层都能解决，但必须有一层动**。

**三、加密改变了可观测性。** 全站 HTTPS 之后，中间设备看不到 HTTP 头，基于 URL 的缓存、路由、限流全部失效。这不是性能问题，是能力问题——**上层的一个决定，让下层的一整类功能消失了**。

所以排查性能问题时，分层用来定位，但**不要假设问题只在一层**。「应用层慢」很可能是传输层窗口太小，而传输层窗口太小可能是因为链路层 MTU 不对。
''')
)

write(
 'physical/signal','基础',['物理层','编码','带宽','信道','奈奎斯特','香农'],
 '物理层 basics：数字信号如何变成线路上的电压或光信号，码元速率、比特率、带宽与奈奎斯特/香农极限。',
 '物理层：信号、编码与带宽',
 ['物理层关心的是「 bit 怎么在线路上传输」：电压、光强、调制与时钟。',
  '码元速率（Baud）与比特率（bps）不同：一个码元可以携带多个 bit。',
  '香农极限给出信道容量上界：`C = B log2(1+S/N)`。'],
 [
  ('## 一、数字信号与编码',
   '常见线路编码：\n\n'
   '- **NRZ**：高电平表示 1，低表示 0；简单但有直流分量与同步问题；\n'
   '- **曼彻斯特编码**：每位中间跳变，自带时钟，以太网常用；\n'
   '- **差分曼彻斯特**：以位开始处是否跳变表示 0/1，抗干扰更好。\n\n'
   '编码的目标是：可可靠识别、自带时钟、减少直流分量。'),
  ('## 二、比特率与码元速率',
   '```text\n比特率 R = 码元速率 B × 每个码元携带的 bit 数\n```\n\n'
   '若采用 4 电平调制（每个码元 2 bit），码元速率 1 Mbaud 对应 2 Mbps。\n\n'
   '> [!NOTE] 别把带宽单位搞混\n> 运营商说的 100 Mbps 是比特率；示波器上的 100 MHz 是模拟带宽，两者不是一回事。'),
  ('## 三、两个极限公式',
   '- **奈奎斯特**（无码间串扰）：`C = 2B log2(M)`，M 为码元种类数；\n'
   '- **香农**（有噪声）：`C = B log2(1 + S/N)`。\n\n'
   + FIG_SHANNON + '\n\n'
   '两个公式管的是不同的事：**奈奎斯特**假设没有噪声，上限只由带宽和码元级数决定——'
   '理论上把 M 提到足够大，速率可以无限高；**香农**把噪声算进来，给出了现实中无法突破的天花板。\n\n'
   '所以实际速率取两者中**更小**的那个。这也解释了为什么不能靠无限提高调制阶数来提速：'
   '码元级数越多，相邻电平越接近，一点噪声就会让接收端判错。\n\n'
   '香农给出的是理论上限，真实系统还要扣掉编码冗余与协议开销。'),
  ('## 四、误码从哪来',
   '- 衰减：距离越长信号越弱；\n'
   '- 串扰：相邻线缆互相干扰；\n'
   '- 噪声：电磁干扰改变电平；\n'
   '- 码间串扰：码元太窄，前后重叠。\n\n'
   '物理层用编码、屏蔽、均衡与纠错来对抗这些问题。'),
 ],
 fig([(25,70,150,46,'比特流','0/1 序列','b1'),(205,70,150,46,'线路编码','曼彻斯特/NRZ','b2'),
      (385,70,150,46,'调制','电平/光强','b3'),(565,70,170,46,'物理介质','双绞线/光纤','b5')],
     [(175,93,205,93,'l'),(355,93,385,93,'l'),(535,93,565,93,'l')],
     '图 1：从比特到物理信号的链路，编码决定同步与抗干扰能力',
     head='物理层不关心语义，只关心可靠传输 bit',
     foot='Baud ≠ bps · 香农给上限 · 衰减与噪声造成误码'),
 (' copper 与光纤的差异',
  ['双绞线便宜、易受电磁干扰，距离通常 100 米级；',
   '光纤带宽高、抗干扰、距离远，但施工与接口成本更高；',
   '介质选择往往由距离与环境决定，而不是理论带宽。'],
 ('理论带宽不是实测吞吐', '协议开销、半双工、冲突与上层拥塞都会让实际速率低于理论值。')),
 ['把 MHz 与 Mbps 混为一谈', '认为编码只影响速度不影响同步', '忽略线缆长度限制',
  '把香农极限当成可达速率', '在强干扰环境用非屏蔽线跑长距离'],
 [('码元速率与比特率的关系是什么？',
   '比特率 = 码元速率 × 每码元携带的 bit 数；4 电平调制时一个码元携带 2 bit。'),
  ('曼彻斯特编码为什么常用？',
   '每位中间有跳变，自带时钟信息，便于接收端同步。'),
  ('香农公式是什么？',
   'C = B log2(1 + S/N)，给出有噪声信道的容量上界。'),
  ('物理层误码主要来自哪里？',
   '衰减、串扰、噪声与码间串扰；通过编码、屏蔽、均衡和纠错来缓解。')],
 example=('算一个信道容量', r'''
香农公式给的是**理论上限**：

```text
C = B × log2(1 + SNR)
```

一条 20 MHz 带宽、信噪比 30 dB 的无线信道：

```text
30 dB → SNR = 10^(30/10) = 1000
C = 20e6 × log2(1001)
  = 20e6 × 9.97
  ≈ 199 Mbps
```

**信噪比每降 10 dB，容量掉多少？**

| 信噪比 | 线性值 | 容量 |
| --- | --- | --- |
| 30 dB | 1000 | 199 Mbps |
| 20 dB | 100 | 133 Mbps |
| 10 dB | 10 | 69 Mbps |
| 0 dB | 1 | 20 Mbps |

**不是线性的。** 从 30 掉到 20 只少三分之一，从 10 掉到 0 要少七成。这解释了无线网络的一个现象：**信号格数从满格掉到三格感觉不明显，从两格掉到一格就卡得厉害**。

另一条实际推论：**加带宽比加功率划算**。容量对带宽是线性的，对信噪比只是对数的——

```text
带宽翻倍（20 → 40 MHz）      ：199 → 399 Mbps，翻倍
发射功率翻倍（SNR +3 dB）     ：199 → 219 Mbps，只涨 10%
```

这就是 WiFi 每一代都在加信道带宽（20 → 40 → 80 → 160 MHz）而不是拼命加功率的原因——**后者受法规限制，而且收益是对数的**。
'''),
 advanced=('信道容量与编码增益', r'''
实际速率永远达不到香农极限，差距在哪：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：香农极限与实际可达速率之间的差距">
<text class="th" x="380" y="28" text-anchor="middle">理论上限与实际速率之间，差着三块</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">香农极限</text>
<rect class="b2" x="190" y="62" width="500" height="28" rx="5"/>
<text class="ts" x="440" y="76" text-anchor="middle" dominant-baseline="middle">199 Mbps</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">减去编码冗余</text>
<rect class="b3" x="190" y="98" width="400" height="28" rx="5"/>
<text class="ts" x="390" y="112" text-anchor="middle" dominant-baseline="middle">约 159 Mbps，纠错码要占两成</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">减去协议开销</text>
<rect class="b3" x="190" y="134" width="330" height="28" rx="5"/>
<text class="ts" x="355" y="148" text-anchor="middle" dominant-baseline="middle">约 132 Mbps，帧头与确认帧</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">减去介质竞争</text>
<rect class="b4" x="190" y="170" width="230" height="28" rx="5"/>
<text class="ts" x="305" y="184" text-anchor="middle" dominant-baseline="middle">约 92 Mbps，多设备抢信道</text>
<text class="ta" x="380" y="220" text-anchor="middle">标称 200 Mbps 的信道，实测跑到 90 多很正常</text>
<rect class="bg" x="40" y="234" width="680" height="28" rx="9"/>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">所以「实测只有标称的一半」通常不是故障，是这三块的累积</text>
</svg>
<figcaption>图 3：三块里只有第一块是物理定律，另外两块是工程选择</figcaption>
</figure>

**第一块的冗余不能省。** 纠错码（LDPC、Turbo 码）用两成的带宽换来接近香农极限的可靠性。不加的话，信噪比稍差一点误码率就会飙升，重传反而更亏——**这和前面校验码那一章「检错还是纠错取决于能不能重传」是同一个权衡**，而无线链路上重传很贵，所以选了纠错。

**第二块和第三块是协议设计的结果。** 802.11 每发一帧要等确认、要退避、要留帧间隙；设备越多，退避等待越长。这是 CSMA/CA 的固有代价——它用「先听后发」换来了不需要中央协调，代价就是信道利用率。

一个很实际的推论：**无线网络的实际吞吐随接入设备数快速下降**，而有线交换网络基本不会（每个端口独占带宽）。所以会议室里五十个人连同一个 AP 卡顿，不是 AP 性能不够，是信道只有一个、大家在排队。

**这也是 WiFi 6 引入 OFDMA 的原因**：把一个信道切成多个子信道，让多个设备同时传小包，而不是轮流独占整个信道——**它优化的正是上图第三块**。
''')
)

write(
 'physical/ethernet','基础',['以太网','MAC','交换机','VLAN','MTU'],
 '以太网帧结构、MAC 地址与交换机转发，VLAN 如何隔离广播域，以及 MTU 不一致为什么会导致卡死。',
 '以太网与交换机',
 ['以太网帧以 MAC 地址寻址，同一链路内有效；跨网段要靠 IP 路由。',
  '交换机按 MAC 地址表转发，未知目的地址会泛洪。',
  'VLAN 隔离广播域；MTU 不一致会导致大包被丢弃或要求分片。'],
 [
  ('## 一、以太网帧',
   '```text\n目的 MAC(6) | 源 MAC(6) | 类型(2) | 数据(46~1500) | FCS(4)\n```\n\n'
   '类型字段 `0x0800` 表示 IPv4，`0x86DD` 表示 IPv6，`0x0806` 表示 ARP。\n\n'
   '最小帧长 64 字节是为了让冲突检测覆盖最远距离；不足 46 字节的载荷会被填充。'),
  ('## 二、交换机转发',
   '交换机自学习：收到帧时记录「源 MAC → 端口」；转发时查目的 MAC：\n\n'
   '- 命中：从对应端口转发；\n'
   '- 未命中：向除入口外的所有端口泛洪；\n'
   '- 广播/组播：泛洪。\n\n'
   + FIG_MAC_LEARN + '\n\n'
   '有一个细节值得记住：**MAC 表是靠「收到的帧」学的，不是靠「发出的帧」**。'
   '所以一个只接收不发送的设备（比如某些单向上报的工控设备），交换机永远学不到它的位置，'
   '发给它的帧会一直泛洪——表现是网段里莫名其妙的广播流量。\n\n'
   '表项还有**老化时间**（常见 300 秒），长时间不通信会被清掉，下次通信要重新泛洪学习。\n\n'
   '> [!NOTE] 交换机不是路由器\n> 它不修改 MAC 地址，也不隔离广播域；跨网段需要路由。'),
  ('## 三、VLAN 与 Trunk',
   'VLAN 用标签把一台物理交换机划分成多个逻辑广播域。Trunk 链路用 802.1Q 标签携带 VLAN ID。\n\n'
   '好处：隔离广播、提升安全、简化布线。代价：配置复杂度上升，跨 VLAN 仍需要路由。'),
  ('## 四、MTU 与分片',
   '以太网默认 MTU 1500 字节。路径上任意一段 MTU 更小，就会出现：\n\n'
   '- IPv4：可由中间路由器分片（DF 位未设置时）；\n'
   '- IPv4 DF / IPv6：发 ICMP Too Big，由源端重发更小包（PMTUD）。\n\n'
   '隧道封装（VXLAN、IPSec）会减小可用 MTU，是「小包通、大包不通」的常见原因。'),
 ],
 fig([(25,66,130,44,'主机 A','源 MAC','b1'),(180,66,130,44,'交换机','查 MAC 表','b2'),
      (335,66,130,44,'端口 3','命中转发','b3'),(490,66,120,44,'VLAN 10','隔离广播','b5'),
      (635,66,100,44,'主机 B','目的 MAC','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：交换机按 MAC 表转发，VLAN 决定广播域边界',
     head='L2 用 MAC 寻址，L3 用 IP 寻址',
     foot='未知目的泛洪 · VLAN 隔离广播 · MTU 决定最大载荷'),
 ('MTU 问题怎么定位',
  ['用 `ping -s 1472 -M do <目标>` 测试 IPv4 是否可通过 1500 MTU（20 IP + 8 ICMP = 1500）。',
   '若大包不通、小包通，先查隧道封装与 PMTUD 是否被防火墙拦截。',
   '隧道环境可降低接口 MTU 或开启 MSS Clamping。'],
 ('MAC 表也会老化', '交换机 MAC 表有老化时间；拓扑变化后短期泛洪是正常的。')),
 ['以为交换机能隔离广播', '忽略 MTU 导致大包不通', '防火墙拦截 ICMP Too Big',
  'VLAN 间未配置路由却期望互通', '混淆 MAC 与 IP 的作用范围'],
 [('以太网帧头部有哪些关键字段？',
   '目的 MAC、源 MAC、类型、载荷与 FCS；类型字段指明上层协议。'),
  ('交换机如何处理未知目的 MAC？',
   '向除入口外的所有端口泛洪；同时通过源 MAC 自学习更新 MAC 表。'),
  ('VLAN 的作用是什么？',
   '隔离广播域、提升安全与管理灵活性；跨 VLAN 通信仍需路由。'),
  ('为什么隧道环境容易出现大包不通？',
   '封装增加了头部，路径有效 MTU 变小；若 PMTUD 被拦截，就会出现小包通大包不通。')],
 example=('MTU 探测', r'''
用 ping 带「不分片」标志，二分法找出路径 MTU：

```bash
# -M do 禁止分片，-s 是 ICMP 数据长度（不含头）
ping -M do -s 1472 example.com    # 1472 + 8 + 20 = 1500，刚好
ping -M do -s 1473 example.com    # 报 "Frag needed"，说明 MTU < 1501
```

几个常见环境的实际 MTU：

| 环境 | MTU | 能 ping 的最大 -s |
| --- | --- | --- |
| 标准以太网 | 1500 | 1472 |
| PPPoE 拨号 | 1492 | 1464 |
| IPsec 隧道 | 约 1400 | 约 1372 |
| WireGuard | 1420 | 1392 |
| 数据中心巨型帧 | 9000 | 8972 |

**那个 -s 的值等于 MTU 减 28**（IP 头 20 + ICMP 头 8），这是最容易算错的地方。

MTU 配错的典型症状很有特点：

```text
ping 通、小请求正常、SSH 能登录
但下载大文件卡住、HTTPS 握手到证书那一步挂掉
```

**原因是握手包都很小，而证书链和数据传输会产生满 MTU 的包。** 这些大包在中间某一跳被丢了，而且如果那一跳没有正确返回 ICMP「需要分片」消息（被防火墙拦了是常事），发送端根本不知道该减小包——这就是 PMTUD 黑洞。

应急处理是降 MSS：

```bash
# 让 TCP 协商时就把段大小压下去
iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN \
  -j TCPMSS --clamp-mss-to-pmtu
```

**这是网关设备上最常见的一条规则**，它存在的全部理由就是「ICMP 经常被拦，PMTUD 不可靠」。
'''),
 advanced=('生成树与环路', r'''
二层网络里接错一根线的后果，比三层严重得多：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：二层环路导致广播帧无限循环并指数放大">
<text class="th" x="380" y="28" text-anchor="middle">一个广播帧，在环里永远转下去</text>
<rect class="b1" x="120" y="62" width="150" height="40" rx="8"/>
<text class="ts" x="195" y="82" text-anchor="middle" dominant-baseline="middle">交换机 A</text>
<rect class="b1" x="490" y="62" width="150" height="40" rx="8"/>
<text class="ts" x="565" y="82" text-anchor="middle" dominant-baseline="middle">交换机 B</text>
<rect class="b1" x="305" y="148" width="150" height="40" rx="8"/>
<text class="ts" x="380" y="168" text-anchor="middle" dominant-baseline="middle">交换机 C</text>
<line class="la" x1="270" y1="82" x2="486" y2="82" marker-end="url(#arr-a)"/>
<line class="la" x1="565" y1="102" x2="455" y2="150" marker-end="url(#arr-a)"/>
<line class="la" x1="305" y1="160" x2="200" y2="106" marker-end="url(#arr-a)"/>
<text class="ts" x="380" y="72" text-anchor="middle">广播帧</text>
<text class="ta" x="380" y="216" text-anchor="middle">三层没有 TTL 那样的跳数限制，帧会一直转</text>
<rect class="bg" x="40" y="230" width="680" height="40" rx="9"/>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">每台交换机还会向其他所有端口复制一份，于是指数放大</text>
<text class="ts" x="380" y="264" text-anchor="middle" dominant-baseline="middle">几秒钟就能把整个二层域的带宽吃光，这叫广播风暴</text>
</svg>
<figcaption>图 3：以太网帧头里没有 TTL 字段，这是环路致命的根本原因</figcaption>
</figure>

**三层为什么没这个问题？** 因为 IP 头里有 TTL，每经过一个路由器减一，到 0 就丢弃。路由环路会让包绕几十跳后消失，顶多浪费点带宽。**以太网帧头没有这个字段**，所以帧一旦进了环就永远出不来。

生成树协议（STP）的作用就是**主动把某些端口阻塞掉**，把带环的物理拓扑裁成一棵无环的树：

```text
物理上  A—B、B—C、C—A 三条线都插着
逻辑上  STP 把 C—A 那条阻塞，变成 A—B—C 一条链
A—B 断了  STP 重新计算，把 C—A 放开
```

它的代价是**收敛时间**：经典 STP 要 30 到 50 秒，这期间网络不通。RSTP 优化到几秒，但在大二层里仍然是个风险。

**所以现代数据中心的做法是不用 STP，改成三层到接入**：每台交换机之间跑路由协议（有 TTL 保护），二层域缩到单个机架甚至单台交换机。环路问题从「要靠协议解决」变成「结构上不存在」——**这比优化 STP 的收敛时间有效得多**。
''')
)

print('overview + physical done')
