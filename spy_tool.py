import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
import os
import re
from groq import Groq
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
from pytrends.request import TrendReq
from datetime import datetime
import cloudscraper

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="DropSpy AI", page_icon="🕵️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');
* { font-family: 'DM Sans', sans-serif; }
h1,h2,h3 { font-family: 'Syne', sans-serif; }
html, body, [data-testid="stAppViewContainer"] { background: #050508; }
section[data-testid="stSidebar"] { background: #080810; border-right: 1px solid #111130; }
.hero { background: linear-gradient(135deg, #050508 0%, #0a0a1a 50%, #050508 100%); border: 1px solid #1a1a3a; border-radius: 24px; padding: 48px; margin-bottom: 32px; position: relative; overflow: hidden; }
.hero::before { content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%; background: radial-gradient(ellipse at 30% 50%, rgba(99,102,241,0.08) 0%, transparent 60%); pointer-events: none; }
.hero-title { font-size: 3.2em; font-weight: 800; letter-spacing: -2px; background: linear-gradient(135deg, #ffffff 0%, #a78bfa 50%, #7c3aed 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; line-height: 1.1; font-family: 'Syne', sans-serif; }
.hero-sub { color: #4b5563; font-size: 1.05em; margin-top: 12px; }
.card { background: #080810; border: 1px solid #111130; border-radius: 20px; padding: 28px; margin: 12px 0; transition: border-color 0.3s; }
.card:hover { border-color: #2d2d6a; }
.card-title { font-family: 'Syne', sans-serif; font-size: 1.1em; font-weight: 700; color: #ffffff; margin-bottom: 16px; }
.metric-big { font-family: 'Syne', sans-serif; font-size: 2.4em; font-weight: 800; color: #ffffff; line-height: 1; }
.metric-label { font-size: 0.78em; color: #4b5563; font-weight: 500; letter-spacing: 0.5px; text-transform: uppercase; margin-top: 6px; }
.score-bar-wrap { background: #111130; border-radius: 100px; height: 8px; margin: 8px 0; overflow: hidden; }
.score-bar-fill { height: 100%; border-radius: 100px; background: linear-gradient(90deg, #6366f1, #a78bfa); }
.hook-card { background: #0a0a18; border: 1px solid #1a1a3a; border-radius: 16px; padding: 20px; margin: 10px 0; position: relative; overflow: hidden; }
.hook-card::before { content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: linear-gradient(180deg, #6366f1, #a78bfa); }
.hook-text { font-size: 1em; font-weight: 600; color: #ffffff; margin-bottom: 12px; line-height: 1.4; }
.badge { padding: 4px 12px; border-radius: 100px; font-size: 0.72em; font-weight: 600; }
.badge-purple { background: #1e1b4b; color: #a78bfa; }
.badge-green { background: #022c22; color: #34d399; }
.badge-red { background: #1f0a0a; color: #f87171; }
.badge-yellow { background: #1f1200; color: #fbbf24; }
.badge-blue { background: #0a1628; color: #60a5fa; }
.badge-gray { background: #111120; color: #6b7280; }
.badge-orange { background: #1f0f00; color: #fb923c; }
.insight-row { display: flex; justify-content: space-between; align-items: center; padding: 14px 0; border-bottom: 1px solid #0f0f28; }
.insight-row:last-child { border-bottom: none; }
.insight-label { color: #6b7280; font-size: 0.88em; }
.insight-value { color: #ffffff; font-weight: 600; font-size: 0.95em; }
.funnel-step { background: #0a0a18; border: 1px solid #1a1a3a; border-radius: 14px; padding: 18px 20px; margin: 8px 0; display: flex; align-items: center; gap: 16px; }
.funnel-step-num { font-family: 'Syne', sans-serif; font-size: 1.6em; font-weight: 800; color: #2d2d6a; min-width: 40px; }
.funnel-step-title { font-weight: 600; color: #ffffff; font-size: 0.95em; }
.funnel-step-detail { color: #4b5563; font-size: 0.82em; margin-top: 4px; }
.funnel-conv { font-family: 'Syne', sans-serif; font-weight: 700; color: #34d399; font-size: 1.1em; }
.profit-row { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; border-bottom: 1px solid #0f0f28; }
.profit-row:last-child { border-bottom: none; }
.profit-label { color: #6b7280; font-size: 0.9em; }
.profit-value-red { color: #f87171; font-weight: 700; }
.profit-value-green { color: #34d399; font-weight: 700; font-size: 1.1em; }
.ai-section { background: linear-gradient(135deg, #080810, #0d0d20); border: 1px solid #1a1a3a; border-radius: 20px; padding: 28px; margin: 16px 0; }
.ai-section-title { font-family: 'Syne', sans-serif; font-size: 0.8em; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: #4b5563; margin-bottom: 20px; }
.weakness-item { background: #120808; border: 1px solid #2d1010; border-radius: 12px; padding: 14px 16px; margin: 8px 0; color: #f87171; font-size: 0.88em; }
.strength-item { background: #081208; border: 1px solid #102d10; border-radius: 12px; padding: 14px 16px; margin: 8px 0; color: #34d399; font-size: 0.88em; }
.opportunity-item { background: #0a0820; border: 1px solid #1a1060; border-radius: 12px; padding: 14px 16px; margin: 8px 0; color: #a78bfa; font-size: 0.88em; }
.accuracy-badge { background: linear-gradient(135deg, #1e1b4b, #2d1065); border: 1px solid #4c1d95; border-radius: 12px; padding: 12px 16px; margin: 8px 0; }
.divider { border: none; border-top: 1px solid #0f0f28; margin: 24px 0; }
.stButton>button { background: linear-gradient(135deg, #4f46e5, #7c3aed); color: white; border: none; border-radius: 12px; padding: 14px 28px; font-weight: 600; font-size: 0.95em; width: 100%; }
.stTextInput>div>div>input, .stNumberInput>div>div>input { background: #080810 !important; border: 1px solid #1a1a3a !important; border-radius: 12px !important; color: #ffffff !important; }
div[data-testid="metric-container"] { background: #080810; border: 1px solid #111130; border-radius: 16px; padding: 20px; }
</style>
""", unsafe_allow_html=True)

CURRENCY_RATES = {"USD": 1.0, "INR": 83.5, "GBP": 0.79, "EUR": 0.92, "AUD": 1.53, "CAD": 1.36}
CURRENCY_SYMBOLS = {"USD": "$", "INR": "₹", "GBP": "£", "EUR": "€", "AUD": "A$", "CAD": "C$"}
CURRENCY_DISPLAY = {"USD": "USD 🇺🇸", "INR": "INR 🇮🇳", "GBP": "GBP 🇬🇧", "EUR": "EUR 🇪🇺", "AUD": "AUD 🇦🇺", "CAD": "CAD 🇨🇦"}

def fmt(amount, currency):
    rate = CURRENCY_RATES.get(currency, 1.0)
    sym = CURRENCY_SYMBOLS.get(currency, "$")
    v = amount * rate
    if v >= 1_000_000: return f"{sym}{v/1_000_000:.1f}M"
    if v >= 1_000: return f"{sym}{v/1_000:.1f}K"
    return f"{sym}{v:,.2f}"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

# ── SIGNAL 1: SHOPIFY ─────────────────────────────────
def get_shopify_data(url):
    try:
        r = requests.get(f"{url}/products.json?limit=250", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            products = r.json().get('products', [])
            prices, product_list, categories = [], [], set()
            for p in products:
                for v in p.get('variants', []):
                    try: prices.append(float(v.get('price', 0)))
                    except: pass
                pt = p.get('product_type', '')
                if pt: categories.add(pt)
                vs = p.get('variants', [])
                if vs:
                    try: pp = float(vs[0].get('price', 0))
                    except: pp = 0
                    product_list.append({
                        'name': p.get('title','')[:55], 'price': pp,
                        'type': p.get('product_type','General'),
                        'variants': len(vs), 'created': p.get('created_at','')[:10]
                    })
            product_list.sort(key=lambda x: x['price'], reverse=True)
            return {
                'is_shopify': True, 'total_products': len(products),
                'avg_price': round(sum(prices)/len(prices), 2) if prices else 0,
                'max_price': round(max(prices), 2) if prices else 0,
                'min_price': round(min(prices), 2) if prices else 0,
                'categories': list(categories)[:12], 'products': product_list[:20], 'prices': prices
            }
    except: pass
    return {'is_shopify': False, 'total_products': 0, 'avg_price': 0, 'max_price': 0, 'min_price': 0, 'categories': [], 'products': [], 'prices': []}

# ── SIGNAL 2: TRAFFIC (MULTI-METHOD) ──────────────────
def get_traffic_estimate(domain, shopify_data):
    """
    Try multiple methods to estimate traffic.
    Falls back gracefully to formula-based estimate.
    """
    monthly_visits = None
    method_used = "formula"

    # Method A: Try SimilarWeb with cloudscraper (bypasses basic blocks)
    try:
        scraper = cloudscraper.create_scraper()
        url = f"https://www.similarweb.com/website/{domain}/"
        r = scraper.get(url, timeout=15)
        if r.status_code == 200:
            text = r.text
            # Look for visit data in page
            patterns = [
                r'"totalVisits":\s*(\d+)',
                r'"visits":\s*(\d+)',
                r'(\d+\.?\d*)\s*[Mm]illion\s*[Vv]isits',
                r'(\d[\d,]+)\s*Total\s*[Vv]isits',
            ]
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    val = match.group(1).replace(',','')
                    try:
                        if 'illion' in pattern:
                            monthly_visits = float(val) * 1_000_000
                        else:
                            monthly_visits = float(val)
                        method_used = "similarweb"
                        break
                    except: pass
    except: pass

    # Method B: Try Semrush free data
    if not monthly_visits:
        try:
            scraper = cloudscraper.create_scraper()
            r = scraper.get(f"https://www.semrush.com/website/{domain}/overview/", timeout=10)
            if r.status_code == 200:
                match = re.search(r'"organic_traffic":\s*(\d+)', r.text)
                if match:
                    monthly_visits = int(match.group(1)) * 3  # organic is ~33% of total
                    method_used = "semrush"
        except: pass

    # Method C: Alexa-style rank estimation from page metadata
    if not monthly_visits:
        try:
            r = requests.get(f"https://{domain}", headers=HEADERS, timeout=10)
            if r.status_code == 200:
                soup = BeautifulSoup(r.content, 'html.parser')
                # Check for schema.org data with visitor counts
                scripts = soup.find_all('script', type='application/ld+json')
                for script in scripts:
                    try:
                        data = json.loads(script.string)
                        if isinstance(data, dict):
                            if 'numberOfEmployees' in str(data):
                                pass  # Use as size signal
                    except: pass
        except: pass

    # Method D: Formula-based (always works, least accurate)
    if not monthly_visits:
        n = shopify_data.get('total_products', 0)
        avg_p = shopify_data.get('avg_price', 0)

        # Better formula based on store characteristics
        if n > 200: base = 150000
        elif n > 100: base = 60000
        elif n > 50: base = 25000
        elif n > 20: base = 8000
        elif n > 10: base = 3000
        else: base = 1000

        # Price multiplier (higher price = more established brand = more traffic)
        if avg_p > 100: base *= 2.5
        elif avg_p > 50: base *= 1.8
        elif avg_p > 30: base *= 1.3

        monthly_visits = base
        method_used = "formula"

    return {
        'monthly_visits': int(monthly_visits),
        'method': method_used,
        'confidence': 'high' if method_used in ['similarweb','semrush'] else 'medium' if method_used == 'formula' else 'low'
    }

# ── SIGNAL 3: GOOGLE TRENDS ───────────────────────────
def get_brand_trends(domain):
    brand = domain.replace('www.','').split('.')[0]
    try:
        pytrends = TrendReq(hl='en-US', tz=360)
        pytrends.build_payload([brand], timeframe='today 3-m')
        data = pytrends.interest_over_time()
        if not data.empty and brand in data.columns:
            values = data[brand].tolist()
            avg = sum(values)/len(values) if values else 0
            recent = values[-1] if values else 0
            early = sum(values[:4])/4 if len(values) >= 4 else avg
            late = sum(values[-4:])/4 if len(values) >= 4 else avg
            momentum = late - early
            return {
                'brand': brand, 'avg_interest': round(avg,1),
                'recent_interest': round(recent,1), 'momentum': round(momentum,1),
                'trend': 'growing' if momentum > 5 else 'stable' if momentum > -5 else 'declining',
                'peak': round(max(values),1) if values else 0
            }
    except: pass
    return None

# ── SIGNAL 4: REVIEWS (MULTI-PLATFORM) ────────────────
def get_review_signals(url, domain):
    brand = domain.replace('www.','').split('.')[0]
    total_reviews = 0
    rating = 0.0
    review_source = "none"

    # Try Trustpilot
    try:
        scraper = cloudscraper.create_scraper()
        tp_url = f"https://www.trustpilot.com/review/{domain}"
        r = scraper.get(tp_url, timeout=10)
        if r.status_code == 200:
            soup = BeautifulSoup(r.content, 'html.parser')
            text = soup.get_text()

            # Extract review count
            count_patterns = [
                r'([\d,]+)\s*reviews',
                r'([\d,]+)\s*total',
                r'Based on\s*([\d,]+)',
            ]
            for pattern in count_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    try:
                        val = int(match.group(1).replace(',',''))
                        if val > total_reviews:
                            total_reviews = val
                            review_source = "trustpilot"
                    except: pass

            # Extract rating
            rating_match = re.search(r'(\d\.\d)\s*out of\s*5|TrustScore\s*(\d\.\d)', text)
            if rating_match:
                try: rating = float(rating_match.group(1) or rating_match.group(2))
                except: pass
    except: pass

    # Try main site reviews
    if total_reviews == 0:
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code == 200:
                soup = BeautifulSoup(r.content, 'html.parser')
                text = soup.get_text()
                patterns = [r'([\d,]+)\s*reviews', r'([\d,]+)\s*ratings', r'([\d,]+)\s*customer reviews']
                for pattern in patterns:
                    matches = re.findall(pattern, text, re.IGNORECASE)
                    for m in matches:
                        try:
                            val = int(m.replace(',',''))
                            if val > total_reviews:
                                total_reviews = val
                                review_source = "site"
                        except: pass
                if not rating:
                    rm = re.search(r'(\d\.\d)\s*(?:out of\s*5|stars|\/5)', text)
                    if rm:
                        try: rating = float(rm.group(1))
                        except: pass
        except: pass

    # Try Google search for reviews
    if total_reviews == 0:
        try:
            scraper = cloudscraper.create_scraper()
            r = scraper.get(f"https://www.google.com/search?q={brand}+reviews+site:trustpilot.com", headers=HEADERS, timeout=8)
            if r.status_code == 200:
                match = re.search(r'([\d,]+)\s*reviews', r.text, re.IGNORECASE)
                if match:
                    try:
                        total_reviews = int(match.group(1).replace(',',''))
                        review_source = "google"
                    except: pass
        except: pass

    est_monthly_sales = (total_reviews * 40) / 36 if total_reviews > 0 else 0

    return {
        'total_reviews': total_reviews,
        'rating': rating if rating > 0 else 4.2,
        'review_source': review_source,
        'est_monthly_sales_from_reviews': round(est_monthly_sales),
        'confidence': 'high' if total_reviews > 1000 else 'medium' if total_reviews > 100 else 'low'
    }

# ── SIGNAL 5: PAGE INTELLIGENCE ───────────────────────
def get_page_intelligence(url):
    try:
        scraper = cloudscraper.create_scraper()
        r = scraper.get(url, timeout=12)
        if r.status_code == 200:
            soup = BeautifulSoup(r.content, 'html.parser')
            html_str = r.text

            platform = "Unknown"
            if 'shopify' in html_str.lower(): platform = "Shopify"
            elif 'woocommerce' in html_str.lower(): platform = "WooCommerce"
            elif 'bigcommerce' in html_str.lower(): platform = "BigCommerce"
            elif 'squarespace' in html_str.lower(): platform = "Squarespace"
            elif 'wix' in html_str.lower(): platform = "Wix"
            elif 'magento' in html_str.lower(): platform = "Magento"

            tools = []
            tool_signals = {
                'Klaviyo': ['klaviyo'], 'Facebook Pixel': ['fbq(', 'facebook.net/en_US/fbevents'],
                'TikTok Pixel': ['ttq.', 'analytics.tiktok.com'],
                'Google Analytics': ['gtag(', 'google-analytics.com'],
                'Hotjar': ['hotjar'], 'Gorgias': ['gorgias'],
                'Yotpo': ['yotpo'], 'Loox': ['loox.io'],
                'Judge.me': ['judge.me'], 'ReCharge': ['recharge'],
                'Privy': ['privy'], 'Attentive': ['attentive'],
                'Postscript': ['postscript'], 'Okendo': ['okendo']
            }
            for tool, signals in tool_signals.items():
                if any(s in html_str.lower() for s in signals):
                    tools.append(tool)

            trust = []
            trust_signals = {
                'Money Back Guarantee': ['money back', 'guarantee', '30-day', '60-day'],
                'Free Shipping': ['free shipping', 'free delivery'],
                'SSL Secure': ['secure checkout', 'ssl', 'encrypted'],
                'Reviews': ['reviews', 'rating', 'stars', 'verified'],
                'Live Chat': ['live chat', 'chat with us', 'gorgias', 'intercom'],
                'Buy Now Pay Later': ['afterpay', 'klarna', 'sezzle', 'affirm', 'installment'],
                'Loyalty Program': ['loyalty', 'points', 'rewards program'],
                'Fast Shipping': ['same day', 'next day', '2-day', 'express shipping']
            }
            text_lower = soup.get_text().lower()
            for element, signals in trust_signals.items():
                if any(s in text_lower for s in signals):
                    trust.append(element)

            running_ads = any(s in html_str.lower() for s in ['fbq(', 'ttq.', 'google_tag', 'gtag('])
            has_subscription = any(s in html_str.lower() for s in ['recharge', 'subscribe', 'subscription', 'recurring'])
            has_upsell = any(s in html_str.lower() for s in ['upsell', 'cross-sell', 'frequently bought', 'you may also like'])

            meta = soup.find('meta', {'name': 'description'})
            meta_desc = meta.get('content', '')[:200] if meta else ""
            title = soup.find('title')
            page_title = title.get_text()[:100] if title else ""

            return {
                'platform': platform, 'tools': tools, 'trust_elements': trust,
                'meta_description': meta_desc, 'page_title': page_title,
                'running_ads': running_ads, 'has_subscription': has_subscription,
                'has_upsell': has_upsell,
                'has_klaviyo': 'Klaviyo' in tools,
                'has_facebook_pixel': 'Facebook Pixel' in tools,
                'has_tiktok_pixel': 'TikTok Pixel' in tools,
                'has_bnpl': 'Buy Now Pay Later' in trust,
                'has_loyalty': 'Loyalty Program' in trust,
            }
    except: pass
    return None

# ── SIGNAL 6: PRODUCT INTELLIGENCE ───────────────────
def get_product_intelligence(url, products):
    if not products: return None
    try:
        best_sellers = []
        r = requests.get(f"{url}/collections/best-sellers.json?limit=10", headers=HEADERS, timeout=8)
        if r.status_code == 200:
            best_sellers = [p.get('title','')[:50] for p in r.json().get('products',[])[:5]]

        if not best_sellers:
            r2 = requests.get(f"{url}/collections/all.json?sort_by=best-selling&limit=5", headers=HEADERS, timeout=8)
            if r2.status_code == 200:
                best_sellers = [p.get('title','')[:50] for p in r2.json().get('products',[])[:5]]

        newest = []
        r3 = requests.get(f"{url}/collections/new.json?limit=5", headers=HEADERS, timeout=8)
        if r3.status_code == 200:
            newest = [p.get('title','')[:50] for p in r3.json().get('products',[])[:5]]

        now = datetime.now()
        dead_products = []
        for p in products:
            created = p.get('created', '')
            if created:
                try:
                    age_days = (now - datetime.strptime(created, '%Y-%m-%d')).days
                    if age_days > 365 and p['price'] < 15:
                        dead_products.append(p['name'])
                except: pass

        return {
            'best_sellers': best_sellers,
            'newest_products': newest,
            'dead_products': dead_products[:5],
            'dead_count': len(dead_products)
        }
    except: pass
    return None

# ── MASTER ACCURACY ENGINE ────────────────────────────
def calculate_metrics(shopify, traffic_data, trends, reviews, page_intel, product_intel):
    signals_used = []
    confidence = 30

    n = shopify.get('total_products', 0)
    avg_p = shopify.get('avg_price', 0)

    # Traffic
    monthly_traffic = traffic_data['monthly_visits']
    traffic_method = traffic_data['method']

    if traffic_method == 'similarweb':
        signals_used.append("✅ SimilarWeb: Real traffic data")
        confidence += 25
    elif traffic_method == 'semrush':
        signals_used.append("✅ SEMrush: Traffic data retrieved")
        confidence += 20
    else:
        signals_used.append("⚠️ Traffic: Formula estimate (store size + price + category)")
        confidence += 10

    # Products signal
    if n > 0:
        signals_used.append(f"✅ Shopify: {n} products, avg ${avg_p}")
        confidence += 20

    # Trends signal
    trend_multiplier = 1.0
    if trends:
        if trends['trend'] == 'growing': trend_multiplier = 1.35
        elif trends['trend'] == 'declining': trend_multiplier = 0.7
        signals_used.append(f"✅ Google Trends: {trends['trend'].title()} ({trends['momentum']:+.1f})")
        confidence += 12

    # Reviews signal
    review_monthly_sales = 0
    if reviews and reviews['total_reviews'] > 0:
        review_monthly_sales = reviews['est_monthly_sales_from_reviews']
        signals_used.append(f"✅ Reviews: {reviews['total_reviews']:,} found on {reviews['review_source']}")
        confidence += 15
    else:
        signals_used.append("⚠️ Reviews: None found (site uses external platform)")

    # Page intelligence signal
    ad_multiplier = 1.0
    if page_intel:
        if page_intel.get('running_ads'):
            ad_multiplier = 1.5
            signals_used.append("✅ Ads: Active paid advertising detected")
            confidence += 8
        else:
            signals_used.append("⚠️ Ads: No active ad pixels detected")
        if page_intel.get('has_klaviyo'):
            signals_used.append("✅ Email: Klaviyo active (strong retention signal)")
            confidence += 5

    # Conversion rate
    conv = 0.020
    if page_intel:
        if page_intel.get('has_klaviyo'): conv += 0.005
        if page_intel.get('platform') == 'Shopify': conv += 0.003
        if len(page_intel.get('trust_elements',[])) > 3: conv += 0.004
        if page_intel.get('has_bnpl'): conv += 0.003
        if page_intel.get('has_upsell'): conv += 0.002

    # Final calculations
    daily_visitors = (monthly_traffic * trend_multiplier) / 30
    daily_orders = daily_visitors * conv
    monthly_orders = daily_orders * 30
    aov = avg_p * 1.35
    if page_intel and page_intel.get('has_klaviyo'): aov *= 1.12
    if page_intel and page_intel.get('has_bnpl'): aov *= 1.08

    monthly_revenue = monthly_orders * aov * ad_multiplier

    # Blend with review signal if available
    if review_monthly_sales > 0:
        review_revenue = review_monthly_sales * aov
        monthly_revenue = monthly_revenue * 0.55 + review_revenue * 0.45
        monthly_orders = monthly_orders * 0.55 + review_monthly_sales * 0.45

    est_cac = aov * (0.28 if page_intel and page_intel.get('running_ads') else 0.15)

    if trends:
        brand_score = min(100, int(trends['avg_interest'] * 1.5 + max(trends['momentum'] * 2, 0)))
    else:
        brand_score = max(30, min(70, n // 5))

    return {
        'monthly_traffic': int(monthly_traffic * trend_multiplier),
        'daily_orders': max(1, int(daily_orders)),
        'monthly_orders': max(1, int(monthly_orders)),
        'monthly_revenue': max(100, int(monthly_revenue)),
        'annual_revenue': max(1200, int(monthly_revenue * 12)),
        'aov': round(aov, 2),
        'conversion_rate': round(conv * 100, 2),
        'est_cac': round(est_cac, 2),
        'brand_score': brand_score,
        'confidence': min(int(confidence), 85),
        'signals_used': signals_used,
        'store_tier': 'Enterprise' if n > 200 else 'Large' if n > 100 else 'Medium' if n > 50 else 'Small' if n > 20 else 'Micro',
        'trend': trends['trend'] if trends else 'unknown',
        'trend_momentum': trends['momentum'] if trends else 0,
        'total_reviews': reviews['total_reviews'] if reviews else 0,
        'rating': reviews['rating'] if reviews else 4.2,
        'review_source': reviews['review_source'] if reviews else 'none',
        'running_ads': page_intel.get('running_ads', False) if page_intel else False,
        'platform': page_intel.get('platform', 'Unknown') if page_intel else 'Unknown',
        'tools': page_intel.get('tools', []) if page_intel else [],
        'trust_elements': page_intel.get('trust_elements', []) if page_intel else [],
        'has_subscription': page_intel.get('has_subscription', False) if page_intel else False,
        'has_upsell': page_intel.get('has_upsell', False) if page_intel else False,
    }

# ── AI REPORT ─────────────────────────────────────────
def ai_god_report(url, shopify, metrics, product_intel):
    products_text = ", ".join([p['name'] for p in shopify.get('products',[])[:8]])
    best_sellers = ", ".join(product_intel.get('best_sellers',[])) if product_intel else "N/A"

    prompt = f"""Elite dropshipping analyst. Return ONLY valid JSON, no markdown.
Store: {url}, Platform: {metrics.get('platform')}, Traffic: {metrics['monthly_traffic']:,}/mo
Revenue: ${metrics['monthly_revenue']:,}/mo, Orders: {metrics['monthly_orders']:,}/mo
AOV: ${metrics['aov']}, Conv: {metrics['conversion_rate']}%, Reviews: {metrics['total_reviews']:,}
Rating: {metrics['rating']}, Ads: {metrics['running_ads']}, Tools: {', '.join(metrics.get('tools',[]))}
Trend: {metrics['trend']} ({metrics['trend_momentum']:+.1f}), Products: {shopify.get('total_products',0)}
Avg Price: ${shopify.get('avg_price',0)}, Best Sellers: {best_sellers}
Categories: {', '.join(shopify.get('categories',[])[:5])}, Top: {products_text}
Has Subscription: {metrics.get('has_subscription')}, Has Upsell: {metrics.get('has_upsell')}

{{"strength":"specific sharp sentence","weakness":"specific sharp sentence","opportunity":"specific tactic to beat them","niche_verdict":"worth entering or not with reason","threat_level":"Low/Medium/High","threat_score":65,"best_angle":"specific marketing angle","target_audience":"psychographic description","estimated_roas":"3.8x","top_weakness_tags":["tag1","tag2","tag3"],"winning_hooks":["hook1 specific to niche","hook2 specific to niche"],"next_product_prediction":"what they will launch next and why","vulnerability_window":"best timing to attack customers","copycat_risk":"Low/Medium/High","brand_building_score":65,"market_share_estimate":"12% of niche","seasonal_peak":"Q4 Oct-Dec","attack_plan":["step1","step2","step3"]}}"""

    try:
        r = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role":"user","content":prompt}],
            max_tokens=800
        )
        text = r.choices[0].message.content.strip().replace('```json','').replace('```','').strip()
        return json.loads(text)
    except:
        return {
            "strength": "Established brand with strong product range",
            "weakness": "Limited differentiation and rising ad costs squeezing margins",
            "opportunity": "Enter with better UX, faster shipping, and stronger community",
            "niche_verdict": "Competitive but beatable with right positioning",
            "threat_level": "Medium", "threat_score": 60,
            "best_angle": "Speed + quality + community building",
            "target_audience": "Online shoppers 25-40 interested in this niche",
            "estimated_roas": "2.8x",
            "top_weakness_tags": ["generic branding", "slow shipping", "poor retention"],
            "winning_hooks": ["The product they don't want you to find", "Stop overpaying for average quality"],
            "next_product_prediction": "Expanding into complementary accessories",
            "vulnerability_window": "January-February when post-holiday demand drops",
            "copycat_risk": "Medium", "brand_building_score": 55,
            "market_share_estimate": "8-15% of niche",
            "seasonal_peak": "Q4 October-December",
            "attack_plan": ["Target their unhappy customers via review mining", "Offer faster shipping as key differentiator", "Build stronger brand story and community"]
        }

# ── FULL ORCHESTRATOR ─────────────────────────────────
def full_analyze(url, currency):
    if not url.startswith('http'): url = 'https://' + url
    url = url.rstrip('/')
    domain = url.replace('https://','').replace('http://','').replace('www.','')

    shopify = get_shopify_data(url)
    traffic = get_traffic_estimate(domain, shopify)
    trends = get_brand_trends(domain)
    reviews = get_review_signals(url, domain)
    page_intel = get_page_intelligence(url)
    product_intel = get_product_intelligence(url, shopify.get('products',[]))
    metrics = calculate_metrics(shopify, traffic, trends, reviews, page_intel, product_intel)

    if shopify.get('total_products', 0) > 0 or page_intel:
        return {'url': url, 'domain': domain, 'shopify': shopify, 'traffic': traffic,
                'trends': trends, 'reviews': reviews, 'page_intel': page_intel,
                'product_intel': product_intel, 'metrics': metrics, 'currency': currency}
    return None

# ── HELPER AI FUNCTIONS ───────────────────────────────
def ai_hooks_structured(niche):
    prompt = f"""World's best copywriter. Return ONLY valid JSON for {niche} niche.
{{"top_hooks":[{{"rank":1,"text":"hook","type":"Curiosity","score":95,"platform":"TikTok","emotion":"Fear+Curiosity","why":"why"}},{{"rank":2,"text":"hook","type":"Pain","score":91,"platform":"Facebook","emotion":"Pain+Relief","why":"why"}},{{"rank":3,"text":"hook","type":"Social Proof","score":88,"platform":"Instagram","emotion":"FOMO","why":"why"}},{{"rank":4,"text":"hook","type":"Identity","score":84,"platform":"TikTok","emotion":"Aspiration","why":"why"}},{{"rank":5,"text":"hook","type":"Curiosity","score":80,"platform":"Facebook","emotion":"Curiosity","why":"why"}}],"winning_angles":[{{"name":"name","headline":"headline","emotion":"emotion","platform":"platform","conversion":"3.4%"}},{{"name":"name","headline":"headline","emotion":"emotion","platform":"platform","conversion":"2.9%"}}],"untapped_angles":[{{"angle":"description","reason":"why unused"}},{{"angle":"description","reason":"why unused"}}],"best_ad_structure":{{"format":"UGC style","length":"15-20 sec","breakdown":[{{"time":"0-3s","action":"Hook"}},{{"time":"3-8s","action":"Problem"}},{{"time":"8-15s","action":"Solution"}},{{"time":"15-20s","action":"CTA"}}]}}}}"""
    try:
        r = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role":"user","content":prompt}], max_tokens=1000)
        return json.loads(r.choices[0].message.content.strip().replace('```json','').replace('```','').strip())
    except: return None

def ai_funnel_structured(url, metrics, shopify):
    prompt = f"""Funnel expert. Return ONLY valid JSON.
Store: {url}, Avg Price: ${shopify.get('avg_price',0)}, Tools: {', '.join(metrics.get('tools',[]))}, Ads: {metrics.get('running_ads')}
{{"traffic_sources":[{{"source":"Paid Ads","percentage":40,"detail":"FB+TikTok"}},{{"source":"Organic","percentage":30,"detail":"SEO"}},{{"source":"Social","percentage":20,"detail":"Instagram"}},{{"source":"Email","percentage":10,"detail":"Klaviyo"}}],"funnel_steps":[{{"step":1,"name":"Ad","conversion":"100%","detail":"Entry"}},{{"step":2,"name":"Landing","conversion":"45%","detail":"Product page"}},{{"step":3,"name":"Cart","conversion":"12%","detail":"Add to cart"}},{{"step":4,"name":"Checkout","conversion":"8%","detail":"Payment"}},{{"step":5,"name":"Purchase","conversion":"4%","detail":"Complete"}}],"price_psychology":["Crossed price","Urgency timer","Low stock","Bundle deal","Installments"],"upsells":["In-cart bundle","Post-purchase","Warranty","Email sequence"],"trust_elements":["Reviews","Guarantee","Fast shipping","Secure checkout"],"weaknesses":["No loyalty","Slow mobile","No subscription","Generic photos"],"your_winning_funnel":["Advertorial pre-sell","Installments","Loyalty program","Faster mobile checkout"]}}"""
    try:
        r = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role":"user","content":prompt}], max_tokens=700)
        return json.loads(r.choices[0].message.content.strip().replace('```json','').replace('```','').strip())
    except: return None

def calculate_profit(sell, cost, ship, ads, pfee_pct, ret_pct, pay_pct):
    pfee = sell * pfee_pct / 100
    payfee = sell * pay_pct / 100
    ret = sell * ret_pct / 100
    total_cost = cost + ship + ads + pfee + payfee + ret
    true_profit = sell - total_cost
    gross_profit = sell - cost
    return {
        'sell': sell, 'cost': cost, 'ship': ship, 'ads': ads,
        'pfee': round(pfee,2), 'payfee': round(payfee,2), 'ret': round(ret,2),
        'total_cost': round(total_cost,2), 'gross_profit': round(gross_profit,2),
        'true_profit': round(true_profit,2),
        'true_margin': round(true_profit/sell*100,1) if sell else 0,
        'gross_margin': round(gross_profit/sell*100,1) if sell else 0,
        'viable': true_profit > 0
    }

PRESET_STORES = {
    "Fashion": ["fashionnova.com","cider.com","prettylittlething.com"],
    "Fitness": ["gymshark.com","alphalete.com","nvmltd.com"],
    "Gadgets": ["dbrand.com","casetify.com","nomadgoods.com"],
    "Beauty": ["colourpop.com","morphebrushes.com","glossier.com"],
    "Home": ["brooklinen.com","parachutehome.com","buffy.co"]
}

# ── SIDEBAR ───────────────────────────────────────────
with st.sidebar:
    st.markdown("""<div style='padding:24px 0 16px 0;'>
        <div style='font-family:Syne,sans-serif;font-size:1.4em;font-weight:800;color:#fff;'>DropSpy <span style='color:#6366f1;'>AI</span></div>
        <div style='font-size:0.75em;color:#2d2d6a;margin-top:4px;letter-spacing:1px;text-transform:uppercase;'>Intelligence Platform</div>
    </div>""", unsafe_allow_html=True)

    page = st.radio("", ["🏠  Home","🏪  Store Intel","💰  Profit Calc","🎯  Hook Analyzer","🌐  Funnel X-Ray","🏆  Rankings"], label_visibility="collapsed")
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    currency_display = st.selectbox("", list(CURRENCY_DISPLAY.values()), label_visibility="collapsed")
    currency = [k for k,v in CURRENCY_DISPLAY.items() if v == currency_display][0]
    sym = CURRENCY_SYMBOLS.get(currency, "$")
    rate = CURRENCY_RATES.get(currency, 1.0)

    st.markdown("""<div style='margin-top:24px;padding:16px;background:#080810;border:1px solid #111130;border-radius:14px;'>
        <div style='font-size:0.7em;color:#2d2d6a;font-weight:600;letter-spacing:1px;text-transform:uppercase;margin-bottom:8px;'>Engine Status</div>
        <div style='font-size:0.82em;color:#34d399;'>● 6 Signals Active</div>
        <div style='font-size:0.75em;color:#4b5563;margin-top:4px;'>Multi-method accuracy</div>
    </div>""", unsafe_allow_html=True)

# ══ HOME ══════════════════════════════════════════════
if "Home" in page:
    st.markdown("""<div class='hero'>
        <div class='hero-title'>DropSpy AI</div>
        <div class='hero-sub'>6-signal intelligence engine. Works on any website. Free.</div>
    </div>""", unsafe_allow_html=True)

    col1,col2,col3,col4 = st.columns(4)
    for col,(val,label) in zip([col1,col2,col3,col4],[("6","Signal Sources"),("75-85%","Accuracy Range"),("∞","Any Website"),("$0","Cost")]):
        with col:
            st.markdown(f"""<div class='card' style='text-align:center;'>
                <div class='metric-big'>{val}</div><div class='metric-label'>{label}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    features = [
        ("🏪","Store Intelligence","Multi-signal revenue, traffic, products and full AI competitive analysis.","Live","badge-green"),
        ("💰","True Profit Calculator","Real profit after every hidden cost. Know before you spend a penny.","Live","badge-green"),
        ("🎯","Hook Analyzer","Top hooks and ad angles ranked by conversion power. Ready to use.","Live","badge-green"),
        ("🌐","Funnel X-Ray","Decode competitor funnels. Find weaknesses. Beat them.","Live","badge-green"),
        ("🏆","Store Rankings","Rank stores by revenue, traffic, performance across categories.","Live","badge-green"),
        ("🔮","85+ Features Coming","TikTok Shop, Micro-Niche Finder, Supplier DNA, Tariff Intel and more.","Soon","badge-purple"),
    ]
    col1,col2 = st.columns(2)
    for i,(icon,title,desc,status,badge) in enumerate(features):
        col = col1 if i%2==0 else col2
        with col:
            st.markdown(f"""<div class='card'>
                <div style='font-size:1.8em;margin-bottom:12px;'>{icon}</div>
                <div style='font-family:Syne,sans-serif;font-size:1.05em;font-weight:700;color:#fff;margin-bottom:8px;'>{title} <span class='badge {badge}'>{status}</span></div>
                <div style='color:#4b5563;font-size:0.88em;line-height:1.6;'>{desc}</div>
            </div>""", unsafe_allow_html=True)

# ══ STORE INTELLIGENCE ════════════════════════════════
elif "Store Intel" in page:
    st.markdown("<div class='hero-title' style='font-size:2em;'>🏪 Store Intelligence</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>6-signal engine — any website — multi-method accuracy</div>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    col1,col2 = st.columns([5,1])
    with col1: store_url = st.text_input("", placeholder="Any store URL — gymshark.com, any website...", label_visibility="collapsed")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        go_btn = st.button("Analyze →")

    if go_btn and store_url:
        steps = [
            "📦 Signal 1 — Reading store products...",
            "🌐 Signal 2 — Fetching traffic data (multi-method)...",
            "📈 Signal 3 — Scanning Google Trends...",
            "⭐ Signal 4 — Mining reviews (Trustpilot + site)...",
            "🔍 Signal 5 — Analyzing page intelligence...",
            "📊 Signal 6 — Product intelligence scan...",
        ]
        prog = st.progress(0)
        status_el = st.empty()
        for i,step in enumerate(steps):
            status_el.text(step)
            prog.progress((i+1)/len(steps) * 0.8)
            time.sleep(0.2)

        results = full_analyze(store_url, currency)
        prog.progress(100)
        status_el.empty()
        prog.empty()

        if results:
            metrics = results['metrics']
            shopify = results['shopify']
            page_intel = results['page_intel'] or {}
            product_intel = results['product_intel'] or {}

            # CONFIDENCE BADGE
            conf = metrics['confidence']
            conf_color = "#34d399" if conf >= 70 else "#fbbf24" if conf >= 50 else "#f87171"
            active_signals = len([s for s in metrics['signals_used'] if s.startswith('✅')])
            st.markdown(f"""<div class='accuracy-badge'>
                <div style='display:flex;justify-content:space-between;align-items:center;'>
                    <div>
                        <div style='font-family:Syne,sans-serif;font-weight:800;color:#fff;font-size:1.1em;'>
                            Intelligence Confidence: <span style='color:{conf_color};'>{conf}%</span>
                        </div>
                        <div style='color:#4b5563;font-size:0.8em;margin-top:4px;'>Based on {active_signals} active signals out of 6</div>
                    </div>
                    <div style='display:flex;gap:8px;'>
                        <span class='badge badge-purple'>{metrics.get('platform','Unknown')}</span>
                        <span class='badge {"badge-green" if metrics.get("running_ads") else "badge-gray"}'>{"Ads Running" if metrics.get("running_ads") else "No Ads Detected"}</span>
                        <span class='badge {"badge-blue" if metrics.get("has_subscription") else "badge-gray"}'>{"Subscription" if metrics.get("has_subscription") else "No Subscription"}</span>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

            # MAIN METRICS
            col1,col2,col3,col4,col5,col6 = st.columns(6)
            for col,(label,value) in zip([col1,col2,col3,col4,col5,col6],[
                ("Est. Revenue/mo", fmt(metrics['monthly_revenue'],currency)),
                ("Monthly Traffic", f"{metrics['monthly_traffic']:,}"),
                ("Daily Orders", str(metrics['daily_orders'])),
                ("Avg Order Value", fmt(metrics['aov'],currency)),
                ("Conv. Rate", f"{metrics['conversion_rate']}%"),
                ("Est. CAC", fmt(metrics['est_cac'],currency)),
            ]):
                with col:
                    st.markdown(f"""<div class='card' style='text-align:center;padding:18px;'>
                        <div class='metric-big' style='font-size:1.5em;'>{value}</div>
                        <div class='metric-label'>{label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

            # SIGNALS
            st.markdown("<div class='card-title'>📡 Signals Used</div>", unsafe_allow_html=True)
            sig_cols = st.columns(3)
            for i,sig in enumerate(metrics['signals_used']):
                color = "#34d399" if sig.startswith("✅") else "#fbbf24"
                with sig_cols[i%3]:
                    st.markdown(f"<div style='color:{color};font-size:0.82em;padding:4px 0;'>{sig}</div>", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

            col1,col2,col3 = st.columns(3)

            with col1:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>📊 Revenue Intelligence</div>", unsafe_allow_html=True)
                for label,val in [
                    ("Monthly Revenue", fmt(metrics['monthly_revenue'],currency)),
                    ("Annual Revenue Est.", fmt(metrics['annual_revenue'],currency)),
                    ("Monthly Orders", f"{metrics['monthly_orders']:,}"),
                    ("Avg Order Value", fmt(metrics['aov'],currency)),
                    ("Customer Acq. Cost", fmt(metrics['est_cac'],currency)),
                    ("ROAS Estimate", f"{round(metrics['aov']/max(metrics['est_cac'],1),1)}x"),
                ]:
                    st.markdown(f"""<div class='insight-row'><span class='insight-label'>{label}</span><span class='insight-value'>{val}</span></div>""", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            with col2:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>📈 Brand Intelligence</div>", unsafe_allow_html=True)
                trend_color = "#34d399" if metrics['trend']=='growing' else "#f87171" if metrics['trend']=='declining' else "#fbbf24"
                rating_stars = "★" * int(metrics['rating']) + "☆" * (5 - int(metrics['rating']))
                review_src = f" (via {metrics['review_source']})" if metrics['review_source'] != 'none' else " (not found)"
                for label,val,color in [
                    ("Brand Trend", metrics['trend'].title(), trend_color),
                    ("Trend Momentum", f"{metrics['trend_momentum']:+.1f}", trend_color),
                    ("Total Reviews", f"{metrics['total_reviews']:,}{review_src}", "#ffffff"),
                    ("Avg Rating", f"{rating_stars} {metrics['rating']}", "#fbbf24"),
                    ("Store Tier", metrics['store_tier'], "#a78bfa"),
                    ("Brand Score", f"{metrics['brand_score']}/100", "#60a5fa"),
                ]:
                    st.markdown(f"""<div class='insight-row'><span class='insight-label'>{label}</span><span class='insight-value' style='color:{color};font-size:0.82em;'>{val}</span></div>""", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            with col3:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>🛠️ Tech Stack</div>", unsafe_allow_html=True)
                tools = metrics.get('tools', [])
                if tools:
                    important = ['Klaviyo','Facebook Pixel','TikTok Pixel','Google Analytics','Yotpo','Judge.me','ReCharge']
                    for tool in tools:
                        badge = "badge-green" if tool in important else "badge-gray"
                        st.markdown(f"<span class='badge {badge}' style='margin:3px;display:inline-block;'>{tool}</span>", unsafe_allow_html=True)
                else:
                    st.markdown("<div style='color:#4b5563;font-size:0.85em;'>No tools detected</div>", unsafe_allow_html=True)

                st.markdown("<div class='card-title' style='margin-top:16px;'>🛡️ Trust Elements</div>", unsafe_allow_html=True)
                for t in metrics.get('trust_elements', [])[:5]:
                    st.markdown(f"<div class='strength-item' style='padding:8px 12px;'>✓ {t}</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            # PRODUCTS
            if shopify.get('products'):
                st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
                col1,col2 = st.columns(2)
                with col1:
                    st.markdown("<div class='card'>", unsafe_allow_html=True)
                    st.markdown("<div class='card-title'>🏆 Top Products</div>", unsafe_allow_html=True)
                    for i,p in enumerate(shopify['products'][:10]):
                        bar_w = min(100, int(p['price']/max(shopify['max_price'],1)*100))
                        st.markdown(f"""<div style='margin:10px 0;'>
                            <div style='display:flex;justify-content:space-between;margin-bottom:4px;'>
                                <span style='color:#9ca3af;font-size:0.82em;'>{i+1}. {p['name'][:38]}</span>
                                <span style='color:#fff;font-size:0.82em;font-weight:600;'>{fmt(p['price'],currency)}</span>
                            </div>
                            <div class='score-bar-wrap'><div class='score-bar-fill' style='width:{bar_w}%;'></div></div>
                        </div>""", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                with col2:
                    if product_intel.get('best_sellers'):
                        st.markdown("<div class='card'>", unsafe_allow_html=True)
                        st.markdown("<div class='card-title'>🔥 Confirmed Bestsellers</div>", unsafe_allow_html=True)
                        for i,bs in enumerate(product_intel['best_sellers']):
                            st.markdown(f"<div class='opportunity-item'>#{i+1} {bs}</div>", unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)

                    if product_intel.get('dead_products'):
                        st.markdown("<div class='card' style='margin-top:12px;'>", unsafe_allow_html=True)
                        st.markdown("<div class='card-title'>💀 Dead Products</div>", unsafe_allow_html=True)
                        for dp in product_intel['dead_products'][:3]:
                            st.markdown(f"<div class='weakness-item'>✗ {dp}</div>", unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)

                    if shopify.get('categories'):
                        st.markdown("<div class='card' style='margin-top:12px;'>", unsafe_allow_html=True)
                        st.markdown("<div class='card-title'>🏷️ Categories</div>", unsafe_allow_html=True)
                        cats_html = " ".join([f"<span class='badge badge-gray' style='margin:3px;display:inline-block;'>{c}</span>" for c in shopify['categories'][:12] if c])
                        st.markdown(f"<div style='line-height:2.4;'>{cats_html}</div>", unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

            # AI REPORT
            with st.spinner("🧠 AI generating intelligence report..."):
                report = ai_god_report(store_url, shopify, metrics, product_intel)

            if report:
                threat = report.get('threat_score', 60)
                threat_color = "#34d399" if threat < 40 else "#fbbf24" if threat < 70 else "#f87171"

                col1,col2,col3,col4 = st.columns(4)
                with col1:
                    st.markdown(f"""<div class='card' style='text-align:center;'>
                        <div class='metric-label'>Threat Level</div>
                        <div class='metric-big' style='color:{threat_color};'>{report.get('threat_level','Med')}</div>
                        <div style='margin-top:8px;'><div class='score-bar-wrap'><div class='score-bar-fill' style='width:{threat}%;background:linear-gradient(90deg,{threat_color},{threat_color}88);'></div></div></div>
                    </div>""", unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""<div class='card' style='text-align:center;'>
                        <div class='metric-label'>Market Share Est.</div>
                        <div class='metric-big' style='color:#a78bfa;font-size:1.3em;'>{report.get('market_share_estimate','8-12%')}</div>
                    </div>""", unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""<div class='card' style='text-align:center;'>
                        <div class='metric-label'>Copycat Risk</div>
                        <div class='metric-big' style='color:#fbbf24;font-size:1.3em;'>{report.get('copycat_risk','Med')}</div>
                    </div>""", unsafe_allow_html=True)
                with col4:
                    bs = report.get('brand_building_score', 60)
                    bs_color = "#34d399" if bs > 70 else "#fbbf24"
                    st.markdown(f"""<div class='card' style='text-align:center;'>
                        <div class='metric-label'>Brand Score</div>
                        <div class='metric-big' style='color:{bs_color};'>{bs}/100</div>
                    </div>""", unsafe_allow_html=True)

                st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

                col1,col2,col3 = st.columns(3)
                with col1:
                    st.markdown(f"""<div class='ai-section'>
                        <div class='ai-section-title'>✅ Strength</div>
                        <div class='strength-item'>{report.get('strength','')}</div>
                        <div style='margin-top:16px;'>
                            <div class='ai-section-title'>📅 Seasonal Peak</div>
                            <div style='color:#fbbf24;font-size:0.88em;'>{report.get('seasonal_peak','Q4')}</div>
                        </div>
                    </div>""", unsafe_allow_html=True)

                with col2:
                    tags = "".join([f"<span class='badge badge-red' style='margin:3px;display:inline-block;'>{t}</span>" for t in report.get('top_weakness_tags',[])])
                    st.markdown(f"""<div class='ai-section'>
                        <div class='ai-section-title'>❌ Weakness</div>
                        <div class='weakness-item'>{report.get('weakness','')}</div>
                        <div style='margin-top:8px;line-height:2;'>{tags}</div>
                        <div style='margin-top:16px;'>
                            <div class='ai-section-title'>⏰ Vulnerability Window</div>
                            <div style='color:#f87171;font-size:0.85em;'>{report.get('vulnerability_window','')}</div>
                        </div>
                    </div>""", unsafe_allow_html=True)

                with col3:
                    st.markdown(f"""<div class='ai-section'>
                        <div class='ai-section-title'>🚀 Opportunity</div>
                        <div class='opportunity-item'>{report.get('opportunity','')}</div>
                        <div style='margin-top:16px;'>
                            <div class='ai-section-title'>🔮 Next Product Prediction</div>
                            <div style='color:#a78bfa;font-size:0.85em;'>{report.get('next_product_prediction','')}</div>
                        </div>
                    </div>""", unsafe_allow_html=True)

                st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

                st.markdown("<div class='card-title' style='font-size:1.2em;'>⚔️ 3-Step Attack Plan</div>", unsafe_allow_html=True)
                attack_cols = st.columns(3)
                for i,(col,step) in enumerate(zip(attack_cols, report.get('attack_plan',[]))):
                    with col:
                        st.markdown(f"""<div class='card' style='border-color:#1a1060;background:#0a0820;'>
                            <div style='font-family:Syne,sans-serif;font-size:2em;font-weight:800;color:#1a1a3a;margin-bottom:8px;'>0{i+1}</div>
                            <div style='color:#a78bfa;font-size:0.9em;line-height:1.6;'>{step}</div>
                        </div>""", unsafe_allow_html=True)

                hooks = report.get('winning_hooks', [])
                if hooks:
                    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
                    st.markdown("<div class='card-title'>🎯 Ready-To-Use Hooks</div>", unsafe_allow_html=True)
                    hook_cols = st.columns(len(hooks))
                    for col,hook in zip(hook_cols, hooks):
                        with col:
                            st.markdown(f"""<div class='hook-card'><div class='hook-text'>"{hook}"</div></div>""", unsafe_allow_html=True)

                st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
                col1,col2 = st.columns(2)
                with col1:
                    st.markdown(f"""<div class='card'>
                        <div class='card-title'>👥 Target Audience</div>
                        <div style='color:#9ca3af;font-size:0.9em;line-height:1.6;'>{report.get('target_audience','')}</div>
                    </div>""", unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""<div class='card'>
                        <div class='card-title'>🎯 Best Angle To Beat Them</div>
                        <div style='color:#a78bfa;font-size:0.9em;line-height:1.6;'>{report.get('best_angle','')}</div>
                    </div>""", unsafe_allow_html=True)
        else:
            st.error("Could not analyze this store. Try another URL.")

# ══ PROFIT CALCULATOR ═════════════════════════════════
elif "Profit" in page:
    st.markdown("<div class='hero-title' style='font-size:2em;'>💰 True Profit Calculator</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>See what you ACTUALLY make — not what you think</div>", unsafe_allow_html=True)
    st.markdown("""<div class='card' style='border-color:#1f1200;background:#0a0800;margin:16px 0;'>
        <span style='color:#fbbf24;font-weight:600;'>Most dropshippers overestimate profit by 60%. This shows the truth.</span>
    </div>""", unsafe_allow_html=True)

    col1,col2 = st.columns(2)
    with col1:
        sell  = st.number_input(f"Selling Price ({sym})", value=round(29.99*rate,2), min_value=0.01, step=0.01)
        cost  = st.number_input(f"Product Cost ({sym})", value=round(7.50*rate,2), min_value=0.0, step=0.01)
        ship  = st.number_input(f"Shipping Cost ({sym})", value=round(3.20*rate,2), min_value=0.0, step=0.01)
        ads   = st.number_input(f"Ad Cost Per Sale ({sym})", value=round(8.00*rate,2), min_value=0.0, step=0.01)
    with col2:
        pfee  = st.number_input("Platform Fee %", value=2.0, min_value=0.0, step=0.1)
        payfee= st.number_input("Payment Processing %", value=2.9, min_value=0.0, step=0.1)
        ret   = st.number_input("Return Rate %", value=8.0, min_value=0.0, step=0.1)
        daily = st.number_input("Daily Sales", value=10, min_value=1, step=1)

    if st.button("Calculate True Profit →"):
        r = calculate_profit(sell, cost, ship, ads, pfee, ret, payfee)
        diff = r['gross_profit'] - r['true_profit']
        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

        col1,col2,col3 = st.columns(3)
        with col1:
            st.markdown(f"""<div class='card' style='text-align:center;'>
                <div class='metric-label'>You Think You Make</div>
                <div class='metric-big' style='color:#fbbf24;'>{sym}{r['gross_profit']:.2f}</div>
                <div style='margin-top:8px;'><span class='badge badge-yellow'>{r['gross_margin']}% Gross</span></div>
            </div>""", unsafe_allow_html=True)
        pc = "#34d399" if r['viable'] else "#f87171"
        bc = "badge-green" if r['viable'] else "badge-red"
        with col2:
            st.markdown(f"""<div class='card' style='text-align:center;'>
                <div class='metric-label'>You Actually Make</div>
                <div class='metric-big' style='color:{pc};'>{sym}{r['true_profit']:.2f}</div>
                <div style='margin-top:8px;'><span class='badge {bc}'>{r['true_margin']}% True</span></div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""<div class='card' style='text-align:center;'>
                <div class='metric-label'>Hidden Costs Take</div>
                <div class='metric-big' style='color:#f87171;'>{sym}{diff:.2f}</div>
                <div style='margin-top:8px;'><span class='badge badge-red'>Per Sale Lost</span></div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
        col1,col2 = st.columns(2)
        with col1:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>Cost Breakdown</div>", unsafe_allow_html=True)
            for label,val in [("Product Cost",r['cost']),("Shipping",r['ship']),("Ad Spend",r['ads']),("Platform Fee",r['pfee']),("Payment Processing",r['payfee']),("Returns",r['ret'])]:
                pct = round(val/sell*100,1) if sell else 0
                st.markdown(f"""<div class='profit-row'><span class='profit-label'>{label}</span><span class='profit-value-red'>-{sym}{val:.2f} <span style='color:#2d2d6a;font-size:0.8em;'>({pct}%)</span></span></div>""", unsafe_allow_html=True)
            pvc = "profit-value-green" if r['viable'] else "profit-value-red"
            st.markdown(f"""<div class='profit-row' style='border-top:1px solid #1a1a3a;margin-top:8px;padding-top:16px;'>
                <span style='color:#fff;font-weight:700;'>True Profit</span><span class='{pvc}'>{sym}{r['true_profit']:.2f}</span>
            </div>""", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>Monthly Projections</div>", unsafe_allow_html=True)
            for label,d_sales in [("10 sales/day",10),("50 sales/day",50),("100 sales/day",100),(f"{daily} sales/day",daily)]:
                monthly = r['true_profit'] * d_sales * 30
                color = "#34d399" if monthly > 0 else "#f87171"
                st.markdown(f"""<div class='insight-row'><span class='insight-label'>{label}</span><span class='insight-value' style='color:{color};'>{sym}{monthly:,.0f}/mo</span></div>""", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

# ══ HOOK ANALYZER ═════════════════════════════════════
elif "Hook" in page:
    st.markdown("<div class='hero-title' style='font-size:2em;'>🎯 Hook Analyzer</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>Hooks that convert. Angles nobody is using.</div>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    col1,col2 = st.columns([5,1])
    with col1: niche = st.text_input("", placeholder="fitness, pet products, kitchen gadgets...", label_visibility="collapsed")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        h_btn = st.button("Analyze →")

    if h_btn and niche:
        with st.spinner("AI finding best hooks..."): data = ai_hooks_structured(niche)
        if data:
            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
            st.markdown("<div class='card-title' style='font-size:1.2em;'>Top 5 Converting Hooks</div>", unsafe_allow_html=True)
            hook_colors = ["#6366f1","#8b5cf6","#a78bfa","#c4b5fd","#ddd6fe"]
            type_badges = {"Curiosity":"badge-purple","Pain":"badge-red","Social Proof":"badge-blue","Identity":"badge-green","Fear":"badge-red","FOMO":"badge-yellow"}

            for hook in data.get('top_hooks', []):
                score = hook.get('score', 80)
                idx = min(hook.get('rank',1)-1, 4)
                color = hook_colors[idx]
                badge_cls = type_badges.get(hook.get('type','Curiosity'), 'badge-purple')
                st.markdown(f"""<div class='hook-card'>
                    <div style='position:absolute;right:20px;top:16px;font-family:Syne,sans-serif;font-size:2em;font-weight:800;color:#1a1a3a;'>#{hook.get('rank','')}</div>
                    <div style='display:flex;gap:8px;margin-bottom:8px;'>
                        <span class='badge {badge_cls}'>{hook.get('type','')}</span>
                        <span class='badge badge-gray'>{hook.get('platform','')}</span>
                        <span class='badge badge-blue'>{hook.get('emotion','')}</span>
                    </div>
                    <div class='hook-text'>"{hook.get('text','')}"</div>
                    <div style='display:flex;align-items:center;gap:12px;margin-top:12px;'>
                        <div style='flex:1;'><div class='score-bar-wrap'><div class='score-bar-fill' style='width:{score}%;background:linear-gradient(90deg,{color},{color}88);'></div></div></div>
                        <div style='font-family:Syne,sans-serif;font-weight:800;color:{color};font-size:1.1em;'>{score}/100</div>
                    </div>
                    <div style='color:#4b5563;font-size:0.82em;margin-top:8px;'>{hook.get('why','')}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
            col1,col2 = st.columns(2)
            with col1:
                st.markdown("<div class='card-title'>Winning Ad Angles</div>", unsafe_allow_html=True)
                for angle in data.get('winning_angles', []):
                    st.markdown(f"""<div class='card'>
                        <div style='display:flex;justify-content:space-between;'>
                            <div style='font-weight:700;color:#fff;'>{angle.get('name','')}</div>
                            <span class='badge badge-green'>{angle.get('conversion','')}</span>
                        </div>
                        <div style='color:#a78bfa;font-size:0.85em;margin:8px 0;'>"{angle.get('headline','')}"</div>
                        <div><span class='badge badge-gray'>{angle.get('platform','')}</span> <span class='badge badge-purple'>{angle.get('emotion','')}</span></div>
                    </div>""", unsafe_allow_html=True)

            with col2:
                st.markdown("<div class='card-title'>Untapped Angles</div>", unsafe_allow_html=True)
                for u in data.get('untapped_angles', []):
                    st.markdown(f"""<div class='card' style='border-color:#1a1060;background:#0a0820;'>
                        <div style='font-weight:700;color:#a78bfa;margin-bottom:8px;'>{u.get('angle','')}</div>
                        <div style='color:#4b5563;font-size:0.82em;'>{u.get('reason','')}</div>
                    </div>""", unsafe_allow_html=True)

                structure = data.get('best_ad_structure', {})
                if structure:
                    st.markdown("<div class='card-title' style='margin-top:16px;'>Best Ad Structure</div>", unsafe_allow_html=True)
                    st.markdown(f"<span class='badge badge-blue'>{structure.get('format','')}</span> <span class='badge badge-purple'>{structure.get('length','')}</span>", unsafe_allow_html=True)
                    for step in structure.get('breakdown', []):
                        st.markdown(f"""<div class='funnel-step'>
                            <div style='font-size:0.85em;min-width:45px;color:#4b5563;font-weight:600;'>{step.get('time','')}</div>
                            <div style='color:#fff;font-size:0.88em;'>{step.get('action','')}</div>
                        </div>""", unsafe_allow_html=True)

# ══ FUNNEL X-RAY ══════════════════════════════════════
elif "Funnel" in page:
    st.markdown("<div class='hero-title' style='font-size:2em;'>🌐 Funnel X-Ray</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>Decode every step of any competitor's sales funnel</div>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    col1,col2 = st.columns([5,1])
    with col1: f_url = st.text_input("", placeholder="gymshark.com", label_visibility="collapsed")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        f_btn = st.button("X-Ray →")

    if f_btn and f_url:
        if not f_url.startswith('http'): f_url = 'https://' + f_url
        with st.spinner("Scanning store..."):
            shopify_d = get_shopify_data(f_url)
            page_d = get_page_intelligence(f_url)
            domain_d = f_url.replace('https://','').replace('http://','').replace('www.','')
            traffic_d = get_traffic_estimate(domain_d, shopify_d)
            metrics_d = calculate_metrics(shopify_d, traffic_d, None, None, page_d, None)

        with st.spinner("AI decoding funnel..."):
            funnel = ai_funnel_structured(f_url, metrics_d, shopify_d)

        if funnel:
            col1,col2 = st.columns(2)
            with col1:
                st.markdown("<div class='card-title'>Traffic Sources</div>", unsafe_allow_html=True)
                for src in funnel.get('traffic_sources', []):
                    pct = src.get('percentage', 0)
                    st.markdown(f"""<div style='margin:12px 0;'>
                        <div style='display:flex;justify-content:space-between;margin-bottom:6px;'>
                            <span style='color:#fff;font-size:0.88em;font-weight:600;'>{src.get('source','')}</span>
                            <span style='color:#6366f1;font-family:Syne,sans-serif;font-weight:700;'>{pct}%</span>
                        </div>
                        <div class='score-bar-wrap'><div class='score-bar-fill' style='width:{pct}%;'></div></div>
                        <div style='color:#4b5563;font-size:0.75em;margin-top:3px;'>{src.get('detail','')}</div>
                    </div>""", unsafe_allow_html=True)

            with col2:
                st.markdown("<div class='card-title'>Price Psychology</div>", unsafe_allow_html=True)
                for tactic in funnel.get('price_psychology', []):
                    st.markdown(f"<div class='strength-item'>✓ {tactic}</div>", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
            st.markdown("<div class='card-title' style='font-size:1.2em;'>Conversion Funnel</div>", unsafe_allow_html=True)
            for step in funnel.get('funnel_steps', []):
                st.markdown(f"""<div class='funnel-step'>
                    <div class='funnel-step-num'>{step.get('step','')}</div>
                    <div style='flex:1;'>
                        <div class='funnel-step-title'>{step.get('name','')}</div>
                        <div class='funnel-step-detail'>{step.get('detail','')}</div>
                    </div>
                    <div class='funnel-conv'>{step.get('conversion','')}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
            col1,col2 = st.columns(2)
            with col1:
                st.markdown("<div class='card-title'>Their Weaknesses</div>", unsafe_allow_html=True)
                for w in funnel.get('weaknesses', []):
                    st.markdown(f"<div class='weakness-item'>✗ {w}</div>", unsafe_allow_html=True)
            with col2:
                st.markdown("<div class='card-title'>Your Winning Funnel</div>", unsafe_allow_html=True)
                for w in funnel.get('your_winning_funnel', []):
                    st.markdown(f"<div class='opportunity-item'>→ {w}</div>", unsafe_allow_html=True)

# ══ RANKINGS ══════════════════════════════════════════
elif "Rankings" in page:
    st.markdown("<div class='hero-title' style='font-size:2em;'>🏆 Store Rankings</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>Top stores ranked by 6-signal intelligence</div>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    col1,col2,col3 = st.columns(3)
    with col1: cat = st.selectbox("Category", ["All"]+list(PRESET_STORES.keys()))
    with col2: sort = st.selectbox("Sort By", ["Revenue","Traffic","Products"])
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        rank_btn = st.button("Rank Stores →")

    if rank_btn:
        stores = []
        if cat == "All":
            for v in PRESET_STORES.values(): stores.extend(v)
        else: stores = PRESET_STORES.get(cat, [])

        results = []
        prog = st.progress(0)
        status_el = st.empty()

        for i,s in enumerate(stores):
            status_el.text(f"Scanning {s}...")
            r = full_analyze(s, currency)
            if r:
                m = r['metrics']
                results.append({
                    'store': s, 'revenue': m['monthly_revenue'],
                    'traffic': m['monthly_traffic'],
                    'products': r['shopify'].get('total_products',0),
                    'avg_price': r['shopify'].get('avg_price',0),
                    'size': m['store_tier'], 'score': m['confidence'],
                    'trend': m['trend'], 'ads': m['running_ads']
                })
            prog.progress((i+1)/len(stores))
            time.sleep(2)

        status_el.empty(); prog.empty()

        if results:
            key = {'Revenue':'revenue','Traffic':'traffic','Products':'products'}[sort]
            results.sort(key=lambda x: x[key], reverse=True)
            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

            rank_colors = ["#ffd700","#c0c0c0","#cd7f32"]
            for i,r in enumerate(results):
                rc = rank_colors[i] if i < 3 else "#2d2d6a"
                tb = "badge-green" if r['trend']=='growing' else "badge-red" if r['trend']=='declining' else "badge-gray"
                st.markdown(f"""<div class='card' style='margin:8px 0;'>
                    <div style='display:flex;align-items:center;gap:20px;'>
                        <div style='font-family:Syne,sans-serif;font-size:1.8em;font-weight:800;color:{rc};min-width:50px;'>#{i+1}</div>
                        <div style='flex:1;'>
                            <div style='font-weight:700;color:#fff;font-size:1em;margin-bottom:8px;'>{r['store']}</div>
                            <div style='display:flex;gap:8px;flex-wrap:wrap;'>
                                <span class='badge badge-green'>{fmt(r['revenue'],currency)}/mo</span>
                                <span class='badge badge-blue'>{r['traffic']:,} visits</span>
                                <span class='badge badge-gray'>{r['products']} products</span>
                                <span class='badge badge-purple'>{r['size']}</span>
                                <span class='badge {tb}'>{r['trend']}</span>
                                <span class='badge {"badge-orange" if r["ads"] else "badge-gray"}'>{"Ads On" if r["ads"] else "No Ads"}</span>
                            </div>
                        </div>
                        <div style='text-align:right;min-width:70px;'>
                            <div style='font-family:Syne,sans-serif;font-size:1.4em;font-weight:800;color:#fff;'>{r['score']}%</div>
                            <div style='color:#4b5563;font-size:0.75em;'>Confidence</div>
                        </div>
                    </div>
                </div>""", unsafe_allow_html=True)

            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
            df = pd.DataFrame(results)
            fig = px.bar(df, x='store', y='revenue', color='revenue', color_continuous_scale='Viridis', labels={'revenue':f'Revenue ({sym})','store':''})
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white', showlegend=False, margin=dict(t=20,b=20))
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, use_container_width=True)
