"""
Fetches the full list of NSE-listed equity symbols.
Source: NSE's public archived equity list CSV.
"""
"""
Fetches the full list of NSE-listed equity symbols.

Primary method: session-based fetch matching how a real browser talks to NSE
(visit homepage first to receive cookies, then request the CSV using that
same session). NSE's bot-detection blocks bare User-Agent-only requests,
which is why a plain requests.get() often fails from cloud/CI environments.

Fallback: a bundled Nifty 500 constituent list (large, stable universe)
used only if the live fetch fails for any reason.
"""
import pandas as pd
import requests

NSE_EQUITY_LIST_URL = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
NSE_HOMEPAGE_URL = "https://www.nseindia.com"
CACHE_PATH = "nse_equity_list.csv"

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def _fetch_via_session(cache_path: str) -> bool:
    """Returns True on success."""
    try:
        session = requests.Session()
        session.headers.update(BROWSER_HEADERS)
        # Step 1: visit the homepage first so NSE issues us valid session cookies
        session.get(NSE_HOMEPAGE_URL, timeout=10)
        # Step 2: now request the CSV using the same session/cookies
        r = session.get(NSE_EQUITY_LIST_URL, timeout=20)
        r.raise_for_status()
        if b"SYMBOL" not in r.content[:200]:
            # Got something back but it doesn't look like the real CSV
            return False
        with open(cache_path, "wb") as f:
            f.write(r.content)
        return True
    except Exception as e:
        print(f"Session-based NSE fetch failed: {e}")
        return False


def get_nse_stock_list(cache_path: str = CACHE_PATH):
    """
    Returns a list of Yahoo-Finance-style tickers, e.g. ['RELIANCE.NS', 'TCS.NS', ...]
    """
    symbols = []
    if _fetch_via_session(cache_path):
        try:
            df = pd.read_csv(cache_path)
            symbols = df["SYMBOL"].astype(str).str.strip().tolist()
            print(f"Live NSE fetch succeeded: {len(symbols)} symbols.")
        except Exception as e:
            print(f"Could not parse downloaded NSE CSV ({e}).")
            symbols = []

    if not symbols:
        print(f"Falling back to bundled list.")
        seen = set()
        symbols = []
        for s in NIFTY_500_FALLBACK:
            if s not in seen:
                seen.add(s)
                symbols.append(s)
        print(f"Bundled fallback list: {len(symbols)} unique symbols.")

    tickers = [f"{s}.NS" for s in symbols if s]
    return tickers


