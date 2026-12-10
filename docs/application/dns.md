---
level: 基础
tags: [DNS, 域名解析, 缓存, TTL, 劫持]
summary: DNS 解析流程、记录类型、缓存与 TTL，以及污染/劫持的常见表现与验证命令。
---

# DNS：解析、缓存与劫持

> [!ABSTRACT] 一句话版本
> - DNS 是分布式层次数据库：根 → 顶级域 → 权威域，本地递归解析器负责代查。
> - 缓存由 TTL 控制；改 DNS 后「有的地方生效有的不生效」通常是缓存造成。
> - DNS 不加密（DoH/DoT 除外），存在劫持与污染风险。

## 一、解析流程

浏览器 → 本地 hosts / 系统缓存 → 递归解析器 → 根 DNS → TLD DNS → 权威 DNS。

递归解析器拿到结果后按 TTL 缓存，再返回给客户端。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：一次递归查询的路径，缓存可能在任意一层命中">
<text class="ts" x="380" y="24" text-anchor="middle">DNS 是分布式的，结果取决于「谁在查」</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">客户端</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">查询域名</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">递归解析器</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">缓存/代查</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">根 DNS</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">指向 TLD</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">权威 DNS</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">返回记录</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">结果</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">按 TTL 缓存</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">TTL 控制缓存 · CNAME 有排他性 · 多解析器交叉验证</text>
</svg>
<figcaption>图 1：一次递归查询的路径，缓存可能在任意一层命中</figcaption>
</figure>

## 二、常见记录

| 类型 | 用途 |
| --- | --- |
| A / AAAA | 域名 → IPv4 / IPv6 |
| CNAME | 别名指向另一个域名 |
| MX | 邮件服务器 |
| TXT | 文本信息（SPF、验证） |
| NS | 权威服务器 |

> [!NOTE] CNAME 不能与其他记录共存
> 同一主机名有 CNAME 时不能再有 A 记录，这是常见配置错误。

## 三、TTL 与发布

TTL 决定缓存时间。**改 IP 前必须提前降低 TTL**，改完再恢复——否则切换后最长还要等一个旧 TTL 的时长。

<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：改 IP 前先降低 TTL，改完再恢复的发布时序">
<text class="th" x="380" y="34" text-anchor="middle">改 IP 前要先降 TTL</text>
<rect class="b1" x="40" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="120" y="76" text-anchor="middle" dominant-baseline="middle">T-2h</text>
<text class="ts" x="120" y="96" text-anchor="middle" dominant-baseline="middle">TTL 3600 → 60</text>
<line class="l" x1="200" y1="83" x2="215" y2="83" marker-end="url(#arr)"/>
<rect class="b2" x="215" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="295" y="76" text-anchor="middle" dominant-baseline="middle">T-1h</text>
<text class="ts" x="295" y="96" text-anchor="middle" dominant-baseline="middle">等旧 TTL 过期</text>
<line class="l" x1="375" y1="83" x2="390" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="390" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="470" y="76" text-anchor="middle" dominant-baseline="middle">T</text>
<text class="ts" x="470" y="96" text-anchor="middle" dominant-baseline="middle">改 A 记录</text>
<line class="l" x1="550" y1="83" x2="565" y2="83" marker-end="url(#arr)"/>
<rect class="b2" x="565" y="60" width="170" height="46" rx="9"/>
<text class="tb" x="650" y="76" text-anchor="middle" dominant-baseline="middle">T+1h</text>
<text class="ts" x="650" y="96" text-anchor="middle" dominant-baseline="middle">TTL 恢复 3600</text>
<text class="ta" x="380" y="142" text-anchor="middle">不提前降 TTL，改完最长还要等 3600 秒才全量生效</text>
<rect class="bg" x="40" y="160" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="180" text-anchor="middle" dominant-baseline="middle">浏览器、操作系统、递归解析器各有一层缓存，都按 TTL 计时</text>
<text class="ts" x="380" y="202" text-anchor="middle" dominant-baseline="middle">所以「改完立刻不生效」不是故障，是还没过期</text>
</svg>
<figcaption>图 2：TTL 是提前量，不是改完才开始算的等待时间</figcaption>
</figure>

```bash
dig example.com +noall +answer      # 看记录和剩余 TTL
dig example.com A @8.8.8.8          # 指定递归服务器，绕过本地缓存
dig +trace example.com              # 从根开始逐级解析，定位是哪一层返回的
```

> [!TIP] 「改完不生效」先看 TTL 剩多少
> `dig` 返回的 TTL 是**递归服务器上这条记录的剩余秒数**，每查一次都会变小。它归零之前，这台递归服务器不会去问权威——换一台递归服务器查，结果可能完全不同。

## 四、劫持与污染

- 本地 hosts 被改；
- 递归解析器返回错误 IP；
- 中间网络伪造 UDP 响应（DNS 污染）；
- 域名过期被抢注。

验证方法：对不同递归服务器查询同一域名，比较结果。

## 例子：交叉验证解析

怀疑 DNS 有问题时，三个地方分别查一次，看结果一不一致：

```bash
# 1 本机当前用的解析器
dig example.com A +short

# 2 绕过本地缓存，直接问公共 DNS
dig @8.8.8.8 example.com A +short

# 3 直接问权威服务器，拿到的是「真相」
dig @$(dig example.com NS +short | head -1) example.com A +short
```

