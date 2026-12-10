#!/usr/bin/env python3
"""生成「应用层」4 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只支持单行方块流程图）。
# 注意 <figure> 内部不能有空行，check.py 会校验。
FIG_DNS_TTL = '''<figure class="fig">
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
</figure>'''

FIG_HTTP_MUX = '''<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 2：HTTP/1.1 串行、HTTP/2 多路复用、HTTP/3 独立流的队头阻塞差异">
<text class="ts" x="40" y="58" dominant-baseline="middle">HTTP/1.1</text>
<rect class="b1" x="150" y="40" width="130" height="30" rx="7"/>
<text class="ts" x="215" y="55" text-anchor="middle" dominant-baseline="middle">请求 1</text>
<rect class="b1" x="290" y="40" width="130" height="30" rx="7"/>
<text class="ts" x="355" y="55" text-anchor="middle" dominant-baseline="middle">请求 2</text>
<rect class="b1" x="430" y="40" width="130" height="30" rx="7"/>
<text class="ts" x="495" y="55" text-anchor="middle" dominant-baseline="middle">请求 3</text>
<text class="ts" x="575" y="55" dominant-baseline="middle">串行，前一个堵后面</text>
<text class="ts" x="40" y="116" dominant-baseline="middle">HTTP/2</text>
<rect class="bg" x="150" y="96" width="410" height="40" rx="8"/>
<rect class="b2" x="160" y="104" width="120" height="24" rx="6"/>
<text class="ts" x="220" y="116" text-anchor="middle" dominant-baseline="middle">流 1</text>
<rect class="b2" x="290" y="104" width="120" height="24" rx="6"/>
<text class="ts" x="350" y="116" text-anchor="middle" dominant-baseline="middle">流 2</text>
<rect class="b2" x="420" y="104" width="130" height="24" rx="6"/>
<text class="ts" x="485" y="116" text-anchor="middle" dominant-baseline="middle">流 3</text>
<text class="ts" x="575" y="116" dominant-baseline="middle">一条 TCP，丢包全堵</text>
<text class="ts" x="40" y="171" dominant-baseline="middle">HTTP/3</text>
<rect class="b3" x="150" y="156" width="130" height="30" rx="7"/>
<text class="ts" x="215" y="171" text-anchor="middle" dominant-baseline="middle">流 1</text>
<rect class="b3" x="290" y="156" width="130" height="30" rx="7"/>
<text class="ts" x="355" y="171" text-anchor="middle" dominant-baseline="middle">流 2</text>
<rect class="b4" x="430" y="156" width="130" height="30" rx="7"/>
<text class="ts" x="495" y="171" text-anchor="middle" dominant-baseline="middle">流 3 丢包</text>
<text class="ts" x="575" y="171" dominant-baseline="middle">只堵自己那条流</text>
<rect class="bg" x="40" y="200" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">HTTP/2 解决的是应用层队头阻塞，TCP 层的依然存在</text>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">QUIC 让每条流独立重传，这才是 HTTP/3 的核心</text>
</svg>
<figcaption>图 2：队头阻塞被搬了一层，直到 HTTP/3 才真正消除</figcaption>
</figure>'''

FIG_CERT_CHAIN = '''<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：证书链由叶子、中间 CA 与根 CA 组成，服务器必须发送中间证书">
<text class="th" x="380" y="34" text-anchor="middle">证书链：服务器必须把中间证书一起发</text>
<rect class="b1" x="40" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="130" y="76" text-anchor="middle" dominant-baseline="middle">叶子证书</text>
<text class="ts" x="130" y="96" text-anchor="middle" dominant-baseline="middle">example.com</text>
<line class="l" x1="220" y1="83" x2="260" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="260" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="350" y="76" text-anchor="middle" dominant-baseline="middle">中间 CA</text>
<text class="ts" x="350" y="96" text-anchor="middle" dominant-baseline="middle">服务器要发这个</text>
<line class="l" x1="440" y1="83" x2="480" y2="83" marker-end="url(#arr)"/>
<rect class="b2" x="480" y="60" width="180" height="46" rx="9"/>
<text class="tb" x="570" y="76" text-anchor="middle" dominant-baseline="middle">根 CA</text>
<text class="ts" x="570" y="96" text-anchor="middle" dominant-baseline="middle">已在系统信任库</text>
<text class="ta" x="380" y="146" text-anchor="middle">漏发中间证书 → 部分客户端报「证书链不完整」</text>
<rect class="bg" x="40" y="166" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="186" text-anchor="middle" dominant-baseline="middle">浏览器可能缓存过中间证书而「看起来正常」，curl 和移动端则直接失败</text>
<text class="ts" x="380" y="208" text-anchor="middle" dominant-baseline="middle">用 openssl s_client -showcerts 确认服务器发了几张</text>
</svg>
<figcaption>图 2：根证书在客户端，中间证书要你自己带上</figcaption>
</figure>'''

FIG_WS_PROXY = '''<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：反向代理的读超时会单方面切断空闲的 WebSocket 长连接">
<text class="th" x="380" y="34" text-anchor="middle">最常见的 WebSocket 线上问题：代理读超时</text>
<rect class="b1" x="40" y="60" width="160" height="46" rx="9"/>
<text class="ts" x="120" y="83" text-anchor="middle" dominant-baseline="middle">客户端</text>
<line class="l" x1="200" y1="83" x2="240" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="240" y="60" width="200" height="46" rx="9"/>
<text class="tb" x="340" y="76" text-anchor="middle" dominant-baseline="middle">反向代理</text>
<text class="tm" x="340" y="96" text-anchor="middle" dominant-baseline="middle">read timeout 60s</text>
<line class="l" x1="440" y1="83" x2="490" y2="83" marker-end="url(#arr)"/>
<rect class="b2" x="490" y="60" width="160" height="46" rx="9"/>
<text class="ts" x="570" y="83" text-anchor="middle" dominant-baseline="middle">应用服务</text>
<line class="la" x1="340" y1="106" x2="340" y2="134" marker-end="url(#arr-a)"/>
<text class="ta" x="340" y="150" text-anchor="middle">60 秒没有数据就断开</text>
<rect class="bg" x="40" y="170" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="188" text-anchor="middle" dominant-baseline="middle">业务空闲期超过 60 秒，代理单方面断开，两端都不知道</text>
<text class="ts" x="380" y="208" text-anchor="middle" dominant-baseline="middle">心跳间隔必须小于代理超时；同时把代理超时配到大于心跳</text>
</svg>
<figcaption>图 2：长连接断在中间，两端的 TCP 状态都还是 ESTABLISHED</figcaption>
</figure>'''

write(
 'application/dns','基础',['DNS','域名解析','缓存','TTL','劫持'],
 'DNS 解析流程、记录类型、缓存与 TTL，以及污染/劫持的常见表现与验证命令。',
 'DNS：解析、缓存与劫持',
 ['DNS 是分布式层次数据库：根 → 顶级域 → 权威域，本地递归解析器负责代查。',
  '缓存由 TTL 控制；改 DNS 后「有的地方生效有的不生效」通常是缓存造成。',
  'DNS 不加密（DoH/DoT 除外），存在劫持与污染风险。'],
 [
  ('## 一、解析流程',
   '浏览器 → 本地 hosts / 系统缓存 → 递归解析器 → 根 DNS → TLD DNS → 权威 DNS。\n\n'
   '递归解析器拿到结果后按 TTL 缓存，再返回给客户端。'),
  ('## 二、常见记录',
   '| 类型 | 用途 |\n| --- | --- |\n'
   '| A / AAAA | 域名 → IPv4 / IPv6 |\n'
   '| CNAME | 别名指向另一个域名 |\n'
   '| MX | 邮件服务器 |\n'
   '| TXT | 文本信息（SPF、验证） |\n'
   '| NS | 权威服务器 |\n\n'
   '> [!NOTE] CNAME 不能与其他记录共存\n> 同一主机名有 CNAME 时不能再有 A 记录，这是常见配置错误。'),
  ('## 三、TTL 与发布',
   'TTL 决定缓存时间。**改 IP 前必须提前降低 TTL**，改完再恢复——否则切换后最长还要等一个旧 TTL 的时长。\n\n'
   + FIG_DNS_TTL + '\n\n'
   '```bash\ndig example.com +noall +answer      # 看记录和剩余 TTL\ndig example.com A @8.8.8.8          # 指定递归服务器，绕过本地缓存\ndig +trace example.com              # 从根开始逐级解析，定位是哪一层返回的\n```\n\n'
   '> [!TIP] 「改完不生效」先看 TTL 剩多少\n'
   '> `dig` 返回的 TTL 是**递归服务器上这条记录的剩余秒数**，每查一次都会变小。'
   '它归零之前，这台递归服务器不会去问权威——换一台递归服务器查，结果可能完全不同。'),
  ('## 四、劫持与污染',
   '- 本地 hosts 被改；\n'
   '- 递归解析器返回错误 IP；\n'
   '- 中间网络伪造 UDP 响应（DNS 污染）；\n'
   '- 域名过期被抢注。\n\n'
   '验证方法：对不同递归服务器查询同一域名，比较结果。'),
 ],
 fig([(25,66,125,44,'客户端','查询域名','b1'),(175,66,125,44,'递归解析器','缓存/代查','b2'),
      (325,66,125,44,'根 DNS','指向 TLD','b3'),(475,66,125,44,'权威 DNS','返回记录','b5'),
      (625,66,110,44,'结果','按 TTL 缓存','b1')],
     [(150,88,175,88,'l'),(300,88,325,88,'l'),(450,88,475,88,'l'),(600,88,625,88,'l')],
     '图 1：一次递归查询的路径，缓存可能在任意一层命中',
     head='DNS 是分布式的，结果取决于「谁在查」',foot='TTL 控制缓存 · CNAME 有排他性 · 多解析器交叉验证'),
 ('DNS 是应用层的第一跳',
  ['HTTP 之前先 DNS；DNS 慢会表现为「首次访问慢」。',
   '连接池与长连接能摊薄 DNS 成本。',
   '客户端 DNS 缓存与系统缓存可能同时存在，排查要看具体层级。'],
 ('安全 DNS', 'DoH/DoT 加密查询内容，但会带来延迟与运维可见性下降，企业环境要权衡。')),
 ['改记录前不降低 TTL', '同一主机名同时配 CNAME 和 A', '只用一个递归服务器验证解析',
  '忽略 hosts 文件的影响', '认为 DNS 返回 IP 就一定可达'],
 [('DNS 解析的基本流程是什么？',
   '客户端查本地缓存与 hosts，再问递归解析器；递归解析器依次查根、TLD 与权威服务器。'),
  ('TTL 的作用是什么？',
   '控制 DNS 结果在各级缓存中的有效期；改 IP 前应先降低 TTL。'),
  ('CNAME 记录有什么限制？',
   '同一主机名有 CNAME 时不能再有其他记录（如 A 记录）。'),
  ('如何验证 DNS 是否被劫持？',
   '向不同递归服务器查询同一域名并比较结果，同时检查本地 hosts 与缓存。')],
 example=('交叉验证解析', r'''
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
'''),
 advanced=('DNS 负载均衡与故障转移', r'''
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
''')
)

write(
 'application/http','进阶',['HTTP','HTTP2','队头阻塞','多路复用','缓存'],
 'HTTP/1.1 与 HTTP/2：连接复用、队头阻塞、二进制帧与多路复用，以及缓存头部的正确用法。',
 'HTTP/1.1 与 HTTP/2',
 ['HTTP/1.1 用文本协议与长连接；管线化因队头阻塞基本没被用好。',
  'HTTP/2 用二进制帧与流 ID 实现多路复用，但仍受 TCP 队头阻塞影响。',
  '缓存头决定内容能被缓存多久、由谁缓存，是性能与正确性的交汇点。'],
 [
  ('## 一、HTTP/1.1 的瓶颈',
   '- 每域名浏览器连接数有限（常见 6 个）；\n'
   '- 管线化要求响应严格按序，前一个慢会堵住后面；\n'
   '- 头部重复且未压缩，小请求开销大。\n\n'
   '于是出现域名分片、资源合并等「变通方案」。'),
  ('## 二、HTTP/2 的关键机制',
   '- **二进制帧**：LEN / TYPE / FLAGS / STREAM ID / 载荷；\n'
   '- **多路复用**：同一连接上多个流交错发送；\n'
   '- **HPACK**：压缩头部；\n'
   '- **服务器推送**：可主动发资源（实际使用有限）。\n\n'
   + FIG_HTTP_MUX + '\n\n'
   '> [!NOTE] HTTP/2 仍有队头阻塞，只是换了一层\n'
   '> HTTP/1.1 的阻塞在**请求级**：一条连接上前一个响应没回完，后面排队。HTTP/2 用流解决了它。\n'
   '> 但多个流跑在**同一条 TCP 连接**上，而 TCP 保证字节流有序——某个流丢了一个包，'
   '其他流已经到达的数据也要跟着等。所以丢包率高的网络上，HTTP/2 有时反而不如多条 HTTP/1.1 连接。\n'
   '> HTTP/3 把传输层换成 QUIC，每条流独立重传，才真正消除了这一层。'),
  ('## 三、缓存头部',
   '| 头部 | 作用 |\n| --- | --- |\n'
   '| `Cache-Control: max-age=3600` | 浏览器/CDN 缓存时长 |\n'
   '| `ETag` / `If-None-Match` | 条件请求，命中返回 304 |\n'
   '| `Last-Modified` | 时间维度校验 |\n'
   '| `no-cache` | 需校验后才能用缓存 |\n'
   '| `no-store` | 完全不缓存 |\n\n'
   '`no-cache` 不等于 `no-store`，这是常见误解。'),
  ('## 四、状态码与幂等',
   'GET/HEAD/OPTIONS 是安全且幂等的；PUT/DELETE 幂等但不安全；POST 通常既不安全也不幂等。\n\n'
   '重试策略应基于方法与状态码，不能对所有请求一刀切重发。'),
 ],
 fig([(25,66,130,44,'HTTP/1.1','单连接串行','b1'),(180,66,130,44,'连接数限制','每域名 6 条','b2'),
      (335,66,130,44,'HTTP/2 帧','流 ID 标记','b3'),(490,66,120,44,'多路复用','交错发送','b5'),
      (635,66,100,44,'TCP 层','仍可能 HOL','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：HTTP/2 解决了应用层队头阻塞，但 TCP 层的队头阻塞仍在',
     head='HTTP/2 把多个请求放进一条连接',
     foot='二进制帧 · HPACK · 流 ID · TCP HOL 依旧存在'),
 ('域名分片在 HTTP/2 下是反模式',
  ['HTTP/2 鼓励单连接多路复用，拆域名会增加 DNS/TLS 成本。',
   '资源合并也要重新评估：小文件多路复用的代价更低。',
   '缓存失效策略比「打包成一个大文件」更影响体验。'],
 ('看协议版本要抓包', '浏览器 DevTools 的 Protocol 列能快速确认 h2 / http/1.1。')),
 ['认为 HTTP/2 完全没有队头阻塞', '把 no-cache 当 no-store 用',
  '对非幂等 POST 盲目重试', 'HTTP/2 时代仍做大量域名分片',
  '忽略 CDN 对缓存头的影响'],
 [('HTTP/1.1 的主要瓶颈是什么？',
   '连接数受限、管线化队头阻塞与重复未压缩头部。'),
  ('HTTP/2 如何解决多路复用？',
   '把请求/响应拆成带流 ID 的二进制帧，在同一连接上交错传输。'),
  ('no-cache 与 no-store 有什么区别？',
   'no-cache 允许缓存但使用前必须校验；no-store 完全禁止存储。'),
  ('HTTP/2 为什么仍有队头阻塞？',
   '它复用一条 TCP 连接，TCP 保证字节流有序，丢包会阻塞该连接上的所有流。')],
 example=('条件请求', r'''
浏览器第二次请求同一个资源时，带上条件头就能省掉整个响应体：

```text
第一次响应
  HTTP/1.1 200 OK
  ETag: "33a64df5"
  Last-Modified: Wed, 01 Jan 2025 10:00:00 GMT
  Cache-Control: max-age=60
  Content-Length: 148293

第二次请求（60 秒后，缓存已过期）
  GET /app.js HTTP/1.1
  If-None-Match: "33a64df5"

第二次响应
  HTTP/1.1 304 Not Modified
  Content-Length: 0          ← 省掉了 148 KB
```

**省下的是流量，但没省下往返。** 304 仍然要一个完整的 RTT。所以三种缓存策略的实际效果差别很大：

| 策略 | 第二次请求 | 耗时（RTT 50 ms） |
| --- | --- | --- |
| 无缓存头 | 完整下载 148 KB | 50 ms + 传输时间 |
| `max-age` 未过期 | **不发请求** | **0 ms** |
| `max-age` 过期 + ETag | 发请求，收 304 | 50 ms |

**第二行才是真正的优化。** 所以静态资源的正确做法是：

```text
带哈希的文件名（app.33a64df5.js）
  → Cache-Control: max-age=31536000, immutable
  → 一年内永远不再请求，内容变了文件名也变

HTML 入口文件
  → Cache-Control: no-cache
  → 每次都验证，但通常拿到 304，只花一个 RTT
```

`no-cache` 这个名字很有误导性：**它不是「不缓存」，是「缓存了但每次都要验证」**。真正的不缓存是 `no-store`。

两个配合起来，一次回访的开销就是：一个 304（HTML）加零个请求（所有静态资源）——**而不是几十个 304**。
'''),
 advanced=('HPACK 与动态表', r'''
HTTP/2 的头部压缩省掉的量，比大多数人估计的多：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：HTTP 头部在多次请求中被动态表压缩的效果">
<text class="th" x="380" y="28" text-anchor="middle">同样的头，发第二次只要几个字节</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">HTTP/1.1 每次</text>
<rect class="b4" x="190" y="62" width="500" height="28" rx="5"/>
<text class="ts" x="440" y="76" text-anchor="middle" dominant-baseline="middle">约 800 字节，Cookie 和 User-Agent 每次重发</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">HTTP/2 第一次</text>
<rect class="b3" x="190" y="98" width="300" height="28" rx="5"/>
<text class="ts" x="340" y="112" text-anchor="middle" dominant-baseline="middle">约 480 字节，静态表加哈夫曼编码</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">HTTP/2 之后每次</text>
<rect class="b2" x="190" y="134" width="30" height="28" rx="5"/>
<text class="ts" x="232" y="148" dominant-baseline="middle">约 20 字节，只发索引号</text>
<text class="ta" x="380" y="186" text-anchor="middle">一个页面上百个请求，省下的是几十 KB 的上行流量</text>
<rect class="bg" x="40" y="200" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">上行带宽通常比下行小得多，这几十 KB 的影响被低估了</text>
<text class="ts" x="380" y="240" text-anchor="middle" dominant-baseline="middle">代价：两端要各维护一份动态表，而且必须严格同步</text>
</svg>
<figcaption>图 3：第三行那个 20 字节里，大部分是索引号而不是内容</figcaption>
</figure>

HPACK 的三层机制叠在一起：

```text
静态表      61 个预定义的常见头，比如 :method GET 就是索引 2
动态表      本连接出现过的头，按出现顺序编号，双方各存一份
哈夫曼编码  对确实要传的字面值做压缩，中文和长 URL 上效果明显
```

**动态表必须严格同步，这带来一个重要约束：HPACK 的状态是连接级的。** 所以：

- **连接断了，压缩状态全部丢失**，重连后第一批请求又要发完整头部。这是「连接复用」在 HTTP/2 下更重要的原因之一。
- **中间代理如果要改头部，必须完整解压再重新压缩**，不能像 HTTP/1.1 那样直接改一行文本。这让七层代理的开销变大了。

**HTTP/3 换成了 QPACK，原因正在这里。** QUIC 的多个流之间不保证顺序，而 HPACK 要求严格按序更新动态表——顺序乱了两边的表就对不上。QPACK 把动态表的更新放到独立的单向流上，并允许请求流「引用还未确认的表项时降级为字面值」，**用一点压缩率换来了不被队头阻塞**。

这是个很典型的取舍：**上层协议换了底层，原来的优化就得跟着重新设计**。
''')
)

write(
 'application/https','进阶',['HTTPS','TLS','证书','OCSP','HSTS'],
 'HTTPS 建立过程、证书链校验、SNI、OCSP/CRL 与 HSTS，理解浏览器提示「证书不可信」背后的真实原因。',
 'HTTPS 与证书体系',
 ['HTTPS = HTTP over TLS；TLS 提供身份认证、机密性与完整性。',
  '证书链从站点证书到中间 CA 再到根 CA；校验证书包括域名、有效期、吊销状态与信任链。',
  'SNI 让同一 IP 托管多域名；HSTS 强制浏览器只走 HTTPS。'],
 [
  ('## 一、握手过程',
   '```text\nClientHello (SNI, 支持的套件) →\n← ServerHello + 证书 + 密钥交换\n客户端校验证书 → 生成会话密钥 →\nFinished ↔ Finished → 应用数据\n```\n\n'
   'TLS 1.3 减少往返，并把密钥交换提前，握手更快也更安全。'),
  ('## 二、证书校验失败常见原因',
   '- **域名不匹配**（证书签的是 www 但访问了 apex，或缺少 SAN 条目）；\n'
   '- **链不完整**（缺中间证书）；\n'
   '- 已过期或未生效；\n'
   '- 自签名或私有 CA 不在信任库；\n'
   '- **系统时间错误**（客户端时间偏差大会把有效证书判成过期）。\n\n'
   + FIG_CERT_CHAIN + '\n\n'
   '第二条最容易漏，因为它**只在部分客户端上出错**：浏览器可能之前访问别的站点时缓存过同一张中间证书，'
   '于是显示正常；而 `curl`、Java 客户端、移动端没有这层缓存，直接报链不完整。'
   '「浏览器能开、接口调不通」十有八九是这个。\n\n'
   '```bash\n'
   '# 看服务器实际发了几张证书\n'
   'openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null\n'
   '```'),
  ('## 三、OCSP 与吊销',
   '浏览器通过 CRL 或 OCSP 检查证书是否吊销。OCSP Stapling 由服务器附带签名响应，减少一次外部请求并保护隐私。\n\n'
   '> [!WARNING] 别忽略证书错误\n> 生产环境不要让用户点「继续访问」；这会掩盖真实的中间人攻击。'),
  ('## 四、HSTS',
   '`Strict-Transport-Security: max-age=31536000; includeSubDomains` 告诉浏览器在该时间内只使用 HTTPS。\n\n'
   '它能防止首次降级攻击，但配置错误会导致域名长期不可访问，上线前要谨慎。'),
 ],
 fig([(25,66,130,44,'ClientHello','SNI + 套件','b1'),(180,66,130,44,'ServerHello','证书链','b2'),
      (335,66,130,44,'校验证书','域名/有效期/吊销','b3'),(490,66,120,44,'密钥交换','会话密钥','b5'),
      (635,66,100,44,'应用数据','加密 HTTP','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：TLS 握手在传输 HTTP 之前完成身份认证与密钥协商',
     head='HTTPS 的问题多数出在证书链，不是加密算法',
     foot='SNI 多域名 · 链完整 · 吊销检查 · HSTS'),
 ('证书自动化',
  ['Let’s Encrypt 等 CA 让证书免费自动化，但要注意续期与 OCSP 状态。',
   '证书过期导致全站不可用，是最常见的可预防事故。',
   '监控证书剩余有效期，低于 30 天就告警。'],
 ('HTTPS 不等于安全', '它保护传输链路，不保护应用层的越权、注入与逻辑漏洞。')),
 ['缺中间证书导致部分浏览器报错', '证书过期未监控', '忽略域名不匹配告警',
  'HSTS 配错 max-age', '用自签名证书对外服务'],
 [('HTTPS 提供哪些保障？',
   '身份认证（证书）、机密性（加密）与完整性（MAC/AEAD）。'),
  ('证书校验失败常见原因有哪些？',
   '域名不匹配、链不完整、过期、自签名或系统时间错误。'),
  ('SNI 的作用是什么？',
   '客户端在握手初期告知域名，让服务器选择对应证书，支持同 IP 多域名。'),
  ('HSTS 的作用与风险是什么？',
   '强制浏览器只使用 HTTPS，防止降级；配置错误会导致域名在很长时间内无法用 HTTP 访问。')],
 example=('查看证书链', r'''
一条命令把证书链完整打出来：

```bash
openssl s_client -connect example.com:443 -servername example.com \
  -showcerts </dev/null 2>/dev/null | openssl x509 -noout -text | head -20
```

更常用的是只看关键信息：

```bash
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

```text
subject=CN = example.com
issuer=C = US, O = Let's Encrypt, CN = R3
notBefore=Jan  1 00:00:00 2025 GMT
notAfter=Apr  1 00:00:00 2025 GMT
```

**`-servername` 这个参数不能省。** 它就是 SNI——一个 IP 上往往挂着几百个站点，服务器靠它决定返回哪张证书。不带的话，拿到的可能是默认证书，看起来像「证书配错了」。

证书链相关的问题有三类，症状不同：

| 问题 | 症状 | 怎么确认 |
| --- | --- | --- |
| **缺中间证书** | 浏览器正常，curl 和部分客户端报错 | `s_client` 输出里链不完整 |
| 过期 | 所有客户端都报错，时间点明确 | 看 `notAfter` |
| 域名不匹配 | 报 hostname 不匹配 | 看 subject 和 SAN 扩展 |

**第一行最阴险。** 浏览器自带中间证书缓存，或者会自动去补全（AIA fetching），所以用浏览器测一切正常；而 curl、Java、Go 的客户端不会，于是只有服务端到服务端的调用失败。

```bash
# 专门验证链是否完整：不带本地信任库，只靠服务端发的链
openssl s_client -connect example.com:443 -servername example.com \
  -verify_return_error -CApath /dev/null </dev/null
```

**部署证书时一定要把中间证书一起配上**（fullchain 而不是 cert），这一条能挡掉绝大多数「只有某些客户端连不上」的问题。
'''),
 advanced=('会话恢复与 0-RTT', r'''
TLS 握手的往返次数，直接决定首字节时间：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：不同 TLS 版本与会话恢复方式下的握手往返次数">
<text class="th" x="380" y="28" text-anchor="middle">握手要几个往返，首字节就差多少</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">TLS 1.2 全握手</text>
<rect class="b4" x="190" y="62" width="400" height="28" rx="5"/>
<text class="ts" x="390" y="76" text-anchor="middle" dominant-baseline="middle">TCP 1 个加 TLS 2 个，共 3 个 RTT</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">TLS 1.3 全握手</text>
<rect class="b3" x="190" y="98" width="267" height="28" rx="5"/>
<text class="ts" x="323" y="112" text-anchor="middle" dominant-baseline="middle">TCP 1 个加 TLS 1 个，共 2 个 RTT</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">TLS 1.3 会话恢复</text>
<rect class="b2" x="190" y="134" width="267" height="28" rx="5"/>
<text class="ts" x="323" y="148" text-anchor="middle" dominant-baseline="middle">同样 2 个 RTT，但省掉了证书传输</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">0-RTT 恢复</text>
<rect class="b2" x="190" y="170" width="134" height="28" rx="5"/>
<text class="ts" x="336" y="184" dominant-baseline="middle">1 个 RTT，数据跟着第一个包就走</text>
<text class="ta" x="380" y="220" text-anchor="middle">RTT 100 毫秒时，从 300 降到 100，首字节快两百毫秒</text>
<rect class="bg" x="40" y="234" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="251" text-anchor="middle" dominant-baseline="middle">但 0-RTT 的数据可以被重放，这是协议层面无法消除的</text>
</svg>
<figcaption>图 3：最后一行省下的那个 RTT，是用一条安全性让步换来的</figcaption>
</figure>

**0-RTT 的重放风险是设计上的，不是实现 bug。** 攻击者录下那个 0-RTT 的包，之后原样重发，服务器无法区分它是不是重复——因为还没有建立任何新的随机性。

所以规则很明确：

```text
可以放进 0-RTT 的：GET 这类幂等请求
绝对不能放的：下单、转账、任何会改变状态的操作
```

Nginx 的配置里这是两个独立开关：

```nginx
ssl_early_data on;          # 允许 0-RTT
proxy_set_header Early-Data $ssl_early_data;   # 把标记传给后端
```

**第二行是关键**：后端必须知道「这个请求来自 0-RTT」，才能对非幂等操作返回 425 让客户端用正常握手重试。只开第一行不传标记，等于把重放风险直接暴露给了业务。

另外两个相关的点：

- **会话票据也要轮换。** 票据密钥如果长期不变，拿到它就能解密所有历史会话——**前向保密就没了**。Nginx 默认每小时轮换，多机部署时要共享密钥，否则命中率会很低。
- **恢复握手省的主要是证书传输**。一条证书链两三 KB，在移动网络上这部分的传输时间有时比那个 RTT 还长。所以即使 RTT 数一样，恢复握手也明显更快。
''')
)

write(
 'application/websocket','进阶',['WebSocket','长连接','推送','心跳','代理'],
 'WebSocket 握手、帧结构与代理兼容：为什么它从 HTTP 升级而来，以及长连接在线上遇到的实际问题。',
 'WebSocket、长连接与推送',
 ['WebSocket 通过 HTTP Upgrade 建立连接，之后使用独立的二进制帧协议。',
  '连接建立后 TCP 连接长期保持，需要心跳、重连与消息序号。',
  '反向代理必须支持 Upgrade，且要设置合理的读超时。'],
 [
  ('## 一、握手与升级',
   '```http\nGET /ws HTTP/1.1\nUpgrade: websocket\nConnection: Upgrade\nSec-WebSocket-Key: ...\nSec-WebSocket-Version: 13\n```\n\n'
   '服务端返回 `101 Switching Protocols` 后，这条连接不再是 HTTP。'),
  ('## 二、帧结构',
   '```text\nFIN | RSV | opcode | MASK | payload len | masking key | payload\n```\n\n'
   '- opcode：0x1 文本、0x2 二进制、0x8 关闭、0x9 Ping；\n'
   '- 客户端发帧必须掩码，服务端发帧不能掩码。'),
  ('## 三、线上常见问题',
   '- 代理不支持 `Upgrade`，握手直接失败（返回 200 而不是 101）；\n'
   '- **反向代理读超时太短**，空闲的长连接被单方面切断；\n'
   '- NAT 超时导致「假在线」——两端 TCP 状态都是 ESTABLISHED，中间早断了；\n'
   '- 消息无序号，重连后无法续传，用户看到消息丢失。\n\n'
   + FIG_WS_PROXY + '\n\n'
   '第二条是最常见的：Nginx 的 `proxy_read_timeout` 默认 60 秒，业务空闲超过这个时长，'
   '代理就关掉连接，而**两端的应用都不会立刻知道**。\n\n'
   '```nginx\n'
   'location /ws {\n'
   '    proxy_pass http://backend;\n'
   '    proxy_http_version 1.1;\n'
   '    proxy_set_header Upgrade $http_upgrade;\n'
   '    proxy_set_header Connection "upgrade";\n'
   '    proxy_read_timeout 300s;        # 要大于心跳间隔\n'
   '}\n'
   '```\n\n'
   '> [!NOTE] 心跳要双向，且间隔要卡在中间\n'
   '> 服务端发 Ping、客户端回 Pong，同时客户端自己也要有超时检测。'
   '心跳间隔必须**小于**链路上最短的那个超时（代理、NAT、防火墙取最小值），否则等于没配。'),
  ('## 四、与 HTTP 长轮询比较',
   '| 方式 | 延迟 | 开销 |\n| --- | --- | --- |\n'
   '| 短轮询 | 高 | 大量空请求 |\n'
   '| 长轮询 | 中 | 每次响应后重建 |\n'
   '| SSE | 低 | 单向，文本 |\n'
   '| WebSocket | 低 | 双向，需管理连接 |\n\n'
   '选择依据是方向性与连接管理成本。'),
 ],
 fig([(25,66,130,44,'HTTP 请求','Upgrade 头','b1'),(180,66,130,44,'101','切换协议','b2'),
      (335,66,130,44,'WebSocket 帧','文本/二进制','b3'),(490,66,120,44,'心跳','Ping/Pong','b5'),
      (635,66,100,44,'业务','推送/消息','b1')],
     [(155,88,180,88,'l'),(310,88,335,88,'l'),(465,88,490,88,'l'),(610,88,635,88,'l')],
     '图 1：从 HTTP 升级到 WebSocket 后，连接进入长生命周期',
     head='WebSocket 不是 HTTP 的一种请求',foot='Upgrade 握手 · 帧掩码 · 心跳与序号'),
 ('代理配置是高频坑',
  ['Nginx 需设置 `proxy_http_version 1.1` 与 Upgrade 头。',
   '`proxy_read_timeout` 要大于心跳间隔的 2 倍。',
   '负载均衡按连接哈希，重连后可能落到不同后端，状态要外部化。'],
 ('消息序号用于续传', '重连后带 lastSeq，服务端补发增量消息，比全量刷新体验更好。')),
 ['反向代理不支持 Upgrade', '读超时短于心跳间隔', '客户端帧不掩码',
  '消息没有序号导致重连丢数据', '把 WebSocket 当普通 HTTP 请求重试'],
 [('WebSocket 如何建立连接？',
   '通过 HTTP Upgrade 请求，服务端返回 101 Switching Protocols 后切换到 WebSocket 帧协议。'),
  ('客户端与服务端帧的掩码规则是什么？',
   '客户端发送的帧必须掩码，服务端发送的帧不能掩码。'),
  ('反向代理需要哪些配置？',
   '支持 Upgrade、使用 HTTP/1.1，并设置大于心跳间隔的读超时。'),
  ('为什么长连接消息要有序号？',
   '重连后可根据 lastSeq 补发增量，避免丢失消息或全量刷新。')],
 example=('Nginx 最小配置', r'''
WebSocket 反向代理最少要四行：

```nginx
location /ws {
    proxy_pass http://backend;
    proxy_http_version 1.1;                    # 必须，默认 1.0 不支持升级
    proxy_set_header Upgrade $http_upgrade;    # 透传升级请求
    proxy_set_header Connection "upgrade";     # 必须是 upgrade
    proxy_read_timeout 3600s;                  # 默认 60 秒，长连接会被切断
}
```

**四行里每一行少了都有具体症状：**

| 少了哪行 | 症状 |
| --- | --- |
| `proxy_http_version 1.1` | 握手直接失败，返回 400 |
| `Upgrade` 头 | 后端收不到升级请求，当成普通 HTTP |
| `Connection "upgrade"` | 同上，而且很多实现会静默降级 |
| **`proxy_read_timeout`** | **握手成功，但连接每 60 秒断一次** |

**最后一行最难查**，因为它不是「连不上」而是「用着用着断了」，而且时间点非常规律——**看到「正好一分钟断一次」就该想到这个默认值**。

握手本身是一次特殊的 HTTP 请求：

```text
GET /ws HTTP/1.1
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13

HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

**101 之后这条 TCP 连接就不再是 HTTP 了**，双方按 WebSocket 帧格式收发。所以之前基于 HTTP 的那些中间件（缓存、按 URL 路由、WAF 规则）从这一刻起全部失效——**这是部署 WebSocket 时最容易被忽略的影响**。
'''),
 advanced=('连接状态与水平扩展', r'''
长连接把「无状态服务」这个前提打破了：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：长连接场景下消息推送需要跨实例路由">
<text class="th" x="380" y="28" text-anchor="middle">用户连在哪台机器上，是一份必须维护的状态</text>
<rect class="b1" x="30" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="86" text-anchor="middle" dominant-baseline="middle">用户 A</text>
<line class="l" x1="170" y1="86" x2="198" y2="86" marker-end="url(#arr)"/>
<rect class="b2" x="200" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="270" y="86" text-anchor="middle" dominant-baseline="middle">实例 1</text>
<rect class="b1" x="30" y="128" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="148" text-anchor="middle" dominant-baseline="middle">用户 B</text>
<line class="l" x1="170" y1="148" x2="198" y2="148" marker-end="url(#arr)"/>
<rect class="b3" x="200" y="128" width="140" height="40" rx="8"/>
<text class="ts" x="270" y="148" text-anchor="middle" dominant-baseline="middle">实例 2</text>
<text class="ta" x="470" y="100" text-anchor="middle">A 要给 B 发消息</text>
<text class="ts" x="470" y="124" text-anchor="middle">实例 1 手里没有 B 的连接</text>
<line class="la" x1="340" y1="100" x2="420" y2="150" marker-end="url(#arr-a)"/>
<rect class="b5" x="430" y="156" width="290" height="40" rx="8"/>
<text class="ts" x="575" y="176" text-anchor="middle" dominant-baseline="middle">要靠消息总线转给实例 2</text>
<text class="ta" x="380" y="226" text-anchor="middle">于是多出两样东西：连接注册表，和实例之间的消息通道</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">这两样都要和连接的建立与断开保持同步，而断开常常是静默的</text>
</svg>
<figcaption>图 3：无状态服务可以随便扩容，有连接状态的服务不行</figcaption>
</figure>

**最后那句「断开常常是静默的」是最大的麻烦。** 客户端网络切换、手机息屏、中间 NAT 回收映射，这些都不会产生 FIN——服务端以为连接还在，注册表里还写着「用户 B 在实例 2」，而实际上消息发出去石沉大海。

所以这类系统必须有三样东西：

```text
心跳       双向，通常 30 秒一次，连续两三次没响应就判定断开
注册表 TTL 注册信息自带过期时间，实例挂了也能自动清理
幂等与补偿 消息推送失败要能重试，或者落库等客户端重连后拉取
```

**第三行往往被低估。** 推送失败不可能完全避免（客户端刚好在断开的瞬间），所以「推送」不能是唯一的送达手段，必须配一个「重连后拉取未读」的兜底。**只有推送没有拉取的系统，一定会丢消息。**

容量上也要重新算账：

```text
10 万长连接，每条连接的内核缓冲加应用对象约 20 KB
→ 2 GB 内存，还没算业务数据
再加上每条连接的心跳：10 万 × 2 次/分钟 = 3333 QPS 的纯开销
```

**这就是长连接服务的基础成本**——还一条消息都没发呢。所以单实例的连接数上限通常是内存决定的，而不是 CPU。
''')
)

print('application done')
