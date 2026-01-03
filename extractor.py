import re
import requests
import tldextract
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import numpy as np

def get_30_features(url):
    # Setup
    try:
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        status = 1
    except:
        soup = None
        status = -1

    hostname = urlparse(url).netloc
    ext = tldextract.extract(url)

    # Building the feature list to match your CSV order
    features = []

    # 1. having_IP_Address
    features.append(-1 if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", hostname) else 1)
    
    # 2. URL_Length (UCI Scale: <54: 1, 54-75: 0, >75: -1)
    url_len = len(url)
    features.append(1 if url_len < 54 else (0 if url_len <= 75 else -1))

    # 3. Shortining_Service
    features.append(-1 if re.search(r"bit\.ly|goo\.gl|tinyurl|t\.co", url) else 1)

    # 4. having_At_Symbol
    features.append(-1 if "@" in url else 1)

    # 5. double_slash_redirecting (Check if // appears after 7th char)
    features.append(-1 if url.rfind("//") > 7 else 1)

    # 6. Prefix_Suffix (Hyphen in domain)
    features.append(-1 if "-" in hostname else 1)

    # 7. having_Sub_Domain (UCI: 1 dot: 1, 2 dots: 0, 3+ dots: -1)
    dots = hostname.count('.')
    features.append(1 if dots <= 2 else (0 if dots == 3 else -1))

    # 8. SSLfinal_State
    features.append(1 if url.startswith('https') else -1)

    # --- HTML/Content Features ---
    if soup:
        # 14. URL_of_Anchor
        anchors = soup.find_all('a', href=True)
        unsafe = sum(1 for a in anchors if hostname not in a['href'] and a['href'].startswith('http'))
        perc = (unsafe / len(anchors)) * 100 if anchors else 0
        features.append(-1 if perc > 67 else (0 if perc >= 31 else 1))
    else:
        features.append(0) # Placeholder for URL_of_Anchor if site down

    # --- Padding for the rest ---
    # We need 30 features. Let's fill the remaining slots with 0 (Suspicious/Neutral)
    while len(features) < 30:
        features.append(0)

    return np.array(features).reshape(1, -1)

# Example usage with your pkl
# import pickle
# model = pickle.load(open('phish_model.pkl', 'rb'))
# vector = get_30_features("http://secure-login-amazon.xyz/verify")
# prediction = model.predict(vector)
# print("Phish" if prediction[0] == 0 else "Legit")