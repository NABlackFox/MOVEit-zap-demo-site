# Sample report section: OWASP ZAP

> **How to use this sample.** This is a model of how the ZAP section of your report can use the tool's official manual (the ZAP User Guide) as its main reference, as Tutorial 9 asks. Rewrite it in your own words, add your own screenshots from the demo, and check it against your assessment brief and template before you submit. The results below come from a real ZAP 2.16 scan of the ShareBox practice site. Your numbers may differ slightly. Citations are in IEEE style, like your Assessment 1.

---

## X. Tool: OWASP Zed Attack Proxy (ZAP)

### X.1 What the tool is

ZAP is a free, open-source web application security scanner. It sits between the browser and the web application as an intercepting proxy, so it can record, inspect and change every request and response [1]. The ZAP User Guide describes two kinds of automated testing. Passive scanning only examines the traffic that passes through ZAP and does not change it [2]. Active scanning "attempts to find potential vulnerabilities by using known attacks against the selected targets," and the manual warns that it should not be used on applications you do not own [3]. ZAP is installed by default on Kali Linux, where it is started with the `zaproxy` command [4].

### X.2 Why it fits this case

The 2023 MOVEit Transfer breach (CVE-2023-34362) was caused by a SQL injection flaw in a web-facing file-transfer application, which the CL0P group exploited to steal data from many organisations [5], [6]. ZAP's active scanner includes a SQL Injection rule (alert 40018) that tests every parameter it finds [7]. This makes ZAP a suitable tool for finding this class of flaw before attackers do.

### X.3 Method

To demonstrate the tool safely, a small, deliberately vulnerable file-transfer site called "ShareBox" was run on `127.0.0.1` inside a Kali Linux virtual machine. It had a login form and a file search built with string-joined SQL queries, and an admin page that trusted a client-supplied `X-User-Role` header. A second, fixed copy of the site was run on another port for comparison. Only these two local sites were scanned.

The steps followed the ZAP User Guide:

1. **Automated Scan from the Quick Start tab** with the target URL and the traditional spider enabled [8].
2. **Spidering** to discover pages and forms. The spider found `/`, `/files`, `/login` (GET and POST), `/admin` and `/logout` [9], shown in the Sites tab [10].
3. **Passive scanning** of the spidered traffic [2].
4. **Active scanning** of all discovered parameters with the default policy [3]. The results were reviewed in the Alerts tab [11].
5. **Manual testing** of the header flaw. The 403 response for `/admin` was found in the History tab [12] and resent with the Manual Request Editor [13] after adding `X-User-Role: admin`.
6. **Retesting** the fixed site with the same steps.

*[Figure X.1: ZAP Quick Start Automated Scan screen with the target URL. Insert your screenshot.]*

### X.4 Results

**Table X.1 – ZAP alerts, vulnerable site vs fixed site**

| Risk | ZAP alert | Vulnerable site | Fixed site |
|---|---|---|---|
| High | SQL Injection – SQLite [7] | `username`, `password` (`/login`), `q` (`/files`) | Not raised |
| Medium | Content Security Policy (CSP) Header Not Set [14] | All pages | Not raised |
| Medium | Missing Anti-clickjacking Header [15] | All pages | Not raised |
| Medium | Absence of Anti-CSRF Tokens [16] | Login form | Not raised |
| Low | X-Content-Type-Options Header Missing [17] | All pages | Not raised |
| Low | Server Leaks Version Information [18] | All pages | Not raised |
| Info | Authentication Request Identified, User Agent Fuzzer, User Controllable HTML Element Attribute | Raised | Raised (informational only) |

For the SQL injection alert, ZAP sent a single quote (`'`) as the attack. The response contained a SQLite error message, which ZAP used as evidence that the input was being placed inside the SQL query [7].

*[Figure X.2: Alert details for "SQL Injection – SQLite" showing the attack and the evidence. Insert your screenshot.]*

