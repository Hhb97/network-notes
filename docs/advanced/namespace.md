---
level: 深入
tags: [Network Namespace, veth, 容器网络, CNI, Linux Bridge]
summary: Linux 网络命名空间与容器网络：veth pair、网桥与路由如何实现容器隔离，以及为什么容器网络问题常出在 Namespace 边界。
---

# 网络命名空间与容器网络

> [!ABSTRACT] 一句话版本
> - Network Namespace 隔离的是网络协议栈：接口、路由表、iptables 规则都是独立的。
> - veth pair 像一根两端可插入不同 Namespace 的虚拟网线。
> - 容器网络本质是 Namespace + veth + 网桥/路由 + NAT 的组合。

## 一、Namespace 是什么

```bash
ip netns add ns1
ip netns exec ns1 ip addr
ip netns exec ns1 ip route
```

不同 Namespace 的接口与路由互不可见；这是容器网络隔离的基础。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：容器出网链路，每一步都对应一个 Namespace 边界">
<text class="ts" x="380" y="24" text-anchor="middle">容器网络问题的根因常在 Namespace 边界</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">容器 Namespace</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">eth0</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">veth pair</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">虚拟网线</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">网桥/路由</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">二层转发</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">iptables/NAT</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">SNAT/DNAT</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">外部网络</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">公网/集群</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">veth · 网桥 · 路由 · NAT · conntrack</text>
</svg>
<figcaption>图 1：容器出网链路，每一步都对应一个 Namespace 边界</figcaption>
</figure>

## 二、veth 与网桥

```bash
ip link add veth0 type veth peer name veth1
ip link set veth1 netns ns1
ip link set veth0 master br0
```

veth 两端分别在宿主与容器的 Namespace；网桥把它们连成二层网络。

## 三、出网与 DNAT

容器访问公网常经过：veth → 网桥 → 宿主转发 → SNAT（MASQUERADE）。

<figure class="fig">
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
</figure>

这条链路上每一跳都可能是故障点，但最容易被忽略的是 **conntrack**：MASQUERADE 依赖连接跟踪才能把回包还原到正确的容器，所以**每条连接都要在表里占一个条目**。

```bash
sysctl net.netfilter.nf_conntrack_count   # 当前条目数
sysctl net.netfilter.nf_conntrack_max     # 上限
dmesg | grep -i "conntrack table full"    # 满了会在这里报
```

> [!CAUTION] 表满的现象是「新连接随机失败」
> 已建立的连接不受影响，只有新连接建不起来，而且是随机的——这让它看起来像网络抖动而不是资源耗尽。大量短连接的容器环境要把 `nf_conntrack_count` 做成监控指标。

## 四、K8s 网络模型

Kubernetes 要求：Pod 之间无需 NAT 即可通信。常见实现：

- **Overlay（VXLAN）**：封装跨节点流量；
- **路由方案（BGP/Calico）**：Underlay 直接路由；
- **eBPF 方案**：绕过部分 iptables/kube-proxy 路径。

Service 的 ClusterIP 仍要经 NAT 或 eBPF 负载均衡。

## 例子：进容器命名空间抓包

容器里通常没有 `tcpdump`，装一个又会污染镜像。正确做法是**在宿主机上进它的网络命名空间**：

```bash
# 1 拿到容器的主进程 PID
PID=$(docker inspect -f '{{.State.Pid}}' my-container)

# 2 用宿主机的 tcpdump，在容器的网络命名空间里抓
sudo nsenter -t $PID -n tcpdump -i eth0 -nn port 8080
```

**关键是 `-n` 只进网络命名空间，不进挂载命名空间**——所以用的是宿主机的文件系统和二进制，容器里有没有 tcpdump 完全无关。

Kubernetes 下同理：

```bash
PID=$(crictl inspect --output go-template \
      --template '{{.info.pid}}' $CONTAINER_ID)
sudo nsenter -t $PID -n tcpdump -i eth0 -nn -w /tmp/pod.pcap
```

**其他几个常用的命名空间内命令：**

```bash
nsenter -t $PID -n ip addr          # 容器看到的网卡和地址
nsenter -t $PID -n ss -tanp         # 容器里的连接
nsenter -t $PID -n iptables -L -n   # 容器自己的规则（如果有）
nsenter -t $PID -n ip route         # 容器的路由表
```

还有一个更省事的办法，**从宿主机直接找到容器的 veth**：

```bash
# 容器内看 eth0 的 iflink
nsenter -t $PID -n cat /sys/class/net/eth0/iflink
# 输出比如 42

# 宿主机上找 ifindex 为 42 的网卡
ip link | grep '^42:'
# 42: vethabc123@if41 ...
```

