# Dynamic Graph Stream Processing for Fraud Detection

This project detects suspicious trading patterns (e.g., **wash trading** cycles and **high-value anomalies**) in a **dynamic transaction graph** using a sliding window. It combines **graph algorithms** and **robust thresholding** and includes a simple interactive CLI for demos.

![Trader Network Example](examples/demo_graph.png)

## ✨ Features
- Add traders and transactions in real time (sliding window).
- Detect **cycles** (potential wash trading) via DFS.
- Detect **anomalous transactions** using dynamic per-stock thresholds (mean + 3×std).
- Visualize the trader network (NetworkX + Matplotlib).
- Query transaction history by stock and simple trader reputation scores.

## 🗂 Project Structure
```
fraud-detection-dynamic-graphs/
├── src/
│   └── fraud_detector.py
├── tests/
│   └── test_fraud_detector.py
├── examples/
│   ├── demo_transactions.txt
│   └── demo_graph.png
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## 🚀 Quickstart
```bash
# 1) Create and activate a virtual environment (recommended)
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the interactive demo
python src/fraud_detector.py
```

### 🧪 Run Tests
```bash
pip install -r requirements.txt
pytest -q
```

## 📘 Usage Notes
- When prompted, register traders and then enter transactions in the format:
  ```
  TraderA TraderB Amount StockName
  ```
  Example:
  ```
  Alice Bob 1200 INFY
  Bob Carol 850 TCS
  ```

## 🛠 Tech Stack
- Python 3.9+
- NetworkX, NumPy, Matplotlib
- PyTest (for tests)

## 📄 License
MIT — see [LICENSE](LICENSE) for details.

---

> Tip: The included `examples/demo_transactions.txt` contains sample data you can paste directly into the CLI when testing.
