# hunt-auth-bypass · 参考

真实报告源自本仓库第二轮高价值案例（value_score≥8）。始终用**测试账户间**验证越权。

## 绕过模式（Bypasses）

### SAML
- **签名剥离/未校验**：删掉 `<Signature>` 或改 `Assertion` 后重放（#223461）。
- **entityId / NameID 尾随空格/大小写**匹配差异，冒充其他身份（#976603）。
- XML 注释/XSW（签名包裹）：`<NameID>admin<!---->@x</NameID>`。
- 结合 XXE（SAMLResponse 是 XML，见 hunt-xxe）。

### OAuth / OIDC
- **response_type/response_mode 篡改**：改成 `code id_token` + `response_mode=fragment`，配合目标页 XSS 从 fragment 偷 token（#1567186）。
- **redirect_uri 宽松匹配**：`//attacker`、`redirect_uri=https://t.com.attacker.com`、路径追加、`@`。
- **state 缺失**→ Login CSRF / 强制关联攻击者账户（#229528、#384962）。
- code 复用 / 无 PKCE / implicit token 回显。

### 2FA
- 可预测/弱随机（MD5 碰撞预测、时间种子）（#893395、#1067530）。
- 流程可跳过：直接请求 2FA 之后的端点；response 里 `2fa_passed` 可改。
- 无速率限制爆破；备份码逻辑缺陷。

### 邮箱验证 / 注册
- **邮箱规范化差异**：`a@x.com` vs `a@x.com ` vs `a+t@x.com`，或 SCIM/API 直接标记已验证（#565883、#791775）。
- 通过 API/SCIM 建用户绕过验证流程 → 访问依赖邮箱域的内部服务（#565883）。

### 会话 / cookie
- **会话类型混淆**：切换登录方式时状态类型不一致 → 手动构造 cookie 冒充会话（#493324）。
- cookie 解析差异伪造 token（见 hunt-csrf #14883）。

### 密码重置
- token 可预测/不失效、host 头投毒改重置链接、响应泄露 token。

## Detection Patterns（怎么判，而非猜）

- **越权访问（最硬）**：用 A 账户完成绕过后，响应里出现 **B 账户的数据/会话/身份** = 命中。
- **身份切换**：篡改 SAML/OAuth 后，登录成了另一个 subject。
- **2FA 跳过**：绕过后直接进入需 2FA 的资源。
- **redirect_uri 命中**：授权后 token/code 被发到你控制的域。
- 只用测试账户之间验证，绝不读真实用户数据。

## Real Reports（复现索引）

| 机制 | 报告 |
|---|---|
| SAML 签名/entityId | 223461 / 976603 |
| OAuth response_type/mode | 1567186 |
| Login CSRF / 强制关联 | 229528 / 384962 / 155774 |
| 2FA 可预测 | 893395 / 1067530 |
| 邮箱/SCIM 预验证 | 565883 / 791775 |
| 会话类型混淆 | 493324 |

hunt 顺序：先按 recon 指纹定机制 → 跑该机制的已知模式清单 → 用两个测试账户验证越权，任何"拿到他人身份/资源"即 confirmed。

## 更多真实案例（第三轮单例补充）

（来自第二轮单例、第三轮语义路由归入本类；仅列此前未收录的报告，作案例索引）

- **认证绕过**
  - #1892780 libcurl FTP连接重用未考虑账户参数导致认证绕过
  - #1580493 AWS IAM Authenticator 参数大小写绕过
  - #1357948 路径编码绕过 ingress 外部认证
  - #617896 第三方 IdP 集成导致邮箱验证绕过
  - #770504 客户端篡改服务器响应绕过密码验证
  - #921780 IDOR导致OTP token泄露
  - #855618 移动端deeplink拦截导致账户接管
  - #1357013 邀请链接 token 与邮箱解耦导致账户接管
  - #1590102 安全机制失败时静默降级导致认证绕过
  - #1464396 Cookie前缀欺骗通过URL编码
  - #1026146 SOAP Header认证绕过
  - #497047 CI/CD token绕过用户封禁
  - #975983 Safari URL特殊字符解析绕过Referer校验
  - #922456 OAuth授权流程中邮箱验证缺失导致账户接管
  - #905816 通过 cookie 中的 MD5 密码绕过速率限制暴力破解
  - #1040047 敏感令牌泄露给非预期角色导致邮箱验证绕过
  - #490946 暴露的intent绕过锁保护
  - #1020371 账户关闭后预签名 URL 未失效导致文件上传
  - #2233 利用MySQL字符集截断绕过邮箱域名验证
  - #461308 ActivityPub 协议中 keyId 未校验来源导致身份冒充
  - #587910 禁用 2FA 时未验证密码
  - #218230 利用邮件别名功能接收第三方验证信实现身份绕过
  - #1817214 token可预测性导致账户接管
  - #722748 2FA绕过：登录时设置新提供者
  - #141239 Nginx auth_basic密码截断绕过
  - #204802 环境变量覆盖 socket 路径绕过文件权限
  - #103787 CSRF token 未绑定操作 + _method 覆盖 + 浏览器不发送 Origin 头的组合绕过
  - #1552110 连接复用未验证认证凭据导致认证绕过
  - #747726 Android Activity 启动模式绕过锁屏
  - #532225 Android deeplink 中 navigation_bar_type 参数绕过 host 校验
  - #1172205 注销请求参数缺失导致 token 未撤销
  - #168116 空Referer绕过验证
  - #1108874 Host头注入污染密码重置链接导致账户接管
  - #205908 LDAP认证时未强制应用用户过滤器导致任意有效账户登录
  - #1363672 输入规范化不完整绕过限流
  - #2410774 QUIC 证书验证绕过
  - #796956 多步流程依赖URL路径且无服务端状态机校验导致认证绕过
