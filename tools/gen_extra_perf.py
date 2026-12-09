#!/usr/bin/env python3
"""补充 4 篇性能、工程与案例专题。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_EBPF_HOOKS = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：eBPF 可以挂在多个层次，而 tcpdump 只能在协议栈一处抓包">
<text class="th" x="380" y="34" text-anchor="middle">eBPF 能挂在哪，tcpdump 只能看一处</text>
<rect class="b1" x="40" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="105" y="86" text-anchor="middle" dominant-baseline="middle">应用</text>
<text class="ts" x="105" y="106" text-anchor="middle" dominant-baseline="middle">syscall</text>
<rect class="b2" x="190" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="265" y="86" text-anchor="middle" dominant-baseline="middle">socket 层</text>
<text class="ts" x="265" y="106" text-anchor="middle" dominant-baseline="middle">按进程聚合</text>
<text class="ts" x="435" y="60" text-anchor="middle">tcpdump 只在这里</text>
<rect class="b3" x="360" y="70" width="150" height="46" rx="9"/>
<text class="tb" x="435" y="86" text-anchor="middle" dominant-baseline="middle">TCP/IP 栈</text>
<text class="ts" x="435" y="106" text-anchor="middle" dominant-baseline="middle">重传 / RTT</text>
<rect class="b5" x="530" y="70" width="190" height="46" rx="9"/>
<text class="tb" x="625" y="86" text-anchor="middle" dominant-baseline="middle">网卡驱动 XDP</text>
<text class="ts" x="625" y="106" text-anchor="middle" dominant-baseline="middle">最早的丢弃点</text>
<line class="la" x1="265" y1="116" x2="265" y2="140" marker-end="url(#arr-a)"/>
<line class="la" x1="435" y1="116" x2="435" y2="140" marker-end="url(#arr-a)"/>
<line class="la" x1="625" y1="116" x2="625" y2="140" marker-end="url(#arr-a)"/>
<text class="ta" x="435" y="158" text-anchor="middle">eBPF 这三处都能挂</text>
<rect class="bg" x="40" y="172" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">eBPF 能按进程、容器、服务标签聚合，tcpdump 只有五元组</text>
<text class="ts" x="380" y="210" text-anchor="middle" dominant-baseline="middle">代价是需要较新内核；先用 bcc / bpftrace 的现成工具，别一上来自己写</text>
</svg>
<figcaption>图 2：挂载点越靠上，越知道"是谁"；越靠下，越知道"丢在哪"</figcaption>
</figure>'''

FIG_SHAPE_POLICE = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：整形把超额流量排队，监管把超额流量直接丢弃">
<text class="th" x="380" y="34" text-anchor="middle">整形 vs 监管：一个排队，一个直接丢</text>
<rect class="bg" x="40" y="56" width="330" height="110" rx="10"/>
<text class="th" x="205" y="76" text-anchor="middle">Shaping 整形</text>
<rect class="b2" x="60" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="105" text-anchor="middle" dominant-baseline="middle">超出的包进队列等</text>
<rect class="b2" x="60" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="143" text-anchor="middle" dominant-baseline="middle">延迟上升，不丢包</text>
<rect class="bg" x="390" y="56" width="330" height="110" rx="10"/>
<text class="th" x="555" y="76" text-anchor="middle">Policing 监管</text>
<rect class="b4" x="410" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="105" text-anchor="middle" dominant-baseline="middle">超出的包直接丢</text>
<rect class="b4" x="410" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="143" text-anchor="middle" dominant-baseline="middle">延迟不变，丢包率升</text>
<rect class="bg" x="40" y="178" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="196" text-anchor="middle" dominant-baseline="middle">对 TCP：整形让它自然降速，监管会触发重传甚至超时</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">入向只能监管（包已经到了），出向两者都可以</text>
</svg>
<figcaption>图 2：选哪个，取决于你愿意付延迟还是付丢包</figcaption>
</figure>'''

FIG_CONTAINER_PATH = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：容器出网经过 veth、网桥、宿主转发与 SNAT">
<text class="th" x="380" y="34" text-anchor="middle">容器出网的完整路径</text>
<rect class="b1" x="30" y="70" width="120" height="46" rx="9"/>
<text class="tb" x="90" y="86" text-anchor="middle" dominant-baseline="middle">容器 eth0</text>
<text class="ts" x="90" y="106" text-anchor="middle" dominant-baseline="middle">私有 IP</text>
<line class="l" x1="150" y1="93" x2="170" y2="93" marker-end="url(#arr)"/>
<rect class="b2" x="170" y="70" width="120" height="46" rx="9"/>
<text class="tb" x="230" y="86" text-anchor="middle" dominant-baseline="middle">veth 对</text>
<text class="ts" x="230" y="106" text-anchor="middle" dominant-baseline="middle">跨 netns</text>
<line class="l" x1="290" y1="93" x2="310" y2="93" marker-end="url(#arr)"/>
<rect class="b3" x="310" y="70" width="120" height="46" rx="9"/>
<text class="tb" x="370" y="86" text-anchor="middle" dominant-baseline="middle">网桥 br0</text>
<text class="ts" x="370" y="106" text-anchor="middle" dominant-baseline="middle">二层转发</text>
<line class="l" x1="430" y1="93" x2="450" y2="93" marker-end="url(#arr)"/>
<rect class="b5" x="450" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="515" y="86" text-anchor="middle" dominant-baseline="middle">宿主转发</text>
<text class="ts" x="515" y="106" text-anchor="middle" dominant-baseline="middle">ip_forward</text>
<line class="la" x1="580" y1="93" x2="600" y2="93" marker-end="url(#arr-a)"/>
<rect class="b4" x="600" y="70" width="130" height="46" rx="9"/>
<text class="tb" x="665" y="86" text-anchor="middle" dominant-baseline="middle">SNAT</text>
<text class="ts" x="665" y="106" text-anchor="middle" dominant-baseline="middle">MASQUERADE</text>
<text class="ta" x="380" y="152" text-anchor="middle">每条连接都要在 conntrack 里记一条</text>
<rect class="bg" x="40" y="168" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="186" text-anchor="middle" dominant-baseline="middle">大量短连接会打满 conntrack 表，dmesg 里出现 table full</text>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">容器销毁后 NAT 规则和 conntrack 条目也要清，否则会残留</text>
</svg>
<figcaption>图 2：容器网络的每一跳都可能是故障点，conntrack 最容易被忽略</figcaption>
</figure>'''

FIG_INCIDENT_TIMELINE = '''<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：故障时间线上的五个节点，以及 MTTD 与 MTTR 两段">
<text class="th" x="380" y="34" text-anchor="middle">复盘时间线：两个指标决定改进方向</text>
<rect class="b4" x="50" y="70" width="120" height="40" rx="8"/>
<text class="ts" x="110" y="90" text-anchor="middle" dominant-baseline="middle">故障发生</text>
<rect class="b3" x="200" y="70" width="120" height="40" rx="8"/>
<text class="ts" x="260" y="90" text-anchor="middle" dominant-baseline="middle">告警触发</text>
<rect class="b3" x="350" y="70" width="120" height="40" rx="8"/>
<text class="ts" x="410" y="90" text-anchor="middle" dominant-baseline="middle">定位根因</text>
<rect class="b2" x="500" y="70" width="120" height="40" rx="8"/>
<text class="ts" x="560" y="90" text-anchor="middle" dominant-baseline="middle">缓解生效</text>
<rect class="b2" x="640" y="70" width="100" height="40" rx="8"/>
<text class="ts" x="690" y="90" text-anchor="middle" dominant-baseline="middle">完全恢复</text>
<line class="l" x1="60" y1="140" x2="720" y2="140"/>
<line class="ld" x1="110" y1="110" x2="110" y2="140"/>
<line class="ld" x1="260" y1="110" x2="260" y2="140"/>
<line class="ld" x1="410" y1="110" x2="410" y2="140"/>
<line class="ld" x1="560" y1="110" x2="560" y2="140"/>
<line class="ld" x1="690" y1="110" x2="690" y2="140"/>
<line class="la" x1="110" y1="158" x2="260" y2="158" marker-end="url(#arr-a)"/>
<text class="ts" x="185" y="174" text-anchor="middle">MTTD 发现耗时</text>
<line class="la" x1="260" y1="190" x2="690" y2="190" marker-end="url(#arr-a)"/>
<text class="ts" x="475" y="206" text-anchor="middle">MTTR 恢复耗时</text>
<text class="ta" x="380" y="230" text-anchor="middle">MTTD 长 → 补监控；MTTR 长 → 补预案与自动化</text>
</svg>
<figcaption>图 2：两段时间指向两类完全不同的改进</figcaption>
</figure>'''

write(
 'perf/ebpf','深入',['eBPF','可观测','tcpdump','内核','追踪'],
 'eBPF 与网络观测：在内核里安全地采集连接、重传与延迟数据，弥补抓包与日志的盲区。',
 'eBPF 与网络观测',
 ['eBPF 让自定义程序在内核指定钩子安全运行，无需改内核源码。',
  '网络观测常用 hook：socket、kprobe、tracepoint 与 XDP。',
  '它补的是「全量、低开销、带上下文」的观测，而不是替代抓包。'],
 [
  ('## 一、能看什么',
   '- 连接建立/关闭与失败原因；\n'
   '- 重传、乱序、RTT、丢包位置；\n'
   '- 每个 socket 的字节数与延迟；\n'
   '- DNS 查询耗时与错误。\n\n'
   '这些指标可按进程、容器、服务标签聚合，这是传统 tcpdump 很难做到的。\n\n'
   + FIG_EBPF_HOOKS + '\n\n'
   '差别的根源是**挂载位置**：tcpdump 只能在协议栈一处抓包，拿到的是五元组；'
   'eBPF 可以挂在 socket 层（知道是哪个进程、哪个容器）、协议栈（看重传和 RTT）、'
   '乃至网卡驱动的 XDP（在最早的位置丢弃）。\n\n'
   '所以它能回答 tcpdump 回答不了的问题，比如「**哪个容器**在疯狂重连」'
   '——这在共享宿主机、几百个容器的环境里几乎是唯一可行的办法。'),
  ('## 二、常用工具',
   '| 工具 | 用途 |\n| --- | --- |\n'
   '| bpftrace | 单行脚本快速观测 |\n'
   '| bcc | Python 工具集（tcpconnect、tcpretrans） |\n'
   '| cilium/ebpf | Go 生态库 |\n'
   '| pixie/parca | 平台化观测 |\n\n'
   '> [!NOTE] 需要权限与内核支持\n> 通常需要 CAP_BPF/CAP_PERFMON 或 root，且内核版本要足够新。'),
  ('## 三、典型用法',
   '```bash\ntcpconnect.bt       # 追踪 connect 调用与失败\ntcpretrans.bt       # 追踪 TCP 重传\ntcplife.bt          # 连接生命周期与字节数\n```\n\n'
   '输出可以直接关联 PID 与进程名，适合定位「哪个服务在疯狂重连」。'),
  ('## 四、成本与风险',
   '- eBPF 程序有指令与内存限制，但仍有 CPU 开销；\n'
   '- 高频事件要采样或聚合后再输出；\n'
   '- 生产环境先短时验证，再长期常驻。'),
 ],
 fig([(25,66,125,44,'内核 Hook','socket/kprobe','b1'),(175,66,125,44,'eBPF 程序','安全沙箱','b2'),
      (325,66,125,44,'聚合','按进程/服务','b3'),(475,66,125,44,'指标/事件','低开销输出','b5'),
      (625,66,110,44,'诊断','重连/重传','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：eBPF 从内核事件到可观测指标的链路',
     head='eBPF 让网络观测进入进程上下文',foot='内核 Hook · 沙箱程序 · 聚合输出 · 权限控制'),
 ('观测与抓包互补',
  ['抓包看到线上的字节，eBPF 看到本机进程与内核发生了什么。',
   '跨设备问题仍要抓包；本机问题优先 eBPF。',
   '两者时间要同步，才能串起完整链路。'],
 ('生产要克制', '长期常驻的 eBPF 程序要做开销评估与开关，避免影响业务。')),
 ['在生产全量输出高频事件', '忽略权限与内核版本要求', '用 eBPF 替代所有抓包场景',
  '不按进程聚合导致数据无意义', '没有开关与回滚方案'],
 [('eBPF 解决了什么观测盲区？',
   '能在内核事件中带上进程、容器与服务上下文，低开销地采集连接、重传与延迟数据。'),
  ('常用网络观测 hook 有哪些？',
   'socket、kprobe、tracepoint 与 XDP。'),
  ('eBPF 与抓包的关系是什么？',
   '互补：抓包看链路上的字节，eBPF 看本机进程与内核行为；跨设备问题仍需抓包。'),
  ('生产使用 eBPF 要注意什么？',
   '权限与内核版本、CPU 开销、事件采样与聚合，以及可回滚的开关。')],
 example=('定位疯狂重连', '''```bash
tcpconnect.bt
# PID   COMM        SRC   DST           PORT  RESULT
# 12345 java        10.0.0.5  10.0.0.9  5432  -110 (ETIMEDOUT)
```

按 PID 聚合后发现某个服务实例贡献了 90% 的失败 connect，问题定位到该实例的连接池配置。'''),
 advanced=('XDP 与包处理', '''XDP 在网络驱动收到包的最早阶段运行 eBPF 程序，可以：

- 高速丢包（DDoS 防护）；
- 负载均衡与转发；
- 采集流量统计。

因为发生在内核网络栈之前，性能极高，但能访问的信息也有限。复杂协议分析仍要在 socket/TCP 层做。''')
)

write(
 'perf/qos','深入',['QoS','队列调度','PFC','ECN','拥塞'],
 'QoS 与队列调度：分类、标记、整形与拥塞管理，理解为什么「带宽够」仍会出现关键业务卡顿。',
 'QoS 与队列调度',
 ['QoS 解决的是「谁先走、谁被丢」，不是「凭空增加带宽」。',
  '分类与标记（DSCP/802.1p）决定报文进入哪个队列；调度器决定出队顺序。',
  '拥塞管理要在延迟与吞吐之间取舍，过度排队就是 bufferbloat。'],
 [
  ('## 一、四个环节',
   '1. **分类**：按五元组、端口或应用识别流量；\n'
   '2. **标记**：写 DSCP（IP 头）或 802.1p（VLAN 标签）；\n'
   '3. **整形/监管**：限制速率（shaping 排队，policing 直接丢）；\n'
   '4. **拥塞管理**：队列调度与主动丢弃。\n\n'
   + FIG_SHAPE_POLICE + '\n\n'
   '第 3 步里这两个最容易混：**整形**把超额的包排进队列慢慢发，代价是延迟上升；'
   '**监管**直接把超额的包丢掉，延迟不变但丢包率升。\n\n'
   '对 TCP 来说差别很大——整形让发送方因为 RTT 变长而自然降速，比较温和；'
   '监管制造的丢包会触发重传甚至超时重置窗口，吞吐波动更剧烈。'
   '另外**入方向只能监管**（包已经到了，排队也没用），出方向两者都可以。'),
  ('## 二、调度算法',
   '| 算法 | 特点 |\n| --- | --- |\n'
   '| FIFO | 简单，无区分 |\n'
   '| PQ | 高优先级绝对优先，可能饿死低优先级 |\n'
   '| WFQ | 按权重公平分配 |\n'
   '| WRED | 按队列长度概率丢弃，防全局同步 |\n\n'
   '数据中心常用 ECN + PFC 实现近乎无损网络。'),
  ('## 三、DSCP 的信任边界',
   '如果直接信任客户端标记的 DSCP，用户就能给自己打高优先级。通常在接入边界重写标记。\n\n'
   '> [!CAUTION] QoS 不跨运营商生效\n> 公网上的 DSCP 常被重置或忽略，端到端 QoS 只能在自己可控域内保证。'),
  ('## 四、适用场景',
   '- 语音/视频：低延迟队列 + 严格优先级；\n'
   '- 数据库/RDMA：PFC + ECN，避免丢包；\n'
   '- 批量任务：低权重，允许被限速；\n'
   '- 默认流量：保证基本公平。'),
 ],
 fig([(25,66,125,44,'流量分类','五元组/端口','b1'),(175,66,125,44,'标记 DSCP','写入头字段','b2'),
      (325,66,125,44,'队列调度','PQ/WFQ','b3'),(475,66,125,44,'拥塞管理','WRED/ECN','b5'),
      (625,66,110,44,'出接口','按策略发送','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：QoS 从分类到出队的完整链路',
     head='QoS 是资源分配策略',foot='标记可被重写 · 调度会饿死低优先级 · ECN 控制队列'),
 ('QoS 不是安全机制',
  ['QoS 能限制某类流量的体验，但不能阻止未授权访问。',
   '过度复杂策略会带来运维成本，先从少数关键业务开始。',
   '监控每队列深度与丢弃数，而不是只看接口总带宽。'],
 ('PFC 有风险', 'PFC 可能引发死锁与拥塞扩散，必须配合 ECN 和监控。')),
 ['信任用户自定义 DSCP', '把所有流量放严格优先级队列',
  '认为公网会尊重 QoS 标记', '忽略队列饥饿', 'PFC 不配 ECN'],
 [('QoS 解决什么问题？',
   '在有限带宽下决定不同流量的优先级、带宽份额与丢弃策略；它不增加物理带宽。'),
  ('分类、标记、整形与监管的区别是什么？',
   '分类识别流量，标记写入 DSCP/802.1p，整形通过排队平滑速率，监管直接丢弃超额流量。'),
  ('为什么接入边界要重写 DSCP？',
   '防止用户自行标记高优先级， QoS 策略应由网络管理员控制。'),
  ('为什么 QoS 在公网端到端不可靠？',
   '运营商常重置或忽略 DSCP；QoS 通常只在自己可控的网络域内生效。')],
 example=('查看队列', '''```bash
tc -s qdisc show dev eth0
# 看 backlog、dropped、overlimits

cat /proc/net/psched
```

队列持续有 backlog 且 dropped 增长，说明整形与拥塞策略需要调整。'''),
 advanced=('ECN 与 PFC 的配合', '''ECN 在 IP 头标记「经历拥塞」而不丢包，TCP 接收方通过 ACK 回传，发送方降速。

PFC 在二层按优先级暂停流量，实现无损，但：

- 暂停可能向上游传播，造成拥塞树；
- 某些场景会形成死锁（PFC deadlock）；
- 需要 ECN 提前降速，减少 PFC 触发频率。

RDMA/RoCE 网络必须同时设计两者。''')
)

write(
 'advanced/namespace','深入',['Network Namespace','veth','容器网络','CNI','Linux Bridge'],
 'Linux 网络命名空间与容器网络：veth pair、网桥与路由如何实现容器隔离，以及为什么容器网络问题常出在 Namespace 边界。',
 '网络命名空间与容器网络',
 ['Network Namespace 隔离的是网络协议栈：接口、路由表、iptables 规则都是独立的。',
  'veth pair 像一根两端可插入不同 Namespace 的虚拟网线。',
  '容器网络本质是 Namespace + veth + 网桥/路由 + NAT 的组合。'],
 [
  ('## 一、Namespace 是什么',
   '```bash\nip netns add ns1\nip netns exec ns1 ip addr\nip netns exec ns1 ip route\n```\n\n'
   '不同 Namespace 的接口与路由互不可见；这是容器网络隔离的基础。'),
  ('## 二、veth 与网桥',
   '```bash\nip link add veth0 type veth peer name veth1\nip link set veth1 netns ns1\nip link set veth0 master br0\n```\n\n'
   'veth 两端分别在宿主与容器的 Namespace；网桥把它们连成二层网络。'),
  ('## 三、出网与 DNAT',
   '容器访问公网常经过：veth → 网桥 → 宿主转发 → SNAT（MASQUERADE）。\n\n'
   + FIG_CONTAINER_PATH + '\n\n'
   '这条链路上每一跳都可能是故障点，但最容易被忽略的是 **conntrack**：'
   'MASQUERADE 依赖连接跟踪才能把回包还原到正确的容器，所以**每条连接都要在表里占一个条目**。\n\n'
   '```bash\n'
   'sysctl net.netfilter.nf_conntrack_count   # 当前条目数\n'
   'sysctl net.netfilter.nf_conntrack_max     # 上限\n'
   'dmesg | grep -i "conntrack table full"    # 满了会在这里报\n'
   '```\n\n'
   '> [!CAUTION] 表满的现象是「新连接随机失败」\n'
   '> 已建立的连接不受影响，只有新连接建不起来，而且是随机的——这让它看起来像网络抖动而不是资源耗尽。'
   '大量短连接的容器环境要把 `nf_conntrack_count` 做成监控指标。'),
  ('## 四、K8s 网络模型',
   'Kubernetes 要求：Pod 之间无需 NAT 即可通信。常见实现：\n\n'
   '- **Overlay（VXLAN）**：封装跨节点流量；\n'
   '- **路由方案（BGP/Calico）**：Underlay 直接路由；\n'
   '- **eBPF 方案**：绕过部分 iptables/kube-proxy 路径。\n\n'
   'Service 的 ClusterIP 仍要经 NAT 或 eBPF 负载均衡。'),
 ],
 fig([(25,66,125,44,'容器 Namespace','eth0','b1'),(175,66,125,44,'veth pair','虚拟网线','b2'),
      (325,66,125,44,'网桥/路由','二层转发','b3'),(475,66,125,44,'iptables/NAT','SNAT/DNAT','b5'),
      (625,66,110,44,'外部网络','公网/集群','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：容器出网链路，每一步都对应一个 Namespace 边界',
     head='容器网络问题的根因常在 Namespace 边界',foot='veth · 网桥 · 路由 · NAT · conntrack'),
 ('排查要从命名空间内开始',
  ['在容器 netns 里看 ip addr/route，而不是只看宿主。',
   '检查 veth 两端是否 up、是否在正确网桥。',
   '抓包要指定正确的接口，宿主 eth0 与容器 eth0 看到的包不同。'],
 ('MTU 仍重要', 'Overlay 封装后 Pod MTU 要小于宿主 MTU，否则大包不通。')),
 ['只在宿主上排查容器网络', 'veth 一端 down 却期待通信',
  '忽略 conntrack 上限', 'MTU 不随 Overlay 调整', '以为 Service IP 是真实网卡地址'],
 [('Network Namespace 隔离了什么？',
   '网络接口、路由表、iptables 规则与协议栈状态；不同 Namespace 互不可见。'),
  ('veth pair 的作用是什么？',
   '一对虚拟网线，两端可放在不同 Namespace，用于连接容器与宿主网络。'),
  ('容器访问公网通常经过什么路径？',
   'veth → 网桥 → 宿主转发 → SNAT/MASQUERADE → 外部网络。'),
  ('K8s 网络模型对 Pod 通信的要求是什么？',
   'Pod 之间无需 NAT 即可通信；跨节点可用 Overlay、BGP 路由或 eBPF 实现。')],
 example=('进容器命名空间抓包', '''```bash
PID=$(docker inspect -f '{{.State.Pid}}' mycontainer)
nsenter -t $PID -n ip addr
nsenter -t $PID -n tcpdump -i eth0 -nn port 80
```

在宿主与容器两侧同时抓包，能判断丢包发生在 veth 之前还是之后。'''),
 advanced=('iptables 与 eBPF 路径', '''传统 kube-proxy 用 iptables/IPVS 实现 Service 负载均衡，规则数量随 Service 增长，匹配成本上升。

eBPF 方案（Cilium 等）在内核钩子里直接查 map，性能更好、连接 tracked 更灵活。但复杂度转移到内核版本、BPF 程序与可观测性上。选择时要评估团队能力与排障工具链。''')
)

write(
 'advanced/incident','深入',['故障案例','排障','网络事故','复盘','时间线'],
 '三个真实感的网络故障案例：大包不通、连接数暴涨与间歇性超时，按时间线拆解证据与根因。',
 '网络故障案例与复盘方法',
 ['故障复盘的价值不在「找到是谁改的」，而在把现象变成可复现的检测规则。',
  '每个案例都按时间线：现象 → 证据 → 假设 → 验证 → 根因 → 防复发。',
  '好报告要让下次值班的人能在 5 分钟内判断是不是同一个问题。'],
 [
  ('## 一、案例 A：小包通、大包不通',
   '**现象**：VPN 上线后 HTTP 小请求正常，上传文件卡住。\n\n'
   '**证据**：`ping -s 1472` 不通，`ping -s 1200` 通；抓包看到 ICMP Fragment Needed 被防火墙丢弃。\n\n'
   '**根因**：隧道封装使有效 MTU 降到 1400，PMTUD 关键报文被拦截。\n\n'
   '**修复**：隧道接口 MTU 设为 1360，并在出口做 MSS Clamping。'),
  ('## 二、案例 B：连接数暴涨',
   '**现象**：服务 QPS 没变，但新建连接失败率上升。\n\n'
   '**证据**：`ss -tan state syn-recv` 高位；conntrack count 逼近 max；dmesg 出现 table full。\n\n'
   '**根因**：客户端超时时间从 5 s 改成 1 s，重连风暴 + conntrack 表满。\n\n'
   '**修复**：客户端改回指数退避；调大 conntrack 上限并加告警。'),
  ('## 三、案例 C：间歇性超时',
   '**现象**：跨机房调用 P99 偶发从 20 ms 升到 2 s，每天几次。\n\n'
   '**证据**：抓包发现同一 TCP 连接出现乱序与重传；ECMP 两路延迟不同；哈希变更后路径切换。\n\n'
   '**根因**：ECMP 按连接哈希，但 NAT 改变端口后同一连接被分到不同路径。\n\n'
   '**修复**：关闭该场景的端口重写，ECMP 改为按内层五元组哈希。'),
  ('## 四、复盘模板',
   '一份可用报告应包含：\n\n'
   '- 时间线与影响范围；\n'
   '- 关键指标截图与命令输出；\n'
   '- 被排除的假设；\n'
   '- 根因与直接修复；\n'
   '- 防复发项（监控、告警、测试、文档）。\n\n'
   + FIG_INCIDENT_TIMELINE + '\n\n'
   '时间线不只是记叙，它能直接指出该改什么：\n\n'
   '- **MTTD（发现耗时）长** → 问题在监控和告警。故障已经发生了十几分钟才有人知道，'
   '再快的处置也救不回来；\n'
   '- **MTTR（恢复耗时）长** → 问题在预案和自动化。知道了却修得慢，说明缺可执行的回滚/切换手段。\n\n'
   '> [!TIP] 「被排除的假设」是报告里最有价值的一段\n'
   '> 它记录的是**走过的弯路**。下次同类现象出现时，这段能让人直接跳过那些已经验证过不是原因的方向——'
   '比根因本身更能节省时间。'),
 ],
 fig([(25,66,125,44,'现象','用户可感知','b1'),(175,66,125,44,'证据','命令/抓包','b2'),
      (325,66,125,44,'假设','分层排查','b3'),(475,66,125,44,'验证','最小实验','b5'),
      (625,66,110,44,'复盘','防复发','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：故障复盘的标准闭环',
     head='找到根因只是开始，防止复发才算结束',foot='时间线 · 证据 · 假设 · 验证 · 防复发'),
 ('排除假设也要记录',
  ['写下「我们查过什么、为什么排除」，能避免下次重复走弯路。',
   '证据要带时间戳与环境信息，否则事后无法复现。',
   '防复发项要有责任人与完成时间，否则报告只是文档。'],
 ('故障演练', '定期在预发环境注入同类故障，验证监控与预案是否有效。')),
 ['只写「已修复」不写证据', '根因写成「网络抖动」',
  '没有记录被排除的假设', '防复发项无人跟进', '复盘时只看监控不看抓包'],
 [('故障复盘的标准闭环是什么？',
   '现象 → 证据 → 假设 → 验证 → 根因 → 防复发；每一步都要留下可复核记录。'),
  ('VPN 大包不通的常见根因是什么？',
   '隧道封装降低有效 MTU，且 PMTUD 的 ICMP Too Big 被拦截。'),
  ('conntrack 表满通常由什么引发？',
   '大量短连接、客户端重连风暴或超时过短导致条目堆积。'),
  ('为什么复盘要记录被排除的假设？',
   '避免下次重复排查，同时让后来者理解结论的确定性来源。')],
 example=('案例 A 的证据链', '''```text
14:02 VPN 上线
14:10 用户反馈上传卡住
14:12 ping -s 1472 失败 / ping -s 1200 成功
14:15 tcpdump 看到 ICMP frag-needed 被丢弃
14:25 隧道 MTU 1400 → 1360，MSS Clamping 开启
14:31 上传恢复
```'''),
 advanced=('把事故变成测试',
 '''每次事故都应沉淀为：

- 一条监控规则（能提前发现）；
- 一个回归用例（能复现症状）；
- 一条配置基线（防止手工漂移）。

如果事故复盘没有产出这三样，下次大概率还会以另一种形式重现。''')
)

print('extra perf done')
