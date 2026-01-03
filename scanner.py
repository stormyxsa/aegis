import pickle
import numpy as np
import re
import requests
import tldextract
from urllib.parse import urlparse
from bs4 import BeautifulSoup

# Load the model
with open('phish_model.pkl', 'rb') as f:
    model = pickle.load(f)

def extract_uci_features(url):
    hostname = urlparse(url).netloc.lower()
    
    # --- ZERO TRUST DEFAULTS ---
    f = [-1] * 30 

    # --- BRAND PROTECTION LOGIC ---
    # Brands most commonly spoofed
    trusted_brands = {
        'google': 'google.com',
        'paypal': 'paypal.com',
        'amazon': 'amazon.com',
        'microsoft': 'microsoft.com',
        'netflix': 'netflix.com',
        'apple': 'apple.com',
        'wellsfargo': 'wellsfargo.com',
        'facebook': 'facebook.com'
    }
    
    ext = tldextract.extract(url)
    actual_domain = f"{ext.domain}.{ext.suffix}"
    
    is_brand_hijack = False
    for brand_name, real_domain in trusted_brands.items():
        # If 'google' is in the URL but the domain isn't 'google.com'
        if brand_name in url and actual_domain != real_domain:
            is_brand_hijack = True
            break

    # --- FEATURE MAPPING ---
    # [0] IP Address
    f[0] = -1 if re.match(r"^\d{1,3}\.\d{1,3}\.\d.+$", hostname) else 1
    
    # [1] URL Length
    url_len = len(url)
    f[1] = 1 if url_len < 54 else (0 if url_len <= 75 else -1)
    
    # [5] Prefix/Suffix (Dashes)
    f[5] = -1 if "-" in hostname else 1
    
    # [6] Subdomains
    dots = hostname.count('.')
    f[6] = 1 if dots <= 2 else (0 if dots == 3 else -1)
    
    # [7] SSL State
    f[7] = 1 if url.startswith('https') else -1

    # [11] REPURPOSED: Brand Hijack Indicator
    # We use this slot to tell the model "This is an impersonation"
    f[11] = -1 if is_brand_hijack else 1

    # --- LIVE CONTENT CHECK ---
    try:
        # Use a short timeout to prevent hanging
        res = requests.get(url, timeout=3, headers={'User-Agent': 'Mozilla/5.0'})
        f[24], f[25] = 1, 1 # Domain Age / DNS
        
        soup = BeautifulSoup(res.text, 'html.parser')
        anchors = soup.find_all('a', href=True)
        if anchors:
            unsafe = sum(1 for a in anchors if hostname not in a['href'] and a['href'].startswith('http'))
            perc = (unsafe / len(anchors)) * 100
            f[13] = 1 if perc < 31 else (0 if perc <= 67 else -1)
    except:
        # If the site blocks us or is a "deadsite", we keep them at -1
        pass

    return np.array(f).reshape(1, -1)