- **授权绕过**
  - #1485500 S3 签名 URL 路径解析绕过：使用 `/.` 和 `?` 注释掉后续路径
  - #703058 ASP.NET path parsing bypass of redirect rules
  - #674195 账户关联未验证所有权导致数据泄露
  - #1023669 WebSocket事件订阅未授权导致信息泄露
  - #358339 WebDAV搜索和预览API绕过文件访问控制
  - #1751258 通过篡改 noteable_type 参数绕过项目权限检查，访问私有 personal_snippet
  - #312647 Onebox preview bypassing access control via user-controlled parameter
  - #1034346 对象关联劫持：孤儿附件与多态关联绕过授权
  - #901775 利用apps权限提取analytics token绕过权限限制
  - #1424291 内容协商绕过授权检查（Accept: application/json）
  - #423496 邀请token未绑定商店ID导致跨商店注册绕过
  - #2746 S3 URL可预测性结合信息泄露实现数据抓取
  - #429000 IDOR结合CAC认证绕过
  - #1193062 外部用户通过项目令牌提升权限
  - #1519099 Electron 默认配置下 renderer 进程可访问蓝牙设备（Web Bluetooth API）
  - #700831 第三方应用泄露Access Token导致权限撤销失效
  - #213942 文件生成机制与策略继承脱节导致 IDOR
  - #698708 签名URL刷新绕过权限撤销
  - #781150 GraphQL node接口绕过基于角色的授权检查
  - #871749 GraphQL嵌套查询泄露空引用关联数据
  - #1257428 第三方应用代理绕过内部API权限检查
- **IDOR**
  - #1501611 GraphQL IDOR：可预测对象ID与缺失对象级授权
  - #835005 GraphQL泄露内部ID结合IDOR实现组织接管
  - #134299 多态关联 IDOR（noteable_id 跨项目引用）
  - #243943 低权限用户通过IDOR获取商店敏感信息
  - #1892200 IDOR：未验证关联对象权限导致跨组关联
- **证书验证绕过**
  - #329645 LibreSSL和BoringSSL静默忽略证书主机名验证
  - #1583680 Undici ProxyAgent 未使用 CONNECT 隧道导致证书验证失效
  - #1429694 Node.js 证书验证绕过：解析 OpenSSL 打印函数输出导致 SAN 注入
- **协议行为利用**
  - #895727 编码cookie名称绕过安全前缀
  - #731878 DKIM签名绕过通过From头解析差异
  - #425314 API 签名重放与 payload 修改
- **状态混淆**
  - #1615790 过期令牌仍被服务端接受（状态混淆）
  - #1350401 密码重置流程状态混淆绕过邮箱验证
- **状态一致性**
  - #1088159 权限传播状态不一致导致提权
  - #1285226 密码过期状态与token认证不一致导致授权绕过
- **权限残留**
  - #55670 删除用户后权限残留导致越权
  - #1596663 角色变更后权限残留
- **IDOR账户接管**
  - #842625 IDOR 获取敏感信息结合密码重置实现账户接管
- **IDOR信息泄露**
  - #447930 GraphQL node 接口暴露内部主键导致 IDOR
- **IDOR业务逻辑**
  - #743953 导入功能未过滤关联属性导致IDOR
- **业务逻辑认证**
  - #1330529 OTP 验证流程参数篡改导致未授权认领
- **虚拟主机混淆**
  - #501 TLS 虚拟主机混淆导致跨域冒充
- **连接复用**
  - #1565624 curl 连接复用忽略安全选项
- **弱类型比较绕过**
  - #236552 openssl_verify 返回值弱类型比较绕过
- **API认证绕过**
  - #1342088 通过直接调用后端API绕过UI限制进行账户接管
- **会话伪造**
  - #1380121 弱密钥伪造会话结合密码重置接管管理员
- **线程局部变量**
  - #241244 线程局部变量残留导致认证绕过
- **参数解析差异**
  - #126522 参数解析差异（分号分隔）绕过认证
- **TLS绕过**
  - #2298922 TLS 会话重用绕过 OCSP 验证
- **协议混淆**
  - #423467 WebSocket消息类型混淆覆盖公钥
- **Cookie绕过**
  - #1553301 curl cookie 尾点绕过 TLD 限制
- **权限提升**
  - #827816 客户端信任权限标志导致权限提升
- **JWT验证缺陷**
  - #736522 JWT验证逻辑不完整导致身份伪造
- **2FA绕过**
  - #128085 参数优先级导致 2FA 绕过
- **账户绑定缺陷**
  - #1018489 未验证邮箱账户添加外部登录
- **origin校验绕过**
  - #129873 String.search() 隐式正则导致 origin 校验绕过
- **token重用**
  - #124845 跨账户 token 重用绕过密码验证
- **速率限制绕过**
  - #1040471 利用换行符绕过速率限制
- **Service Worker与OAuth**
  - #1439552 Service Worker 拦截 OAuth 响应窃取令牌
- **JWT与2FA绕过**
  - #892337 JWT 路径遍历 + CSS 数据外泄绕过 2FA
- **账户接管**
  - #785833 邮箱重复注册结合密码重置导致账户接管
- **会话固定**
  - #423136 会话固定结合XSS实现跨应用身份冒充
- **邮箱验证缺陷**
  - #968165 邮箱验证仅检查域名部分导致信息泄露
- **密码重置缺陷**
  - #244612 密码重置链接未随邮箱变更失效
- **未文档化端点**
  - #1521336 未文档化内部端点绕过权限
- **状态同步**
  - #608656 禁用账户后 GraphQL 端点未同步状态检查导致授权绕过
- **token权限**
  - #1193321 受限 token 可修改自身权限导致权限提升
- **角色提升**
  - #403039 黑名单角色提升绕过（通过中间角色）
