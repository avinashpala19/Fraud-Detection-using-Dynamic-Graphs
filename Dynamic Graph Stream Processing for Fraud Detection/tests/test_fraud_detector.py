import os, sys
from collections import defaultdict

# Add src to path
CURRENT_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.abspath(os.path.join(CURRENT_DIR, "..", "src"))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from fraud_detector import DynamicGraph

def test_add_trader_and_transaction():
    g = DynamicGraph(window_size=3)
    g.add_trader("Alice")
    g.add_trader("Bob")
    g.add_transaction("Alice", "Bob", 1000, "INFY")
    assert "Alice" in g.graph
    assert "Bob" in g.graph["Alice"]
    assert g.get_trader_reputation("Alice") == 1
    assert g.get_trader_reputation("Bob") == 1

def test_cycle_detection():
    g = DynamicGraph(window_size=5)
    for name in ["A", "B", "C"]:
        g.add_trader(name)
    g.add_transaction("A", "B", 100, "TCS")
    g.add_transaction("B", "C", 100, "TCS")
    g.add_transaction("C", "A", 100, "TCS")
    assert g.detect_cycle() is True

def test_thresholds_and_anomalies():
    g = DynamicGraph(window_size=10)
    for name in ["X", "Y", "Z"]:
        g.add_trader(name)
    g.add_transaction("X", "Y", 100, "RELIANCE")
    g.add_transaction("Y", "Z", 120, "RELIANCE")
    g.add_transaction("Z", "X", 5000, "RELIANCE")  # likely anomaly
    thresholds = g.calculate_thresholds_by_stock()
    anomalies = g.detect_anomalies_by_stock(thresholds)
    assert any(stock == "RELIANCE" and amt == 5000 for _, _, stock, amt in anomalies)

def test_transaction_history_by_stock():
    g = DynamicGraph()
    g.add_trader("M")
    g.add_trader("N")
    g.add_transaction("M", "N", 250, "HDFC")
    hist = g.get_transaction_history_by_stock("HDFC")
    assert len(hist) == 1
    assert hist[0] == ("M", "N", 250)
