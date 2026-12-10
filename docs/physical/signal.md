---
level: 基础
tags: [物理层, 编码, 带宽, 信道, 奈奎斯特, 香农]
summary: 物理层 basics：数字信号如何变成线路上的电压或光信号，码元速率、比特率、带宽与奈奎斯特/香农极限。
---

# 物理层：信号、编码与带宽

> [!ABSTRACT] 一句话版本
> - 物理层关心的是「 bit 怎么在线路上传输」：电压、光强、调制与时钟。
> - 码元速率（Baud）与比特率（bps）不同：一个码元可以携带多个 bit。
> - 香农极限给出信道容量上界：`C = B log2(1+S/N)`。

## 一、数字信号与编码

常见线路编码：

- **NRZ**：高电平表示 1，低表示 0；简单但有直流分量与同步问题；
- **曼彻斯特编码**：每位中间跳变，自带时钟，以太网常用；
- **差分曼彻斯特**：以位开始处是否跳变表示 0/1，抗干扰更好。

编码的目标是：可可靠识别、自带时钟、减少直流分量。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从比特到物理信号的链路，编码决定同步与抗干扰能力">
<text class="ts" x="380" y="24" text-anchor="middle">物理层不关心语义，只关心可靠传输 bit</text>
<rect class="b1" x="25" y="70" width="150" height="46" rx="9"/>
<rect class="b2" x="205" y="70" width="150" height="46" rx="9"/>
<rect class="b3" x="385" y="70" width="150" height="46" rx="9"/>
<rect class="b5" x="565" y="70" width="170" height="46" rx="9"/>
<line class="l" x1="175" y1="93" x2="205" y2="93" marker-end="url(#arr)"/>
<line class="l" x1="355" y1="93" x2="385" y2="93" marker-end="url(#arr)"/>
<line class="l" x1="535" y1="93" x2="565" y2="93" marker-end="url(#arr)"/>
<text class="ts" x="100" y="84" text-anchor="middle" dominant-baseline="middle">比特流</text>
<text class="ts" x="100" y="103" text-anchor="middle" dominant-baseline="middle">0/1 序列</text>
<text class="ts" x="280" y="84" text-anchor="middle" dominant-baseline="middle">线路编码</text>
<text class="ts" x="280" y="103" text-anchor="middle" dominant-baseline="middle">曼彻斯特/NRZ</text>
<text class="ts" x="460" y="84" text-anchor="middle" dominant-baseline="middle">调制</text>
<text class="ts" x="460" y="103" text-anchor="middle" dominant-baseline="middle">电平/光强</text>
<text class="ts" x="650" y="84" text-anchor="middle" dominant-baseline="middle">物理介质</text>
<text class="ts" x="650" y="103" text-anchor="middle" dominant-baseline="middle">双绞线/光纤</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">Baud ≠ bps · 香农给上限 · 衰减与噪声造成误码</text>
</svg>
<figcaption>图 1：从比特到物理信号的链路，编码决定同步与抗干扰能力</figcaption>
</figure>

## 二、比特率与码元速率

```text
比特率 R = 码元速率 B × 每个码元携带的 bit 数
```

若采用 4 电平调制（每个码元 2 bit），码元速率 1 Mbaud 对应 2 Mbps。

> [!NOTE] 别把带宽单位搞混
> 运营商说的 100 Mbps 是比特率；示波器上的 100 MHz 是模拟带宽，两者不是一回事。

## 三、两个极限公式

- **奈奎斯特**（无码间串扰）：`C = 2B log2(M)`，M 为码元种类数；
- **香农**（有噪声）：`C = B log2(1 + S/N)`。

<figure class="fig">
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
</figure>

两个公式管的是不同的事：**奈奎斯特**假设没有噪声，上限只由带宽和码元级数决定——理论上把 M 提到足够大，速率可以无限高；**香农**把噪声算进来，给出了现实中无法突破的天花板。

所以实际速率取两者中**更小**的那个。这也解释了为什么不能靠无限提高调制阶数来提速：码元级数越多，相邻电平越接近，一点噪声就会让接收端判错。

香农给出的是理论上限，真实系统还要扣掉编码冗余与协议开销。

## 四、误码从哪来

- 衰减：距离越长信号越弱；
- 串扰：相邻线缆互相干扰；
- 噪声：电磁干扰改变电平；
- 码间串扰：码元太窄，前后重叠。

物理层用编码、屏蔽、均衡与纠错来对抗这些问题。

## 例子：算一个信道容量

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

## 深化： copper 与光纤的差异

- 双绞线便宜、易受电磁干扰，距离通常 100 米级；
- 光纤带宽高、抗干扰、距离远，但施工与接口成本更高；
- 介质选择往往由距离与环境决定，而不是理论带宽。

> [!TIP] 理论带宽不是实测吞吐
> 协议开销、半双工、冲突与上层拥塞都会让实际速率低于理论值。

## 进阶：信道容量与编码增益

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

## 常见坑

1. 把 MHz 与 Mbps 混为一谈
2. 认为编码只影响速度不影响同步
3. 忽略线缆长度限制
4. 把香农极限当成可达速率
5. 在强干扰环境用非屏蔽线跑长距离

## 自测题

> [!QUESTION] 码元速率与比特率的关系是什么？
> 比特率 = 码元速率 × 每码元携带的 bit 数；4 电平调制时一个码元携带 2 bit。

> [!QUESTION] 曼彻斯特编码为什么常用？
> 每位中间有跳变，自带时钟信息，便于接收端同步。

> [!QUESTION] 香农公式是什么？
> C = B log2(1 + S/N)，给出有噪声信道的容量上界。

> [!QUESTION] 物理层误码主要来自哪里？
> 衰减、串扰、噪声与码间串扰；通过编码、屏蔽、均衡和纠错来缓解。