- **权限模型**
  - #667408 新功能未继承现有权限模型导致信息泄露
- **域名所有权**
  - #1767771 API 端点未验证域名所有权导致子域名接管
- **联邦权限**
  - #1990443 联邦分享权限提升通过伪造通知
- **信任头**
  - #343626 信任Referer头进行权限校验导致提权
- **跨组织token**
  - #809816 跨组织token未校验资源归属导致提权
- **时间窗口**
  - #1043480 授权检查时间窗口绕过
- **响应状态码**
  - #1806387 修改HTTP响应状态码绕过基于重定向的访问控制
- **HMAC**
  - #416983 静态HMAC不绑定用户身份导致权限撤销后仍可重用
- **框架行为利用**
  - #1095612 Kubernetes 验证准入 webhook 的 oldObject 字段未正确传递导致绕过
- **签名绕过**
  - #789579 AWS SDK预签名URL未签名content-length导致上传大小限制绕过
- **参数解析**
  - #1559262 Rails数组参数解析导致批量token验证绕过速率限制
- **竞争条件**
  - #55140 OAuth2 实现中的竞争条件导致 token 撤销绕过

<!-- supplementary-reference:start -->

---

## 补充参考资料

> 本节参考正文按 MIT 许可提供，保留 Copyright (c) 2026 galact-byte；完整许可见 `licenses/Security-Skills-MIT.txt`。本节经过标题与引用适配，不改变其他内容的许可。

### 来源 SKILL.md 正文

### Crown Jewel Targets

Auth bypass is consistently one of the highest-paying vulnerability classes in bug bounty because it directly violates the most fundamental security control. High-value targets include:

- **SSO/SAML implementations** at enterprise SaaS companies (Slack, Okta, OneLogin integrations) — payouts regularly in the $5K–$25K+ range
- **Admin panels and partner/internal portals** — subdomain-separated admin surfaces like `partners.shopify.com`, `admin.company.com`
- **Third-party auth plugin integrations** — WordPress plugins (OneLogin, WP-SAML-Auth), Drupal SSO modules, any CMS with pluggable auth
- **XMLRPC endpoints** on WordPress — often forgotten, bypasses standard WP auth flows entirely
- **OAuth callback flows** — state parameter mishandling, redirect_uri mismatches
- **API authentication layers** — especially where auth was bolted on after the fact

**Asset priority:** Targets with federated identity (SAML, OAuth, OIDC) connected to large user populations. Partner/reseller portals are particularly juicy because they often have elevated permissions and less security scrutiny than the main product.

---

#### SSH certificate-authority trust forgery (Git-hosting / enterprise platforms)
When an org or instance registers an SSH certificate authority, cert `principals` may not be bound server-side to the requesting identity — a member can mint a cert asserting another user's principal and authenticate as them (e.g. modify another user's resource given only its URL). Add SSH-CA trust to the auth-surface list on Git-hosting targets; niche/platform-specific. Disclosed: reports/1901040.

### Attack Surface Signals

**URL patterns to hunt:**
```
/xmlrpc.php
/wp-login.php
/saml/
/sso/
/auth/saml/callback
/oauth/callback
/partners.*
/admin.*
/?wc-api=
/api/v*/auth
/login?redirect=
/accounts/login
```

**Response headers signaling SSO:**
```
X-Frame-Options: SAMEORIGIN (common on SSO portals)
Set-Cookie: SAMLResponse=
Location: https://idp.company.com/saml
WWW-Authenticate: Bearer realm="partners"
```

**JS patterns indicating federated auth:**
```javascript
// Look for in page source
samlRequest
RelayState
SAMLResponse
onelogin
shibboleth
okta
passport.js authenticate
```

**Tech stack signals:**
- WordPress + any SSO plugin → check XMLRPC separately
- Shopify Partner API exposure → cross-tenant privilege escalation risk
- Any app advertising "SSO enabled" or "Login with [Enterprise IdP]"
- Separate subdomains for admin/partner that share session cookies with main domain
- Applications using `SimpleSAMLphp`, `ruby-saml`, `python-saml`

**Burp passive scan triggers:**
- `SAMLResponse` in any POST body
- `openid_connect` or `id_token` in responses
- Cookie domains set to `.company.com` (wildcard)

---

### Step-by-Step Hunting Methodology

1. **Map all authentication entry points**
   - spider the target for every login surface: main login, admin login, API login, partner portal, mobile API endpoints
   - check `robots.txt`, JS files, and the wayback machine for forgotten endpoints like `/xmlrpc.php`

2. **Identify the auth mechanism per entry point**
   - Is it forms-based, SAML, OAuth, API key, session token?
   - For WordPress: always probe `/xmlrpc.php` even if the main login is SSO-protected

3. **Test XMLRPC independently of SSO**
   - If site uses SSO (e.g., OneLogin), manually POST to `/xmlrpc.php`
   - XMLRPC uses WordPress-native credentials, not SSO — test with `system.listMethods` first, then `wp.getUsersBlogs`

4. **Enumerate SAML implementation**
   - Capture a valid SAMLResponse via Burp
   - Decode the Base64 payload, inspect the XML
   - Test signature stripping, comment injection, and XML wrapping attacks
   - Test if SP validates the signature at all (send unsigned assertion)

5. **Test cross-portal session/token reuse**
   - Log into `partners.shopify.com` type portals
   - Attempt to use the issued token/cookie against the main admin portal
   - Look for shared cookie domains, shared JWT secrets, or API tokens that work across contexts

6. **Fuzz auth parameters**
   - Null/empty passwords, `password[]=array`, SQL in username field
   - Try `admin`/`admin`, `test`/`test` on staging subdomains
   - Modify `role`, `is_admin`, `user_type` in JWTs (none algorithm, weak secret)

