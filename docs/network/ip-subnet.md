---
level: 基础
tags: [IP, 子网划分, CIDR, 掩码, VLSM]
summary: IP 地址、CIDR 与子网划分：从掩码算网络号、广播地址和可用主机数，理解为什么地址规划影响路由表规模。
---

# IP 协议与子网划分

> [!ABSTRACT] 一句话版本
> - IPv4 地址 32 位，CIDR 用「前缀长度」表示网络位；掩码只是前缀长度的另一种写法。
> - 网络号 = IP & 掩码；广播地址 = 网络号 | ~掩码；可用主机数 = 2^(32-前缀) - 2。
> - 子网划分的核心是在「地址数量」与「路由条目数」之间取平衡。

## 一、IP 首部关键字段

```text
版本(4) | IHL(4) | DSCP/ECN | 总长度 | ID | 标志 | 片偏移 | TTL | 协议 | 校验和 | 源IP | 目的IP
```

- **TTL**：每过一跳减 1，为 0 时丢弃并回 ICMP Time Exceeded；
- **协议号**：6=TCP，17=UDP，1=ICMP；
- **DF 位**：禁止分片，配合 PMTUD 使用。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：掩码把地址切成网络位与主机位">
<text class="ts" x="380" y="24" text-anchor="middle">CIDR 的前缀长度就是网络位个数</text>
<rect class="b1" x="25" y="68" width="135" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="135" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="135" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="630" y="68" width="105" height="46" rx="9"/>
<line class="l" x1="160" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="605" y1="91" x2="630" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="92" y="82" text-anchor="middle" dominant-baseline="middle">IP 地址</text>
<text class="ts" x="92" y="101" text-anchor="middle" dominant-baseline="middle">32 bit</text>
<text class="ts" x="252" y="82" text-anchor="middle" dominant-baseline="middle">& 掩码</text>
<text class="ts" x="252" y="101" text-anchor="middle" dominant-baseline="middle">提取网络位</text>
<text class="ts" x="412" y="82" text-anchor="middle" dominant-baseline="middle">网络号</text>
<text class="ts" x="412" y="101" text-anchor="middle" dominant-baseline="middle">标识网段</text>
<text class="ts" x="555" y="82" text-anchor="middle" dominant-baseline="middle">主机位</text>
<text class="ts" x="555" y="101" text-anchor="middle" dominant-baseline="middle">标识主机</text>
<text class="ts" x="682" y="82" text-anchor="middle" dominant-baseline="middle">广播地址</text>
<text class="ts" x="682" y="101" text-anchor="middle" dominant-baseline="middle">主机位全 1</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">网络号 = IP & 掩码 · 广播 = 网络号 | 反掩码</text>
</svg>
<figcaption>图 1：掩码把地址切成网络位与主机位</figcaption>
</figure>

## 二、CIDR 与掩码

| 前缀 | 掩码 | 每个子网主机数 |
| --- | --- | --- |
| /24 | 255.255.255.0 | 254 |
| /25 | 255.255.255.128 | 126 |
| /26 | 255.255.255.192 | 62 |
| /30 | 255.255.255.252 | 2（常用于点对点） |

`/31` 有时用于点对点链路（RFC 3021），不再保留网络号与广播号。

## 三、子网划分例子

把 `192.168.10.0/24` 分成 4 个 /26：

```text
192.168.10.0/26   范围 .1 - .62    广播 .63
192.168.10.64/26  范围 .65 - .126  广播 .127
192.168.10.128/26 范围 .129 - .190 广播 .191
192.168.10.192/26 范围 .193 - .254 广播 .255
```

<figure class="fig">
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
</figure>

看二进制就很清楚：`/24` 的最后一段原本 8 位全是主机位，切成 `/26` 相当于**从主机位里借 2 位当网络位**，2 位能表示 4 个子网，剩下 6 位做主机位，每个子网 `2^6 - 2 = 62` 个可用地址。

> [!TIP] 别把网络号或广播地址配给主机
> 这是最常被忽略的低级错误，会导致部分设备无法通信。

## 四、私有地址与 NAT

RFC 1918 私有段：`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`。

私有地址在公网不可路由，出网要经过 NAT。地址规划时给每段留出余量，避免后期重新编号。

## 例子：快速手算

把 `192.168.10.0/24` 划成四个子网：

```text
/24 借两位 → /26，每个子网 64 个地址、62 个可用

192.168.10.0/26     可用 .1   ~ .62    广播 .63
192.168.10.64/26    可用 .65  ~ .126   广播 .127
192.168.10.128/26   可用 .129 ~ .190   广播 .191
192.168.10.192/26   可用 .193 ~ .254   广播 .255
```

**两个手算技巧：**

