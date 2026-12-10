---
level: 深入
tags: [零信任, 微分段, mTLS, 身份, 策略引擎]
summary: 零信任落地：服务身份、mTLS、微分段与策略引擎，理解为什么「内网可信」假设不再成立。
---

# 零信任架构落地

> [!ABSTRACT] 一句话版本
> - 零信任不是某个产品，而是一组原则：默认不信任、显式验证、最小权限、持续评估。
> - 服务身份取代网络位置成为授权依据；mTLS 是常见实现方式。
> - 微分段把网络切成细粒度边界，限制横向移动。

## 一、从网络位置到身份

传统模型：内网 IP 可信 → 防火墙放行整个网段。
零信任模型：每次访问验证「谁在访问、访问什么、设备状态如何」，与来源 IP 无关。

服务身份通常来自证书、SPIFFE ID 或平台签发的令牌。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：零信任把授权依据从 IP 换成身份与策略">
<text class="ts" x="380" y="24" text-anchor="middle">零信任不是不信任网络，而是不依赖网络</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">工作负载</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">身份证书</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">mTLS</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">双向认证</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">策略引擎</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">最小权限</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">微分段</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">横向隔离</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">目标服务</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">持续评估</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">身份 · mTLS · 微分段 · 持续评估</text>
</svg>
<figcaption>图 1：零信任把授权依据从 IP 换成身份与策略</figcaption>
</figure>

## 二、mTLS 的作用

- 双向证书验证：客户端和服务端互相证明身份；
- 加密传输：防止窃听与篡改；
- 与策略结合：证书中的身份决定能访问哪些服务。

服务网格（Istio/Linkerd）常把 mTLS 做成基础设施能力。

<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：边界模型与零信任的差别在于信任的依据是位置还是身份">
<text class="th" x="380" y="34" text-anchor="middle">边界模型 vs 零信任</text>
<rect class="bg" x="40" y="56" width="330" height="110" rx="10"/>
<text class="th" x="205" y="76" text-anchor="middle">传统边界</text>
<rect class="b3" x="60" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="105" text-anchor="middle" dominant-baseline="middle">防火墙：进来就信任</text>
<rect class="b4" x="60" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="143" text-anchor="middle" dominant-baseline="middle">内网横向移动无阻拦</text>
<rect class="bg" x="390" y="56" width="330" height="110" rx="10"/>
<text class="th" x="555" y="76" text-anchor="middle">零信任</text>
<rect class="b2" x="410" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="105" text-anchor="middle" dominant-baseline="middle">每次请求都验身份</text>
<rect class="b2" x="410" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="143" text-anchor="middle" dominant-baseline="middle">按身份微分段，默认拒绝</text>
<rect class="bg" x="40" y="178" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="196" text-anchor="middle" dominant-baseline="middle">边界模型假设内网可信，一旦攻破就畅通无阻</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">零信任把信任从「位置」移到「身份」，mTLS 是最常见的落地手段</text>
</svg>
<figcaption>图 2：信任的依据从"你在哪"换成"你是谁"</figcaption>
</figure>

核心变化是**信任的依据**：边界模型信任「位置」——只要在内网就放行；零信任信任「身份」——每次请求都要证明你是谁、有没有权限。

这个区别在横向移动时体现得最清楚：攻破一台内网机器后，边界模型下攻击者可以随意访问其他服务；零信任下他拿不到对应服务的身份凭证，依然进不去。

## 三、微分段

微分段把数据中心网络细分到工作负载级别：

| 层级 | 控制粒度 |
| --- | --- |
| 传统防火墙 | 网段 |
| 安全组 | VM/实例 |
| 微分段 | 单个工作负载/服务 |

> [!CAUTION] 策略爆炸
> 规则数量会快速增长，必须从身份与标签自动生成，而不是人工逐条配。

## 四、实施路径

1. 梳理服务身份与依赖；
2. 先观测后拦截（audit 模式）；
3. 从关键服务开始启用 mTLS；
4. 逐步收紧默认策略；
5. 建立例外与回滚流程。

## 例子：服务身份示例

零信任里最基础的一步：**让服务有一个和 IP 无关的身份**。

SPIFFE 的身份格式：

```text
spiffe://example.com/ns/prod/sa/order-service
         ↑ 信任域      ↑ 命名空间  ↑ 服务账号
```

这个 ID 被写进证书的 SAN 扩展里：

```bash
# 看工作负载拿到的证书身份
openssl x509 -in /run/secrets/svid.pem -noout -text | grep -A2 'Subject Alternative Name'
# URI:spiffe://example.com/ns/prod/sa/order-service
```

**和传统做法的对比：**

| | 传统 | SPIFFE |
| --- | --- | --- |
| 身份是什么 | IP 地址或网段 | 一个和位置无关的 URI |
| 怎么验证 | 看源 IP 在不在白名单 | 验证 mTLS 证书 |
| 扩容时 | 要更新白名单 | 自动，新实例签发同样的 ID |
| 跨集群 | 要打通网络、规划地址 | 身份不变，网络怎么变都行 |

