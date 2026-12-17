# Class demo: client-side encryption with OpenSSL

**Control #2 in our white paper:** encrypt files on the sender's computer *before* they are uploaded, with a key the file-transfer platform never stores. This guide shows it in about 10 minutes on Kali Linux, using a small upload edition of our ShareBox practice site.

**The point to make in one sentence:** in the MOVEit breach the attackers got into the server, and the server could read every file, so they could too. If the files had been encrypted on the sender's machine first, the stolen copies would have been useless.

> Everything here is made up and runs on `127.0.0.1` inside the Kali VM. The payroll file is fake.

> **Main reference: the official OpenSSL manual.** As Tutorial 9 asks, every command below is taken from the tool's own documentation, and each step says which manual page it comes from. The numbers like **[1]** match the reference list at the end (section 11), in the same IEEE style as our report. The same pages are on Kali offline: type `man openssl-enc` (press `q` to quit). Showing that page for 10 seconds in class is a good way to show where the commands come from.

---

## 0. Words for the slide (first-year level)

| Word | Meaning |
|---|---|
| **Plaintext** | The readable file (`payroll_Q4.csv`). |
| **Ciphertext** | The scrambled file (`payroll_Q4.csv.enc`). |
| **AES-256** | A symmetric cipher: the **same** secret locks and unlocks. 256 is the key length in bits. |
| **Passphrase + PBKDF2** | You type a passphrase; PBKDF2 turns it into a 256-bit key, slowly on purpose (100,000 rounds) so password guessing is slow. |
| **Salt** | Random bytes mixed in, so the same passphrase gives a different key each time. That is the `Salted__` you will see at the start of the file. |
| **RSA** | Asymmetric: a **public key** locks, only the matching **private key** unlocks. Handy for sending the AES key. |

The manual pages that explain these words are `openssl-enc` [1] (AES, PBKDF2, salt) and `openssl-pkeyutl` [5] (RSA encryption).

---

## 1. Before class (5 minutes, inside Kali)

1. Copy the `openssl-demo` folder (or `openssl-demo.zip`) into your Kali home folder, the same way you did for `zap-demo-site`:
   ```sh
   cd ~/Downloads && unzip openssl-demo.zip -d ~ && cd ~/openssl-demo
   ```
2. Check the tools are there (they are on Kali by default):
   ```sh
   openssl version      # OpenSSL 3.x
   ```
   Manual: `openssl` [8]. The links below go to the OpenSSL 3.5 manual. If your Kali shows another 3.x version, the commands are the same; `man openssl-enc` always shows the page for your exact version.
   You already installed `python3-venv` for the ZAP demo. If not: `sudo apt install -y python3-venv`.
3. **Terminal 1** - start the upload site and leave it running:
   ```sh
   cd ~/openssl-demo && sh run_upload.sh      # -> http://127.0.0.1:5002
   ```
   First start takes about 20 seconds (it installs Flask into `.venv`). It can run at the same time as the ZAP sites on 5000 and 5001.
4. Open http://127.0.0.1:5002 in Firefox. You should see a **blue banner** and "No files yet".
5. **Terminal 2** - make two folders, one for each person:
   ```sh
   mkdir -p ~/demo/sender ~/demo/receiver
   cp ~/openssl-demo/sample/payroll_Q4.csv ~/demo/sender/
   ```
6. Pick a demo passphrase and write it on paper, e.g. `Correct-Horse-Battery-2026`. You will type it, not show it.

> **Plan B:** if anything misbehaves live, run `sh ~/openssl-demo/full_demo.sh`. It does every step below on its own and pauses for Enter between steps.

---

## 2. The sender has a sensitive file (30 seconds)

```sh
cd ~/demo/sender
cat payroll_Q4.csv
```

Say: "This is what Alice wants to send to Bob through ShareBox. Names, bank accounts, salaries."

---

## 3. Encrypt it with AES-256 before uploading (1 minute)

```sh
openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -salt -in payroll_Q4.csv -out payroll_Q4.csv.enc
```

OpenSSL asks for the passphrase twice. Nothing appears while you type; that is normal.

Read the command out, part by part:

| Part | Meaning |
|---|---|
| `enc` | encrypt or decrypt a file |
| `-aes-256-cbc` | use AES with a 256-bit key |
| `-pbkdf2 -iter 100000` | turn the passphrase into a key the slow, safe way |
| `-salt` | add random salt (on by default, shown for clarity) |
| `-in` / `-out` | file in, file out |

Manual: `openssl-enc` [1], sections OPTIONS and EXAMPLES. Points worth quoting from it:
- `-pbkdf2` uses PBKDF2 with a default of 10,000 iterations "unless otherwise specified by the `-iter`" option; the manual says higher values make brute-forcing the file slower, which is why we use 100,000.
- `-salt` is the default, and the random salt is stored in the first bytes of the output file (that is the `Salted__` header you will see in step 5).
- Where the passphrase can come from (typed at the prompt, `pass:`, `file:`, and so on) is in `openssl-passphrase-options` [2].