三个结果对照着看：

| 情况 | 说明 |
| --- | --- |
| 三个一致 | 解析没问题，去查别的层 |
| 1 和 2、3 不同 | 本地缓存或本地解析器有问题 |
| 1、2 和 3 不同 | 递归解析器缓存了旧记录，等 TTL 过期 |
| 3 本身就是错的 | 权威服务器上的记录改错了 |

**看 TTL 能知道还要等多久：**

```bash
dig example.com A | grep -A1 'ANSWER SECTION'
# example.com.  243  IN  A  93.184.216.34
#               ↑ 这条记录在缓存里还能活 243 秒
```

**这个数每次查都在减小**，减到 0 时解析器会去重新查。所以「改了 DNS 但没生效」的等待时间，上限就是记录原本的 TTL。

一个常被忽略的点：**TTL 是从权威服务器返回时开始算的，不是从你改记录时算的**。如果某个递归解析器在你改记录前一秒刚缓存了一份 TTL 3600 的记录，它会再用整整一小时——**所以计划内的切换要提前把 TTL 调小，比如提前一天改成 60 秒**。

## 深化：DNS 是应用层的第一跳

- HTTP 之前先 DNS；DNS 慢会表现为「首次访问慢」。
- 连接池与长连接能摊薄 DNS 成本。
- 客户端 DNS 缓存与系统缓存可能同时存在，排查要看具体层级。

> [!TIP] 安全 DNS
> DoH/DoT 加密查询内容，但会带来延迟与运维可见性下降，企业环境要权衡。

## 进阶：DNS 负载均衡与故障转移

用 DNS 做故障转移，切换窗口比想象中长得多：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：DNS 故障转移的实际生效时间由多段叠加">
<text class="th" x="380" y="28" text-anchor="middle">改完 DNS 到流量真的切走，中间有四段</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">① 健康检查发现</text>
<rect class="b1" x="190" y="62" width="80" height="26" rx="5"/>
<text class="ts" x="282" y="76" dominant-baseline="middle">30 秒，三次检查失败才判定</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">② 权威记录更新</text>
<rect class="b2" x="190" y="98" width="30" height="26" rx="5"/>
<text class="ts" x="232" y="112" dominant-baseline="middle">几秒</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">③ 递归解析器缓存过期</text>
<rect class="b4" x="190" y="134" width="380" height="26" rx="5"/>
<text class="ts" x="582" y="148" dominant-baseline="middle">最长等一个 TTL</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">④ 客户端自己的缓存</text>
<rect class="b4" x="190" y="170" width="240" height="26" rx="5"/>
<text class="ts" x="442" y="184" dominant-baseline="middle">浏览器和系统各有一层，不一定守 TTL</text>
<text class="ta" x="380" y="220" text-anchor="middle">第三和第四段不受你控制，这才是 DNS 切换慢的原因</text>
<rect class="bg" x="40" y="234" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="251" text-anchor="middle" dominant-baseline="middle">所以要秒级切换，就不能只靠 DNS，要在它前面加一层</text>
</svg>
<figcaption>图 3：前两段你能优化，后两段只能等——而它们是大头</figcaption>
</figure>

**第四段最不讲道理。** 浏览器有自己的 DNS 缓存（Chrome 默认约 60 秒），Java 的默认 JVM 缓存更极端——老版本里 `networkaddress.cache.ttl` 默认是永久缓存，意味着**进程不重启就永远用旧 IP**。这是用 DNS 做故障转移时最常见的翻车点。

所以 DNS 的定位应该是：

| 用途 | 合适吗 |
| --- | --- |
| 跨地域调度（按地理位置返回不同 IP） | **合适**，本来就是分钟级的事 |
| 灰度发布（按权重返回） | 勉强，粒度粗、生效慢 |
| **秒级故障转移** | **不合适** |

秒级切换要靠别的机制：**浮动 IP（同一个 IP 在两台机器间漂移）、BGP Anycast（撤销路由宣告）、或者客户端侧重试多个 IP**。

**最后那一条其实最便宜**：DNS 返回多个 A 记录，客户端连不上第一个就立刻试第二个。这是 Happy Eyeballs 的思路，很多 HTTP 客户端库已经内置了——**它把故障转移从「等 DNS」变成了「连接失败后几百毫秒」**。

## 常见坑

1. 改记录前不降低 TTL
2. 同一主机名同时配 CNAME 和 A
3. 只用一个递归服务器验证解析
4. 忽略 hosts 文件的影响
5. 认为 DNS 返回 IP 就一定可达

## 自测题

> [!QUESTION] DNS 解析的基本流程是什么？
> 客户端查本地缓存与 hosts，再问递归解析器；递归解析器依次查根、TLD 与权威服务器。

> [!QUESTION] TTL 的作用是什么？
> 控制 DNS 结果在各级缓存中的有效期；改 IP 前应先降低 TTL。

> [!QUESTION] CNAME 记录有什么限制？
> 同一主机名有 CNAME 时不能再有其他记录（如 A 记录）。

> [!QUESTION] 如何验证 DNS 是否被劫持？
> 向不同递归服务器查询同一域名并比较结果，同时检查本地 hosts 与缓存。
