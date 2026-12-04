# Network Notes · 计算机网络学习笔记

在线阅读：https://hhb97.github.io/network-notes/

面向开发者与学生：用现象理解协议，每篇配协议图、数值例子、常见坑与自测题。纯静态，无构建步骤。

共 **4 个顶部标签 / 8 个分类 / 36 篇**。

## 目录

| 顶部标签 | 分类（篇数） | 解决什么 |
| --- | --- | --- |
| **入门与链路** | 从这里开始（2）、链路与物理层（2） | 学习路线、分层模型、信号编码、以太网与交换 |
| **网络与路由** | 网络层（7） | IP 子网、路由转发、ARP/ICMP 诊断、IPv6、BGP、OSPF、Anycast |
| **传输与应用** | 传输层（6）、应用层（5） | UDP、TCP、Socket、QUIC、MPTCP、DNS、HTTP、HTTPS、WebSocket、gRPC |
| **安全与工程** | 网络安全（4）、性能与排障（5）、深入与工程（5） | NAT、攻击、VPN、零信任、指标、BDP、抓包、eBPF、QoS、数据中心、容器网络、故障复盘 |

每篇包含：front matter、核心要点、协议图或时序图、对比表格、**可照着做的「例子」**、**页专属的「深化」与「进阶」**、常见坑、页尾自测题。自测题支持掌握度跟踪，按 1 / 3 / 7 / 14 / 30 天复习，进度只存本地。

## 工具链

```bash
python tools/gen_overview_physical.py  # 入门 + 链路
python tools/gen_network.py            # 网络层
python tools/gen_transport.py          # 传输层
python tools/gen_application.py        # 应用层
python tools/gen_security_perf.py      # 安全 + 性能
python tools/gen_advanced.py           # 深入与工程
python tools/gen_extra_network.py      # BGP / OSPF / Anycast / SD-WAN
python tools/gen_extra_transport.py    # QUIC / MPTCP / gRPC / 零信任
python tools/gen_extra_perf.py         # eBPF / QoS / 容器网络 / 故障复盘
python tools/build_index.py            # 搜索索引
python tools/check.py                  # 内容校验
python tools/svgcheck.py               # SVG 排版检查
```

页面由 `tools/pagegen.py` 统一生成骨架，SVG 只使用 CSS 类着色，随明暗主题变化。

## 本地预览

```bash
python -m http.server 8000
```

打开 http://localhost:8000 。

## 新增笔记

1. 在 `docs/<分类>/` 下新建 `.md`，front matter 含 `level` / `tags` / `summary`；
2. 在 `assets/nav.js` 登记 `{ title: '标题', path: '分类/文件名' }`；新分类还要在 `assets/app.js` 的 `TAB_GROUPS` 挂载；
3. 页尾必须有 `## 深化：……`、`## 进阶：……`、`## 常见坑`、`## 自测题`，每页至少 1 张 `<figure class="fig">`；
4. 运行 `python tools/build_index.py && python tools/check.py && python tools/svgcheck.py`。

写作原则：**准确性优先**。协议字段、参数默认值与命令行为以 RFC 和所用系统版本为准；文中代码与配置用于说明机制。