7. **Check redirect and state parameters**
   - Does removing `state` from OAuth break anything?
   - Can you change `redirect_uri` to an open redirect target?
   - Does the `RelayState` in SAML get validated?

8. **Verify impact by escalating privileges**
   - Don't stop at login — prove you can access admin functions, other users' data, or sensitive configuration
   - Screenshot the highest-privilege action you can perform

---

### Legacy-Protocol Matrix (Probe These First on Any Custom-Branded Login)

When a target has a custom, branded login UI (e.g. `customlogin.aspx`, `/auth/signin`, `/account/login`), **always probe the platform's legacy protocol endpoints with native credentials** in parallel. These endpoints frequently outlive the custom UI's protections and accept native credentials with NO rate limit, NO MFA challenge, NO CAPTCHA, NO anti-automation. This is the WordPress XMLRPC pattern generalised across CMS / portal / framework stacks.

| Target tech | Legacy endpoint(s) to probe | Native-cred bypass surface |
|---|---|---|
| **WordPress** | `/xmlrpc.php` (`system.listMethods`, `wp.getUsersBlogs`, `system.multicall`) | Native WP user/pass; bypasses SSO, MFA, IP-allow rules on `/wp-login.php` |
| **WordPress (REST)** | `/?rest_route=/wp/v2/users`, `/wp-json/wp/v2/users` | User enumeration anonymously even when login page is hardened |
| **SharePoint (any version)** | `/_vti_bin/Authentication.asmx` (`Mode` + `Login` SOAP ops) | Native Forms-auth credential; FedAuth cookie returned; no rate limit on this endpoint observed on SP2013 farms — **this is the canonical SP equivalent of the WP XMLRPC bypass** |
| **SharePoint legacy** | `/_vti_bin/_vti_aut/author.dll`, `/_vti_bin/_vti_adm/admin.dll`, `/_vti_bin/owssvr.dll` | FrontPage RPC; sometimes still wired to credential validators |
| **SharePoint REST** | `/_api/contextinfo` (POST), `/_api/$metadata` | Anonymous FormDigest issuance; full API surface enumeration |
| **Atlassian (Jira / Confluence)** | `/rest/auth/1/session` (basic-auth), `/rest/api/2/myself`, legacy `/rest/api/1.0/` | Native credentials accepted on `/rest/auth/1/session` even when Atlassian Crowd / Atlassian Access SSO is enforced on the UI |
| **Drupal** | `/jsonapi/`, `/user/login?_format=json` | JSON POST endpoint that accepts native passwords; separate from SSO middleware |
| **Drupal (D7 legacy)** | `/?q=user/login`, `/services/`, `/rest/` | Older REST modules with independent auth |
| **Joomla** | `/administrator/index.php?option=com_login`, `/api/index.php/v1/users` | Native Joomla credentials accepted on admin entry independent of any front-site SSO |
| **Exchange / OWA** | `/EWS/Exchange.asmx`, `/Autodiscover/Autodiscover.xml`, `/Microsoft-Server-ActiveSync` | NTLM / Basic; bypasses OWA UI restrictions (MFA, IP-allow). The classic CVE-2020-0688 / CVE-2021-26855 surface |
| **Citrix NetScaler** | `/vpn/index.html`, `/cgi/login`, `/nf/auth/doAuthentication.do` | Native AD credentials; independent of MFA wrappers |
| **F5 BIG-IP** | `/mgmt/tm/util/bash`, `/tmui/login.jsp` | Native admin credentials |
| **Generic ASP.NET app** | `*.asmx?WSDL`, `*.svc?WSDL`, `trace.axd`, `elmah.axd`, `.disco` | Find every web service; many take credentials independently of the WebForms login |
| **Spring Boot** | `/actuator/*`, `/management/*`, `/api/v1/auth/login`, `/api/v1/swagger-ui` | Actuator endpoints sometimes anonymously enumerable |
| **Jenkins** | `/jnlpJars/jenkins-cli.jar`, `/script`, `/manage`, `/computer/(master)/script` | API tokens + native auth |
| **GitLab** | `/api/v3/*` (deprecated but still on old installs), `/api/v4/users`, `/api/v4/projects` | Personal Access Tokens with looser scoping than UI session |
| **TeamCity** | `/app/rest/users`, `/login.html?username=&password=` (GET-form-login) | Native admin credentials |
| **Apache Tomcat** | `/manager/html`, `/host-manager/html`, `/manager/text/list` | Native Tomcat realm credentials independent of any front auth |
| **WebLogic** | `/console/login/LoginForm.jsp`, `/wls-wsat/*` | Native admin |
| **Oracle EBS / PeopleSoft** | `/OA_HTML/AppsLogin`, `/psp/*/?cmd=login` | Native ERP credentials |

**How to use:**
1. Identify the tech stack from headers + paths (use `hunt-misc` Attack Surface Signals).
2. Find the row above that matches.
3. Probe the legacy endpoint anonymously to confirm it's reachable and not 403/404.
4. Test with synthetic credentials to confirm it accepts native credential format and returns differential responses (success vs failure).
5. Verify there is no rate limit, no lockout, no CAPTCHA — burst 10 requests at the same user, confirm uniform timing.
6. Report as **Critical / High** depending on chain to ATO: an anonymous + unlimited credential brute-force endpoint is consistently Critical on bug-bounty programs.

**Lesson from a authorized engagement:** A an enterprise dealer portal on SharePoint 2013 had a custom branded `customlogin.aspx`. The hunt-auth-bypass skill was loaded but the matrix above did not exist in this document — and the WordPress XMLRPC pattern was not connected to the SharePoint equivalent. `/_vti_bin/Authentication.asmx` was reachable anonymously, accepted unlimited credential attempts with no rate limit and no lockout, and was the highest-impact finding in the engagement. Walking this matrix on the first pass would have surfaced it immediately.

