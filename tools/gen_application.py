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
 example=('交叉验证解析', '''```bash
dig example.com A +short
dig example.com A @1.1.1.1 +short
dig example.com A @8.8.8.8 +short
dig +trace example.com
cat /etc/hosts   # Windows: C:\\Windows\\System32\\drivers\\etc\\hosts
```

若只有某个递归服务器返回异常 IP，问题多半在该解析器或其上游。'''),
 advanced=('DNS 负载均衡与故障转移', '''很多服务用 DNS 返回多个 A 记录实现简单负载均衡。要注意：

- 客户端与递归解析器都会缓存，故障切换受 TTL 限制；
- 多个 IP 并不能按请求粒度精确调度；
- 单个 IP 故障时，只能依赖客户端重试或健康检查更新 DNS。

更精细的流量调度通常交给 CDN 或 Anycast，DNS 只做粗粒度入口。''')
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
 example=('条件请求', '''```bash
curl -I https://example.com/app.js
# ETag: "abc123"
# Cache-Control: public, max-age=3600

curl -H 'If-None-Match: "abc123"' -I https://example.com/app.js
# HTTP/2 304
```'''),
 advanced=('HPACK 与动态表', '''HPACK 通过静态表、动态表与哈夫曼编码压缩头部。动态表在连接上维护，跨请求复用相同头字段。

- 大量唯一头部（如带随机 token）会污染动态表，反而降低压缩率；
- 连接复用率越高，HPACK 收益越大；
- HTTP/3 的 QPACK 针对 QUIC 乱序做了适配。''')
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
 example=('查看证书链', '''```bash
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null | openssl x509 -noout -dates -subject -issuer

curl -v https://example.com 2>&1 | grep -E "subject:|issuer:|SSL certificate verify"
```'''),
 advanced=('会话恢复与 0-RTT', '''TLS 1.3 支持会话票据与 PSK 恢复，减少握手 RTT。0-RTT 可让客户端在握手完成前发送数据，但存在重放风险：

- 只有幂等请求适合 0-RTT；
- 服务端要做重放缓存或限制窗口；
- 多实例部署需共享票据密钥，否则恢复失败。

对延迟敏感的业务，先确认连接复用率，再考虑 0-RTT。''')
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
 example=('Nginx 最小配置', '''```nginx
location /ws/ {
    proxy_pass http://backend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 300s;
}
```'''),
 advanced=('连接状态与水平扩展', '''WebSocket 连接有状态，单实例重启会导致全部客户端重连。工程做法：

- 把 session 状态放到 Redis 等外部存储；
- 用消息广播总线把消息投到持有目标连接的实例；
- 客户端重连时带 lastSeq 做增量补齐。

这样实例可以自由扩缩容，而不会出现「消息只发到了另一个实例」。''')
)

print('application done')
