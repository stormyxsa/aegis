let lastScannedUrl = "";
const RED_ICON_DATA = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.url && changeInfo.url.startsWith('http') && changeInfo.url !== lastScannedUrl) {
    lastScannedUrl = changeInfo.url;

    fetch('http://127.0.0.1:8000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: lastScannedUrl })
    })
    .then(response => response.json())
    .then(json => {
      const data = json.data;
      if (data.verdict === "PHISHING") {
        chrome.action.setBadgeBackgroundColor({ color: '#FF0000' });
        chrome.action.setBadgeText({ text: '!' });

        chrome.notifications.create(`aegis_${Date.now()}`, {
          type: 'basic',
          iconUrl: RED_ICON_DATA,
          title: '🛡️ AEGIS: THREAT DETECTED',
          message: `Verdict: ${data.verdict} (${data.confidence})\n${data.red_flags[0] || "Malicious patterns identified."}`,
          priority: 2,
          requireInteraction: true
        });
      } else {
        chrome.action.setBadgeText({ text: '' });
      }
    })
    .catch(err => console.log("AEGIS API offline. Run main.py."));
  }
});