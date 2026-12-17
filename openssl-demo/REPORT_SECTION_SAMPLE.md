# Sample report section: Control 2, client-side encryption with OpenSSL

> **How to use this sample.** This is a model of what the OpenSSL part of the white paper can look like, with the OpenSSL manual as the main reference, as Tutorial 9 asks. Rewrite it in your group's own words and fit it to your report's length and headings. Renumber the references to follow on from the ones already in your report (the MOVEit sources [10] and [11] are probably already there). About 750 words without the tables.

---

## X. Control 2: Client-side encryption with OpenSSL

### X.1 What the control is

Client-side encryption means a file is encrypted on the sender's own computer before it is uploaded, and only the sender and the intended receiver hold the key. The file-transfer platform stores and forwards ciphertext but never holds the key, so it cannot read the content. We use OpenSSL, a free and widely used open-source cryptography toolkit, to apply this control. Its command-line program is installed by default on Kali Linux and most Linux systems [8].

### X.2 Why it addresses the MOVEit breach

In the 2023 MOVEit Transfer breach, the CL0P group used an SQL injection flaw (CVE-2023-34362) to install a web shell on internet-facing MOVEit servers and copy the files stored there [10], [11]. MOVEit did encrypt stored files, but the server itself encrypted and decrypted them, so the keys were available to anyone who controlled the server. Once the attackers were in, that encryption gave little protection.

Client-side encryption changes who holds the key. Even if an attacker fully compromises the transfer server, as happened with MOVEit, the stolen files are ciphertext and the key is not on the server to steal. Control 1 (finding the injection flaw with OWASP ZAP) tries to stop the break-in; Control 2 limits the damage if a break-in still happens. Together they give defence in depth.

| | Server-side encryption (MOVEit) | Client-side encryption (OpenSSL) |
|---|---|---|
| Who encrypts | The transfer server | The sender's computer |
| Where the key is kept | On the server | Only with the sender and receiver |
| Result of a server compromise | Readable files can be taken | Only ciphertext can be taken |

### X.3 How the tool is used

The steps below follow the official OpenSSL manual pages, which are our main reference for using the tool.

**1. Encrypt the file (sender).** The `openssl enc` command encrypts a file with a symmetric cipher [1]. We use AES with a 256-bit key:

```
openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -salt -in payroll.csv -out payroll.csv.enc
```

The manual explains that `-pbkdf2` derives the key from the passphrase with the PBKDF2 algorithm, with a default of 10,000 iterations unless `-iter` sets another number; more iterations make brute-force guessing of the passphrase slower [1]. We use 100,000. The `-salt` option, which is the default, adds random salt that is stored at the start of the output file [1]. The passphrase is typed at a prompt, so it does not appear on screen or in the shell history; other ways to supply it are listed in the `openssl-passphrase-options` page [2].

**2. Upload only the ciphertext.** The `.enc` file is uploaded through the transfer platform as normal. The platform needs no change.

**3. Decrypt (receiver).** The receiver runs the same command with `-d` and the shared passphrase [1], then checks that the file is unchanged by comparing SHA-256 digests with `openssl dgst -sha256` [6].

**4. Share the key safely with RSA (optional).** A shared passphrase still has to reach the receiver. Public-key cryptography solves this. The receiver creates an RSA key pair with `openssl genpkey` [4] and publishes only the public key, extracted with `openssl pkey -pubout` [7]. The sender creates a random file key with `openssl rand` [3], encrypts the file with it, then encrypts the file key with the receiver's public key using `openssl pkeyutl -encrypt -pubin` and OAEP padding [5]. Only the receiver's private key can recover the file key, so both files can travel through the platform safely.

### X.4 Demonstration

We tested the control on Kali Linux with a local practice file-transfer site (ShareBox) and a fictional payroll file. After the encrypted file was uploaded, we played the attacker and copied it straight from the server's storage folder. The copy was unreadable: it began with the salt header followed by random-looking bytes, a search for an employee's name found nothing, and decryption with a guessed password failed with a "bad decrypt" error. The receiver decrypted it with the correct passphrase, and the SHA-256 digests of the original and the decrypted file matched. As a contrast, we stored a file encrypted with a key kept on the same server, the MOVEit situation, and the "attacker" read it in plain text with one command.

*(Add 2 or 3 screenshots from the demo here: the ciphertext as the attacker sees it, the failed guess, and the matching digests.)*

### X.5 Limitations

- **It protects the stored copy, not the endpoints.** If the sender's or receiver's computer is compromised, the file can be taken before encryption or after decryption.
- **Key management is the hard part.** A weak passphrase can be guessed offline, and a lost key means a lost file. Organisations would need a key-sharing process (for example RSA, as above) and staff training.
- **No tamper detection.** The OpenSSL manual states that `enc` "does not support authenticated encryption modes like CCM and GCM, and will not support such modes in the future" [1]. AES-CBC hides content but does not prove the file was not changed. A production solution should use a tool with authenticated encryption or digital signatures.
- **Usability.** A command-line tool suits a demonstration; an organisation would wrap the same idea into its transfer software or use an established client-side encryption product.

---

## References (IEEE)

[1] OpenSSL Project, "openssl-enc: symmetric cipher routines," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-enc/ (accessed Dec. 16, 2026).

[2] OpenSSL Project, "openssl-passphrase-options: pass phrase options," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-passphrase-options/ (accessed Dec. 16, 2026).

[3] OpenSSL Project, "openssl-rand: generate pseudo-random bytes," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-rand/ (accessed Dec. 16, 2026).

[4] OpenSSL Project, "openssl-genpkey: generate a private key or key pair," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-genpkey/ (accessed Dec. 16, 2026).

[5] OpenSSL Project, "openssl-pkeyutl: asymmetric key command," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-pkeyutl/ (accessed Dec. 16, 2026).

[6] OpenSSL Project, "openssl-dgst: perform digest operations," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-dgst/ (accessed Dec. 16, 2026).

[7] OpenSSL Project, "openssl-pkey: public or private key processing command," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-pkey/ (accessed Dec. 16, 2026).

[8] OpenSSL Project, "openssl: OpenSSL command line program," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl/ (accessed Dec. 16, 2026).

[10] Mandiant, "Zero-day vulnerability in MOVEit Transfer exploited for data theft," Jun. 2023. [Online]. Available: https://cloud.google.com/blog/topics/threat-intelligence/zero-day-moveit-data-theft

[11] CISA and FBI, "#StopRansomware: CL0P ransomware gang exploits CVE-2023-34362 MOVEit vulnerability," Advisory AA23-158A, Jun. 7, 2023. [Online]. Available: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-158a

*(Numbers match the demo guide; [9], the curl manual, is only used in the guide. Renumber when you merge into the report.)*
