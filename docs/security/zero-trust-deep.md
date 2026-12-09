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

```text
SPIFFE ID: spiffe://example.com/ns/prod/sa/payment
证书 SAN 中携带该 ID
策略：payment 可访问 db-orders:5432，不可访问 db-users
```

授权时不再看 source IP 是否属于内网，而是看证书中的服务身份。

## 深化：先观测再拦截

- 直接开启拒绝策略会打断现有业务，先在审计模式收集依赖。
- 证书生命周期与轮换是基础设施的一部分，不能靠人工。
- 例外要有过期时间，避免永久白名单。

> [!TIP] 零信任不等于无边界
> 边界从网段变成策略与身份，依然需要明确设计。

## 进阶：策略决策与执行分离

零信任架构通常分为：

- PDP（策略决策点）：根据身份、设备与上下文决定是否允许；
- PEP（策略执行点）：在请求路径上执行决策（Sidecar、网关、主机防火墙）；
- 控制平面：分发策略与收集遥测。

这种分离让策略集中一致、执行点可以分布 everywhere。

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