```sh
ls -l
```

Two files now. Only `payroll_Q4.csv.enc` will leave this computer.

---

## 4. Upload the encrypted file to ShareBox (1 minute)

In Firefox at http://127.0.0.1:5002: **Browse** → `~/demo/sender/payroll_Q4.csv.enc` → **Upload**. It appears in the file table.

Or from the terminal:

```sh
curl -F "file=@payroll_Q4.csv.enc" http://127.0.0.1:5002/upload
```

(`curl -F` sends the file as an HTML form upload; see the curl manual [9].)

Say: "The server stores exactly what it received. It never saw the passphrase, so it cannot read the file, even if it wanted to."

---

## 5. An attacker steals a copy from the server (2 minutes)

Pretend the attacker has broken into the server, like Cl0p did with MOVEit. Everything ShareBox stores is in `server_uploads/`, so the attacker just copies it:

```sh
mkdir -p ~/demo/attacker && cd ~/demo/attacker
cp ~/openssl-demo/server_uploads/payroll_Q4.csv.enc stolen.enc
```

Now try to read it:

```sh
cat stolen.enc                          # scrambled characters
od -A x -t x1z -N 96 stolen.enc         # hex view: "Salted__", then random-looking bytes
grep -c "Jordan" stolen.enc             # 0: the names are not in there
```

Try guessing the password:

```sh
openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 -in stolen.enc -out guess.csv
# type: password123
```

Manual: `-d` means decrypt [1]. The guess fails because the key is derived from the passphrase; without it, the attacker cannot rebuild the key.

Result: `bad decrypt` (very rarely, about 1 try in 256, it "succeeds" but writes garbage instead; still unreadable). Say: "The attacker has the file, but the key was never on the server, so the data is useless to them. That is the whole point of the control."

(If `cat` messes up the terminal display, type `reset` and press Enter.)

---

## 6. The receiver decrypts it (1 minute)

Download it as Bob: in Firefox click **Download** next to the file and save it to `~/demo/receiver/`. Or:

```sh
cd ~/demo/receiver
curl -o payroll_Q4.csv.enc http://127.0.0.1:5002/download/payroll_Q4.csv.enc
openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 -in payroll_Q4.csv.enc -out payroll_Q4.csv
cat payroll_Q4.csv
```

Type the same passphrase. The file is readable again. Prove it is identical:

```sh
sha256sum ~/demo/sender/payroll_Q4.csv ~/demo/receiver/payroll_Q4.csv
```

Both hashes match. You can do the same check with OpenSSL itself, which keeps everything in one tool [6]:

```sh
openssl dgst -sha256 ~/demo/sender/payroll_Q4.csv ~/demo/receiver/payroll_Q4.csv
```

Note: Bob must get the passphrase some other way (phone call, in person, or the RSA trick in step 8), **never** in the same upload as the file.

---

## 7. Contrast: the MOVEit situation, where the server holds the key (2 minutes)

MOVEit did encrypt files at rest, but the **server** did the encrypting and decrypting, so the key had to live on the server. Once attackers controlled the server (through SQL injection, the flaw we found with ZAP), they could make it hand over the files decrypted.

Public write-ups of the attack: Mandiant [10] and the CISA/FBI advisory [11].

Show it in four commands (manual: `openssl-rand` [3] makes the random key, `openssl-enc` [1] with `-pass file:` [2] reads it). This folder plays the MOVEit server, with the key stored next to the data:

```sh
mkdir -p ~/demo/moveit_server && cd ~/demo/moveit_server
openssl rand -hex 32 > server_master.key
openssl enc -aes-256-cbc -pbkdf2 -in ~/demo/sender/payroll_Q4.csv -out payroll_Q4.csv.enc -pass file:server_master.key
ls -l
```

Attacker copies the whole folder, key included, and decrypts in one line:

```sh
cp ~/demo/moveit_server/* ~/demo/attacker/ && cd ~/demo/attacker
openssl enc -d -aes-256-cbc -pbkdf2 -in payroll_Q4.csv.enc -pass file:server_master.key
```

The payroll prints in plain text.

| | MOVEit-style (server-side encryption) | Our control (client-side encryption) |
|---|---|---|
| Who encrypts | The server | The sender's computer |
| Where the key lives | On the server | Only with sender and receiver |
| Attacker takes over the server | Gets readable files | Gets only ciphertext |
| What the server can read | Everything | Nothing |

---

## 8. Optional: share the key with RSA (2 minutes)

Problem: how does Bob get the passphrase safely? Answer: public-key cryptography. Bob makes a key pair and gives Alice only the **public** key.

