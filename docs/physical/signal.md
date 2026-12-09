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

```text
带宽 B = 3 kHz，信噪比 S/N = 30 dB = 1000

C = 3000 × log2(1 + 1000) ≈ 3000 × 9.97 ≈ 29.9 kbps
```

若实际调制只支持 4 电平，奈奎斯特上限为：

```text
C = 2 × 3000 × log2(4) = 12 kbps
```

实际速率受限于两者中较小的一个。

## 深化： copper 与光纤的差异

- 双绞线便宜、易受电磁干扰，距离通常 100 米级；
- 光纤带宽高、抗干扰、距离远，但施工与接口成本更高；
- 介质选择往往由距离与环境决定，而不是理论带宽。

> [!TIP] 理论带宽不是实测吞吐
> 协议开销、半双工、冲突与上层拥塞都会让实际速率低于理论值。

## 进阶：信道容量与编码增益

现代通信通过纠错编码逼近香农极限：发送端加入冗余，接收端用算法恢复错误比特。

- 编码率越高（冗余越少），有效速率越高，但抗噪能力越差；
- Wi-Fi 和 4G/5G 会根据信道质量动态选择调制阶数与编码率；
- 信号差时速率自动下降，这正是「满格信号但网速变慢」的原因之一。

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
