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
 example=('一次最小实验', '''```bash
# 1. 看默认路由与本机地址
ip route | head -5
ip addr show

# 2. 解析一个域名
dig example.com +short

# 3. 看一次 TCP 连接的状态
curl -sv https://example.com 2>&1 | grep -E "Connected|SSL|HTTP/"

# 4. 抓 DNS 包
sudo tcpdump -i any -nn port 53 -c 5
```'''),
 advanced=('分层模型的局限', '''OSI 七层是教学模型，真实协议栈并不严格分层：

- HTTP/2 的帧层与 TLS 状态机交织；
- TCP 的拥塞控制依赖 IP 层的 ECN 标记；
- NAT 让传输层与网络层边界模糊。

把分层当**定位问题的方法**，而不是物理事实。遇到跨层现象时，以实际抓包为准。''')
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
 example=('HTTP 请求的分层字段', '''```text
HTTP:  GET /index.html HTTP/1.1
TCP:   src port 51234, dst port 443, seq, ack, flags
IP:    src 192.168.1.10, dst 93.184.216.34, TTL 64
Ethernet: src MAC aa:bb:..., dst MAC 网关 MAC, Type 0x0800
```'''),
 advanced=('跨层耦合的现实', '''严格分层在现实中并不总是成立：

- TLS 位于 TCP 与应用之间，但会改变记录大小与时序；
- ECN 是 IP 层标记，却由 TCP 拥塞控制响应；
- NAT 改写了传输层端口与网络层地址。

因此遇到复杂问题时，要结合多层信息看抓包，而不是只盯着某一层。''')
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
 example=('算一个信道容量', '''```text
带宽 B = 3 kHz，信噪比 S/N = 30 dB = 1000

C = 3000 × log2(1 + 1000) ≈ 3000 × 9.97 ≈ 29.9 kbps
```

若实际调制只支持 4 电平，奈奎斯特上限为：

```text
C = 2 × 3000 × log2(4) = 12 kbps
```

实际速率受限于两者中较小的一个。'''),
 advanced=('信道容量与编码增益', '''现代通信通过纠错编码逼近香农极限：发送端加入冗余，接收端用算法恢复错误比特。

- 编码率越高（冗余越少），有效速率越高，但抗噪能力越差；
- Wi-Fi 和 4G/5G 会根据信道质量动态选择调制阶数与编码率；
- 信号差时速率自动下降，这正是「满格信号但网速变慢」的原因之一。''')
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
 example=('MTU 探测', '''```bash
# IPv4: 1500 MTU 对应 ICMP payload 1472（20 IP + 8 ICMP）
ping -M do -s 1472 8.8.8.8

# 逐步减小 payload，找到可通过的最大值
ping -M do -s 1372 8.8.8.8

# Linux 查看接口 MTU
ip link show eth0
```'''),
 advanced=('生成树与环路', '''二层环路会导致广播风暴。STP/RSTP 通过阻塞冗余链路消除环路，故障时再启用备份路径。

工程要点：

- 接入层开启 STP 边缘端口，避免终端接入时等待收敛；
- 环路一旦形成，交换机会 CPU 飙升、MAC 表震荡；
- 云环境中很多二层转发被软件实现，环路危害同样存在。''')
)

print('overview + physical done')
