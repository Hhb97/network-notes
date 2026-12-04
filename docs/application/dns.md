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

TTL 决定缓存时间。改 IP 前应提前降低 TTL，改完再恢复，避免旧 IP 继续被访问。

```bash
dig example.com +noall +answer
dig example.com A @8.8.8.8
dig +trace example.com
```

## 四、劫持与污染

- 本地 hosts 被改；
- 递归解析器返回错误 IP；
- 中间网络伪造 UDP 响应（DNS 污染）；
- 域名过期被抢注。

验证方法：对不同递归服务器查询同一域名，比较结果。

## 例子：交叉验证解析

```bash
dig example.com A +short
dig example.com A @1.1.1.1 +short
dig example.com A @8.8.8.8 +short
dig +trace example.com
cat /etc/hosts   # Windows: C:\Windows\System32\drivers\etc\hosts
```

若只有某个递归服务器返回异常 IP，问题多半在该解析器或其上游。

## 深化：DNS 是应用层的第一跳

- HTTP 之前先 DNS；DNS 慢会表现为「首次访问慢」。
- 连接池与长连接能摊薄 DNS 成本。
- 客户端 DNS 缓存与系统缓存可能同时存在，排查要看具体层级。

> [!TIP] 安全 DNS
> DoH/DoT 加密查询内容，但会带来延迟与运维可见性下降，企业环境要权衡。

## 进阶：DNS 负载均衡与故障转移

很多服务用 DNS 返回多个 A 记录实现简单负载均衡。要注意：

- 客户端与递归解析器都会缓存，故障切换受 TTL 限制；
- 多个 IP 并不能按请求粒度精确调度；
- 单个 IP 故障时，只能依赖客户端重试或健康检查更新 DNS。

更精细的流量调度通常交给 CDN 或 Anycast，DNS 只做粗粒度入口。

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