**Bob (receiver):**

```sh
cd ~/demo/receiver
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out bob_private.pem
openssl pkey -in bob_private.pem -pubout -out bob_public.pem
cp bob_public.pem ~/demo/sender/          # the public key can be shared openly
```

Manual: `openssl-genpkey` [4] (`-algorithm RSA`, `-pkeyopt rsa_keygen_bits:3072`) and `openssl-pkey` [7] (`-pubout` writes the public half).

**Alice (sender):** make a random AES key, encrypt the file with it, then lock the AES key with Bob's public key:

```sh
cd ~/demo/sender
openssl rand -base64 32 > file.key
openssl enc -aes-256-cbc -pbkdf2 -in payroll_Q4.csv -out payroll_rsa.enc -pass file:file.key
openssl pkeyutl -encrypt -pubin -inkey bob_public.pem -pkeyopt rsa_padding_mode:oaep -in file.key -out file.key.enc
```

Manual: `openssl-rand` [3] for the random key; `openssl-pkeyutl` [5]: "`-encrypt` Encrypt the input data using a public key", `-pubin` reads a public key, and `rsa_padding_mode:oaep` selects OAEP padding, the safe padding for RSA encryption.

Upload **both** `payroll_rsa.enc` and `file.key.enc` to ShareBox. The server, and any attacker, now has both files and still cannot read either, because only Bob's private key opens `file.key.enc`.

**Bob:** download both into `~/demo/receiver/`, then:

```sh
cd ~/demo/receiver
openssl pkeyutl -decrypt -inkey bob_private.pem -pkeyopt rsa_padding_mode:oaep -in file.key.enc -out file.key
openssl enc -d -aes-256-cbc -pbkdf2 -in payroll_rsa.enc -pass file:file.key
```

This is how real tools work (PGP, S/MIME, HTTPS): RSA moves a small key, AES encrypts the big file.

---

## 9. Limits to mention (honest slide, 30 seconds)

- If the sender's own computer is hacked, the attacker can grab the file before it is encrypted. Client-side encryption protects the **server** copy.
- The passphrase is only as strong as people make it. A weak one can be guessed offline.
- `aes-256-cbc` hides the content but does not detect tampering. Real products add an integrity check (e.g. AES-GCM or a signature). The `openssl-enc` manual [1] says plainly that it "does not support authenticated encryption modes like CCM and GCM, and will not support such modes in the future." Quoting the tool's own manual here is a strong point for the report: we know the limit and say so.
- It works best with ZAP's findings fixed too: control #1 stops the break-in, control #2 makes a break-in less damaging (defence in depth).

---

## 10. Reset after class

```sh
rm -rf ~/demo ~/openssl-demo/server_uploads/* ~/openssl-demo/work
```

Ctrl+C in Terminal 1 stops the upload site.

---

## 11. References (IEEE style, same as our report)

The OpenSSL manual is the main reference for how the tool is used. Pages are from the OpenSSL 3.5 documentation; Kali has the same pages offline through `man`.

[1] OpenSSL Project, "openssl-enc: symmetric cipher routines," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-enc/ (accessed Dec. 16, 2026).

[2] OpenSSL Project, "openssl-passphrase-options: pass phrase options," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-passphrase-options/ (accessed Dec. 16, 2026).

[3] OpenSSL Project, "openssl-rand: generate pseudo-random bytes," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-rand/ (accessed Dec. 16, 2026).

[4] OpenSSL Project, "openssl-genpkey: generate a private key or key pair," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-genpkey/ (accessed Dec. 16, 2026).

[5] OpenSSL Project, "openssl-pkeyutl: asymmetric key command," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-pkeyutl/ (accessed Dec. 16, 2026).

[6] OpenSSL Project, "openssl-dgst: perform digest operations," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-dgst/ (accessed Dec. 16, 2026).

[7] OpenSSL Project, "openssl-pkey: public or private key processing command," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl-pkey/ (accessed Dec. 16, 2026).

[8] OpenSSL Project, "openssl: OpenSSL command line program," *OpenSSL 3.5 Documentation*. [Online]. Available: https://docs.openssl.org/3.5/man1/openssl/ (accessed Dec. 16, 2026).

[9] curl project, "curl.1 the man page," *curl documentation*. [Online]. Available: https://curl.se/docs/manpage.html (accessed Dec. 16, 2026).

[10] Mandiant, "Zero-day vulnerability in MOVEit Transfer exploited for data theft," Jun. 2023. [Online]. Available: https://cloud.google.com/blog/topics/threat-intelligence/zero-day-moveit-data-theft

[11] CISA and FBI, "#StopRansomware: CL0P ransomware gang exploits CVE-2023-34362 MOVEit vulnerability," Advisory AA23-158A, Jun. 7, 2023. [Online]. Available: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-158a

