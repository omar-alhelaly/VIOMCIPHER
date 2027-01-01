# دليل VIOMCIPHER الكامل

دليل عملي كامل لأداة **VIOMCIPHER**، النسخة **v1.3.0**، من التثبيت لأول أمر، لكل خوارزمية، لكل flag، ولكل رسالة خطأ بتطلع من الأداة فعلًا.

الأرقام والمخرجات اللي في الدليل ده كلها متولدة من تشغيل حقيقي للأداة، مش مكتوبة باليد.

---

## المحتويات

1. [VIOMCIPHER إيه، وبيحل إيه، ومش بيتعمل بيه إيه](#s01)
2. [المتطلبات والتثبيت على Kali وأي Debian](#s02)
3. [الـ Interactive Wizard خطوة بخطوة](#s03)
4. [كل الـ flags في جدول واحد](#s04)
5. [الصيغ والـ encodings والـ modes والـ padding](#s05)
6. [Caesar وPlayfair وHill](#s06)
7. [DES و3DES وAES](#s07)
8. [RSA بالكامل](#s08)
9. [الـ Hashing والـ Hash Audit](#s09)
10. [الشرح خطوة بخطوة: الـ trace والصناديق](#s10)
11. [الـ HTML Report](#s11)
12. [الاختبارات والـ sample data](#s12)
13. [الأخلاق والنطاق، وإيه اللي مش آمن فعلًا](#s13)
14. [Troubleshooting من الرسائل الحقيقية](#s14)

---

<a id="s01"></a>

## 1. VIOMCIPHER إيه، وبيحل إيه، ومش بيتعمل بيه إيه

VIOMCIPHER أداة سطر أوامر مكتوبة بـ Python 3 من غير أي مكتبات خارجية، بتجمع الخوارزميات الكلاسيكية (Caesar، Playfair، Hill) مع الحديثة (DES، 3DES، AES، RSA) ومع عائلة الـ hashes، وبتنفذهم من الصفر جوه الأداة نفسها.

```
 _    __________  __  _________________  __  ____________
| |  / /  _/ __ \/  |/  / ____/  _/ __ \/ / / / ____/ __ \
| | / // // / / / /|_/ / /    / // /_/ / /_/ / __/ / /_/ /
| |/ // // /_/ / /  / / /____/ // ____/ __  / /___/ _, _/
|___/___/\____/_/  /_/\____/___/_/   /_/ /_/_____/_/ |_|

        Classical & Modern Cryptography Toolkit

        VIOMCIPHER v1.3.0 · Made by Zeckor & Vida
        Zeckor: linkedin.com/in/omar-abdulaziz-a092b8373
        Vida: linkedin.com/in/abdallah-saed-86a42936a
```

### المشكلة اللي بيحلها

لما بتدرس cryptography، بتفهم الـ mathematical concepts والـ steps اللي كل algorithm بيعتمد عليها، لكن في أوقات كتير بتكتفي بالنتيجة النهائية ومبتشوفش إيه اللي بيحصل فعلًا جوه الخوارزمية. VIOMCIPHER بيغطي الفجوة دي بحاجتين:

1. **كل حاجة من الصفر.** AES S-boxes بتتحسب في GF(2^8)، ثوابت SHA بتتطلع من الجذور التكعيبية للأعداد الأولية، Keccak-f[1600] وBLAKE2b مكتوبين يدوي، وتوليد أعداد RSA الأولية بـ Miller-Rabin. مفيش `hashlib` ولا `Crypto` ورا الكواليس.
2. **الـ trace.** مع `--explain` الأداة بترسم اللي حصل مرحلة مرحلة: صندوق لكل مرحلة، القيمة الداخلة والخارجة، والقيم الحقيقية اللي استُخدمت في التشغيل ده بالذات، مش مثال مكتوب في التوثيق.

ومع ذلك الأداة مش بس بتشرح، هي بتنفذ: بتشفر وتفك وتعمل hash وتوقّع وتتحقق، وبتطلع JSON وHTML.

### اللي VIOMCIPHER مش بيتعمل بيه

الأداة دي **أداة تعلم ومختبرات**، ودي حدودها بصراحة:

- **مش مكتبة تشفير للإنتاج.** لو بتعمل نظام حقيقي، استخدم مكتبة موثوقة مدققة (libsodium، OpenSSL، مكتبات الـ AEAD في لغتك) مش أداة تعليمية مكتوبة للشرح.
- **مش بديل عن KDF لكلمات المرور.** كل الـ hashes اللي فيها سريعة، والسرعة دي بالظبط هي المشكلة في كلمات المرور. الـ bcrypt وscrypt وArgon2id مش موجودين في الأداة، وهي اللي المفروض تستخدمها لتخزين كلمات المرور.
- **مش أداة كسر تشفير.** `audit` بتبني جدول بحث محلي صغير في الذاكرة وبتدور فيه، عشان توريك المبدأ. مش hashcat، ومش محرك كسر شامل.
- **مش أداة شبكة.** مفيش اتصال بالشبكة ولا سيرفر ولا API، كل حاجة محلية على الجهاز.
- **الخوارزميات الكلاسيكية وDES وECB مش للحماية الحقيقية.** التفاصيل في [القسم 13](#s13).

> **Warning اللي في الأداة نفسها:** Caesar وPlayfair وHill كلاسيكية وتاريخية، وDES مكسور (مفتاح 56-bit)، وECB mode بيسرّب patterns. احمي البيانات الحقيقية بـ AES في CBC على الأقل، وفي الإنتاج استخدم AEAD من مكتبة موثوقة.

---

<a id="s02"></a>

## 2. المتطلبات والتثبيت على Kali وأي Debian

### المتطلبات

| المطلوب | التفاصيل |
|---|---|
| Python | Python 3، أي نسخة حديثة. الأداة اتجربت على Python 3.10.12 |
| مكتبات | **مفيش**. Standard library بس: `argparse`، `base64`، `secrets`، `json`، `struct`، `math`، `html` |
| الشبكة | مش محتاجة شبكة وقت التشغيل |
| نظام التشغيل | أي Linux فيه `python3` و`bash`. `install.sh` مكتوب لـ Kali وأي Debian-based |

تأكد إن Python موجود:

```bash
python3 --version
```

لو مش موجود على Debian أو Kali:

```bash
sudo apt update && sudo apt install -y python3
```

### التثبيت على Kali (والـ Debian-based بشكل عام)

```bash
git clone https://github.com/omar-alhelaly/VIOMCIPHER.git
cd VIOMCIPHER
chmod +x install.sh
./install.sh
```

الـ installer بيعمل خمس حاجات بالترتيب:

1. بيتأكد إن `python3` موجود، ولو مش موجود بيقولك أمر التثبيت ويقف.
2. بيختار مكان التثبيت: `/usr/local/bin`، ولو مش قابل للكتابة بيستخدم `sudo` تلقائيًا.
3. بينسخ `viomcipher.py` إلى `/usr/local/bin/viomcipher` وبيخليه executable.
4. بيعمل sanity check بـ `--version`.
5. بيشغّل `viomcipher test --no-color`، ولو الـ known-answer tests فشلت التثبيت بيفشل.

آخر مخرج للتثبيت بيبقى بالشكل ده:

```
[+] python3 found: Python 3.10.12
[+] installing system-wide (sudo) into /usr/local/bin
[+] installed /usr/local/bin/viomcipher
[+] sanity check passed: VIOMCIPHER v1.3.0 · Made by Zeckor & Vida
[+] known-answer tests passed (FIPS/NIST/RFC vectors)
```

### التثبيت لليوزر من غير sudo

لو مش عايز تلمس `/usr/local/bin`، أو مش معاك sudo أصلًا:

```bash
./install.sh --user
```

ده بينسخ الأداة إلى `~/.local/bin/viomcipher` بدل المسار النظامي. لو `~/.local/bin` مش في الـ PATH، الـ installer بيقولك بالحرف:

```
[!] /home/you/.local/bin is not in your PATH. Add it:
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
```

نفّذ السطر ده، وبعدين:

```bash
source ~/.bashrc
viomcipher --version
```

### التشغيل من غير تثبيت خالص

الأداة ملف واحد، فتقدر تشغلها من جوه الريبو على طول:

```bash
python3 viomcipher.py --help
python3 viomcipher.py encrypt --algo caesar --shift 3 "HELLO"
```

وده مفيد في الـ labs اللي مش عايزة تعديل على النظام فيها، وكمان على أي نظام فيه Python 3، لأن الملف pure Python، أما `install.sh` فهو bash فمحتاج Linux.

### إزالة التثبيت

```bash
sudo rm /usr/local/bin/viomcipher      # تثبيت نظامي
rm ~/.local/bin/viomcipher             # تثبيت لليوزر
```

---

<a id="s03"></a>

## 3. الـ Interactive Wizard خطوة بخطوة

لو شغّلت `viomcipher` من غير أي arguments، الأداة بتفتح الـ wizard:

```bash
viomcipher
```

وده أول اللي بيظهر:

```
Interactive mode. Answer the questions; press Enter for the
default shown in brackets. Ctrl+C to quit.

What do you want to do?
  [1] Encrypt
  [2] Decrypt
  [3] Hash a message
> choose 1-3 [1]:
```

كل سؤال بيبين الـ default بين قوسين مربعة، فلو دوست Enter بتاخد الـ default. لو كتبت رقم بره المدى، الأداة بترفض وبتسأل تاني:

```
> choose 1-3 [2]: [x] pick a number between 1 and 3
> choose 1-3 [2]:
```

### لو اخترت Encrypt أو Decrypt

**السؤال التاني، الخوارزمية:**

```
Pick an algorithm:
  [1] Caesar  (shift cipher, educational)
  [2] Playfair (digraph substitution, educational)
  [3] Hill     (matrix cipher, educational)
  [4] DES      (broken, educational)
  [5] 3DES     (deprecated)
  [6] AES      (modern standard)
  [7] RSA      (public key, real cryptography)
> choose 1-7 [1]:
```

بعدها الأداة بتسأل الأسئلة اللي الخوارزمية دي محتاجاها بالظبط، ومش بتسأل عن أي حاجة تانية:

| الخوارزمية | الأسئلة |
|---|---|
| Caesar | `Shift (0-25)` والـ default `3` |
| Playfair | `Keyword` والـ default `MONARCHY`، وبعدها `I/J rule: merge J into I [i] or I into J [j]` والـ default `i` |
| Hill | `Matrix size n (2 or 3)` والـ default `2`، وبعدها `Row 1: 2 numbers, comma separated` لكل صف |
| DES / 3DES / AES | `Key format?` (hex بالطول المظبوط، أو text)، ولو AES واخترت text بيسأل `AES key size: 128, 192 or 256`، وبعدها `Key (...)`، وبعدها `Block mode?`، ولو CBC بيسأل `IV in hex (...)، or empty for random`، وبعدها `Padding?` |
| RSA | `Key file (empty to make a new 2048-bit key now)`، وبعدها `Padding?` بـ PKCS#1 v1.5 أو OAEP with SHA-256 أو raw |

مثال حقيقي لمسار AES كامل، من أول سؤال لآخر مخرج:

```
Key format?
  [1] hex (exact length: 16/24/32 bytes = 32/48/64 hex chars)
  [2] text (padded/truncated)
> choose 1-2 [1]:
> Key (16/24/32 bytes = 32/48/64 hex chars):
Block mode?
  [1] ECB (educational, insecure)
  [2] CBC (recommended)
> choose 1-2 [1]:
> IV in hex (32 chars), or empty for random:
Padding?
  [1] pkcs7 (recommended)
  [2] zeros
  [3] none
> choose 1-3 [1]:
Input format?
  [1] text    (words you type: letters, digits, spaces)
  [2] hex     (bytes as 0-9a-f pairs: what encrypt prints)
  [3] base64  (bytes as base64 text)
> choose 1-3 [1]:
Output format?
  [1] text    (readable, only when the bytes are valid UTF-8)
  [2] hex     (0-9a-f pairs: the safe way to carry ciphertext)
  [3] base64  (shorter than hex, still plain text)
> choose 1-3 [2]:
Where is the input?
  [1] type it now
  [2] read a file
> choose 1-2 [1]:
> Input:
```

**نقطة مهمة في الـ wizard:** سؤال الـ format بيتبع اتجاه العملية. في التشفير الـ Input format بيبقى `text` والـ Output format بيبقى `hex`، وفي فك التشفير العكس: الـ Input format بيبقى `hex` والـ Output format بيبقى `text`. يعني لو دوست Enter في كل الأسئلة وعملت round trip، هترجع لك نفس النص اللي بدأت بيه.

ولو الناتج مش نص مقروء (زي ciphertext)، الأداة بتحوله لـ hex وتقولك:

```
[!] the bytes are not readable text, so they are shown as hex: paste that hex back with input format hex to decrypt them
```

ده مقصود: في الـ wizard مفيش سطر أوامر تقدر تنفذ عليه نصيحة زي "use --out-format hex"، فالأداة بتنجيك بدل ما تسيبك في نص باينش.

### لو اخترت Hash a message

```
Pick a hash:
  [1] SHA-256   (fine for integrity, default)
  [2] SHA-512   (fine for integrity)
  [3] SHA3-256  (sponge construction)
  [4] BLAKE2b   (fast, modern)
  [5] HMAC-SHA256 (keyed)
> choose 1-5 [1]:
```

ولو اخترت HMAC-SHA256 بيسأل `HMAC key (the secret that must stay secret)`. وبعدين:

```
Salt (empty for none, r for a random one) []:
Pepper (application-wide secret, empty for none) []:
Input:
```

لو كتبت `r` في الـ salt، الأداة بتولد 16 byte عشوائية وبتطبعها:

```
  salt: 38401feca8bdaef86079db42832653c3
```

### بعد النتيجة

الأداة بتطبع النتيجة الأول، وبعدين بتسألك إيه اللي عايز تشوفه، وكل الأسئلة دي الـ default بتاعها "لأ":

```
Show what it did, step by step?
  [1] yes
  [2] no
> choose 1-2 [1]:
Show the code behind each step?
  [1] no
  [2] yes
> choose 1-2 [1]:
Write an HTML report you can open in a browser?
  [1] no
  [2] yes
> choose 1-2 [1]:
```

وفي مسار الـ hash فيه سؤالين زيادة: `Attack this digest with a local rainbow table?` (الـ default بتاعه `yes`) و`Explain how a hash leaks and how to fix it?` (الـ default بتاعه `no`).

الـ wizard مش بيشرح أي حاجة من غير ما تطلبها، ولا بيطبع النصايح لوحدها.

---

<a id="s04"></a>

## 4. كل الـ flags في جدول واحد

الأوامر اللي الأداة بتفهمها:

```
viomcipher                          interactive wizard
viomcipher encrypt|decrypt [options] [INPUT]
viomcipher hash [options] [INPUT]
viomcipher audit [HASH]
viomcipher rsa-keygen [--bits N] [-o key.json]
viomcipher sign|verify [options] [INPUT]
command ... | viomcipher encrypt [options]
viomcipher list | test
```

### flags التشفير وفك التشفير (`encrypt` / `decrypt`)

| Flag | بيعمل إيه | الـ default |
|---|---|---|
| `--algo` | الخوارزمية: `caesar`، `playfair`، `hill`، `des`، `3des`، `aes`، `rsa` | مطلوب |
| `--shift` | إزاحة Caesar من 0 لـ 25 | `3` |
| `--keyword` | كلمة Playfair | فاضي |
| `--ij` | قاعدة الدمج في Playfair: `i` (J بتتحول لـ I) أو `j` | `i` |
| `--matrix` | مصفوفة Hill، مثال `"6,24,1;13,16,10;20,17,15"` | فاضي |
| `--key` | المفتاح المتماثل (hex أو text أو base64 حسب `--key-format`) | فاضي |
| `--key-format` | شكل المفتاح: `hex` (طول مظبوط) أو `text` أو `base64` | `hex` |
| `--keybits` | حجم مفتاح AES لما المفتاح يكون text: 128 أو 192 أو 256 | `256` |
| `--key-file` | ملف مفتاح RSA من `rsa-keygen` | فاضي |
| `--rsa-padding` | `pkcs1` أو `oaep` أو `raw` | `pkcs1` |
| `--mode` | بلوك مود: `ecb` أو `cbc` | `cbc` |
| `--iv` | الـ IV بصيغة hex (DES/3DES: 16 حرف، AES: 32 حرف) | فاضي، وبيتولد عشوائي عند التشفير |
| `--padding` | `pkcs7` أو `zeros` أو `none` | `pkcs7` |
| `--in-format` | شكل الدخل: `text` أو `hex` أو `base64` | `hex` في `decrypt`، و`text` غير كده |
| `--out-format` | شكل الناتج: `text` أو `hex` أو `base64` | `text` في `decrypt`، و`hex` غير كده |
| `-f, --file` | اقرأ الدخل من ملف بدل الـ argument | فاضي |
| `-o, --output` | اكتب الناتج في ملف | فاضي |
| `--html` | اكتب التشغيل كله في صفحة HTML | فاضي |
| `--json` | مخرج JSON للبرامج، وفيه الـ trace | off |
| `--no-color` | اقفل الألوان | off |
| `--explain` | بعد النتيجة، اعرض الشرح مرحلة مرحلة | off |
| `--explain-code` | مع `--explain`، اطبع الكود المسؤول عن كل مرحلة | off |

### flags الـ hash

| Flag | بيعمل إيه | الـ default |
|---|---|---|
| `--algo` | `sha256`، `sha512`، `sha3-256`، `blake2b`، `hmac-sha256` | `sha256` |
| `--hmac-key` | المفتاح لـ HMAC-SHA256 | فاضي، ومطلوب لو الخوارزمية HMAC |
| `--salt` | الـ salt اللي بيتحط قبل كلمة المرور | فاضي |
| `--random-salt` | ولّد 16 byte عشوائية واطبعها | off |
| `--pepper` | السر على مستوى التطبيق، بيتحط بعد الدخل | فاضي |
| `--in-format` | `text` أو `hex` أو `base64` | `text` |
| `-f, --file` | اقرأ الدخل من ملف | فاضي |
| `-o, --output` | اكتب الناتج في ملف | فاضي |
| `--audit` | بعد الـ hash، اهجم على الـ digest بجدول بحث محلي | off |
| `--html` | اكتب التشغيل في صفحة HTML | فاضي |
| `--json` | مخرج JSON | off |
| `--no-color` | اقفل الألوان | off |
| `--explain` | اطبع كمان إزاي الـ hash بيتسرب وبيتكسر والعلاج | off |
| `--explain-code` | اطبع الكود المسؤول عن كل مرحلة | off |

### flags الـ audit

| Flag | بيعمل إيه | الـ default |
|---|---|---|
| `digest` | الـ hash نفسه بصيغة hex | مطلوب |
| `--algo` | حدد الخوارزمية بدل ما تخمنها من الطول | فاضي، وبيخمن من الطول |
| `--limit` | حجم جدول البحث | `20000` |
| `--json` | مخرج JSON | off |
| `--no-color` | اقفل الألوان | off |
| `--explain` | اطبع النصايح كمان | off |

### flags الـ rsa-keygen

| Flag | بيعمل إيه | الـ default |
|---|---|---|
| `--bits` | حجم المفتاح، والحد الأدنى 512 | `2048` |
| `-o, --output` | مسار ملف المفتاح، وبيتكتب بـ mode 600 | فاضي |
| `--json` | مخرج JSON | off |
| `--no-color` | اقفل الألوان | off |

> خد بالك: `rsa-keygen --json` بيطبع المفتاح الخاص كامل في الـ JSON. لو بتسجل المخرجات في log، الـ log ده هيبقى فيه المفتاح الخاص.

### flags الـ sign والـ verify

| Flag | بيعمل إيه | الـ default |
|---|---|---|
| `--key-file` | ملف مفتاح RSA | مطلوب |
| `--sig` | التوقيع اللي بيتحقق منه (`verify` بس) | فاضي، ومطلوب في `verify` |
| `--in-format` | `text` أو `hex` أو `base64` | `text` |
| `-f, --file` | اقرأ الرسالة من ملف | فاضي |
| `--html` | اكتب التشغيل في صفحة HTML | فاضي |
| `--json` | مخرج JSON | off |
| `--no-color` | اقفل الألوان | off |
| `--explain` | اعرض الشرح مرحلة مرحلة | off |
| `--explain-code` | اطبع الكود المسؤول عن كل مرحلة | off |

### flags عامة

| Flag | بيعمل إيه |
|---|---|
| `-v, --version` | النسخة وسطور الكريدت |
| `-h, --help` | صفحة المساعدة الكاملة |
| `--no-color` | متطبعش ANSI colors |

### الـ list والـ test

```bash
viomcipher list
viomcipher test
```

`list` بيطبع كل خوارزمية ومحتاجة إيه وحالتها، و`test` بيشغل الـ known-answer tests. الاتنين بيقبلوا `--no-color` بس.

```bash
viomcipher list --no-color
```

```
algorithm  needs                                   status
---------  --------------------------------------  --------------------
caesar     --shift 0-25                            educational, broken
playfair   --keyword, optional --ij                educational, broken
hill       --matrix (invertible mod 26)            educational, broken
des        --key (8 bytes), --mode, IV for CBC     broken, educational
3des       --key (16/24 bytes), --mode, IV for CBC deprecated
aes        --key (16/24/32 bytes), --mode, IV CBC  current standard
rsa        --key-file (rsa-keygen), --rsa-padding  current standard

hash       --algo, optional --salt/--pepper        one way, not encryption
  sha256    256 bits                               fine for integrity
  sha512    512 bits                               fine for integrity
  sha3-256  256 bits                               fine for integrity
  blake2b   512 bits                               fine for integrity
  hmac-sha256 256 bits, needs --hmac-key           keyed, fine for MACs
```

---

<a id="s05"></a>

## 5. الصيغ والـ encodings والـ modes والـ padding

الحاجات دي بتتكرر مع كل الخوارزميات، فخلينا نحطها مرة واحدة هنا.

### الـ encodings: text وhex وbase64

الأداة بتتعامل مع البيانات كـ bytes. الـ `--in-format` بيقولها إزاي تقرا اللي أنت كتبته، والـ `--out-format` بيقولها إزاي تكتب الناتج.

| الصيغة | معناها |
|---|---|
| `text` | النص زي ما هو، وبيتحول لـ UTF-8 bytes |
| `hex` | bytes على شكل أزواج `0-9a-f` |
| `base64` | bytes على شكل نص base64 |

الـ defaults بتتبع اتجاه العملية:

- `encrypt`: الدخل `text` والناتج `hex`
- `decrypt`: الدخل `hex` والناتج `text`
- `hash`: الدخل `text`
- `sign` / `verify`: الدخل `text`

وليه `hex` هو الـ default للناتج؟ لأن الـ ciphertext مش نص، ولو طبعته كـ text هيتلخبط أو يتقطع. الـ hex بيحفظ الـ bytes بالظبط، وده اللي بيخليك تقدر تنقل الـ ciphertext وتلزقه وتفك تشفيره بعدين.

مثال بـ base64:

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --iv 000102030405060708090a0b0c0d0e0f \
    --out-format base64 "meet me at midnight"
```

```
== Result ==
algorithm : AES
operation : encrypt
mode      : CBC   padding: pkcs7   key: 16 bytes
output (base64):
cJEzTnzh8scS+pmHBIpjOPHUM5fmeTYFd3bVvv4bvas=
```

ونفس الناتج بـ hex:

```
7091334e7ce1f2c712fa9987048a6338f1d43397e67936057776d5befe1bbdab
```

الاتنين نفس الـ 32 byte بالظبط، الفرق في طريقة الكتابة بس.

### القراءة من ملف والكتابة في ملف

```bash
viomcipher encrypt --algo aes --key-format text --key "kali linux" \
    -f samples/plaintext.txt
viomcipher encrypt --algo caesar --shift 3 "HELLO" -o result.txt
```

`-o` بيكتب الناتج في الملف وبيطبع سطر تأكيد:

```
[+] saved to result.txt
```

والملف بيبقى فيه الناتج لوحده من غير أي زخرفة، عشان تقدر تقراه بأمر تاني.

### الـ stdin

لو مديت للأداة input من pipe، بتقراه:

```bash
printf 'HELLO' | viomcipher encrypt --algo caesar --shift 3
```

```
KHOOR
[!] classical cipher: educational only, trivially broken
```

### الـ Block Modes

| Mode | بيعمل إيه | الحالة |
|---|---|---|
| `ECB` | كل بلوك بيتشفر لوحده، من غير أي ارتباط باللي قبله | تعليمي، بيسرّب patterns |
| `CBC` | كل بلوك بيتعمل له XOR مع البلوك اللي قبله (أو مع الـ IV في الأول) وبعدين يتشفر | الـ default، والمقبول |

الفرق ده مش تفصيلة. شوف بنفسك، نفس المفتاح ونفس الرسالة، 32 حرف A:

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode ecb "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
```

```
dd4b1a0b47daa7067d0b59d95d58a6aedd4b1a0b47daa7067d0b59d95d58a6ae954f64f2e4e86e9eee82d20216684899
```

الـ 16 byte الأولى والـ 16 byte التانية متطابقين حرف بحرف: `dd4b1a0b47daa7067d0b59d95d58a6ae`. أي حد يشوف الـ ciphertext يعرف إن أول بلوكين في الرسالة نفس المحتوى، وده معناه إنه بيشوف الـ structure.

ونفس الحاجة في CBC بـ IV كله أصفار:

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --iv 00000000000000000000000000000000 \
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
```

```
dd4b1a0b47daa7067d0b59d95d58a6ae0fdbc4e2eea77988b21faae055ca59992d53d730da8b9e572cdb48e6cbbe4143
```

البلوك الأول زي ما هو (لأن IV أصفار فمفيش XOR فعلي)، لكن التاني بقى مختلف تمامًا. ده اللي بيخلي الـ patterns تختفي.

وفي CBC، الـ IV بيتولد عشوائي تلقائيًا لو مش حددته، والأداة بتطبعه عشان تحتفظ بيه:

```
IV (hex)  : 378c10b18a452fff (random, save it to decrypt)
```

من غير الـ IV ده مش هتقدر تفك التشفير، والـ IV مش سر، بس لازم يكون عشوائي ومختلف كل مرة.

### الـ Padding

البلوك شيفر بيشتغل على مضاعفات حجم البلوك: 8 bytes في DES و3DES، و16 bytes في AES. لو الرسالة مش مضاعف، لازم تتضاف لها bytes.

| Scheme | بيعمل إيه | الملاحظة |
|---|---|---|
| `pkcs7` | بيضيف N bytes كلهم قيمتهم N، ولو الرسالة مضاعف بالظبط بيضيف بلوك كامل قيمته 16 | الـ default، والصح |
| `zeros` | بيضيف أصفار لحد آخر البلوك | بيقص كل الأصفار في الآخر عند فك التشفير، فلو الرسالة نفسها بتنتهي بـ `00` هتضيع |
| `none` | مفيش padding | لازم الدخل يكون مضاعف للبلوك، وإلا خطأ |

مثال على رفض `none` لما الطول مش مضاعف:

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --padding none "meet me at midnight"
```

```
[x] Input length 19 is not a multiple of the 16-byte block; choose pkcs7 or zeros padding
```

### التحقق من المفتاح

الأداة مش بتاخد أي مفتاح وخلاص، بتتحقق من الطول والشكل قبل ما تشتغل:

| الخوارزمية | الطول المطلوب |
|---|---|
| DES | 8 bytes = 16 حرف hex |
| 3DES | 16 أو 24 bytes = 32 أو 48 حرف hex |
| AES | 16 أو 24 أو 32 bytes = 32 أو 48 أو 64 حرف hex |

ولو المفتاح text أو base64 أقصر من المطلوب، الأداة بتملاه أصفار وبتقولك إن ده ضعيف:

```
[!] key is 10 bytes, zero-padded to 32: weak. Use a full-length hex key.
```

> **خد بالك:** لو كتبت مفتاح text أو base64 لـ AES، الـ default هو 256-bit، يعني 32 byte. لو عايز مفتاح 16 byte من نص، لازم تحدد `--keybits 128`، وإلا الأداة هتملأ الـ 16 byte الباقيين أصفار.

---

<a id="s06"></a>

## 6. Caesar وPlayfair وHill

التلاتة دول خوارزميات كلاسيكية، وكل واحدة فيهم بتطبع مع النتيجة التحذير ده:

```
[!] classical cipher: educational only, trivially broken
```

ودي مش مجاملة، دي حقيقة رياضية: كل واحدة فيهم بتتكسر بالورقة والقلم أو بثانية على حاسبة.

### Caesar

**بيعمل إيه:** بيزحزح كل حرف مسافة ثابتة جوه الأبجدية، مودولو 26. الحرف الكبير يفضل كبير، والصغير يفضل صغير، وأي حاجة مش حرف بتتنقل زي ما هي.

**الـ parameter:** `--shift` من 0 لـ 25، والـ default `3`.

```bash
viomcipher encrypt --algo caesar --shift 3 "HELLO"
```

```
== Result ==
algorithm : CAESAR
operation : encrypt
output (text):
KHOOR
[!] classical cipher: educational only, trivially broken
```

وفك التشفير بنفس الإزاحة:

```bash
viomcipher decrypt --algo caesar --shift 3 "KHOOR"
```

```
== Result ==
algorithm : CAESAR
operation : decrypt
output (text):
HELLO
[!] classical cipher: educational only, trivially broken
```

**الحساب اللي حصل:** H هي 7، و7 زائد 3 يساوي 10، و10 هي K. وE هي 4، و4 زائد 3 يساوي 7، و7 هي H. وهكذا. الـ trace بيعرض الحساب ده حرف حرف، وفي [القسم 10](#s10) فيه المثال كامل بالصناديق.

**الـ gotchas:**

- **shift = 0 مسموح** ومعناه إن النص بيطلع زي ما هو. ده مش bug، ده اللي بيخلي المجال 0-25 بدل 1-25.
- **أي رقم بره المجال بيترفض:**

```bash
viomcipher encrypt --algo caesar --shift 26 "HELLO"
```

```
[x] Caesar shift must be between 0 and 25
```

ونفس الرسالة بالظبط مع `--shift -1`.

- **الحروف بس اللي بتتحرك.** المسافات والعلامات والأرقام بتتنقل زي ما هي، فالنص بيحافظ على شكله.
- **مفتاح Caesar هو رقم واحد من 26.** يعني 25 تجربة وخلاص، ومفيش أي أمان. وده اللي بيخليه مثال ممتاز للشرح وسيء جدًا للحماية.

### Playfair

**بيعمل إيه:** بيشفر الحروف في أزواج (digraphs) بدل حرف حرف، عن طريق مربع 5x5 مبني من كلمة مفتاحية. المربع 25 خانة لأن الحروف 26، فحرف واحد بيتشال بقاعدة الـ I/J.

**الـ parameters:** `--keyword` (مطلوب)، و`--ij` لتحديد مين بيتشال: `i` معناها J بتتحول لـ I (وده الـ default)، و`j` معناها العكس.

```bash
viomcipher encrypt --algo playfair --keyword MONARCHY "HELLO WORLD"
```

```
== Result ==
algorithm : PLAYFAIR
operation : encrypt
output (text):
CFSUPMVNMTBZ
[!] classical cipher: educational only, trivially broken
```

**إزاي المربع اتبنى:** الكلمة المفتاحية الأول من غير تكرار حروفها، وبعدها باقي الأبجدية. مع MONARCHY المربع بيطلع:

```
MONAR
CHYBD
EFGIK
LPQST
UVWXZ
```

J مش موجودة، لأنها اندمجت في I.

**إزاي النص اتقسم:** الحروف بس، وكبيرة، وJ بقت I، وأي حرف مكرر جنب نفسه بياخد X فاصل، وأي حرف لوحده في الآخر بياخد X كمان:

```
HE   LX   LO   WO   RL   DX
```

HELLO بقت HE LX LO، وWORLD بقت WO RL DX.

**القواعد التلاتة لكل زوج:**

| الحالة | القاعدة |
|---|---|
| نفس الصف | كل حرف بيتحرك خطوة يمين (ولفه عند آخر الصف) |
| نفس العمود | كل حرف بيتحرك خطوة تحت (ولفه عند آخر العمود) |
| غير كده | خد الركنين التانيين من المستطيل: نفس الصفوف وبدل الأعمدة |

مثال من الـ trace: الزوج HE عند (1,1) و(2,0)، مستطيل، فالنتيجة CF.

**فك التشفير:**

```bash
viomcipher decrypt --algo playfair --keyword MONARCHY "GATLMZCLRQXA"
```

```
== Result ==
algorithm : PLAYFAIR
operation : decrypt
output (text):
INSTRUMENTSX
[!] classical cipher: educational only, trivially broken
```

**الـ gotchas:**

- **طول النص بيتغير.** الرسالة بتتقسم أزواج، فبتطلع دايمًا عدد زوجي من الحروف، وفيه X بتتضاف. عشان كده INSTRUMENTS رجعت INSTRUMENTSX، والـ X الزيادة دي مش جزء من الرسالة الأصلية.
- **كل حاجة مش حرف بتتشال.** جرب:

```bash
viomcipher encrypt --algo playfair --keyword MONARCHY "hello, world! 123"
```

```
output (text):
CFSUPMVNMTBZ
```

نفس ناتج `HELLO WORLD` بالظبط، لأن الفاصلة والمسافات والأرقام اتشالت قبل التشفير. يعني Playfair بيضيّع أي تنسيق في الرسالة.
- **الكلمة المفتاحية لازم فيها حروف:**

```
[x] Playfair needs a keyword with letters
```

- **قاعدة الـ I/J بتغير المربع كله.** نفس النص بـ `--ij j` بيطلع حاجة تانية خالص:

```bash
viomcipher encrypt --algo playfair --keyword MONARCHY --ij j "JIG"
```

```
output (text):
SAKJ
```

- **مفيش أمان حقيقي.** التكرار والحروف الشائعة (E، T، A) بتفضل باينة في الـ digraphs، والتحليل التكراري بيكسرها.

### Hill

**بيعمل إيه:** بيشتغل على مصفوفة مفتاح n×n، وبياخد كل n حروف كبلوك، وبيحولهم لأرقام (A=0 لحد Z=25)، وبعدين بيضرب المصفوفة في البلوك مودولو 26.

**الـ parameter:** `--matrix` بصيغة صفوف مفصولة بـ `;` وأرقام مفصولة بـ `,`. مثال: `"6,24,1;13,16,10;20,17,15"` مصفوفة 3x3.

```bash
viomcipher encrypt --algo hill --matrix "6,24,1;13,16,10;20,17,15" "ACT"
```

```
== Result ==
algorithm : HILL
operation : encrypt
output (text):
POH
[!] classical cipher: educational only, trivially broken
```

**الحساب:** A=0، C=2، T=19، يعني البلوك [0, 2, 19]. ضربه في المصفوفة مودولو 26 بيطلع [15, 14, 7] يعني POH. والـ trace بيقولك كده بالحرف:

```
[0, 2, 19] x matrix = [15, 14, 7] -> POH
```

وفك التشفير:

```bash
viomcipher decrypt --algo hill --matrix "6,24,1;13,16,10;20,17,15" "POH"
```

```
output (text):
ACT
```

**التحقق من المصفوفة:** المصفوفة لازم تكون invertible مودولو 26، وإلا فك التشفير مستحيل. الأداة بتحسب الـ determinant وتتأكد إن مفيش عامل مشترك مع 26:

```
det = 25, gcd(25, 26) = 1, so it is invertible
```

ولو المصفوفة مش صالحة:

```bash
viomcipher encrypt --algo hill --matrix "1,2;2,4" "ACT"
```

```
[x] Matrix is not invertible mod 26 (det = 0 shares a factor with 26). Pick other key values.
```

**الـ gotchas:**

- **المصفوفة لازم تكون مربعة:**

```bash
viomcipher encrypt --algo hill --matrix "1,2;3,4;5,6" "HI"
```

```
[x] Hill key matrix must be square (2x2, 3x3, ...)
```

- **لو كتبت حاجة مش أرقام، الخطأ بيطلع من الـ parser مش من الأداة:**

```bash
viomcipher encrypt --algo hill --matrix "abc" "HI"
```

```
[x] invalid literal for int() with base 10: 'abc'
```

ده مش أجمل خطأ في الأداة، بس مفهوم.
- **حجم البلوك = حجم المصفوفة.** مصفوفة 2x2 بتشتغل على حرفين، و3x3 على تلاتة. النص بيتملى لو مش مضاعف.
- **كل حاجة مش حرف بتتشال** زي Playfair بالظبط.
- **Hill بيتكسر بـ known-plaintext attack.** لو معاك زوج نص أصلي ونص مشفر بطول كافٍ، بتقدر تحل المصفوفة وتطلع المفتاح. الحماية الحقيقية الوحيدة هنا إن المفتاح يبقى سر، وده مش كفاية.

---

<a id="s07"></a>

## 7. DES و3DES وAES

التلاتة دول بلوك شيفرز: بياخدوا بلوك بيانات ثابت الحجم ويشفرروه بمفتاح. الفرق بينهم في حجم البلوك وحجم المفتاح وفي حالة الأمان.

| الخوارزمية | حجم البلوك | حجم المفتاح | الحالة |
|---|---|---|---|
| DES | 8 bytes | 8 bytes (56-bit فعليًا) | مكسور |
| 3DES | 8 bytes | 16 أو 24 bytes | deprecated |
| AES | 16 bytes | 16 أو 24 أو 32 bytes | المعيار الحالي |

### DES

**بيعمل إيه:** بياخد بلوك 8 bytes، بيعمل Initial Permutation، بيقسمه نصين، بيعمل 16 round من نوع Feistel، وبعدين Final Permutation. كل round بتستخدم مفتاح فرعي من 16 مفتاح بيتولدوا من المفتاح الأصلي.

```bash
viomcipher encrypt --algo des --key 133457799bbcdff1 --mode ecb "top secret"
```

```
== Result ==
algorithm : DES
operation : encrypt
mode      : ECB   padding: pkcs7   key: 8 bytes
output (hex):
8271ec55e7880314fcc6553a5c31e02a
[!] DES is broken (56-bit key): educational only
[!] ECB mode leaks patterns: educational only, use CBC or better
```

وفك التشفير:

```bash
viomcipher decrypt --algo des --key 133457799bbcdff1 --mode ecb \
    --in-format hex "8271ec55e7880314fcc6553a5c31e02a"
```

```
== Result ==
algorithm : DES
operation : decrypt
mode      : ECB   padding: pkcs7   key: 8 bytes
output (text):
top secret
[!] DES is broken (56-bit key): educational only
[!] ECB mode leaks patterns: educational only, use CBC or better
```

وCBC بنفس المفتاح مع IV أصفار:

```bash
viomcipher encrypt --algo des --key 133457799bbcdff1 --mode cbc \
    --iv 0000000000000000 "top secret"
```

```
output (hex):
8271ec55e7880314d7eebeff4b0411d2
```

خد بالك من حاجة لطيفة: البلوك الأول `8271ec55e7880314` هو نفسه بتاع ECB بالظبط. ليه؟ لأن XOR مع IV كله أصفار مش بيغير حاجة، فأول بلوك في CBC بيساوي أول بلوك في ECB. الاختلاف يبدأ من البلوك التاني.

ولما تسيب الـ IV عشوائي:

```bash
viomcipher encrypt --algo des --key 133457799bbcdff1 --mode cbc "top secret"
```

```
mode      : CBC   padding: pkcs7   key: 8 bytes
IV (hex)  : 378c10b18a452fff (random, save it to decrypt)
output (hex):
9eeda532b290dff61632a7bb405feeb4
```

**الـ gotchas:**

- **المفتاح لازم 8 bytes بالظبط.** 16 حرف hex.
- **المفتاح لازم hex صحيح بعدد أرقام زوجي:**

```bash
viomcipher encrypt --algo des --key 133457799bbcdff "hi"
```

```
[x] the key is not valid hex (use only 0-9 a-f, an even number of digits)
```

- **DES مكسور.** المفتاح 64-bit بس 56 منهم فعليين (8 bits parity)، والـ keyspace ده بيتكسر بالـ brute force على hardware عادي من التسعينات. متستخدمهوش لحماية أي حاجة حقيقية، والتحذير بيطلع مع كل تشغيل عشان ميبقاش فيه لبس.
- **الـ trace بيوضح كل حاجة:** key schedule وK1 وK2 وK16، والـ IP، وأول round كامل (expansion وXOR وS-boxes وP)، والـ IP^-1.

### 3DES

**بيعمل إيه:** بيطبق DES تلات مرات على كل بلوك: تشفير بـ K1، ثم فك تشفير بـ K2، ثم تشفير بـ K3. الترتيب ده اسمه EDE، وسببه إنه لو K1 = K2 = K3 الأداة بترجع DES عادي، وده اللي بيخليها متوافقة مع DES القديم.

```bash
viomcipher encrypt --algo 3des \
    --key 0123456789abcdef23456789abcdef01456789abcdef0123 \
    --mode ecb "top secret"
```

```
== Result ==
algorithm : 3DES
operation : encrypt
mode      : ECB   padding: pkcs7   key: 24 bytes
output (hex):
60fef4cd361d4ad08b123b8cfd816a3e
[!] 3DES is deprecated (Sweet32): prefer AES
[!] ECB mode leaks patterns: educational only, use CBC or better
```

ونفس المفتاح في CBC:

```bash
viomcipher encrypt --algo 3des \
    --key 0123456789abcdef23456789abcdef01456789abcdef0123 \
    --mode cbc --iv 0000000000000000 "top secret"
```

```
output (hex):
60fef4cd361d4ad0698f2cafd2907276
```

**الـ gotchas:**

- **المفتاح 16 أو 24 bytes.** لو 8 bytes بس:

```bash
viomcipher encrypt --algo 3des --key 0123456789abcdef --mode ecb "hi"
```

```
[x] 3DES key in hex must be exactly 16 or 24 bytes
```

- **16 bytes معناها 2-key 3DES:** K3 = K1، وده أضعف من 3-key. لو عايز 3-key استخدم 24 byte.
- **3DES deprecated بسبب Sweet32:** حجم البلوك 8 bytes صغير، ومع كمية بيانات كبيرة (جيجابايتات على نفس المفتاح) فيه هجوم birthday بيلاقي تصادم في البلوكات. التحذير بيطلع مع كل تشغيل.
- **DES = 3DES لما المفاتيح التلاتة تبقى واحدة**، وده أحد الـ tests الرسمية في الأداة.

### AES

**بيعمل إيه:** المعيار الحالي. بلوك 16 bytes، ومفتاح 128 أو 192 أو 256 bit. كل بلوك بيمر بـ AddRoundKey، وبعدين 9 أو 11 أو 13 round فيهم SubBytes وShiftRows وMixColumns وAddRoundKey، وبعدين final round من غير MixColumns. عدد الـ rounds بيتحدد من حجم المفتاح: 10 لـ 128، و12 لـ 192، و14 لـ 256.

**AES-128 في ECB:**

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode ecb "meet me at midnight"
```

```
== Result ==
algorithm : AES
operation : encrypt
mode      : ECB   padding: pkcs7   key: 16 bytes
output (hex):
89c2103e56ae87600e9eb17e5314164368567db3f875ea0fac186aa38ef4b0aa
[!] ECB mode leaks patterns: educational only, use CBC or better
```

**AES-128 في CBC بـ IV ثابت** (عشان تقدر تكرر نفس الناتج):

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --iv 000102030405060708090a0b0c0d0e0f "meet me at midnight"
```

```
== Result ==
algorithm : AES
operation : encrypt
mode      : CBC   padding: pkcs7   key: 16 bytes
output (hex):
7091334e7ce1f2c712fa9987048a6338f1d43397e67936057776d5befe1bbdab
```

وفك التشفير:

```bash
viomcipher decrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --iv 000102030405060708090a0b0c0d0e0f \
    --in-format hex "7091334e7ce1f2c712fa9987048a6338f1d43397e67936057776d5befe1bbdab"
```

```
output (text):
meet me at midnight
```

**AES-192:**

```bash
viomcipher encrypt --algo aes \
    --key 000102030405060708090a0b0c0d0e0f1011121314151617 \
    --mode cbc --iv 000102030405060708090a0b0c0d0e0f "meet me at midnight"
```

```
mode      : CBC   padding: pkcs7   key: 24 bytes
output (hex):
2ca4613b51a7ece77badda700094154d4084226b9c8d3d90d31fec3e394a2446
```

**AES-256:**

```bash
viomcipher encrypt --algo aes \
    --key 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f \
    --mode cbc --iv 000102030405060708090a0b0c0d0e0f "meet me at midnight"
```

```
mode      : CBC   padding: pkcs7   key: 32 bytes
output (hex):
1a65081c1ca5f69cc92d0127c8553e7529875e3441dc82b113bbf59169af518d
```

**الـ gotchas:**

- **طول المفتاح لازم يكون 16 أو 24 أو 32 byte:**

```bash
viomcipher encrypt --algo aes --key 0011 "hi"
```

```
[x] AES key in hex must be exactly 16 or 24 or 32 bytes
```

- **المفتاح text أو base64 بيروح لـ 256-bit افتراضيًا.** لو عايز 128 من نص، حدد `--keybits 128`:

```bash
viomcipher encrypt --algo aes --key-format text --key "kali linux" \
    --keybits 128 -f samples/plaintext.txt
```

```
mode      : CBC   padding: pkcs7   key: 16 bytes
IV (hex)  : 02460698f70d7624021f90c93537ecb6 (random, save it to decrypt)
output (hex):
49c01cba996ad43b0cbf26d3d2053078e073d70c79d857a174c3df2ef86820d4e99070a2ca8dd4b5f9a3e13d9719ab9bd2d21a3dcbeb2031a27171f77e7b4c34
[!] key is 10 bytes, zero-padded to 16: weak. Use a full-length hex key.
```

ودي نفس الحاجة من غير `--keybits`، عشان تشوف الفرق:

```
mode      : CBC   padding: pkcs7   key: 32 bytes
IV (hex)  : 4cbf1076fcfe4b549a37ca8824ec1148 (random, save it to decrypt)
[!] key is 10 bytes, zero-padded to 32: weak. Use a full-length hex key.
```

- **"kali linux" مش مفتاح.** 10 bytes بس، والأداة بتملأ الباقي أصفار. ده يشتغل، بس الـ entropy الحقيقية 10 bytes. للاستخدام الجدي استخدم مفتاح hex كامل الطول أو مفتاح من `secrets`.
- **الـ IV لازم 32 حرف hex لـ AES:**

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --iv 0011 "hi"
```

```
[x] IV must be 16 bytes (32 hex chars)
```

- **فك التشفير في CBC من غير IV بيترفض:**

```
[x] CBC decryption needs the IV (--iv)
```

- **الـ trace بيوضح key expansion وAddRoundKey 0 والـ round الأول خطوة خطوة والـ final round.** وزي ما قلت في [القسم 5](#s05)، الـ ECB بيسرّب patterns وCBC لأ.

---

<a id="s08"></a>

## 8. RSA بالكامل

RSA هو الجزء الوحيد في الأداة اللي بيتعامل مع مفاتيح عامة وخاصة، وله أوامر لوحده.

### توليد المفاتيح

```bash
viomcipher rsa-keygen --bits 1024 -o key.json
```

```
== RSA key pair ==
modulus  : 1024 bits
public e : 65537
private d: 1024 bits
[+] private key saved: key.json  (mode 600)
  encrypt with: viomcipher encrypt --algo rsa --key-file key.json ...
  the same file decrypts and signs: it holds the private half

public key (safe to share):
{
  "type": "viomcipher-rsa-public",
  "version": 1,
  "bits": 1024,
  "n": "83ce0583d3f65a45908baff682ae86e7fc770fa411c3066e18f3a66a0e11e9a69c0340a479f4b8bf558864c533e357931532a2e9364bf1dac7973075cb58f923463ba9bcbe70a1fc73461b8cb43c536734a94da10db797def524a6d0fc6076b67b8c721e23f09125f476b0da1c91679c9be5e46397126ae621b48dc2ff59b7e5",
  "e": "010001"
}
```

**الـ parameters:**

| Flag | المعنى | الـ default |
|---|---|---|
| `--bits` | حجم المفتاح، الحد الأدنى 512 | `2048` |
| `-o` | مسار ملف المفتاح | فاضي |

الأداة بتولّد عددين أوليين بـ Miller-Rabin (8 rounds شهود عشوائية)، وبعدين بتحسب n وd وp وq وقيم الـ CRT.

**الملف فيه إيه:** المفتاح الخاص ملف JSON فيه `n` و`e` و`d` و`p` و`q` و`dp` و`dq` و`qinv`، وكلهم hex، وفيه كمان نسخة عددية منهم بحروف `_` في الأول للاستخدام الداخلي. الملف بيتكتب بـ mode 600، يعني تقدر تقراه لوحدك.

**نص المفتاح العام:** اللي بيتطبع على الشاشة هو نفس الملف بدون الحقول الخاصة، ونوعه `viomcipher-rsa-public`. ده اللي المفروض تشاركه. لو حد معاه الملف ده بس، يقدر يشفر ويتحقق من التوقيعات، ومش يقدر يفك تشفير ولا يوقّع.

### PKCS#1 v1.5

ده الـ padding الافتراضي، واللي بيستخدمه معظم الناس في التشفير بـ RSA.

```bash
viomcipher encrypt --algo rsa --key-file key.json --out-format base64 \
    "meet me at midnight"
```

```
== Result ==
algorithm : RSA
operation : encrypt
padding   : pkcs1   key: 1024 bits
output (base64):
B8dCUuo1GX3fE026CNkJskfU98wp7s6PAdTwOxjR7blR5ZY0ngItu6XrT+YZY6u0OnrVHZq/puhzS1HqobO1VX1zO8yCoDzi4VqNcAE4qhqvBdqo5CJWWV0M6DZupGhHPWr4PPlAb8O0qJsk+/f6hj8WmVmk2nkpvqca6hfVfds=
```

وفك التشفير:

```bash
viomcipher decrypt --algo rsa --key-file key.json --in-format base64 \
    "B8dCUuo1GX3fE026CNkJskfU98wp7s6PAdTwOxjR7blR5ZY0ngItu6XrT+YZY6u0OnrVHZq/puhzS1HqobO1VX1zO8yCoDzi4VqNcAE4qhqvBdqo5CJWWV0M6DZupGhHPWr4PPlAb8O0qJsk+/f6hj8WmVmk2nkpvqca6hfVfds="
```

```
== Result ==
algorithm : RSA
operation : decrypt
padding   : pkcs1   key: 1024 bits
output (text):
meet me at midnight
```

> **ملاحظة مهمة:** الـ ciphertext اللي فوق اتولد من مفتاح معين مرة واحدة. لو انت ولّدت `key.json` جديد، الـ ciphertext ده مش هيفك معاك، وده متوقع. كل تشغيل تشفير بـ RSA بيطلع ciphertext مختلف، لأن الـ padding عشوائي. الـ ciphertext بيبقى بنفس طول الـ modulus دايمًا، 128 byte لمفتاح 1024-bit.

**أقصى طول رسالة:** المفتاح 1024-bit بيشفر 117 byte كحد أقصى بـ PKCS#1 v1.5، لأن 11 byte بيروحوا للـ padding:

```bash
viomcipher encrypt --algo rsa --key-file key.json --out-format base64 \
    "AAAA...200 حرف..."
```

```
[x] message is 200 bytes, but this key can encrypt at most 117 bytes with PKCS#1 v1.5
```

القاعدة: k ناقص 11، وk هو طول المفتاح بالبايت. عشان تشفر رسالة أطول، استخدم مفتاح أكبر، أو الأفضل: اشفر مفتاح متماثل بـ RSA واشفر الرسالة بيه، لأن RSA بطيء ومش مصمم للبيانات الكبيرة.

### OAEP-SHA256

ده الـ padding الحديث، وأقوى من PKCS#1 v1.5.

```bash
viomcipher encrypt --algo rsa --key-file key.json --rsa-padding oaep \
    --out-format base64 "meet me at midnight"
```

```
== Result ==
algorithm : RSA
operation : encrypt
padding   : oaep   key: 1024 bits
output (base64):
Wuh6DxYwJl395tCZX0A3OV+Khb8Q8exjkW38Xt6a3TIKCz2JuFiVCAn9dBsQ2Wlw75/SScCCMLIerCE/trskgtX0l9OF+64tkQYmLzstHk4HSBcSo/dXDhIYOSwHID6LqewRH4j/Oe7CXFMFkXl1qa2CUoS94qu8AUiw1n3J12E=
```

وفك التشفير:

```bash
viomcipher decrypt --algo rsa --key-file key.json --rsa-padding oaep \
    --in-format base64 "Wuh6DxYwJl395tCZX0A3OV+Khb8Q8exjkW38Xt6a3TIKCz2JuFiVCAn9dBsQ2Wlw75/SScCCMLIerCE/trskgtX0l9OF+64tkQYmLzstHk4HSBcSo/dXDhIYOSwHID6LqewRH4j/Oe7CXFMFkXl1qa2CUoS94qu8AUiw1n3J12E="
```

```
output (text):
meet me at midnight
```

**الـ gotcha:** OAEP محتاج مفتاح 1024-bit على الأقل، لأن الـ padding نفسه بيستهلك مكان:

```bash
viomcipher encrypt --algo rsa --key-file key512.json --rsa-padding oaep \
    --out-format base64 "hi"
```

```
[x] this key is too small for OAEP-SHA256: use 1024 bits or more, or --rsa-padding pkcs1
```

### Raw RSA، وليه للتعليم بس

`--rsa-padding raw` هو textbook RSA: تحويل الرسالة لعدد ورفعه للأس e مودولو n، من غير أي padding خالص.

```bash
viomcipher encrypt --algo rsa --key-file key.json --rsa-padding raw \
    --out-format hex "hi"
```

```
== Result ==
algorithm : RSA
operation : encrypt
padding   : raw   key: 1024 bits
output (hex):
53ce96cd6c33e10bee3e3db1e73d752227a5635de8e82c339c24961ea276a4f724f7f9dd41e9a1ffae878bc24c4a8a3429553bd7dc84547e5efbf63d2c34848720a4f8d02ed5dc9890f4ff12d475b2469d2f2737970bbfc3a9f48169175c923c1ebbb48b637e2de2760a8c8152af1e4b54327bbbde50fc181c08ab2ec94cfee4
[!] raw RSA has no padding: it is deterministic and malleable, textbook only
```

**ليه ممنوع في الحقيقة:**

- **Deterministic:** نفس الرسالة بنفس المفتاح بتطلع نفس الـ ciphertext كل مرة، فالمهاجم يقدر يعرف إن رسالتين متطابقتين من غير ما يفكهم.
- **Malleable:** لأنه ضرب مودولو، فيه هجوم multiplicative: لو معاك c للرسالة m، تقدر تعمل c × r^e وتخلي الضحية يفكها، فتحصل على m × r. الرسالة اتغيرت من غير ما حد يكسر المفتاح.
- **مفيش randomness ولا بنية** بتمنع التلاعب ده.

الـ trace بيقولك نفس الكلام في كل تشغيل، والتحذير جزء من المخرج مش ملاحظة في التوثيق.

### التوقيع والتحقق

التوقيع في VIOMCIPHER هو PKCS#1 v1.5 على SHA-256.

```bash
viomcipher sign --key-file key.json "release v1.2.0"
```

```
== Result ==
algorithm : RSA
operation : sign
padding   : pkcs1 v1.5 + sha256   key: 1024 bits
output (hex):
587593f5ec6fafd453e9ea0a8dfe1bbad7b0a07be991232c475790168e89955357174b3f2ceb56f27a57c5c9b108eedf6102dfd3f60982624547ce6d4accf07629f7383b83e8260ebd2d70a7b3d44242333c4182c6b6334e26eac07e0d6fc5ba69794826b48dd9ccb2d4588c3c49eab1fd9637841ce6a15092b18eb78e1ac13e
```

والتحقق:

```bash
viomcipher verify --key-file key.json \
    --sig 587593f5ec6fafd453e9ea0a8dfe1bbad7b0a07be991232c475790168e89955357174b3f2ceb56f27a57c5c9b108eedf6102dfd3f60982624547ce6d4accf07629f7383b83e8260ebd2d70a7b3d44242333c4182c6b6334e26eac07e0d6fc5ba69794826b48dd9ccb2d4588c3c49eab1fd9637841ce6a15092b18eb78e1ac13e \
    "release v1.2.0"
```

```
== Result ==
algorithm : RSA
operation : verify
padding   : pkcs1 v1.5 + sha256   key: 1024 bits
output (text):
VALID
```

ولو غيّرت حرف واحد في الرسالة:

```bash
viomcipher verify --key-file key.json --sig <same-sig> "release v1.2.1"
```

```
output (text):
INVALID
```

**الـ gotchas:**

- **`verify` من غير `--sig` بيترفض:**

```
[x] verifying needs the signature: --sig HEX
```

- **التوقيع بيتحسب على الـ hash مش على الرسالة.** عشان كده هو SHA-256 جوه PKCS#1 v1.5، ومهما كانت الرسالة طويلة التوقيع بيبقى بطول المفتاح.
- **التوقيع بيحتاج المفتاح الخاص.** لو الملف فيه النص العام بس:

```
[x] signing needs the private key file
```

ونفس الرسالة بالظبط مع `decrypt`:

```
[x] decrypting needs the private key file
```

### CRT

فك التشفير بـ RSA مباشرة معناه حساب c^d mod n، وd ممكن يكون 2048 bit، وده مكلف. الأداة بتستخدم Chinese Remainder Theorem: بتحسب c^dp mod p وc^dq mod q، وكل واحدة نص الحجم، وبعدين بتجمعهم بـ CRT.

في الـ trace بتشوف ده بالنص:

```
┌─ 3. Compute m = c^d mod n with the CRT ──────────────────────────────┐
│ in  : c (1022 bits)                                                  │
│       two exponentiations of half the size instead of one full one:  │
│       510 + 511 squarings                                            │
│       then the Chinese Remainder Theorem glues them back together    │
│ out : m = 0x2ae653320739a0d9e7b9c36e...                              │
└──────────────────────────────────────────────────────────────────────┘
```

يعني بدل عملية أس واحدة على 1024 bit، عملتين على 512 bit، ومجموع الشغل أقل بحوالي أربع مرات. وده اللي كل مكتبات RSA بتعمله فعليًا.

### التوافق مع OpenSSL

الأداة متوافقة مع OpenSSL في الاتجاهين، بس ملف المفتاح بتاعها JSON مش PEM، فالخطوة اللي بتوصل الاتنين هي تحويل المفتاح لـ PEM. السكربت ده بيعمل التحويل (اتجرب وفعلاً شغال):

```bash
python3 - <<'PY'
import json, base64
def L(n):
    if n < 128: return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, 'big'); return bytes([0x80 | len(b)]) + b
def T(tag, body): return bytes([tag]) + L(len(body)) + body
def I(v):
    b = v.to_bytes((v.bit_length() + 7) // 8 or 1, 'big')
    if b[0] & 0x80: b = b'\x00' + b
    return T(0x02, b)
k = json.load(open('key.json'))
n, e, d, p, q, dp, dq, qinv = (int(k[x], 16) for x in ['n','e','d','p','q','dp','dq','qinv'])
priv = T(0x30, I(0) + I(n) + I(e) + I(d) + I(p) + I(q) + I(dp) + I(dq) + I(qinv))
pub = T(0x30, I(n) + I(e))
def pem(der, label):
    b = base64.encodebytes(der).decode().replace('\n', '')
    body = '\n'.join(b[i:i+64] for i in range(0, len(b), 64))
    return "-----BEGIN %s-----\n%s\n-----END %s-----\n" % (label, body, label)
open('priv.pem', 'w').write(pem(priv, 'RSA PRIVATE KEY'))
open('pub.pem', 'w').write(pem(pub, 'RSA PUBLIC KEY'))
print('wrote priv.pem and pub.pem')
PY
```

الأمر ده بيطلع `priv.pem` و`pub.pem` من نفس `key.json`. تأكد من المفتاح:

```bash
openssl rsa -in priv.pem -check -noout
```

```
RSA key ok
```

**١. OpenSSL يفك تشفير VIOMCIPHER:**

```bash
viomcipher encrypt --algo rsa --key-file key.json --out-format base64 "meet me at midnight" \
    --json | jq -r .result | base64 -d > ct.bin
openssl pkeyutl -decrypt -inkey priv.pem -in ct.bin -pkeyopt rsa_padding_mode:pkcs1
```

```
meet me at midnight
```

**٢. VIOMCIPHER يفك تشفير OpenSSL:**

```bash
printf 'meet me at midnight' > msg.txt
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in msg.txt -out ct2.bin \
    -pkeyopt rsa_padding_mode:pkcs1
viomcipher decrypt --algo rsa --key-file key.json --in-format base64 "$(base64 -w0 ct2.bin)"
```

```
output (text):
meet me at midnight
```

**٣. OpenSSL يتحقق من توقيع VIOMCIPHER:**

```bash
printf 'release v1.2.0' > sigmsg.txt
viomcipher sign --key-file key.json "release v1.2.0" --json | jq -r .result \
    | xxd -r -p > sig.bin
openssl dgst -sha256 -verify pub.pem -signature sig.bin sigmsg.txt
```

```
Verified OK
```

**٤. VIOMCIPHER يتحقق من توقيع OpenSSL:**

```bash
openssl dgst -sha256 -sign priv.pem -out sig2.bin sigmsg.txt
viomcipher verify --key-file key.json --sig "$(xxd -p -c 1000 sig2.bin)" "release v1.2.0"
```

```
output (text):
VALID
```

**٥. OAEP في الاتجاهين** محتاج تحديد الـ hash صراحة في OpenSSL:

```bash
openssl pkeyutl -decrypt -inkey priv.pem -in oa.bin \
    -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in msg.txt -out oa2.bin \
    -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256
```

الاتنين شغالين في الاتجاهين مع VIOMCIPHER.

**ملاحظة:** التحويل لـ PEM مش موجود كأمر جوه VIOMCIPHER، لازم تعمله بالسكربت فوق. ده أسهل حاجة تتعمل لو الأداة هتتكامل مع OpenSSL أو مع نظام تاني بيقرا PEM.

### أخطاء RSA الشائعة

```bash
viomcipher encrypt --algo rsa "hi"
```

```
[x] RSA needs a key file: --key-file PATH (make one with: viomcipher rsa-keygen -o key.json)
```

```bash
viomcipher encrypt --algo rsa --key-file /nope.json "hi"
```

```
[x] cannot read the key file /nope.json: No such file or directory
```

```bash
viomcipher rsa-keygen --bits 256
```

```
[x] RSA needs at least 512 bits (use 2048 in real life)
```

```bash
viomcipher decrypt --algo rsa --key-file key.json --in-format base64 "AAAA"
```

```
[x] the ciphertext must be 128 bytes (256 hex chars), not 3
```

الرسالة دي بتطلع لما الـ ciphertext مش بنفس طول المفتاح، وده بيحصل كتير لما الـ base64 بيتقطع في النص أو لما تحط ciphertext من مفتاح تاني. الرقم في آخر الرسالة هو عدد البايتات اللي الأداة قدرت تقراها فعلًا.

---

<a id="s09"></a>

## 9. الـ Hashing والـ Hash Audit

الهاش دالة في اتجاه واحد: بتاخد أي بيانات وبتطلع بصمة بحجم ثابت، ومفيش طريقة ترجع منها البيانات. وده الفرق الجوهري بينه وبين التشفير: التشفير بيرجع، الهاش لأ.

### الـ digests المدعومة

| الـ algo | الحجم | ملاحظة |
|---|---|---|
| `sha256` | 256 bit | الـ default |
| `sha512` | 512 bit | |
| `sha3-256` | 256 bit | sponge construction، مش Merkle-Damgard |
| `blake2b` | 512 bit | سريع، وArgon2 مبني عليه |
| `hmac-sha256` | 256 bit | keyed، ومحتاج `--hmac-key` |

خمسة تشغيلات على نفس الكلمة، `hello`:

```bash
viomcipher hash --algo sha256 "hello"
```

```
== Hash ==
algorithm : SHA-256   digest: 256 bits
digest    : 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
```

```bash
viomcipher hash --algo sha512 "hello"
```

```
digest    : 9b71d224bd62f3785d96d46ad3ea3d73319bfbc2890caadae2dff72519673ca72323c3d99ba5c11d7c7acc6e14b8c5da0c4663475c2e5c3adef46f73bcdec043
```

```bash
viomcipher hash --algo sha3-256 "hello"
```

```
digest    : 3338be694f50c5f338814986cdf0686453a888b84f424d792af4b9202398f392
```

```bash
viomcipher hash --algo blake2b "hello"
```

```
digest    : e4cfa39a3d37be31c59609e807970799caa68a19bfaa15135f165085e01d41a65ba1e1b146aeb6bd0092b49eac214c103ccfa3a365954bbbe52f74a2b3620c94
```

كل الأرقام دي مطابقة لـ `hashlib`، والأداة بتتأكد من كده في `viomcipher test`.

**الـ HMAC:**

```bash
viomcipher hash --algo hmac-sha256 --hmac-key secret "hello"
```

```
== Hash ==
algorithm : HMAC-SHA256   digest: 256 bits
digest    : 88aab3ede8d3adf94d26ab90d3bafd4a2083070c3bcce9c014ee04a443847c0b
keyed     : yes, HMAC  (the key must stay out of the database)
[!] HMAC key is short: use 32 random bytes
```

التحذير ده مقصود: مفتاح 6 حروف مش مفتاح. HMAC بقوته من المفتاح، ومفتاح قصير بيبقى قابل للتخمين.

ولو نسيت المفتاح:

```bash
viomcipher hash --algo hmac-sha256 "hi"
```

```
[x] HMAC-SHA256 needs a key: --hmac-key SECRET
```

**الدخل من hex أو من ملف:**

```bash
viomcipher hash --algo sha256 --in-format hex 68656c6c6f
```

```
digest    : 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
```

نفس ناتج `"hello"`، لأن `68656c6c6f` هي نفس الـ bytes.

ولو مديتش أي input، الأداة بتحسب هاش للنص الفاضي:

```
digest    : e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

ده SHA-256 للنص الفاضي، ورقم معروف ومهم.

### الـ Salt

الـ salt قيمة بتتحط مع كلمة المرور قبل الـ hash، وبتتخزن جنب الـ hash نفسه في الداتابيز. مش سر، ووظيفته إنه يخلي كل hash مختلف.

```bash
viomcipher hash --algo sha256 --salt demo "hunter2"
```

```
== Hash ==
algorithm : SHA-256   digest: 256 bits
digest    : 625c4848e739fabca6235c1503f408b053e36653ebf757c50dd1690592ed27d4
salt      : demo  (store it next to the hash)
```

والـ trace بيوريك الترتيب بالحرف:

```
┌─ 1. Add the salt ────────────────────────────────────────────────────┐
│ in  : "demo"  (4 chars)                                              │
│       the salt is stored next to the hash, so it is not secret: its  │
│       job is to make every hash unique                               │
│       hash(salt || password) defeats rainbow tables: a table would   │
│       have to be rebuilt for every salt                              │
│ out : "demo|hunter2"  (12 chars)                                     │
└──────────────────────────────────────────────────────────────────────┘
```

يعني اللي بيتعمله hash هو `demo|hunter2` مش `hunter2`.

ولو عايز salt عشوائي:

```bash
viomcipher hash --algo sha256 --random-salt "hunter2"
```

```
== Hash ==
algorithm : SHA-256   digest: 256 bits
digest    : 65fe7699dea2b1aa528a9f5bd0219d1b42cca9395c4c70e24a38832e58b1b1aa
salt      : 38401feca8bdaef86079db42832653c3  (store it next to the hash)
```

الـ salt هنا 16 byte عشوائية. لو شغّلت نفس الأمر تاني هتطلع لك قيمة مختلفة، وده المطلوب بالظبط.

### الـ Pepper

الـ pepper سر واحد على مستوى التطبيق كله، وبيتحفظ بره الداتابيز (متغير بيئة، KMS، HSM). الأداة بتضيفه بعد الدخل:

```bash
viomcipher hash --algo sha256 --salt demo --pepper app-secret "hunter2"
```

```
== Hash ==
algorithm : SHA-256   digest: 256 bits
digest    : 77f50c32dac5203557036dceb0cb39fefd448fec017ee66e30c0e53b481eec85
salt      : demo  (store it next to the hash)
[!] a pepper added to a fast hash is only a second salt: use HMAC-SHA256 with the pepper as the key, or Argon2id's secret parameter
```

لاحظ إن الـ digest اتغير فعلًا: من غير pepper كان `625c4848...`، ومعاه بقى `77f50c32...`. الـ pepper بيتحسب، بس التحذير بيقول حاجة أهم: **على hash سريع، الـ pepper مجرد salt تاني**. ليه؟ لأن اللي بيمسك الداتابيز لوحده مش هيعرف يكسر، بس اللي معاه الكود أو إعدادات التطبيق (واللي بيبقى في `.env` أو الريبو أو صورة Docker) بياخد الـ pepper ويرجع لنفس المشكلة. القيمة الحقيقية للـ pepper إنه يبقى **مفتاح HMAC** مش bytes ملزوقة، وفي الحالة دي الأداة بتعمل الصح: لما الخوارزمية `hmac-sha256`، الـ pepper بيتضاف للمفتاح مش للرسالة.

### الـ Hash Audit

`audit` بياخد digest، بيحدد نوعه من طوله، وبيحاول يلاقيه في جدول بحث محلي بيتبنى في الذاكرة في اللحظة.

```bash
viomcipher audit 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8
```

```
== Audit of a hash ==
digest     : 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8
looks like : SHA256, SHA3-256   (256 bits)
tested as  : SHA256   status: OK for integrity, WEAK for passwords

Local rainbow table (offline, built here and now)
  entries : 10250 common passwords and PINs
  built in: 1.37 s in pure Python (a GPU does this in microseconds)
  result  : CRACKED  the password is 'password'

  Anyone who dumps this database reads this password in milliseconds.
  If it is reused anywhere else, those accounts are open too.
```

الجدول ده بيتبني من 120 كلمة شائعة، وكل الأرقام من `0000` لـ `9999`، والسنين من 1900 لـ 2029. يعني 10,250 مدخل. الأداة بتعمل hash لكل واحد فيهم وبتدور على الـ digest اللي معاك بينهم.

ولو الـ digest مش موجود:

```bash
viomcipher hash --algo sha256 --audit "hunter2"
```

```
== Audit of a hash ==
digest     : f52fbd32b2b3b86ff88ef6c490628285f482af15ddcb29541f94bcf526a3f6c7
looks like : SHA256, SHA3-256   (256 bits)
tested as  : SHA256   status: OK for integrity, WEAK for passwords

Local rainbow table (offline, built here and now)
  entries : 10250 common passwords and PINs
  built in: 1.41 s in pure Python (a GPU does this in microseconds)
  result  : not in this small table

  Not in the table does not mean safe: the real tables are billions of entries,
  and one GPU still tries about 20 billion candidates per second.
```

وده الدرس الحقيقي: **"مش موجود في الجدول" مش معناها "آمن"**. معناه إن كلمة المرور دي مش من ضمن 10,250 حاجة. الجداول الحقيقية فيها مليارات، والـ GPU الواحد بيجرب حوالي 20 مليار في الثانية.

**الـ limit:** تقدر تصغر الجدول عشان تشوف الفرق في الوقت:

```bash
viomcipher audit --limit 1000 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8
```

```
  entries : 1000 common passwords and PINs
  built in: 0.15 s in pure Python (a GPU does this in microseconds)
  result  : CRACKED  the password is 'password'
```

**الـ gotchas:**

- **الأداة مش بتعرف MD5.** الطول 32 حرف بيترفض:

```bash
viomcipher audit 5f4dcc3b5aa765d61d8327deb882cf99
```

```
[x] unknown digest length (32 hex chars); pass --algo
```

والـ `--algo` نفسه مش بيقبل `md5`، لأن الخوارزميات المدعومة خمسة بس:

```
viomcipher audit: error: argument --algo: invalid choice: 'md5' (choose from 'sha256', 'sha512', 'sha3-256', 'blake2b', 'hmac-sha256')
```

- **لازم hex صحيح:**

```bash
viomcipher audit 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d
```

```
[x] that is not a hex digest
```

(لاحظ إن الطول ناقص حرف).

- **التمييز بالطول مش دقيق.** 256 bit ممكن تكون SHA-256 أو SHA3-256، والأداة بتجرب الأولى وتقولك الاتنين ممكنين. عشان كده فيه `--algo` لما تكون عارف.

- **الجدول مش rainbow table بالمعنى الحرفي.** الـ rainbow table الحقيقية سلاسل مختصرة بتوفر مساحة. اللي بيحصل هنا إن الأداة بتبني قاموس من hash لـ password في الذاكرة، وده أسرع وأبسط وبيأدي نفس الغرض التعليمي. الأداة نفسها بتسميه rainbow table في المخرج.

### الـ hash بيحميك من إيه ومش بيحميك من إيه

مع `--explain` كل تشغيل hash بيجاوب على أربع أسئلة بالترتيب.

**١. الـ hash بيتسرب إزاي؟** SQL injection أو فحص access مكسور، نسخة داتابيز مسربة على S3 مفتوح، replica للقراءة محدش بيراقبها، logs وصفحات الأخطاء وملفات `.env`، أو حد جوه الشركة. وبعد كده الداتابيز بتتباع وتتعاد مشاركتها في combolists لسنين.

**٢. بيتحول لكلمة المرور إزاي؟** rainbow tables جاهزة، خدمات lookup زي crackstation وhashes.com، wordlists وقواعد زي rockyou وSecLists، أدوات GPU زي hashcat وjohn، وفي NTLM فيه pass-the-hash اللي بيخليك مش محتاج تكسر الـ hash أصلًا.

**٣. بياخد وقت قد إيه؟** الأداة بتحسبها من سرعة hashcat الحقيقية لكل خوارزمية:

| الخوارزمية | hashcat mode | سرعة GPU واحدة |
|---|---|---|
| SHA-256 | 1400 | ~20 مليار/ثانية |
| SHA-512 | 1700 | ~3 مليار/ثانية |
| SHA3-256 | 17400 | ~5 مليار/ثانية |
| BLAKE2b | 600 | ~8 مليار/ثانية |
| HMAC-SHA256 | 1450 | ~20 مليار/ثانية |

والنتيجة على أرض الواقع:

```
8 characters, letters + digits (62^8 = 2.2e+14)      3.0 hours
8 lowercase letters (26^8 = 2.1e+11)                 10 seconds
10 digits, like a phone number (10^10)               under a second
one word from rockyou.txt, 14 million entries        under a second
```

**٤. العلاج، بالترتيب اللي يهم:**

- **salt** فريد لكل يوزر، 16 byte على الأقل، متخزن جنب الـ hash. كل يوزر ليه hash مختلف حتى لو نفس كلمة المرور، فالجداول الجاهزة بتبقى بلا قيمة.
- **pepper** سر واحد للتطبيق، 32 byte على الأقل، بره الداتابيز. يتطبق كـ HMAC-SHA256(pepper, salt || password) أو كـ secret parameter في Argon2id.
- **KDF بطيء** وهو الدفاع الحقيقي: bcrypt بـ cost 12 أو أكتر، scrypt بـ N=2^15، أو Argon2id بـ 64 MiB. واضبطهم على 100-250 ms لكل hash على العتاد بتاعك.
- **مقارنة بوقت ثابت** بـ `hmac.compare_digest` مش `==`، عشان توقيت الرد ميسربش bytes.
- **rate limit وMFA** وفحص كلمات المرور المسربة، لأن الـ hash مش بيمنع credential stuffing.
- **ترحيل القديم:** ارفع مستوى الـ hash عند أول login ناجح، وخلي كل صف يقولك خوارزميته.

**اللي الهاش مش بيحميك منه:**

- **مش بيحمي من كلمة مرور ضعيفة.** لو كلمة المرور في rockyou، الهاش مش هينقذها.
- **مش بيحمي من داتابيز مسربة لو من غير salt.** الجداول الجاهزة هتلاقيها.
- **مش تشفير.** مفيش مفتاح ترجع بيه، ومفيش سر. أي حد عنده الـ hash بيقدر يهجم عليه offline براحته.
- **مش بيحمي من pass-the-hash** في أنظمة بتقبل الـ hash نفسه كإثبات هوية زي NTLM.
- **HMAC بيحمي بس لو المفتاح سر.** لو المفتاح في نفس الداتابيز، بقى زي الـ salt وخلاص.

---

<a id="s10"></a>

## 10. الشرح خطوة بخطوة: الـ trace والصناديق

ده أهم جزء في الأداة، واللي بيفرقها عن أي مكتبة تشفير.

### الـ trace بيسجل إيه

الـ trace بيتسجل **أثناء التنفيذ الفعلي**، مش بيترسم بعدين من مثال مكتوب. كل مرحلة بتسجل:

- عنوان المرحلة ورقمها
- الـ input اللي دخل عليها
- شرح قصير باللي بيحصل فيها
- الـ output اللي طلع منها

وعشان القيم دي هي القيم الحقيقية، لو غيّرت المفتاح أو النص أو الإزاحة، الصناديق بتتغير معاك. مفيش مثال ثابت بيتطبع.

### إزاي تقرا الصناديق

كل مرحلة في صندوق، والصناديق متوصلة بأسهم من فوق لتحت:

```
┌─ 1. Read the input text ─────────────────────────────────────────────┐
│ in  : text                                                           │
│       the classical ciphers work on letters only                     │
│ out : "HELLO"  (5 chars)                                             │
└──────────────────────────────────────────────────────────────────────┘
                                   ▼
```

- السطر الأول هو اسم المرحلة ورقمها.
- `in` هي القيمة الداخلة.
- السطر أو السطور اللي في النص هي الشرح، وهو بيقولك القاعدة اللي بتتحكم في المرحلة.
- `out` هي القيمة الخارجة، وهي اللي بتدخل الصندوق اللي بعده.
- السهم `▼` معناه إن الـ output ده هو الـ input اللي بعده.

ولو الصناديق بتبان مقطوعة في الطرف، ده لأن عرض الطرفية مش كفاية. الأداة بتلف النص الطويل على سطور متعددة تحت نفس الـ label، والقيم بتتقص بـ `..` لو أطول من الصندوق.

### المثال الكامل: Caesar بـ shift 3 على HELLO

```bash
viomcipher encrypt --algo caesar --shift 3 --explain "HELLO"
```

```
== Result ==
algorithm : CAESAR
operation : encrypt
output (text):
KHOOR
[!] classical cipher: educational only, trivially broken


== How it worked, step by step ==
algorithm : CAESAR   operation : encrypt

┌─ 1. Read the input text ─────────────────────────────────────────────┐
│ in  : text                                                           │
│       the classical ciphers work on letters only                     │
│ out : "HELLO"  (5 chars)                                             │
└──────────────────────────────────────────────────────────────────────┘
                                   ▼
┌─ 2. Check the shift ─────────────────────────────────────────────────┐
│ in  : shift = 3                                                      │
│       the shift has to be a whole number from 0 to 25                │
│       shift = 3, so the run continues                                │
│ out : valid                                                          │
└──────────────────────────────────────────────────────────────────────┘
                                   ▼
┌─ 3. Walk every character and shift the letters ──────────────────────┐
│ in  : "HELLO"  (5 chars)                                             │
│       A-Z and a-z move +3 places around the alphabet (mod 26);       │
│       anything else is copied                                        │
│       H  7 +3 = 10 -> K                                              │
│       E  4 +3 = 7 -> H                                               │
│       L  11 +3 = 14 -> O                                             │
│       L  11 +3 = 14 -> O                                             │
│       O  14 +3 = 17 -> R                                             │
│ out : "KHOOR"  (5 chars)                                             │
└──────────────────────────────────────────────────────────────────────┘
                                   ▼
┌─ 4. Hand back the result ────────────────────────────────────────────┐
│ in  : letters                                                        │
│       the output is plain letters, so nothing is encoded             │
│ out : "KHOOR"  (5 chars)                                             │
└──────────────────────────────────────────────────────────────────────┘

  add --explain-code to see the code behind each step
```

اقرا الصناديق بالترتيب:

1. **قراءة النص:** الدخل `"HELLO"` بطول 5 حروف، والقاعدة إن الخوارزميات الكلاسيكية بتشتغل على الحروف بس.
2. **التأكد من الإزاحة:** 3 رقم صحيح بين 0 و25، فالتحقق نجح.
3. **الحساب الحقيقي:** كل حرف بيتحول لرقم (A=0، B=1، ...)، ويتزاد عليه 3 مودولو 26، ويرجع حرف. H هي 7، و7+3=10، و10 هي K. E هي 4، و4+3=7، و7 هي H. وهكذا لحد O اللي بقت R.
4. **تسليم الناتج:** الحروف خرجت زي ما هي، فمفيش encoding.

### الـ trace لكل خوارزمية

كل خوارزمية ليها مراحلها، وده اللي بيظهر في كل واحدة:

| الخوارزمية | المراحل |
|---|---|
| Caesar | التحقق من الإزاحة، اتجاه فك التشفير، أول الحروف واحد واحد |
| Playfair | المربع 5x5، الـ digraphs، القاعدة (صف/عمود/مستطيل) لكل زوج |
| Hill | التحقق من المصفوفة والـ determinant، المصفوفة العكسية عند الفك، الحروف لأرقام، الـ padding، ضرب المصفوفة لكل بلوك |
| DES | key schedule وK1 وK2 وK16، الـ IP، أول Feistel round بالكامل (expansion، XOR، S-boxes، P)، الـ rounds 2-16، الـ IP^-1 |
| 3DES | التلات passes (E بـ K1، D بـ K2، E بـ K3) والقيم الوسيطة |
| AES | key expansion، AddRoundKey 0، الـ round الأول خطوة خطوة، الـ rounds 2..Nr-1، الـ final round |
| ECB / CBC | كل بلوك، وفي CBC الـ XOR مع الـ IV أو مع البلوك اللي قبله |
| RSA | المفتاح، بلوك الـ padding، عدد عمليات الضرب في الـ square-and-multiply، وعند الفك نصفي الـ CRT |
| Hashes | القراءة، الـ padding (Merkle-Damgard أو pad10*1)، تقسيم البلوكات، دالة الضغط مع أرقام الـ round الأول، الـ digest النهائي |
| HMAC | تجهيز المفتاح، الـ inner hash، الـ outer hash |

مثال على عدد المراحل فعلًا: AES في CBC على رسالة 19 حرف فيها 17 مرحلة، لأن البلوكات 2 وكل بلوك بيتفصل لخطواته. وDES في CBC فيها 14 مرحلة.

> **حد مهم:** التفاصيل الداخلية بتتعرض للبلوك الأول بس، عشان الرسالة الطويلة تفضل مقروءة. البلوكات التانية بتظهر كمراحل بس من غير ما تتفصل خطوة خطوة.

### الكود ورا كل مرحلة

```bash
viomcipher encrypt --algo caesar --shift 3 --explain-code "HI"
```

بعد الصناديق، بيطلع قسم زيادة:

```
== The code behind each step ==

  step 1 - Read the input text   ->   the engine
    (no single function does this step)

  step 2 - Check the shift   ->   caesar()
    def caesar(text, shift, decrypt=False):
        if not 0 <= shift <= 25:
            raise ValueError("Caesar shift must be between 0 and 25")
        _t("Check the shift",
```

الكود بيتسحب من الدالة اللي بتنفذ المرحلة فعلًا (`caesar()`، `_des_block()`، `aes_encrypt_block()`، `_modexp()`، `sha256()`، ...)، يعني اللي بتقراه هو اللي اشتغل مش نسخة توضيحية.

`--explain-code` لوحده بيطلع الصناديق كمان، مش الكود بس.

### الـ trace في الـ JSON

```bash
viomcipher encrypt --algo caesar --shift 3 "HELLO" --json
```

```
{
  "algorithm": "caesar",
  "operation": "encrypt",
  "result": "KHOOR",
  "format": "text",
  "warnings": [
    "classical cipher: educational only, trivially broken"
  ]
}
```

ومع `--explain` الـ JSON بيحتوي كمان على `trace` (المراحل بقيمها) و`diagram` (نفس الرسم كنص). المفاتيح بتبقى: `algorithm` و`operation` و`result` و`format` و`warnings` و`trace` و`diagram`.

---

<a id="s11"></a>

## 11. الـ HTML Report

بدل ما تقرا الصناديق في الطرفية، تقدر تطلع نفس التشغيل صفحة واحدة تفتحها في المتصفح.

```bash
viomcipher hash --algo sha256 --explain-code --html report.html "hello"
```

```
[+] HTML report saved: report.html
  open it: file:///path/to/report.html
```

**الصفحة فيها إيه:**

- **النتيجة** في كارت في الأول، وفيه اسم الخوارزمية والعملية والناتج نفسه بالـ format اللي اخترته.
- **الـ diagram** كله، مرحلة مرحلة، كل مرحلة كارت لوحدها والأسهم بينها، بنفس القيم الحقيقية اللي في الطرفية.
- **الكود** ورا كل مرحلة، لو استخدمت `--explain-code`.
- **نصايح الـ hash** كاملة لو العملية كانت hash، يعني نفس الأربع إجابات بتاعت `--explain`.
- **التحذيرات** بلون أصفر، زي تحذير DES أو ECB.

**الصفحة self-contained بالكامل:**

- الـ CSS جواها inline، مفيش ملفات ستايل خارجية.
- مفيش JavaScript خالص.
- مفيش صور ولا fonts خارجية.
- مفيش أي طلب شبكة، فبتفتح وتشتغل من غير إنترنت.

الروابط الخارجية الوحيدة فيها هي لينكات الكريدت بتاعة المؤلفين في الفوتر. الصفحة نفسها مش محتاجة أي حاجة منهم عشان تتعرض.

عشان كده تقدر تبعتها لحد أو تحطها في تقرير lab وهي هتفتح زي ما هي:

```bash
viomcipher encrypt --algo aes --key 000102030405060708090a0b0c0d0e0f \
    --mode cbc --html aes-run.html "hi"
```

`--html` لوحده كفاية، مش لازم `--explain`. والـ wizard بيسألك في الآخر: `Write an HTML report you can open in a browser?`، ولو اخترت yes بيكتب الملف باسم `viomcipher-report.html` في المجلد اللي انت واقف فيه.

---

<a id="s12"></a>

## 12. الاختبارات والـ sample data

### الاختبارات الجاهزة جوه الأداة

```bash
viomcipher test
```

بيشغل 22 فحص على المتجهات الرسمية، وكل واحد بيطلع PASS أو FAIL:

```
[+] Caesar                         PASS
[+] Playfair                       PASS
[+] Hill                           PASS
[+] Hill decrypt                   PASS
[+] DES (FIPS)                     PASS
[+] DES decrypt                    PASS
[+] 3DES = DES when K1=K2=K3       PASS
[+] AES-128 (FIPS-197)             PASS
[+] AES-192 (FIPS-197)             PASS
[+] AES-256 (FIPS-197)             PASS
[+] AES-128-CBC (SP 800-38A)       PASS
[+] AES-128-CBC decrypt            PASS
[+] SHA-256 (FIPS 180-4)           PASS
[+] SHA-512 (FIPS 180-4)           PASS
[+] SHA3-256 (FIPS 202)            PASS
[+] BLAKE2b (RFC 7693)             PASS
[+] HMAC-SHA256 (RFC 4231)         PASS
[+] RSA (textbook vector)          PASS
[+] RSA (textbook vector back)     PASS
[+] RSA PKCS#1 round trip          PASS
[+] RSA signature verifies         PASS
[+] RSA signature rejects a change PASS

22 checks, 0 failed
```

دي أهم حاجة في أداة تعليمية: إن الأرقام اللي بتطلع منها مطابقة للمعايير، مش بس إنها "شكلها مظبوط". وده كمان اللي بيشغله الـ installer بعد التثبيت.

### مجموعة الاختبارات الكاملة

```bash
python3 -m unittest discover -s tests -v
```

الاختبارات متقسمة على الملفات دي:

| الملف | بيختبر إيه |
|---|---|
| `tests/test_viomcipher.py` | الـ round trips الكلاسيكية ومتجهات DES (FIPS 46-3) و3DES وAES (FIPS-197 وSP 800-38A) |
| `tests/test_viomcipher_round2.py` | معالجة الأخطاء من الـ CLI: مفتاح فاضي، hex غلط، تحذير المفتاح الضعيف، format غلط، ومفيش traceback بيتسرب للمستخدم |
| `tests/test_explain.py` | الـ trace: كل خوارزمية بتسجل واحد، والقيم بتسلسل مع النتيجة الحقيقية، والـ diagram بيفضل مستطيل |
| `tests/test_hash.py` | كل hash مقابل `hashlib` و`hmac` عند حدود الـ padding، والـ trace، والـ audit، وHTML escaping |
| `tests/test_rsa.py` | توليد المفاتيح، وPKCS#1 v1.5 وOAEP وraw، والتوقيعات، والمفاتيح التالفة، والـ CLI |
| `tests/test_cli_decrypt.py` | سلوك الفك من سطر الأوامر |
| `tests/test_interactive_formats.py` | الـ defaults بتاعة الـ format في الـ wizard |
| `tests/test_quiet_by_default.py` | إن الأمر بيطبع نتيجته وبس، والنصايح محتاجة `--explain` |

العدد الحالي 135 اختبار. ولو شغلتهم على نسخة `v1.3.0` هتلاقي واحد منهم فاشل، `test_bad_shift` في `tests/test_viomcipher.py`، لأنه لسه بيعتبر إن `caesar("abc", 0)` لازم يرفع خطأ، وده اتغير لما الإزاحة بقت من 0 لـ 25. الاختبار قديم مش الكود، وتصليحه سطر واحد: يتأكد إن `shift = 26` هو اللي بيترفض.

### الـ sample data

الريبو فيه ملف جاهز للتجربة:

```bash
cat samples/plaintext.txt
```

```
Meet me at the safe house at midnight. Bring the documents.
```

جرب عليه على طول:

```bash
viomcipher encrypt --algo aes --key-format text --key "kali linux" -f samples/plaintext.txt
```

```
== Result ==
algorithm : AES
operation : encrypt
mode      : CBC   padding: pkcs7   key: 32 bytes
IV (hex)  : 4cbf1076fcfe4b549a37ca8824ec1148 (random, save it to decrypt)
output (hex):
89721d8e5509062bf55427cccac5cdeab7e98b9f28c6c78617dd2632868923f841983678565a19faa46199a0183a3fd82a9e38958f6435e1e9bf978fda0ae612
[!] key is 10 bytes, zero-padded to 32: weak. Use a full-length hex key.
```

ولاحظ إن التحذير بيطلع لوحده، من غير ما تطلب شرح: الأداة بتقولك إن المفتاح اللي كتبته ضعيف، وبعدها بتكمل شغلها.

---

<a id="s13"></a>

## 13. الأخلاق والنطاق، وإيه اللي مش آمن فعلًا

### النطاق

VIOMCIPHER أداة تعلم لكورسات التشفير، والـ CTFs، والـ labs المصرح بها. اشتغل على بياناتك، أو بيانات مصرح لك تتعامل معاها. أمر `audit` مخصص للـ hashes بتاعتك وللتدريب.

يعني عمليًا:

- الـ labs بتاعتك، أو lab في كورس، أو CTF، أو جهازك.
- الـ hashes اللي انت عملتها أو اللي معاك تصريح تختبر قوتها.
- مفيش استخدام على أنظمة أو بيانات مش بتاعتك أو من غير تصريح مكتوب.

الأداة نفسها مش بتوصل للشبكة، ومفيش فيها أي حاجة تتفاعل مع نظام تاني. أي استخدام خارج النطاق ده هو مسؤولية اللي بيشغلها، مش مسؤولية الأداة.

### إيه اللي مش آمن، وليه

| الخوارزمية | ليه مش آمنة |
|---|---|
| Caesar | 25 مفتاح محتمل. بتتكسر بالعين أو بأمر واحد |
| Playfair | 26^2 احتمال للـ digraphs، والتحليل التكراري بيكسرها بنص صفحة |
| Hill | خطية. known-plaintext attack بيحل المصفوفة على طول |
| DES | مفتاح 56-bit. اكسر بالـ brute force على hardware عادي |
| 3DES | حجم بلوك 8 bytes، وهجوم Sweet32 بيصطدم البلوكات مع بيانات كبيرة |
| ECB mode | بيسرّب patterns، زي ما شفت في [القسم 5](#s05): نفس البلوك بيطلع نفس الـ ciphertext |
| Raw RSA | deterministic وم malleable، ومفيش padding بيحمي من التلاعب |
| Fast hashes لكلمات المرور | 20 مليار تخمين في الثانية على GPU واحدة |
| MD5 وSHA-1 | مش موجودين في الأداة أصلًا، ومكسورين من سنين |

### إيه اللي آمن فعلًا

- **AES في CBC مع IV عشوائي**، أو أحسن: AEAD زي AES-GCM أو ChaCha20-Poly1305 من مكتبة موثوقة. الـ AEAD بيحمي السرية والسلامة مع بعض.
- **RSA بـ OAEP-SHA256** للتشفير، و**PKCS#1 v1.5 أو PSS** للتوقيع، بمفتاح 2048-bit على الأقل (3072 أو 4096 أحسن للمدى الطويل).
- **كلمات المرور:** Argon2id أو scrypt أو bcrypt، مع salt فريد وpepper بره الداتابيز.
- **السلامة:** HMAC-SHA256 بمفتاح سري، أو AEAD.
- **المكتبات:** libsodium، OpenSSL، أو مكتبة اللغة الموثوقة، مش أداة تعليمية.

الأداة نفسها بتقول الكلام ده في أكتر من مكان: في البانر، في `--help`، وفي التحذيرات اللي بتطلع مع كل خوارزمية ضعيفة.

---

<a id="s14"></a>

## 14. Troubleshooting من الرسائل الحقيقية

كل رسالة تحت دي طلعت من الأداة فعلًا، ومعاها السبب والحل.

### أخطاء المفاتيح

| الرسالة | السبب | الحل |
|---|---|---|
| `[x] a key is required (--key)` | شغلت `encrypt` من غير مفتاح | ضيف `--key` |
| `[x] the key is not valid hex (use only 0-9 a-f, an even number of digits)` | المفتاح فيه حروف مش hex أو عدد أرقامه فردي | استخدم hex بعدد زوجي، زي `133457799bbcdff1` |
| `[x] AES key in hex must be exactly 16 or 24 or 32 bytes` | طول المفتاح غلط | 32 أو 48 أو 64 حرف hex |
| `[x] DES key in hex must be exactly 8 bytes` | مفتاح DES مش 16 حرف | 16 حرف hex بالظبط |
| `[x] 3DES key in hex must be exactly 16 or 24 bytes` | مفتاح 3DES غلط | 32 أو 48 حرف hex |
| `[!] key is 10 bytes, zero-padded to 32: weak.` | مفتاح text أو base64 أقصر من المطلوب | مفتاح hex كامل الطول، أو `--keybits` لو AES |
| `[x] IV must be 16 bytes (32 hex chars)` | الـ IV مش 32 حرف | 32 حرف hex لـ AES، 16 لـ DES و3DES |
| `[x] CBC decryption needs the IV (--iv)` | بتفك CBC من غير IV | هات الـ IV اللي طلع مع التشفير |

### أخطاء الخوارزميات

| الرسالة | السبب | الحل |
|---|---|---|
| `[x] Caesar shift must be between 0 and 25` | الإزاحة بره المجال | 0 لـ 25 |
| `[x] Playfair needs a keyword with letters` | المفتاح فاضي أو مش فيه حروف | كلمة فيها حروف |
| `[x] Matrix is not invertible mod 26 (det = 0 shares a factor with 26). Pick other key values.` | مصفوفة Hill مش invertible | غير قيمة أو أكتر |
| `[x] Hill key matrix must be square (2x2, 3x3, ...)` | عدد الصفوف مش زي عدد الأعمدة | مصفوفة مربعة |
| `[x] invalid literal for int() with base 10: 'abc'` | المصفوفة فيها حاجة مش رقم | أرقام مفصولة بـ `,` و`;` |
| `viomcipher encrypt: error: argument --algo: invalid choice: 'foo'` | اسم خوارزمية مش موجود | من `viomcipher list` |

### أخطاء الـ padding والـ encoding

| الرسالة | السبب | الحل |
|---|---|---|
| `[x] Input length 19 is not a multiple of the 16-byte block; choose pkcs7 or zeros padding` | `--padding none` مع طول مش مضاعف | استخدم `pkcs7`، أو ظبط طول الدخل |
| `[x] Invalid PKCS#7 padding (wrong key or data?)` | المفتاح غلط، أو الـ IV غلط، أو الدخل مش ciphertext صحيح | راجع المفتاح والـ IV والـ `--in-format` |
| `[x] the input is not valid base64` | الـ base64 متقطع أو فيه حروف غريبة | انسخ الـ string كامل من غير مسافات |
| `[x] Bad PKCS#7 padded length` | طول الدخل مش مضاعف للبلوك | راجع إنك مش ناسي جزء من الـ ciphertext |
| `[x] Data length must be a multiple of 16 bytes` | نفس السبب، وبيطلع قبل مرحلة الـ padding | كمّل الـ ciphertext للنهاية |

### أخطاء RSA

| الرسالة | السبب | الحل |
|---|---|---|
| `[x] RSA needs a key file: --key-file PATH (make one with: viomcipher rsa-keygen -o key.json)` | مفيش `--key-file` | ولّد مفتاح الأول |
| `[x] cannot read the key file X: No such file or directory` | المسار غلط | راجع المسار |
| `[x] decrypting needs the private key file` | الملف فيه المفتاح العام بس | استخدم الملف الخاص |
| `[x] signing needs the private key file` | نفس السبب | استخدم الملف الخاص |
| `[x] verifying needs the signature: --sig HEX` | `verify` من غير توقيع | ضيف `--sig` |
| `[x] message is 200 bytes, but this key can encrypt at most 117 bytes with PKCS#1 v1.5` | الرسالة أطول من قدرة المفتاح | مفتاح أكبر، أو اشفر مفتاح متماثل بـ RSA |
| `[x] this key is too small for OAEP-SHA256: use 1024 bits or more, or --rsa-padding pkcs1` | OAEP مع مفتاح 512 | 1024 أو أكتر |
| `[x] the ciphertext must be 128 bytes (256 hex chars), not 3` | الـ ciphertext مش بطول المفتاح | راجع إنك ناسخه كامل ومن نفس المفتاح |
| `[x] RSA needs at least 512 bits (use 2048 in real life)` | `--bits` صغير | 2048 للاستخدام الجدي |

### أخطاء الـ hash والـ audit

| الرسالة | السبب | الحل |
|---|---|---|
| `[x] HMAC-SHA256 needs a key: --hmac-key SECRET` | HMAC من غير مفتاح | ضيف `--hmac-key` |
| `[!] HMAC key is short: use 32 random bytes` | المفتاح قصير | 32 byte عشوائية |
| `[x] that is not a hex digest` | الـ digest فيه حروف مش hex أو طوله ناقص | انسخه كامل |
| `[x] unknown digest length (32 hex chars); pass --algo` | الطول مش من الخمسة المدعومين (زي MD5) | الأداة مش بتدعم MD5 |
| `viomcipher audit: error: argument --algo: invalid choice: 'md5'` | MD5 مش من الخوارزميات | استخدم واحدة من الخمسة |
| `[!] a pepper added to a fast hash is only a second salt` | pepper على hash سريع | HMAC-SHA256 بالمفتاح، أو Argon2id |

### مشاكل مش أخطاء

| اللي بيحصل | السبب | الحل |
|---|---|---|
| الناتج فيه أكواد غريبة زي `^[[92m` | الألوان بتطلع حتى لو المخرج بيتحول لملف أو pipe | ضيف `--no-color` أو `export NO_COLOR=1` |
| ناتج فاضي خالص | مديتش input، فالأداة قريت stdin الفاضي | مرر النص كـ argument أو بـ `-f` |
| `tail -1` بيرجع سطر فاضي | الأداة بتطبع سطر فاضي بعد النتيجة | استخدم `--json` مع `jq -r .result` في السكربتات |
| الـ ciphertext مش بيفك | الـ IV أو المفتاح مختلف، أو الـ `--in-format` مش مطابق | راجع الثلاثة |
| مفيش شرح في المخرج | الشرح محتاج `--explain` | ضيفه، أو قول yes في الـ wizard |

---

## آخر حاجة

لو عايز تبدأ في دقيقة:

```bash
viomcipher                       # الـ wizard، وهو بيشرح نفسه
viomcipher test                  # تأكد إن كل حاجة شغالة على جهازك
viomcipher list                  # كل خوارزمية ومحتاجة إيه
viomcipher encrypt --algo caesar --shift 3 --explain "HELLO"
```

والريبو: https://github.com/omar-alhelaly/VIOMCIPHER

Made by **Zeckor & Vida**.
