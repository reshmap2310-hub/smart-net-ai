import pandas as pd
import numpy as np

# Reproducible dataset
np.random.seed(42)

# Number of samples
samples = 1000

# Generate network traffic features
bandwidth = np.random.uniform(0.5, 20, samples)
packet_rate = np.random.uniform(100, 1000, samples)
latency = np.random.uniform(5, 150, samples)
packet_loss = np.random.uniform(0, 8, samples)

# Congestion indicators
low_bandwidth = bandwidth < 5
high_latency = latency > 90
high_packet_loss = packet_loss > 4
high_packet_rate = packet_rate > 850

# Count congestion indicators
congestion_score = (
    low_bandwidth.astype(int)
    + high_latency.astype(int)
    + high_packet_loss.astype(int)
    + high_packet_rate.astype(int)
)

# Label congestion when at least two indicators are present
congestion = (congestion_score >= 2).astype(int)

# Create dataset
df = pd.DataFrame({
    "bandwidth": bandwidth,
    "packet_rate": packet_rate,
    "latency": latency,
    "packet_loss": packet_loss,
    "congestion": congestion
})

# Save dataset
df.to_csv("dataset/network_traffic.csv", index=False)

print("SYNTHETIC DATASET GENERATED SUCCESSFULLY!")
print("----------------------------------------")
print("Total Samples:", len(df))
print("Congested Samples:", int((df["congestion"] == 1).sum()))
print("Normal Samples:", int((df["congestion"] == 0).sum()))

print("\nDataset Preview:")
print(df.head(10))

print("\nDataset saved to dataset/network_traffic.csv")
