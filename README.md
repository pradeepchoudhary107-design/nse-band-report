# NSE Weekly Volatility Band Report

Har hafte automatically saare NSE stocks ka "blue band width % of price"
nikaal ke (1W, 2W, 1M, 3M, 6M, 12M, 3Y) ek Excel file banata hai aur email
kar deta hai. Har period ek alag sheet me hai, thinnest band (sabse tight)
sabse upar sorted.

## Files
- `nse_universe.py` — NSE ke saare listed stocks ki list laata hai
- `band_calc.py` — Pine Script wali band-width % logic Python me
- `main.py` — sab stocks ke liye data fetch + Excel banata hai
- `email_sender.py` — Excel ko email attachment se bhejta hai
- `run_weekly.py` — dono ko chalata hai (entry point)
- `.github/workflows/weekly-report.yml` — GitHub Actions cron job

---

## STEP-BY-STEP SETUP (bilkul micro-detail)

### 1. GitHub par naya repo banao
1. github.com par login karo → top-right "+" → **New repository**
2. Naam do, e.g. `nse-band-report` → **Private** rakho (recommended, kyunki
   ismein aapka email waghera secrets me jayega, code khud public/private
   dono chalega)
3. **Create repository**

### 2. In files ko repo me daalo
Do tarike hai:

**Option A — GitHub website se seedha upload (sabse aasaan):**
1. Naye repo ke andar "Add file" → "Upload files"
2. Yeh saari files (aur `.github` folder poora, uske andar `workflows` folder,
   uske andar `weekly-report.yml`) drag-drop karo
3. Commit karo

**Option B — Git command line se (agar git pata hai):**
```bash
git clone <your-repo-url>
cd nse-band-report
# yahan saari files copy karo
git add .
git commit -m "Initial commit: NSE band report"
git push
```

### 3. Gmail App Password banao (email bhejne ke liye)
Normal Gmail password se SMTP kaam nahi karega, App Password chahiye:
1. https://myaccount.google.com/security par jao
2. "2-Step Verification" ON karo (agar pehle se nahi hai)
3. Usi page par neeche "App passwords" search karo (ya seedha
   https://myaccount.google.com/apppasswords)
4. App name do (e.g. "NSE Report"), **Generate** dabao
5. 16-digit password milega (jaise `abcd efgh ijkl mnop`) — ise copy kar lo,
   sirf ek baar dikhega

> Agar Gmail nahi, koi aur SMTP (Outlook/Yahoo) use karna hai to
> `email_sender.py` me `smtp.gmail.com` line change karni hogi (mujhe
> batana, main update kar dunga).

### 4. GitHub Secrets me email details daalo
1. Apne repo me → **Settings** tab → left menu me **Secrets and variables**
   → **Actions**
2. **New repository secret** par click karo, teen secrets banao:
   - Name: `EMAIL_FROM` → Value: aapka gmail address (e.g. `you@gmail.com`)
   - Name: `EMAIL_APP_PASSWORD` → Value: wahi 16-digit app password
   - Name: `EMAIL_TO` → Value: jis address par report chahiye (same bhi ho sakta hai)

### 5. Actions enable karo
1. Repo ke **Actions** tab par jao
2. Agar "I understand my workflows, go ahead and enable them" jaisa
   koi button dikhe, click karo
3. Left side me "Weekly NSE Band Report" workflow dikhega

### 6. Manually test karo (schedule ka wait mat karo)
1. Actions tab → "Weekly NSE Band Report" workflow select karo
2. Right side "Run workflow" button → **Run workflow**
3. 2-10 minute me run complete hoga (2000+ stocks ke liye time lag sakta hai)
4. Green tick ✅ aaye to matlab sab sahi chala, email aa gaya hoga
5. Red cross ❌ aaye to us run ko open karke log dekho, error line milegi

### 7. Schedule
`weekly-report.yml` me cron `30 3 * * 1` = **har Monday, 9:00 AM IST**
(3:30 AM UTC). Time change karna ho to cron expression badal do
(crontab.guru par easily samjho).

---

## Important notes / limitations

0. **Market Cap column added**: Fetching market cap needs ONE extra network
   call per stock (on top of the price history call), so a full ~2000-stock
   run will take noticeably longer than before (could be 20-40+ minutes).
   If your GitHub repo is **Private**, Actions minutes are limited on the
   free plan (2000 min/month) — if you hit that limit, make the repo
   **Public** instead (unlimited free Actions minutes for public repos),
   just don't commit your email address anywhere in code (it's safely in
   Secrets, not in the code, so this is fine either way).


1. **Universe size**: NSE me ~2000 stocks hain. Yahoo Finance se itna data
   khinchne me time lagta hai aur kabhi-kabhi rate-limit/temporary block bhi
   ho sakta hai. Agar workflow baar-baar fail ho:
   - `main.py` me `BATCH_SIZE` kam karo (e.g. 25)
   - `SLEEP_BETWEEN_BATCHES` badhao (e.g. 5)
   - Ya universe ko Nifty 500 tak limit karo (zyada reliable)

2. **2W / 3Y alignment approximation**: Pine Script ka 2W boundary
   `weekofyear` ke odd/even par exactly align hota hai, aur 3Y block
   calendar year ke `year // 3` par. Python code isi logic ko follow karta
   hai, lekin agar aapke broker/exchange ka week-start Monday nahi hai to
   minor mismatch ho sakta hai — practically negligible hai for ranking
   purpose.

3. **Tick size (mintick)**: Pine indicator har symbol ka asli tick size
   (`syminfo.mintick`) use karta hai band clamp ke liye. Python me hum
   ek approx constant (₹0.05) use kar rahe hain, kyunki Yahoo se exact tick
   size nahi milta. Isse sirf un stocks par thoda farak padega jinka
   volatility bahut hi kam ho (near-zero stdev) — top rankings pe asar
   negligible hai.

4. **First run**: Pehli baar chalne par `nse_equity_list.csv` NSE se
   download hoga. Agar NSE ka server block kare (kabhi-kabhi karta hai),
   to fallback list use hogi (sirf 10 bade stocks) — is case me
   `nse_universe.py` me apna manual list daal sakte ho.

## Local test (GitHub push se pehle apne computer par try karna ho)
```bash
pip install -r requirements.txt
python main.py            # sirf Excel banayega, email nahi bhejega
```
Email test karne ke liye environment variables set karke:
```bash
export EMAIL_FROM="you@gmail.com"
export EMAIL_APP_PASSWORD="xxxxxxxxxxxxxxxx"
export EMAIL_TO="you@gmail.com"
python run_weekly.py
```
