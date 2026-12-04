<div class="hero">
<div class="eyebrow">Network Notes · 从协议到抓包</div>
<h1>计算机网络，用现象理解协议</h1>
<p>从分层模型和以太网出发，走完 IP、BGP/OSPF、TCP、QUIC、HTTP、DNS、TLS，再到 NAT、抓包、eBPF、性能测量、容器网络与故障复盘。每篇配协议图、数值例子、常见坑和自测题。</p>
<div class="hero-actions">
<a class="btn btn-primary" href="#/overview/roadmap">从学习路线开始</a>
<a class="btn btn-ghost" href="#/overview/layers">直接看分层地图</a>
</div>
</div>

<div id="reviewBox"></div>
<div id="home-stats"></div>

## 学习地图

四组主题、八个分类。图中方块可点击跳转。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="计算机网络学习地图：入门与链路、网络层、传输与应用、安全与工程">
<a href="#/physical/ethernet"><rect class="b1" x="20" y="50" width="165" height="48" rx="9"/><text class="ts" x="102" y="74" text-anchor="middle" dominant-baseline="middle">① 入门与链路</text></a>
<a href="#/network/ip-subnet"><rect class="b2" x="205" y="50" width="165" height="48" rx="9"/><text class="ts" x="287" y="74" text-anchor="middle" dominant-baseline="middle">② 网络与路由</text></a>
<a href="#/transport/tcp-connection"><rect class="b3" x="390" y="50" width="165" height="48" rx="9"/><text class="ts" x="472" y="74" text-anchor="middle" dominant-baseline="middle">③ 传输与应用</text></a>
<a href="#/security/attacks"><rect class="b5" x="575" y="50" width="165" height="48" rx="9"/><text class="ts" x="657" y="74" text-anchor="middle" dominant-baseline="middle">④ 安全与工程</text></a>
<line class="l" x1="185" y1="74" x2="205" y2="74" marker-end="url(#arr)"/>
<line class="l" x1="370" y1="74" x2="390" y2="74" marker-end="url(#arr)"/>
<line class="l" x1="555" y1="74" x2="575" y2="74" marker-end="url(#arr)"/>
<text class="ts" x="380" y="26" text-anchor="middle">先观察现象，再解释协议；先分层定位，再动手改配置</text>
<rect class="bg" x="20" y="130" width="720" height="62" rx="10"/>
<text class="th" x="380" y="152" text-anchor="middle" dominant-baseline="middle">横切能力：抓包 · 子网规划 · 状态机 · 拥塞控制 · 证书与加密</text>
<text class="ts" x="380" y="176" text-anchor="middle" dominant-baseline="middle">它们贯穿所有层次，不是某一章的附属内容</text>
<text class="ts" x="380" y="220" text-anchor="middle">适合开发者与学生：默认你用过命令行，愿意动手做实验</text>
</svg>
<figcaption>图 1：四组主题，分层是地图，抓包是验证手段</figcaption>
</figure>

## 学习路线

| 你想解决什么 | 怎么读 |
| --- | --- |
| **建立整体认知** | [学习路线与工具](#/overview/roadmap) → [分层地图](#/overview/layers) |
| **地址与连通性** | [IP 与子网](#/network/ip-subnet) → [路由与转发](#/network/routing) → [诊断命令](#/network/diagnostics) |
| **连接为什么慢/断** | [TCP 状态机](#/transport/tcp-connection) → [可靠与拥塞](#/transport/tcp-control) → [抓包定位](#/perf/tcpdump) |
| **Web 访问链路** | [DNS](#/application/dns) → [HTTP](#/application/http) → [HTTPS](#/application/https) → [WebSocket](#/application/websocket) |
| **网络慢怎么量化** | [性能指标](#/perf/metrics) → [带宽时延积](#/perf/bdp) → [eBPF 观测](#/perf/ebpf) → [内核参数](#/advanced/tuning) |
| **进阶专题** | [BGP](#/network/bgp) / [OSPF](#/network/ospf) → [QUIC](#/transport/quic) → [gRPC](#/application/grpc) → [故障复盘](#/advanced/incident) |
| **安全与边界** | [NAT 与防火墙](#/security/nat-firewall) → [常见攻击](#/security/attacks) → [零信任与 VPN](#/security/vpn) |

> [!TIP] 每章都做小实验
> 用 `ping`、`ip route`、`ss`、`dig`、`tcpdump` 验证书里的内容。抓包看一次，胜过背十遍首部字段。

<div id="home-cats"></div>

## 阅读约定

- **核心要点**：先看结论和边界，再看机制。
- **协议图与时序图**：点击可放大，明暗主题下都清晰。
- **例子**：可照着算或照着敲的命令与配置。
- **深化 / 进阶**：深化讲本页延伸，进阶讲边界条件与工程取舍。
- **自测题**：默认折叠；可标记掌握程度，按 1/3/7/14/30 天复习。
- 快捷键：<kbd>Ctrl</kbd> + <kbd>K</kbd> 或 <kbd>/</kbd> 打开全文搜索。
