document.getElementById('scanBtn').addEventListener('click', async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const resultDiv = document.getElementById('result');
  
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = 'Analyzing...';

  try {
    const response = await fetch('http://127.0.0.1:8000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: tab.url })
    });
    
    const json = await response.json();
    const data = json.data;

    resultDiv.className = data.verdict;
    resultDiv.innerHTML = `
      <strong>${data.verdict}</strong><br>
      Confidence: ${data.confidence}<br>
      <div class="flag">${data.red_flags.join('<br>')}</div>
    `;
  } catch (err) {
    resultDiv.innerHTML = 'Error: Is the API running?';
  }
});