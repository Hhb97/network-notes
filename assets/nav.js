// 计算机网络笔记目录：按「分层 → 网络层 → 传输层 → 应用层 → 安全与工程」组织
window.NAV = [
  {
    id: 'overview', title: '从这里开始', desc: '先建立分层地图和工具箱：协议栈怎么分工、用什么命令和抓包工具观察',
    children: [
      { title: '入门', children: [
        { title: '学习路线与工具准备', path: 'overview/roadmap' },
        { title: '计算机网络分层地图', path: 'overview/layers' }
      ]}
    ]
  },
  {
    id: 'physical', title: '链路与物理层', desc: '从信号与编码到以太网、交换机与 VLAN，理解比特怎么变成帧',
    children: [
      { title: '底层基础', children: [
        { title: '物理层：信号、编码与带宽', path: 'physical/signal' },
        { title: '以太网与交换机', path: 'physical/ethernet' }
      ]}
    ]
  },
  {
    id: 'network', title: '网络层', desc: 'IP、子网、路由、ARP/ICMP 与 IPv6：包怎么找到下一跳',
    children: [
      { title: '地址与转发', children: [
        { title: 'IP 协议与子网划分', path: 'network/ip-subnet' },
        { title: '路由与转发：从路由表到下一跳', path: 'network/routing' }
      ]},
      { title: '协议与诊断', children: [
        { title: 'ICMP、ARP 与网络诊断', path: 'network/diagnostics' },
        { title: 'IPv6 与过渡技术', path: 'network/ipv6' }
      ]},
      { title: '路由进阶', children: [
        { title: 'BGP 与自治系统', path: 'network/bgp' },
        { title: 'OSPF 与链路状态路由', path: 'network/ospf' },
        { title: 'Anycast、CDN 与 DNS 调度', path: 'network/anycast' }
      ]}
    ]
  },
  {
    id: 'transport', title: '传输层', desc: 'UDP、TCP 状态机、可靠传输与拥塞控制，以及 Socket 缓冲区的真实行为',
    children: [
      { title: '两种协议', children: [
        { title: 'UDP：简单与适用场景', path: 'transport/udp' },
        { title: 'TCP 连接管理与状态机', path: 'transport/tcp-connection' }
      ]},
      { title: '机制与编程', children: [
        { title: 'TCP 可靠传输、流量控制与拥塞控制', path: 'transport/tcp-control' },
        { title: 'Socket 编程与内核缓冲', path: 'transport/socket' }
      ]},
      { title: '新一代传输', children: [
        { title: 'QUIC 与 HTTP/3', path: 'transport/quic' },
        { title: 'MPTCP 与多路径传输', path: 'transport/multipath' }
      ]}
    ]
  },
  {
    id: 'application', title: '应用层', desc: 'DNS、HTTP、HTTPS 与 WebSocket：把网络能力变成应用协议',
    children: [
      { title: 'Web 协议', children: [
        { title: 'DNS：解析、缓存与劫持', path: 'application/dns' },
        { title: 'HTTP/1.1 与 HTTP/2', path: 'application/http' },
        { title: 'HTTPS 与证书体系', path: 'application/https' }
      ]},
      { title: '长连接与 RPC', children: [
        { title: 'WebSocket、长连接与推送', path: 'application/websocket' },
        { title: 'gRPC 与 HTTP/2 流控', path: 'application/grpc' }
      ]}
    ]
  },
  {
    id: 'security', title: '网络安全', desc: 'NAT、防火墙、常见攻击与零信任：边界怎么划、流量怎么隔离',
    children: [
      { title: '边界防护', children: [
        { title: 'NAT 与防火墙', path: 'security/nat-firewall' },
        { title: '常见网络攻击与防护', path: 'security/attacks' },
        { title: '零信任与 VPN 基础', path: 'security/vpn' },
        { title: '零信任架构落地', path: 'security/zero-trust-deep' }
      ]}
    ]
  },
  {
    id: 'perf', title: '性能与排障', desc: '指标、BDP、抓包与故障定位：把「网络慢」变成可测量的量',
    children: [
      { title: '测量与诊断', children: [
        { title: '网络性能指标与测量', path: 'perf/metrics' },
        { title: '带宽时延积与缓冲膨胀', path: 'perf/bdp' },
        { title: '抓包与故障定位', path: 'perf/tcpdump' }
      ]},
      { title: '深度观测', children: [
        { title: 'eBPF 与网络观测', path: 'perf/ebpf' },
        { title: 'QoS 与队列调度', path: 'perf/qos' }
      ]}
    ]
  },
  {
    id: 'advanced', title: '深入与工程', desc: '数据中心网络、Overlay 与内核参数：把协议知识落到真实系统',
    children: [
      { title: '工程实践', children: [
        { title: '数据中心网络与 Overlay', path: 'advanced/datacenter' },
        { title: '网络编程调优与内核参数', path: 'advanced/tuning' },
        { title: 'SD-WAN 与分支组网', path: 'advanced/sdwan' },
        { title: '网络命名空间与容器网络', path: 'advanced/namespace' },
        { title: '网络故障案例与复盘方法', path: 'advanced/incident' }
      ]}
    ]
  }
];