**第三行是实际收益最大的一条。** 基于 IP 的策略在 Kubernetes 里几乎无法维护——Pod IP 每次重建都变，一个 Deployment 滚动更新就能让白名单全部失效。

证书的生命周期很短，这是设计使然：

```text
典型有效期：1 小时到 24 小时
自动轮换：工作负载 API 在过期前推送新证书
```

**短有效期替代了吊销机制。** 传统 PKI 要维护 CRL 或 OCSP，而那套东西在大规模下很难用好（吊销列表会很大、OCSP 查询会成为单点）。**证书一小时就过期，被盗用的窗口也只有一小时**——用「自动续期」换掉了「吊销」这个难题。

代价是签发系统必须高可用：**它挂了，一小时之后所有服务之间的调用全断**。

## 深化：先观测再拦截

- 直接开启拒绝策略会打断现有业务，先在审计模式收集依赖。
- 证书生命周期与轮换是基础设施的一部分，不能靠人工。
- 例外要有过期时间，避免永久白名单。

> [!TIP] 零信任不等于无边界
> 边界从网段变成策略与身份，依然需要明确设计。

## 进阶：策略决策与执行分离

零信任落地时最重要的一个架构选择，是把「判断」和「执行」拆开：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：策略执行点与策略决策点分离的架构">
<text class="th" x="380" y="28" text-anchor="middle">谁来拦，和谁来判断，不是同一个组件</text>
<rect class="b1" x="30" y="66" width="140" height="44" rx="8"/>
<text class="ts" x="100" y="88" text-anchor="middle" dominant-baseline="middle">调用方</text>
<line class="l" x1="170" y1="88" x2="198" y2="88" marker-end="url(#arr)"/>
<rect class="b3" x="200" y="66" width="180" height="44" rx="8"/>
<text class="ts" x="290" y="82" text-anchor="middle" dominant-baseline="middle">执行点 PEP</text>
<text class="ts" x="290" y="100" text-anchor="middle" dominant-baseline="middle">在数据路径上</text>
<line class="la" x1="290" y1="110" x2="290" y2="138" marker-end="url(#arr-a)"/>
<rect class="b5" x="200" y="142" width="180" height="44" rx="8"/>
<text class="ts" x="290" y="158" text-anchor="middle" dominant-baseline="middle">决策点 PDP</text>
<text class="ts" x="290" y="176" text-anchor="middle" dominant-baseline="middle">不在数据路径上</text>
<line class="l" x1="380" y1="88" x2="408" y2="88" marker-end="url(#arr)"/>
<rect class="b2" x="410" y="66" width="140" height="44" rx="8"/>
<text class="ts" x="480" y="88" text-anchor="middle" dominant-baseline="middle">被调方</text>
<text class="ta" x="640" y="88" text-anchor="middle">放行才到这里</text>
<text class="ta" x="380" y="216" text-anchor="middle">分开之后，策略可以集中管理，而执行分散在每一跳</text>
<rect class="bg" x="40" y="230" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="247" text-anchor="middle" dominant-baseline="middle">但每次调用都问一次决策点，延迟和可用性都扛不住</text>
</svg>
<figcaption>图 3：最后那句决定了实现方式——决策结果必须能缓存或下发</figcaption>
</figure>

**解决「每次都问」的两种做法：**

```text
缓存决策结果     执行点缓存一段时间，策略变更有延迟
下发策略到本地   决策点把编译好的策略推给每个执行点，本地直接判断
```

第二种是主流（Istio、OPA 的典型部署都是这样）。它把「决策」提前到了策略下发时，运行时只是在本地查表——**延迟从一次 RPC 降到几微秒**。

代价是**策略变更的生效时间**：改一条策略，要等它推到所有执行点。这个窗口通常是秒级，但在「紧急封禁某个服务」这类场景下要特别注意——**你以为封了，其实还有几秒的窗口**。

另外两个实践要点：

- **失败时该放行还是拒绝。** 决策点挂了、或者策略推不下来时，执行点怎么办？「失败放行」保可用性但有安全风险，「失败拒绝」保安全但一个组件挂了全站不可用。**多数系统选的是「用上一份有效策略继续工作」**——这是第三条路，前提是策略要在本地持久化。
- **审计日志从执行点出，不从决策点出。** 决策点只知道「有人问了一次」，执行点才知道「这次调用最终怎么样了」。两边的日志对不上时，以执行点为准。

## 常见坑

1. 只买产品不改流程
2. 直接全量拦截不做观测
3. 证书长期不轮换
4. 人工维护大量静态白名单
5. 认为 VPN 就是零信任

## 自测题

> [!QUESTION] 零信任的核心原则是什么？
> 默认不信任、显式验证、最小权限与持续评估；授权依据是身份与上下文，而非网络位置。

> [!QUESTION] mTLS 在零信任中的作用是什么？
> 双向证书验证服务身份，同时加密传输，并把身份交给策略引擎做授权。

> [!QUESTION] 微分段解决什么问题？
> 把网络边界细化到工作负载/服务级，限制攻击者在内网的横向移动。

> [!QUESTION] 零信任落地为什么要先观测后拦截？
> 直接拒绝会打断未知依赖；审计模式能先梳理真实调用关系，再逐步收紧策略。