**找到之后就可以在宿主机上直接 `tcpdump -i vethabc123`**，连 `nsenter` 都省了。这在需要长时间抓包、或者容器会反复重启的场景下更稳——**veth 的名字在容器生命周期内不变，而 PID 会变。**

## 深化：排查要从命名空间内开始

- 在容器 netns 里看 ip addr/route，而不是只看宿主。
- 检查 veth 两端是否 up、是否在正确网桥。
- 抓包要指定正确的接口，宿主 eth0 与容器 eth0 看到的包不同。

> [!TIP] MTU 仍重要
> Overlay 封装后 Pod MTU 要小于宿主 MTU，否则大包不通。

## 进阶：iptables 与 eBPF 路径

容器网络的转发路径，不同实现差别很大，而这直接影响规模上限：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：iptables 链式匹配与 eBPF 哈希查找在规模上的差异">
<text class="th" x="380" y="28" text-anchor="middle">服务数量涨上去之后，差别才显出来</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">iptables 模式</text>
<text class="ts" x="195" y="104" text-anchor="middle">每个服务每个后端一条规则</text>
<text class="ts" x="195" y="128" text-anchor="middle">匹配是顺着链一条条往下走</text>
<text class="ts" x="195" y="152" text-anchor="middle">规则数线性增长，延迟跟着涨</text>
<text class="ta" x="195" y="180" text-anchor="middle">几千个服务就有几万条规则</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">eBPF 模式</text>
<text class="ts" x="565" y="104" text-anchor="middle">服务和后端放在哈希表里</text>
<text class="ts" x="565" y="128" text-anchor="middle">一次查表就定位</text>
<text class="ts" x="565" y="152" text-anchor="middle">规模增长不影响单次查找</text>
<text class="ta" x="565" y="180" text-anchor="middle">还能绕过一部分协议栈</text>
<text class="ta" x="380" y="226" text-anchor="middle">小集群两者没区别，大集群差的不只是延迟，还有规则下发时间</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">几万条 iptables 规则全量刷新一次要几秒，期间转发会抖动</text>
</svg>
<figcaption>图 3：最后那句往往比转发延迟本身更致命</figcaption>
</figure>

**「规则下发时间」这件事值得单独讲。** iptables 的更新不是增量的——改一条规则，整张表要重新加载。规则到几万条时：

```text
一次全量刷新       几秒
Pod 频繁扩缩容     刷新排队，新 Pod 的流量要等好几秒才通
症状               「扩容了但新实例收不到流量」
```

三种模式的对比：

| 模式 | 查找复杂度 | 更新代价 | 适用规模 |
| --- | --- | --- | --- |
| iptables | 线性 | 全量刷新 | 几百个服务以内 |
| **IPVS** | **哈希，常数** | **增量更新** | **几千个服务** |
| eBPF | 哈希，常数 | 增量更新 map | 更大，且路径更短 |

**IPVS 是最容易切换的中间选项**：kube-proxy 改个启动参数就行，不用换 CNI。它解决了上面两个问题的大部分，代价很小。

eBPF 模式（比如 Cilium 的 kube-proxy replacement）额外的优势是**路径更短**：

```text
传统路径   网卡 → 协议栈 → iptables → 路由 → veth → 容器协议栈
eBPF 路径  网卡 → eBPF 程序直接改写目标并重定向 → 容器
```

**省掉的是宿主机侧的一整段协议栈处理。** 在东西向流量很大的集群里，这部分 CPU 占比能到个位数百分点——不算惊人，但对高密度部署是实打实的省。

**代价是调试变难**：`iptables -L` 看不到任何东西，排查要用 `cilium monitor` 这类专用工具，而且内核版本要求高。**这是又一次「性能换可观测性」的取舍**，和前面 XDP 那一页是同一个权衡。

## 常见坑

1. 只在宿主上排查容器网络
2. veth 一端 down 却期待通信
3. 忽略 conntrack 上限
4. MTU 不随 Overlay 调整
5. 以为 Service IP 是真实网卡地址

## 自测题

> [!QUESTION] Network Namespace 隔离了什么？
> 网络接口、路由表、iptables 规则与协议栈状态；不同 Namespace 互不可见。

> [!QUESTION] veth pair 的作用是什么？
> 一对虚拟网线，两端可放在不同 Namespace，用于连接容器与宿主网络。

> [!QUESTION] 容器访问公网通常经过什么路径？
> veth → 网桥 → 宿主转发 → SNAT/MASQUERADE → 外部网络。

> [!QUESTION] K8s 网络模型对 Pod 通信的要求是什么？
> Pod 之间无需 NAT 即可通信；跨节点可用 Overlay、BGP 路由或 eBPF 实现。