ZAP's automated scan did **not** raise an alert for the trusted header on `/admin`. When the request was resent in the Manual Request Editor with `X-User-Role: admin` added, the response changed from 403 Forbidden to 200 OK and showed the admin page without a login [13]. This shows a limit of automated scanning: logic flaws, such as trusting a header the client controls, need a human tester who uses the tool's manual features.

*[Figure X.3: Manual Request Editor with the added header and the 200 OK response. Insert your screenshot.]*

### X.5 Remediation and verification

Each ZAP alert page gives a recommended solution. For SQL injection, the manual advises not to "create dynamic SQL queries using simple string concatenation" and to use parameterised queries [7]. This agrees with the OWASP SQL Injection Prevention Cheat Sheet [19]. The fixed site:

- uses parameterised queries (`?` placeholders) for the login and the search, and stores password hashes;
- rejects any request that carries the internal `X-User-Role` header (HTTP 400), and takes the user's role only from the server-side session set at login;
- adds the security headers and the anti-CSRF token named in the alert solutions [14]–[18].

A second scan of the fixed site raised no High, Medium or Low alerts, and the manual header test returned 400 Bad Request. This confirms the fixes worked.

### X.6 Strengths and limitations

**Strengths:** ZAP is free and open source. It is preinstalled on Kali [4], and its Quick Start makes a first scan easy [8]. Each alert links to a manual page with an explanation and a fix [7].

**Limitations:** active scanning is an attack and needs permission [3]. Automated scans can miss business-logic flaws, as the header test showed, and can report false positives, so every alert must be checked by hand. Results also depend on how well the spider covers the site [9].

---

## References

Accessed 16 Dec. 2026. References [1]–[3] and [7]–[18] are the official ZAP User Guide (the tool's manual), the main reference for this section.

[1] ZAP Dev Team, "Getting Started," *ZAP*. [Online]. Available: https://www.zaproxy.org/getting-started/

[2] ZAP Dev Team, "Passive Scan," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/pscan/

[3] ZAP Dev Team, "Active Scan," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/ascan/

[4] Kali Linux, "zaproxy," *Kali Linux Tools*. [Online]. Available: https://www.kali.org/tools/zaproxy/

[5] NIST National Vulnerability Database, "CVE-2023-34362 Detail," 2023. [Online]. Available: https://nvd.nist.gov/vuln/detail/CVE-2023-34362

[6] Cybersecurity and Infrastructure Security Agency (CISA) and FBI, "#StopRansomware: CL0P Ransomware Gang Exploits CVE-2023-34362 MOVEit Vulnerability," Advisory AA23-158A, Jun. 2023. [Online]. Available: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-158a

[7] ZAP Dev Team, "SQL Injection (alert 40018)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/40018/

[8] ZAP Dev Team, "Quick Start," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/quick-start/

[9] ZAP Dev Team, "Spider," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/spider/

[10] ZAP Dev Team, "Sites tab," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/ui/tabs/sites/

[11] ZAP Dev Team, "Alerts," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/alerts/

[12] ZAP Dev Team, "History tab," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/ui/tabs/history/

[13] ZAP Dev Team, "Manual Request Editor dialog," *ZAP User Guide* (Requester add-on). [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/requester/dialogs/

[14] ZAP Dev Team, "Content Security Policy (CSP) Header Not Set (alert 10038)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10038/

[15] ZAP Dev Team, "Anti-clickjacking Header (alert 10020)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10020/

[16] ZAP Dev Team, "Absence of Anti-CSRF Tokens (alert 10202)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10202/

[17] ZAP Dev Team, "X-Content-Type-Options Header Missing (alert 10021)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10021/

[18] ZAP Dev Team, "HTTP Server Response Header (alert 10036)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10036/

[19] OWASP Foundation, "SQL Injection Prevention Cheat Sheet," *OWASP Cheat Sheet Series*. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