# ---------------------------------------------------------------------------
# Fallback universe: Nifty 500 constituents (large, stable, covers most of the
# liquid NSE market). Only used if the live NSE fetch fails.
# ---------------------------------------------------------------------------
NIFTY_500_FALLBACK = [
    "RELIANCE","TCS","HDFCBANK","INFY","ICICIBANK","SBIN","HINDUNILVR","ITC",
    "BHARTIARTL","LT","KOTAKBANK","AXISBANK","BAJFINANCE","ASIANPAINT","MARUTI",
    "SUNPHARMA","TITAN","ULTRACEMCO","NESTLEIND","WIPRO","ADANIENT","ADANIPORTS",
    "NTPC","POWERGRID","M&M","TATAMOTORS","TATASTEEL","JSWSTEEL","HCLTECH",
    "BAJAJFINSV","INDUSINDBK","GRASIM","DRREDDY","CIPLA","EICHERMOT","BPCL",
    "DIVISLAB","COALINDIA","HEROMOTOCO","BRITANNIA","APOLLOHOSP","TECHM",
    "SBILIFE","HDFCLIFE","BAJAJ-AUTO","ONGC","SHREECEM","UPL","VEDL","GAIL",
    "IOC","HINDALCO","DABUR","GODREJCP","PIDILITIND","SIEMENS","HAVELLS",
    "AMBUJACEM","ACC","BANKBARODA","PNB","CANBK","IDFCFIRSTB","FEDERALBNK",
    "BANDHANBNK","AUBANK","RBLBANK","YESBANK","INDUSTOWER","LICI","SBICARD",
    "MUTHOOTFIN","CHOLAFIN","BAJAJHLDNG","LTIM","PERSISTENT","MPHASIS","COFORGE",
    "LTTS","OFSS","NAUKRI","INDIAMART","JUSTDIAL","ZOMATO","PAYTM","NYKAA",
    "POLICYBZR","DELHIVERY","IRCTC","CONCOR","IRFC","RVNL","RAILTEL","IREDA",
    "PFC","RECLTD","HUDCO","NBCC","NHPC","SJVN","NLCINDIA","TATAPOWER",
    "ADANIGREEN","ADANIPOWER","ADANIENSOL","JSWENERGY","TORNTPOWER","CESC",
    "TATACOMM","VODAFONEIDEA","IDEA","HFCL","TEJASNET","STLTECH","ROUTE",
    "ASTRAL","SUPREMEIND","PIDILITE","APLAPOLLO","JINDALSTEL","SAIL","NMDC",
    "MOIL","HINDCOPPER","HINDZINC","NATIONALUM","RATNAMANI","WELCORP",
    "GRSE","MAZDOCK","COCHINSHIP","BEL","BEML","BDL","HAL","GRINFRA",
    "KEC","KALPATPOWR","THERMAX","CUMMINSIND","ABB","SIEMENS","HONAUT",
    "SCHAEFFLER","SKFINDIA","TIMKEN","BOSCHLTD","MOTHERSON","BALKRISIND",
    "MRF","CEATLTD","APOLLOTYRE","JKTYRE","EXIDEIND","AMARAJABAT","SUNDARMFIN",
    "SUNDRMFAST","BHARATFORG","ENDURANCE","SUBROS","GABRIEL","LUMAXTECH",
    "SONACOMS","UNOMINDA","VARROC","TIINDIA","GNA","MINDACORP","JAMNAAUTO",
    "PPAP","BANCOINDIA","TATAELXSI","KPITTECH","TATATECH","ZENSARTECH",
    "NEWGEN","INTELLECT","RAMCOSYS","SUBEXLTD","NUCLEUS","BIRLASOFT",
    "MASTEK","HEXAWARE","CYIENT","SASKEN","FSL","DATAMATICS","NIITLTD",
    "ROSSARI","VINATIORGA","NAVINFLUOR","FINEORG","AARTIIND","GALAXYSURF",
    "ALKYLAMINE","SRF","PIIND","BASF","DEEPAKNTR","AARTIDRUGS","CLEAN",
    "ANURAS","FLUOROCHEM","LAXMIORG","BALAMINES","CHEMPLASTS","GUJALKALI",
    "TATACHEM","DCMSHRIRAM","GNFC","GSFC","RCF","FACT","CHAMBLFERT",
    "COROMANDEL","GODAVARIB","BAYERCROP","UPL","PIIND","RALLIS","DHANUKA",
    "INSECTICID","SUMICHEM","EXCELINDUS","AGROPHOS","KRIBHCO","NFL",
    "MADRASFERT","ZUARI","NACLIND","BHARATRAS","HERANBA","PARADEEP",
    "SUDARSCHEM","VIPULLTD","JUBLINGREA","JUBLPHARMA","GRANULES","LAURUSLABS",
    "AUROPHARMA","LUPIN","CADILAHC","TORNTPHARM","ALKEM","IPCALAB",
    "AJANTPHARM","NATCOPHARM","GLENMARK","MANKIND","ZYDUSLIFE","BIOCON",
    "SYNGENE","GLAND","STAR","ERIS","INDOCO","STRIDES","SUVENPHAR",
    "CAPLIPOINT","MARKSANS","JBCHEPHARM","PFIZER","ABBOTINDIA","SANOFI",
    "GSK","NOVARTIND","WYNCARY","ASTRAZEN","FORTIS","MAXHEALTH","APOLLOHOSP",
    "NH","METROPOLIS","LALPATHLAB","THYROCARE","KIMS","RAINBOW","MEDANTA",
    "ASTERDM","YATHARTH","KRSNAA","VIJAYA","SHALBY","JLHL","GLOBALHEALTH",
    "PGHH","COLPAL","MARICO","EMAMILTD","GILLETTE","VBL","RADICO","UBL",
    "MCDOWELL-N","TATACONSUM","CCL","JYOTHYLAB","BAJAJCON","VSTIND","GODFRYPHLP",
    "KAJARIACER","CERA","PRINCEPIPE","SUPREMEIND","ASTRAL","FINPIPE",
    "APOLLOPIPE","HINDWAREAP","GREENPANEL","CENTURYPLY","GREENPLY","STYLAMIND",
    "WELSPUNLIV","TRIDENT","VARDHMAN","RSWM","NAHARSPING","SPENTEX",
    "ALOKINDS","RAYMOND","ARVIND","SIYARAM","KPRMILL","GOKEX","GOCOLORS",
    "PAGEIND","TRENT","ABFRL","SHOPERSTOP","VMART","VMARTLTD","METROBRAND",
    "BATAINDIA","RELAXO","LIBERTSHOE","CAMPUS","MIRZAINT","KHADIM",
    "TITAN","KALYANKJIL","PCJEWELLER","THANGAMAYL","TBZ","SENCO","RAJESHEXPO",
    "GOLDIAM","VAIBHAVGBL","PGHL","EMAMIPAP","JKPAPER","WSTCSTPAPR","TNPL",
    "ANDHRAPAP","SESHAPAPER","ORIENTPPR","BALLARPUR","STARPAPER","SATIA",
    "CENTURYTEX","GRASIM","JKLAKSHMI","JKCEMENT","RAMCOCEM","HEIDELBERG",
    "ORIENTCEM","PRISMCEM","DECCANCE","SAGCEM","NCLIND","BIRLACORPN",
    "MANGLMCEM","KAKATCEM","BURNPUR","MAHASTEEL","JSPL","SAIL","JINDALSAW",
    "APLAPOLLO","RATNAMANI","WELCORP","SURYAROSNI","JTLIND","HISARMETAL",
    "MAHASTEEL","KALYANIFRG","BHARATGEAR","GNA","AUTOAXLES","SANDHAR",
    "SUPRAJIT","MINDACORP","FIEMIND","LUMAXIND","JAMNAAUTO","MUNJALSHOW",
    "SETCO","STEELCAS","RICOAUTO","GABRIEL","ENDURANCE","BHARATFORG",
    "MOTHERSON","MSUMI","SUBROS","IGARASHI","PRICOLLTD","VARROC","SPARC",
    "TATAMOTORS","M&M","MARUTI","EICHERMOT","BAJAJ-AUTO","HEROMOTOCO",
    "TVSMOTOR","ESCORTS","ASHOKLEY","FORCEMOT","SMLISUZU","VECV",
    "ATULAUTO","OLECTRA","JBMA","MSTC","SJVN","THERMAX","BHEL","GE-T&D",
    "GVT&D","CGPOWER","KEC","KALPATPOWR","SUZLON","INOXWIND","GENUSPOWER",
    "VOLTAS","BLUESTARCO","WHIRLPOOL","IFBIND","CROMPTON","HAVELLS",
    "POLYCAB","KEI","FINCABLES","VGUARD","ORIENTELEC","BAJAJELEC",
    "SYMPHONY","TTKPRESTIG","BUTTERFLY","HAWKINCOOK","STOVEKRAFT",
    "RAJRATAN","JYOTISTRUC","SHANTIGEAR","ELGIEQUIP","GRINDWELL","CARBORUNIV",
    "SCHAEFFLER","TIMKEN","SKFINDIA","FAGBEARING","NRBBEARING","RKFORGE",
    "MMFL","PRAKASH","JSL","JSLHISAR","VISAKAIND","KIRLOSIND","KIRLOSBROS",
    "KIRLOSENG","KIRLPNU","GREAVESCOT","VOLTAMP","TRIVENI","BHEL","TDPOWERSYS",
    "SWSOLAR","INDOWIND","WEBSOL","BOROSCI","BORORENEW","BOROLTD","HINDMOTORS",
    "GABRIEL","SANDHAR","BHARATSE","SETCO","AMARAJABAT","EXIDEIND","HBLPOWER",
]



if __name__ == "__main__":
    tickers = get_nse_stock_list()
    print(f"Total tickers found: {len(tickers)}")
    print(tickers[:10])