```text
块大小 = 256 - 掩码最后一个非零段
  /26 → 掩码 255.255.255.192 → 块大小 = 256 - 192 = 64
  /28 → 掩码 255.255.255.240 → 块大小 = 256 - 240 = 16

子网地址一定是块大小的整数倍
  /26 的合法网络号只能是 .0 .64 .128 .192
  写成 192.168.10.100/26 是错的，它属于 .64 那个子网
```

**变长子网划分（VLSM）按需求从大到小排：**

```text
需求：A 部门 100 台、B 部门 50 台、C 部门 20 台、三条点对点链路

A 需要 100 → /25（126 可用）→ 192.168.10.0/25
B 需要  50 → /26（ 62 可用）→ 192.168.10.128/26
C 需要  20 → /27（ 30 可用）→ 192.168.10.192/27
链路各 2 台 → /30（  2 可用）→ .224/30、.228/30、.232/30
```

**必须从大到小分配**，否则会出现「剩下的空间够但边界对不齐」。比如先分了一个 /27 在 .0，那 /25 就只能从 .128 开始，而 .128 之后只剩 128 个地址——刚好够，但一点余量都没有了。

## 深化：VLSM 的价值

- 不同部门主机数不同，用不同长度的网段能减少地址浪费。
- 规划时先分大块再分小块，避免地址重叠与路由无法聚合。
- 地址连续才能做路由聚合，减少核心路由表条目。

> [!TIP] 地址规划是长期资产
> 网段一旦分配，改起来牵动 DHCP、防火墙、监控和文档；宁可先留余量。

## 进阶：路由聚合的条件

四条路由能不能合成一条，有两个硬条件，缺一不可：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：路由聚合要求地址块连续且起始边界对齐">
<text class="th" x="380" y="28" text-anchor="middle">聚合要同时满足两条，差一条都不行</text>
<rect class="b2" x="30" y="56" width="330" height="128" rx="10"/>
<text class="th" x="195" y="78" text-anchor="middle">可以聚合</text>
<text class="ts" x="195" y="106" text-anchor="middle">10.1.0.0/24 到 10.1.3.0/24</text>
<text class="ts" x="195" y="130" text-anchor="middle">四块连续，起点 10.1.0.0 是 4 的倍数</text>
<text class="ta" x="195" y="160" text-anchor="middle">合成 10.1.0.0/22</text>
<rect class="b4" x="400" y="56" width="330" height="128" rx="10"/>
<text class="th" x="565" y="78" text-anchor="middle">不能聚合</text>
<text class="ts" x="565" y="106" text-anchor="middle">10.1.1.0/24 到 10.1.4.0/24</text>
<text class="ts" x="565" y="130" text-anchor="middle">虽然连续，但起点 10.1.1.0 不对齐</text>
<text class="ta" x="565" y="160" text-anchor="middle">合成会多包含别人的地址</text>
<text class="ta" x="380" y="206" text-anchor="middle">对齐的意思是：起始地址必须是块大小的整数倍</text>
<rect class="bg" x="40" y="220" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">所以地址规划要在部署之前做，事后很难补救</text>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">随手分出去的网段，几年后就聚合不起来了</text>
</svg>
<figcaption>图 3：右边那种强行聚合，会把别人的地址也宣告成自己的</figcaption>
</figure>

**聚合的价值是路由表规模。** 一台核心路由器如果每个 /24 都单独一条，几千个网段就是几千条路由；聚合成 /22 之后只剩几百条。这直接影响：

- **查找速度**：表项少，最长前缀匹配快。
- **收敛时间**：拓扑变化时要重算的条目少。
- **内存**：路由器的转发表（FIB）通常在昂贵的 TCAM 里，容量有限。

**互联网骨干上这件事更要命。** 全球 BGP 路由表已经超过 90 万条，每条都要进 TCAM。设备的 TCAM 容量一旦不够，要么丢路由要么崩溃——**几年前就因为路由表突破 51.2 万条，让一批老设备集体出过事**。

所以 RIR 分配地址时会尽量给连续块，而运营商也被鼓励聚合后再宣告。**这是一个「每个人多做一点，所有人都受益」的典型例子**——而它的前提恰恰是上图那两个几何条件。

## 常见坑

1. 把网络号当主机地址
2. 掩码写反导致跨网段误判
3. 私有地址直接出现在公网路由
4. 地址不连续导致无法聚合
5. 忽略 IPv4 地址耗尽问题

## 自测题

> [!QUESTION] CIDR 中 /26 的掩码和可用主机数是多少？
> 掩码 255.255.255.192，可用主机 62 个（2^6 - 2）。

> [!QUESTION] 网络号与广播地址怎么算？
> 网络号 = IP & 掩码；广播地址 = 网络号 | (~掩码)。

> [!QUESTION] TTL 字段的作用是什么？
> 每经过一跳减一，到 0 时丢弃并回 ICMP 超时，防止路由环路中的包无限转发。

> [!QUESTION] RFC 1918 私有地址段有哪些？
> 10.0.0.0/8、172.16.0.0/12、192.168.0.0/16；公网不可路由，需 NAT。