---

### Payload & Detection Patterns

**XMLRPC auth probe (bypasses SSO):**
```bash
curl -s -X POST https://target.com/xmlrpc.php \
  -H "Content-Type: text/xml" \
  -d '<?xml version="1.0"?>
<methodCall>
  <methodName>system.listMethods</methodName>
  <params></params>
</methodCall>'

# If 200 with method list → XMLRPC is enabled, test auth:
curl -s -X POST https://target.com/xmlrpc.php \
  -H "Content-Type: text/xml" \
  -d '<?xml version="1.0"?>
<methodCall>
  <methodName>wp.getUsersBlogs</methodName>
  <params>
    <param><value><string>admin</string></value></param>
    <param><value><string>password</string></value></param>
  </params>
</methodCall>'
```

**SAML signature stripping (send unsigned assertion):**
```python
import base64, re

# Decode captured SAMLResponse
saml_b64 = "BASE64_FROM_BURP"
saml_xml = base64.b64decode(saml_b64).decode()

# Strip the Signature element entirely
stripped = re.sub(r'<ds:Signature.*?</ds:Signature>', '', saml_xml, flags=re.DOTALL)

# Re-encode and submit
print(base64.b64encode(stripped.encode()).decode())
```

**SAML XML comment injection (username confusion):**
```xml
<!-- Original NameID -->
<NameID>attacker@evil.com</NameID>

<!-- Injected to confuse parser -->
<NameID>attacker@evil.com<!---->.victim@company.com</NameID>

<!-- Or namespace confusion -->
<NameID xmlns:evil="http://evil.com">victim@company.com</NameID>
```

**Partner/cross-portal token reuse test:**
```bash
# Get token from partner portal
TOKEN=$(curl -s -X POST https://partners.target.com/login \
  -d 'email=attacker@test.com&password=pass' \
  -c cookies.txt | grep -o 'token=[^;]*')

# Replay against admin portal
curl -s https://admin.target.com/dashboard \
  -H "Authorization: Bearer $TOKEN" \
  -H "Cookie: $TOKEN"
```

**JWT none algorithm attack:**
```python
import base64, json

header = base64.b64encode(json.dumps({"alg":"none","typ":"JWT"}).encode()).decode().rstrip('=')
payload = base64.b64encode(json.dumps({"user_id":1,"role":"admin","email":"victim@company.com"}).encode()).decode().rstrip('=')
token = f"{header}.{payload}."
print(token)
```

**Grep patterns for auth bypass surface:**
```bash
# Find XMLRPC in scope
grep -r "xmlrpc" scope_urls.txt

# Find SSO indicators in JS
grep -rE "(SAMLResponse|samlRequest|RelayState|onelogin|shibboleth)" *.js

# Find partner/admin subdomains
subfinder -d target.com | grep -E "(admin|partner|internal|sso|auth|login)"
```

---

### Common Root Causes

1. **SSO bypasses local auth entirely at the UI layer, but not at the API layer** — developers disable the login form but forget that API endpoints (`/xmlrpc.php`, REST API, mobile API) have their own auth handlers that still accept native credentials.

2. **SAML signature validation is skipped or optional** — library defaults often don't enforce signature checking; developers use `wantAssertionsSigned: false` or fail to configure the IdP certificate correctly.

3. **Shared session infrastructure across different trust levels** — partner portals and admin portals reuse the same session cookie or JWT secret because they're built on the same internal framework, assuming access control at the application layer is sufficient.

4. **Trust inheritance in multi-tenant architectures** — a token issued in a lower-privilege context (partner, reseller) is accepted in a higher-privilege context because the verification only checks signature validity, not the issuance context.

5. **Plugin/module auth is independent of application auth** — every WordPress plugin that handles auth (contact forms, REST API extensions, WooCommerce) may implement its own auth handler inconsistently with the main site's SSO.

6. **XML parsing inconsistencies** — different XML parsers (used by SP vs. IdP) handle comments, namespaces, and whitespace differently, enabling confusion attacks where the signed content differs from the evaluated content.

---

### Bypass Techniques

| Defense | Bypass |
|---|---|
| SSO enforced on login page | Probe alternate entry points: XMLRPC, REST API, mobile API, legacy endpoints |
| SAML signature validation | XML comment injection, namespace wrapping, signature wrapping (XSW), remove signature entirely |
| IP allowlisting on admin portal | Use partner portal token if it shares auth backend |
| Rate limiting on login | XMLRPC allows credential stuffing via `system.multicall` — batches hundreds of auth attempts in one request |
| CSRF token on login form | SAML flow is POST-based cross-origin by design; no CSRF token needed on `/saml/callback` |
| JWT signature validation | `alg: none`, key confusion (RS256 → HS256 with public key as secret), brute-force weak secrets |
| Separate session stores per portal | Check if cookie domain is `.target.com` (wildcard) — cookie bleeds between subdomains |
| MFA on primary login | If SAML SP doesn't enforce MFA at the assertion level and accepts pre-auth assertions, MFA can be skipped |

**XMLRPC multicall for mass auth bypass:**
```xml
<methodCall>
  <methodName>system.multicall</methodName>
  <params><param><value><array><data>
    <value><struct>
      <member><name>methodName</name><value><string>wp.getUsersBlogs</string></value></member>
      <member><name>params</name><value><array><data>
        <value><string>admin</string></value>
        <value><string>password1</string></value>
      </data></array></value></member>
    </struct></value>
    <!-- repeat for each credential pair -->
  </data></array></value></param></params>
</methodCall>
```

---

### Gate 0 Validation

Before writing any report, answer these three questions:

1. **What can the attacker DO right now?**
   Must be: authenticate as another user OR authenticate without valid credentials OR elevate to admin/privileged role. "Partial information disclosure" is not auth bypass.

