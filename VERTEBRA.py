import sys
import requests

# ========= COLOR SETUP =========
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    COLOR = True
except ImportError:
    COLOR = False

def c(text, color):
    return color + text + Style.RESET_ALL if COLOR else text

GREEN = Fore.GREEN if COLOR else ""
YELLOW = Fore.YELLOW if COLOR else ""
RED = Fore.RED if COLOR else ""
BLUE = Fore.CYAN if COLOR else ""
GRAY = Fore.LIGHTBLACK_EX if COLOR else ""

# ========= UI =========
def banner():
    print("=" * 65)
    print("  V E R T E B R A  —  Session Context Extractor")
    print("  Purpose: Identity / Permission / KYC Assumption Mapping")
    print("=" * 65)

def signal(color, tag, msg):
    icon = {
        GREEN: "✓",
        YELLOW: "!",
        RED: "✗",
        BLUE: "→",
        GRAY: "·"
    }.get(color, "*")
    print(c(f"[{icon} {tag}]", color), msg)

def explain(text):
    print(c("    ↳ " + text, GRAY))

# ========= SESSION INPUT =========
def load_session():
    print("\n[ Session Material Input ]")
    cookies = {}

    print("Paste cookies (key=value), empty line to finish:")
    while True:
        line = input("> ").strip()
        if not line:
            break
        if "=" in line:
            k, v = line.split("=", 1)
            cookies[k.strip()] = v.strip()

    token = input("\nOptional Authorization Bearer token (or press Enter): ").strip()
    return cookies, token

# ========= SAFE PROBE =========
def safe_get(name, url, cookies, token):
    signal(BLUE, "GET", f"{name} → {url}")

    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        r = requests.get(
            url,
            headers=headers,
            cookies=cookies,
            timeout=10,
            allow_redirects=False
        )

        status_color = GREEN if r.status_code == 200 else YELLOW
        signal(status_color, "HTTP", f"{r.status_code}")
        explain(f"Response size: {len(r.text)} bytes")

        return {
            "endpoint": name,
            "url": url,
            "status": r.status_code,
            "length": len(r.text),
            "body": r.text[:300]  # preview only
        }

    except Exception as e:
        signal(RED, "ERROR", str(e))
        return None

# ========= ANALYSIS =========
def analyze(results):
    print("\n[ Cross‑Surface Assumption Analysis ]")

    ok = [r for r in results if r and r["status"] == 200]

    if len(ok) >= 2:
        signal(RED, "DESYNC", "Multiple systems accept and contextualize the same session")
        explain("High‑value logic‑chain / ATO candidate")
    else:
        signal(GREEN, "CONSISTENT", "No obvious cross‑system context mismatch")

    print("\n[ Endpoint Summary ]")
    for r in results:
        if not r:
            continue
        signal(GRAY, r["endpoint"], f"{r['status']} | {r['length']} bytes")

# ========= MAIN =========
def main():
    banner()

    if len(sys.argv) != 2:
        print("Usage: python VERTEBRA.py https://auth.ripio.com")
        sys.exit(1)

    auth_base = sys.argv[1].rstrip("/")

    cookies, token = load_session()

    print("\n[ Context Extraction Begins ]")

    endpoints = {
        "AUTH_CONTEXT": f"{auth_base}/me",
        "AUTH_SESSION": f"{auth_base}/session",
        "TRADE_ACCOUNT": "https://trade.ripio.com/api/account",
        "TRADE_LIMITS": "https://trade.ripio.com/api/limits",
        "KYC_STATUS": "https://kyc.ripio.com/api/status",
        "KYC_PROFILE": "https://kyc.ripio.com/api/profile"
    }

    results = []
    for name, url in endpoints.items():
        results.append(safe_get(name, url, cookies, token))

    analyze(results)

    signal(GREEN, "DONE", "VERTEBRA analysis complete")

if __name__ == "__main__":
    main()
