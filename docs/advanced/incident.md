---
level: 深入
tags: [故障案例, 排障, 网络事故, 复盘, 时间线]
summary: 三个真实感的网络故障案例：大包不通、连接数暴涨与间歇性超时，按时间线拆解证据与根因。
---

# 网络故障案例与复盘方法

> [!ABSTRACT] 一句话版本
> - 故障复盘的价值不在「找到是谁改的」，而在把现象变成可复现的检测规则。
> - 每个案例都按时间线：现象 → 证据 → 假设 → 验证 → 根因 → 防复发。
> - 好报告要让下次值班的人能在 5 分钟内判断是不是同一个问题。

## 一、案例 A：小包通、大包不通

**现象**：VPN 上线后 HTTP 小请求正常，上传文件卡住。

**证据**：`ping -s 1472` 不通，`ping -s 1200` 通；抓包看到 ICMP Fragment Needed 被防火墙丢弃。

**根因**：隧道封装使有效 MTU 降到 1400，PMTUD 关键报文被拦截。

**修复**：隧道接口 MTU 设为 1360，并在出口做 MSS Clamping。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：故障复盘的标准闭环">
<text class="ts" x="380" y="24" text-anchor="middle">找到根因只是开始，防止复发才算结束</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">现象</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">用户可感知</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">证据</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">命令/抓包</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">假设</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">分层排查</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">验证</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">最小实验</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">复盘</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">防复发</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">时间线 · 证据 · 假设 · 验证 · 防复发</text>
</svg>
<figcaption>图 1：故障复盘的标准闭环</figcaption>
</figure>

## 二、案例 B：连接数暴涨

**现象**：服务 QPS 没变，但新建连接失败率上升。

**证据**：`ss -tan state syn-recv` 高位；conntrack count 逼近 max；dmesg 出现 table full。

**根因**：客户端超时时间从 5 s 改成 1 s，重连风暴 + conntrack 表满。

**修复**：客户端改回指数退避；调大 conntrack 上限并加告警。

## 三、案例 C：间歇性超时

**现象**：跨机房调用 P99 偶发从 20 ms 升到 2 s，每天几次。

**证据**：抓包发现同一 TCP 连接出现乱序与重传；ECMP 两路延迟不同；哈希变更后路径切换。

**根因**：ECMP 按连接哈希，但 NAT 改变端口后同一连接被分到不同路径。

**修复**：关闭该场景的端口重写，ECMP 改为按内层五元组哈希。

## 四、复盘模板

一份可用报告应包含：

- 时间线与影响范围；
- 关键指标截图与命令输出；
- 被排除的假设；
- 根因与直接修复；
- 防复发项（监控、告警、测试、文档）。

<figure class="fig">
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
</figure>

时间线不只是记叙，它能直接指出该改什么：

- **MTTD（发现耗时）长** → 问题在监控和告警。故障已经发生了十几分钟才有人知道，再快的处置也救不回来；
- **MTTR（恢复耗时）长** → 问题在预案和自动化。知道了却修得慢，说明缺可执行的回滚/切换手段。

> [!TIP] 「被排除的假设」是报告里最有价值的一段
> 它记录的是**走过的弯路**。下次同类现象出现时，这段能让人直接跳过那些已经验证过不是原因的方向——比根因本身更能节省时间。

## 例子：案例 A 的证据链

```text
14:02 VPN 上线
14:10 用户反馈上传卡住
14:12 ping -s 1472 失败 / ping -s 1200 成功
14:15 tcpdump 看到 ICMP frag-needed 被丢弃
14:25 隧道 MTU 1400 → 1360，MSS Clamping 开启
14:31 上传恢复
```

## 深化：排除假设也要记录

- 写下「我们查过什么、为什么排除」，能避免下次重复走弯路。
- 证据要带时间戳与环境信息，否则事后无法复现。
- 防复发项要有责任人与完成时间，否则报告只是文档。

> [!TIP] 故障演练
> 定期在预发环境注入同类故障，验证监控与预案是否有效。

## 进阶：把事故变成测试

每次事故都应沉淀为：

- 一条监控规则（能提前发现）；
- 一个回归用例（能复现症状）；
- 一条配置基线（防止手工漂移）。

如果事故复盘没有产出这三样，下次大概率还会以另一种形式重现。

## 常见坑

1. 只写「已修复」不写证据
2. 根因写成「网络抖动」
3. 没有记录被排除的假设
4. 防复发项无人跟进
5. 复盘时只看监控不看抓包

## 自测题

> [!QUESTION] 故障复盘的标准闭环是什么？
> 现象 → 证据 → 假设 → 验证 → 根因 → 防复发；每一步都要留下可复核记录。

> [!QUESTION] VPN 大包不通的常见根因是什么？
> 隧道封装降低有效 MTU，且 PMTUD 的 ICMP Too Big 被拦截。

> [!QUESTION] conntrack 表满通常由什么引发？
> 大量短连接、客户端重连风暴或超时过短导致条目堆积。

> [!QUESTION] 为什么复盘要记录被排除的假设？
> 避免下次重复排查，同时让后来者理解结论的确定性来源。