2. **What does the victim LOSE?**
   Must identify a concrete asset: account takeover of specific user, access to all admin functions, ability to read/modify other tenants' data, or access to privileged APIs. Abstract "security control bypass" without impact is not sufficient.

3. **Can it be reproduced in 10 minutes from scratch?**
   You must be able to: (a) start from a fresh browser/session, (b) follow your exact steps, and (c) arrive at authenticated access to a protected resource. If reproduction requires special preconditions you can't re-create (a specific victim's active session, timing windows), the report needs more work.

---

### Real Impact Examples

**Scenario 1 — SSO Enforcement Bypassed via Forgotten Protocol Endpoint**
A large ride-sharing company enforced SSO (via OneLogin) on all WordPress-based internal/public properties. The XMLRPC endpoint (`/xmlrpc.php`) remained active and accepted WordPress-native credentials entirely independent of the SSO flow. An attacker with any valid WP-native credentials (obtained via credential stuffing or from a previous breach) could authenticate directly through XMLRPC, bypassing MFA, SSO policies, and IP restrictions enforced on the main login form. Impact: Full authenticated access to all WordPress functions available to that user role, including content management and potentially admin functions.

**Scenario 2 — SAML Assertion Forgery via Signature Validation Failure**
A major enterprise communication platform's SAML SP implementation failed to properly validate assertion signatures in specific edge cases. By manipulating the XML structure of a captured SAMLResponse (specifically through comment injection or namespace prefix attacks), an attacker could modify the `NameID` value to impersonate any user in an organization — including workspace administrators — without possessing that user's credentials or private key material. Impact: Complete account takeover of any user within a SAML-enabled organization; attacker gains access to all messages, files, and integrations in the workspace.

**Scenario 3 — Cross-Portal Privilege Escalation via Shared Auth Backend**
An e-commerce platform's partner/reseller portal issued authentication tokens that were validated by the same backend service as the merchant admin portal. A partner-level account (lower trust, external-facing) could use its issued credentials or tokens to authenticate directly against admin-tier API endpoints, bypassing the merchant onboarding and permission assignment flow. Impact: A malicious partner could access any merchant's admin panel, modify store configurations, exfiltrate customer PII and payment data, or install malicious scripts — affecting thousands of merchant storefronts.

---

### Disclosed Report Citations (Backfill +8 — 2016-2025)

The following real, verified bug-bounty / coordinated-disclosure cases extend this skill. Spans 4 SAML subclasses, 4 JWT subclasses, 1 legacy-protocol (XMLRPC), and 2 partner-portal cross-domain reuse patterns.

