from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from scanner import extract_uci_features, model

app = FastAPI(title="AEGIS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScanRequest(BaseModel):
    url: str

@app.on_event("startup")
async def startup_event():
    print("""
    ================================================
    |                AEGIS ACTIVE                  |
    |       Zero-Trust AI Phishing Defense         |
    ================================================
    """)

@app.post("/predict")
async def predict(request: ScanRequest):
    url = request.url.strip()
    try:
        features = extract_uci_features(url)
        # XGBoost prediction
        phish_prob = float(model.predict_proba(features)[0][0])
        
        # Aegis Brand Protection logic (Feature 11)
        is_impersonation = features[0][11] == -1
        
        if is_impersonation:
            verdict = "PHISHING"
            confidence = max(phish_prob, 0.99)
            reasons = ["🚨 AEGIS ALERT: Brand Impersonation Detected!"]
        else:
            verdict = "PHISHING" if phish_prob > 0.35 else "LEGITIMATE"
            confidence = phish_prob if verdict == "PHISHING" else (1 - phish_prob)
            reasons = []

        return {
            "status": "success",
            "data": {
                "verdict": verdict,
                "confidence": f"{round(confidence * 100, 2)}%",
                "red_flags": reasons
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)