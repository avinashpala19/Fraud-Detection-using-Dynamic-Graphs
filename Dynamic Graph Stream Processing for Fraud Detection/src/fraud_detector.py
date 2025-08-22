from collections import defaultdict, deque
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt


class DynamicGraph:
    def __init__(self, window_size=5):
        self.graph = defaultdict(dict)  # Adjacency list: {node: {neighbor: (weight, stock_name)}}
        self.transaction_log = deque(maxlen=window_size)  # Store recent transactions for sliding window
        self.trader_profiles = {}  # Trader metadata
        self.trader_reputation = defaultdict(int)  # Trader reputation system

    def add_trader(self, trader_name, metadata=None):
        """Add a trader profile with optional metadata."""
        if trader_name not in self.trader_profiles:
            self.trader_profiles[trader_name] = metadata or {}
            print(f"Trader profile added: {trader_name} (Metadata: {self.trader_profiles[trader_name]})")

    def add_transaction(self, trader_a, trader_b, weight, stock_name):
        """Add a new transaction to the graph."""
        if trader_a not in self.trader_profiles or trader_b not in self.trader_profiles:
            print(f"Error: Both {trader_a} and {trader_b} must be registered traders.")
            return

        self.graph[trader_a][trader_b] = (weight, stock_name)
        self.transaction_log.append((trader_a, trader_b, weight, stock_name))
        print(f"Transaction added: {trader_a} -> {trader_b} (₹{weight}, Stock: {stock_name})")

        # Update trader reputation
        self.trader_reputation[trader_a] += 1
        self.trader_reputation[trader_b] += 1

    def remove_old_transaction(self):
        """Remove oldest transaction for sliding window."""
        if self.transaction_log:
            trader_a, trader_b, _, _ = self.transaction_log.popleft()
            del self.graph[trader_a][trader_b]
            if not self.graph[trader_a]:  # Remove empty nodes
                del self.graph[trader_a]
            print(f"Transaction removed: {trader_a} -> {trader_b}")

    def detect_cycle(self):
        """Detect cycles (e.g., wash trading) in the graph."""
        visited = set()
        stack = set()
        cycle_nodes = []

        def dfs(node):
            visited.add(node)
            stack.add(node)
            for neighbor in list(self.graph[node]):  # Iterate over a copy of neighbors
                if neighbor not in visited:
                    if dfs(neighbor):
                        cycle_nodes.append(node)
                        return True
                elif neighbor in stack:
                    cycle_nodes.append(node)
                    return True
            stack.remove(node)
            return False

        for node in list(self.graph):  # Iterate over a copy of graph keys
            if node not in visited:
                if dfs(node):
                    print(f"Cycle detected involving nodes: {cycle_nodes}")
                    return True
        return False

    def calculate_thresholds_by_stock(self):
        """Calculate dynamic thresholds for each stock type."""
        stock_volumes = defaultdict(list)
        for _, neighbors in self.graph.items():
            for weight, stock_name in neighbors.values():
                stock_volumes[stock_name].append(weight)

        thresholds = {}
        for stock, volumes in stock_volumes.items():
            if len(volumes) < 2:  # Not enough data to calculate meaningful thresholds
                mean_volume = 0
                std_dev_volume = 0
                thresholds[stock] = 800  # Default threshold
            else:
                mean_volume = np.mean(volumes)
                std_dev_volume = np.std(volumes)
                thresholds[stock] = mean_volume + 3 * std_dev_volume  # 3 standard deviations above mean
            
            # Print threshold details for debugging
            print(f"Threshold for {stock}: ₹{thresholds[stock]:.2f} (Mean: ₹{mean_volume:.2f}, Std Dev: ₹{std_dev_volume:.2f})")
        
        return thresholds

    def detect_anomalies_by_stock(self, thresholds):
        """Detect anomalies for each stock based on dynamic thresholds."""
        anomalies = []
        for trader, neighbors in self.graph.items():
            for neighbor, (weight, stock_name) in neighbors.items():
                if stock_name in thresholds and weight > thresholds[stock_name]:
                    anomalies.append((trader, neighbor, stock_name, weight))
        return anomalies

    def visualize_graph(self):
        """Visualize the trader network."""
        G = nx.DiGraph()
        for trader, neighbors in self.graph.items():
            for neighbor, (weight, stock_name) in neighbors.items():
                G.add_edge(trader, neighbor, weight=weight, stock=stock_name)

        pos = nx.spring_layout(G)  # Layout for better visualization
        plt.figure(figsize=(12, 8))
        nx.draw(G, pos, with_labels=True, node_size=3000, node_color="skyblue", font_size=10, font_weight="bold", arrowsize=20)
        edge_labels = {(u, v): f"₹{d['weight']} ({d['stock']})" for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
        plt.title("Trader Network Visualization")
        plt.show()

    def get_trader_reputation(self, trader_name):
        """Retrieve the reputation score of a trader."""
        return self.trader_reputation.get(trader_name, 0)

    def get_transaction_history_by_stock(self, stock_name):
        """Get all transactions involving a specific stock."""
        history = [
            (trader_a, trader_b, weight)
            for trader_a, neighbors in self.graph.items()
            for trader_b, (weight, stock) in neighbors.items()
            if stock == stock_name
        ]
        return history


# Simulating Stock Market Transactions
if __name__ == "__main__":
    market_graph = DynamicGraph(window_size=10)

    print("Register traders before adding transactions:")
    while True:
        user_input = input("Enter trader name (or 'done' to finish): ").strip()
        if user_input.lower() == "done":
            break
        metadata = input(f"Enter metadata for {user_input} (optional): ").strip()
        market_graph.add_trader(user_input, metadata)

    print("\nEnter transactions (format: TraderA TraderB Amount StockName). Type 'done' to finish:")
    while True:
        user_input = input("Enter transaction: ").strip()
        if user_input.lower() == "done":
            break
        try:
            trader_a, trader_b, weight, stock_name = user_input.split()
            weight = int(weight)
            market_graph.add_transaction(trader_a, trader_b, weight, stock_name)
        except ValueError:
            print("Invalid input. Please use the format: TraderA TraderB Amount StockName")

    # Detecting cycles
    if market_graph.detect_cycle():
        print("\nCycle detected: Possible wash trading!")
    else:
        print("\nNo cycles detected.")

    # Calculating thresholds for each stock
    thresholds = market_graph.calculate_thresholds_by_stock()

    # Detecting anomalies
    anomalies = market_graph.detect_anomalies_by_stock(thresholds)
    if anomalies:
        print("\nAnomalies detected:")
        for trader, neighbor, stock, weight in anomalies:
            print(f"  Trader: {trader} -> {neighbor}, Stock: {stock}, Amount: ₹{weight}")
    else:
        print("\nNo anomalies detected.")

    # Visualizing the graph
    market_graph.visualize_graph()

    # Query transaction history by stock
    stock_name = input("\nEnter stock name to view transaction history: ").strip()
    history = market_graph.get_transaction_history_by_stock(stock_name)
    if history:
        print(f"Transaction history for {stock_name}:")
        for record in history:
            print(f"  {record[0]} -> {record[1]}, Amount: ₹{record[2]}")
    else:
        print(f"No transactions found for {stock_name}.")

    # Query trader reputation
    trader_name = input("\nEnter trader name to view reputation: ").strip()
    reputation = market_graph.get_trader_reputation(trader_name)
    print(f"Reputation score for {trader_name}: {reputation}")