5. **GitHub Enterprise Server — SAML XSW via parser differential (CVE-2025-25291/25292)** ([H1 #2579939](https://hackerone.com/reports/2579939) · [Blog](https://github.blog/security/sign-in-as-anyone-bypassing-saml-sso-authentication-with-parser-differentials/))
    - Subclass: SAML signature stripping / XSW (parser-differential variant)
    - Payload: signed SAML response; inject a sibling `<Assertion>` so REXML (signature-checker) and Nokogiri (business-logic reader) resolve different nodes via the same XPath. Signature validates against benign node; SP consumes attacker-controlled `<NameID>admin@target</NameID>`
    - Root cause: two XML parsers used for verification vs consumption return different elements for the same XPath
    - Year: 2025 — GitHub Security Lab bounty (program max class, internally rated Critical)

6. **GitHub Enterprise — SAML signature bypass on encrypted assertions (CVE-2024-4985)** ([H1 #2475347](https://hackerone.com/reports/2475347) · [ProjectDiscovery advisory](https://projectdiscovery.io/blog/github-enterprise-saml-authentication-bypass))
    - Subclass: SAML signature stripping (XSW family) when encrypted-assertions feature enabled
    - Payload: forge SAML response with attacker-controlled assertion; exploit improper signature verification on the encrypted-assertion code branch; provision arbitrary user including `site_admin`
    - Root cause: improper cryptographic signature verification on the encrypted-assertion code branch
    - Year: 2024 — bounty undisclosed, CVSS 10.0

7. **Uber — SAML auth bypass on `uchat.uberinternal.com`** ([H1 #223014](https://hackerone.com/reports/223014))
    - Subclass: SAML signature stripping / improper assertion verification (OneLogin SP-side)
    - Payload: replay/modify SAML assertion with forged `NameID`; SP did not strictly validate signature scope, so attacker-controlled assertion accepted, granting OneLogin SSO session to internal chat
    - Root cause: improper SAML signature verification on SP implementation
    - Year: 2017 — **$8,500**

8. **Uber — OneLogin SSO bypass via WordPress XMLRPC** ([H1 #138869](https://hackerone.com/reports/138869))
    - Subclass: WordPress XMLRPC bypassing SSO (legacy-auth path not gated) — canonical Legacy-Protocol Matrix case
    - Payload: OneLogin plugin auto-created WP users with literal password `@@@nopass@@@`. SSO plugin blocked `wp-login.php` only. POST `xmlrpc.php` with `wp.getUsersBlogs` + known shared password → authenticated as any previously-SSO'd user
    - Root cause: SSO enforcement applied at one auth surface (wp-login) but legacy XML-RPC path retained password auth with a guessable shared password
    - Year: 2016 — **$7,000**

9. **Slack — SAML "confused-deputy" assertion reuse** ([Writeup](http://blog.intothesymmetry.com/2017/10/slack-saml-authentication-bypass.html))
    - Subclass: partner-portal / cross-IdP assertion reuse (audience-restriction not validated)
    - Payload: take an old expired GitHub-signed SAML assertion (different audience, different subject) → present to Slack ACS → Slack logs attacker in as the asserted username
    - Root cause: no audience-restriction nor freshness check; trust extended across IdPs
    - Year: 2017 — **$3,000**

10. **HackerOne — SAML signup domain enforcement bypass via control characters** ([H1 #2101076](https://hackerone.com/reports/2101076))
    - Subclass: partner-portal / SAML domain-binding bypass via unicode control characters
    - Payload: new user sign-up at SAML-enforced org; append trailing control character (e.g., `\r`, `\x00`) to email → domain comparison normalises away, signup proceeds → unauthorised access to the org
    - Root cause: inconsistent unicode/control-char normalisation between domain check and identity write
    - Year: 2024 — bounty awarded (amount undisclosed)

11. **8x8 / Jitsi-Meet — JWT alg-confusion (asymmetric verifier accepts symmetric alg)** ([H1 #1210502](https://hackerone.com/reports/1210502))
    - Subclass: JWT alg-confusion (RS256 → HS256 using public key as HMAC secret)
    - Payload: server publishes RS256 verification public key. Send a token with header `{"alg":"HS256"}` signed with that public key as the HMAC secret → Prosody module validates and admits attacker into authenticated/moderator room
    - Root cause: verifier did not enforce `alg=RS256`; allowed symmetric algorithm using the public key as shared secret
    - Year: 2021 — bounty undisclosed

12. **Argo CD (Internet Bug Bounty) — JWT audience claim not validated (CVE-2023-22482)** ([H1 #1889161](https://hackerone.com/reports/1889161))
    - Subclass: token-scope / audience check at issuance not at use (cross-audience token confusion)
    - Payload: obtain any RS256-signed token signed by the cluster's OIDC issuer but minted for a different `aud` (e.g., `kubernetes`) → present it as bearer to Argo CD API → API treats it as valid because it accepted the issuer's signature and skipped `aud` enforcement
    - Root cause: `aud` claim not enforced; signature-trust extended across audiences
    - Year: 2023 — **$2,400** via IBB

---

### Duende BFF — Token-Confusion & Session-Fixation (2024-2026 surface)

Duende BFF deployments expose two distinct auth-bypass families beyond the CSRF angle covered in `hunt-csrf`. Both are documented architectural realities, not unicorn CVEs.

#### Attack class 1 — YARP `UserOrClient` / `UserOrNone` privilege escalation

`Duende.BFF.Yarp` attaches access tokens to proxied routes via `WithAccessToken(TokenType.X)` metadata. The **misconfig pattern**: developer marks a route `UserOrClient` (use user token if logged in, else fall back to *client-credentials* token) intending it for a "public catalog" endpoint. The client-credentials (M2M) token frequently has broader scope (`api.admin`, `internal.read`) than any user token. An **unauthenticated** attacker hitting that route gets the request proxied with the **service-account token attached** to the downstream API — privilege escalation by design when the downstream trusts the bearer.

**Payload shape:** identify a BFF route marked `TokenType.UserOrClient` (visible via 401-vs-200 differential when no session, or via leaked OpenAPI/NSwag spec). Hit it with no cookies → BFF forwards with M2M token granting admin-scope downstream. ([docs.duendesoftware.com/bff/fundamentals/apis/yarp](https://docs.duendesoftware.com/bff/fundamentals/apis/yarp/))

**Adjacent confirmed CVE:** **CVE-2024-51987** in `Duende.AccessTokenManagement.OpenIdConnect` — *"HTTP client uses incorrect token after refresh"* — materially the same family of token-confusion at the proxy layer. Moderate severity, fixed 2024. ([GHSA-...51987](https://github.com/advisories?query=duende))

#### Attack class 2 — Cookie-domain wildcard + sliding expiration = persistent ATO

When BFF session cookie has `Domain=.example.com` (devs do this to share login across `app.` and `admin.`), the `__Host-` prefix protection is dropped. Any sibling subdomain — including a **taken-over** one (`legacy.example.com` CNAMEd to deprovisioned Heroku/S3) — can write `Set-Cookie: .AspNetCore.Cookies=<attacker_session>; Domain=.example.com`. Victim hits `app.example.com` carrying the attacker's session = **session-fixation ATO**.

If `SlidingExpiration=true` (default) and `ExpireTimeSpan` is large (e.g. 8h), an exfiltrated cookie remains valid and keeps sliding forward as long as the attacker periodically calls `/bff/user`. There is no server-side refresh-token rotation check on the cookie itself — only the OIDC token (server-side) rotates. Persistent ATO window per stolen cookie.

**Payload shape:** subdomain takeover → write the BFF session cookie with `Domain=.example.com` → victim's next visit to `app.example.com` adopts attacker's session. Cron-curl `GET /bff/user -H 'X-CSRF: 1' -b '.AspNetCore.Cookies=...'` every 6h indefinitely to keep the session alive.

**Hardening reference:** [docs.duendesoftware.com/bff/fundamentals/session/handlers](https://docs.duendesoftware.com/bff/fundamentals/session/handlers/), [nestenius.se BFF cookie guide](https://nestenius.se/net/bff-in-asp-net-core-3-the-bff-pattern-explained/), [Langkemper on `__Host-` prefix](https://www.sjoerdlangkemper.nl/2017/02/09/cookie-prefixes/).

#### Attack class 3 — `/bff/user` claim disclosure

`GET /bff/user` returns the **full claim set** of the active session as a JSON array — `sub`, `sid`, `email`, `bff:session_expires_in`, `bff:session_state`, `bff:logout_url`, plus every custom claim the OP issued (department, role, internal employee ID, tenant ID). The endpoint is gated only by session cookie + `X-CSRF: 1`. If `AnonymousSessionResponse=Response200` is set, the endpoint also acts as a session probe (200 + claims vs 200 + `null`) usable as an auth-state oracle. Low/Medium info-disclosure on its own; valuable as recon for the YARP token-confusion class above. ([docs.duendesoftware.com/bff/fundamentals/session/management/user](https://docs.duendesoftware.com/bff/fundamentals/session/management/user/))

#### Evidence strength + reporting tip

No Duende.BFF-direct CVE exists. The three classes are exploitable via real-world misconfigurations; CVE-2024-51987 and CVE-2025-26620 in the adjacent `Duende.AccessTokenManagement` packages make token-confusion a confirmed family. **Report by chain impact** (e.g., "low-priv session reaches admin-scope downstream API via UserOrClient route" → Critical) rather than by CVE citation, since the issue is design-level.

Cross-references for the chain:
- `hunt-csrf` — the role-partitioned antiforgery class (the CSRF angle on the same BFF surface).
- `hunt-subdomain` — required primitive for the cookie-domain attack.

---

### Function-Level Access Control (Broken Authorization)

Authentication bypass gets you *in*; **function-level access control** failures let an already-authenticated low-privilege user reach privileged *functions* the UI never offered them. This is the authorization sibling of `hunt-idor` (object-level access) — test both whenever you hold any authenticated session.

**The sibling-function rule:** if 9 endpoints under a path enforce auth/role middleware, the 10th that doesn't is your bug. Admin route families are the highest-yield place to look:

```
/api/admin/users   → has auth middleware
/api/admin/export  → often MISSING it
/api/admin/delete  → often MISSING it
/api/admin/reset   → often MISSING it
```

**Anti-patterns to grep for:**
```javascript
// Missing middleware on a sibling route
router.get('/admin/users',  authenticate, authorize('admin'), getUsers);
router.get('/admin/export', getExport);            // No middleware!

// Client-side role check only — server never re-checks
if (user.role === 'admin') showAdminButton();      // frontend gate
app.post('/api/admin/delete', deleteUser);         // no server-side check
```

**How to hunt:** enumerate every privileged endpoint (admin/export/delete/reset/impersonate, GraphQL admin queries), then replay each from a *regular* authenticated session — and again with no session. A 200 (or a differential vs the 403 its siblings return) is broken function-level access control.

**Real paid example — HackerOne TrustHub:** `POST /graphql` with the `TrustHubQuery` operation had no authorization check — a regular user could read all vendors' data (CVSS 8.7, High). The object-level variant (e.g. a WebSocket `get_history` accepting an arbitrary UUID with no ownership check) belongs to `hunt-idor`.

---

### Trusted-Header Auth Bypass (header-spray class)

A distinct, high-frequency class separate from the SSO/SAML/JWT taxonomy above: an internal trust header the edge is *supposed* to strip but doesn't, so an external request carrying it is treated as pre-authenticated. Found by spraying a header catalogue across the whole infra, then fuzzing the identity value. Two axes — the header alone is only half the test.

**Header catalogue to spray** (on any endpoint that returns 401/403 unauthenticated):
```
X-Forwarded-User / X-Forwarded-Email / X-Forwarded-Preferred-Username
X-Remote-User / X-Authenticated-User / X-User / X-User-Id / X-Uid
X-Customer-Id / X-Account-Id / X-Tenant-Id
X-Admin / X-Is-Admin / X-Role / X-Auth-Request-User
X-Consumer-Username / X-Consumer-Custom-Id        (Kong gateway)
X-WEBAUTH-USER                                    (reverse-proxy SSO)
```

**Identity-value fuzzing** (the second axis):
- your own account's UID / username / email on the program — baseline that proves the header is honored at all
- another user's UID / username / email — cross-user read (→ IDOR/ATO)
- sequential numeric IDs (`1`, `2`, …) and `admin` / `administrator` / `root` / `0`
- empty and wildcard values — some backends treat `*` or empty as superuser

**Why it pays:** the header is trusted at the app tier that assumes the proxy stripped it, and the strip rule is frequently per-route — one unstripped route authenticates you as anyone. Spray it across *every* host and route family and it becomes a standing, repeatable sweep, not a one-off.

**Validation:** a differential — the same request with vs without the header flips 401/403 → 200 and returns *that identity's* data. Confirm with two identities (yours plus a second) so it is provably cross-user, not merely "a header changed the response." Critical when it reaches another user's data or an admin function; otherwise High.

---

### Related Skills & Chains

- **`hunt-idor`** — Auth bypass without object-level access is half a finding; pair them. Chain primitive: legacy `/v1/users/{id}` route missing both auth middleware AND ownership check = unauthenticated cross-tenant data read via direct ID substitution → full PII dump from "I am nobody" starting position.
- **`hunt-ato`** — Auth-bypass primitives feed the ATO funnel. Chain primitive: XMLRPC native-cred acceptance + no rate limit on `wp.getUsersBlogs` → credential-stuff with breach corpus from `hunt-misc` recon → `system.multicall` batches 1000 cred pairs per request → one valid pair = ATO bypassing the SSO + MFA the UI enforces.
- **`hunt-sharepoint`** — The SP equivalent of the WordPress XMLRPC pattern lives here. Chain primitive: `/_vti_bin/Authentication.asmx` anonymous reachable + native Forms-auth credential accepted + zero rate limit = unlimited credential brute-force endpoint bypassing custom-branded `customlogin.aspx` protections → FedAuth cookie → full SharePoint farm access.
- **`security-arsenal`** — Pull the JWT-attack payloads section (alg=none, kid path-traversal, JWK injection, RS256→HS256 key confusion) when JWT validation is the auth wall; pull the SAML signature-stripping section when the SP accepts unsigned assertions.
- **`triage-validation`** — Run the Pre-Severity Gate before claiming Critical on an "auth bypass" that only enumerates usernames or only reveals a 401-vs-403 differential. Username enumeration alone without lockout-amplification is consistently N/A or Informational on H1.

<!-- supplementary-reference:end -->
