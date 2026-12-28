from mininet.net import Mininet
from mininet.topo import Topo
from mininet.node import OVSSwitch
from mininet.link import TCLink
import pandas as pd
import time
import re

class SmartNetTopo(Topo):
    def build(self):
        h1 = self.addHost("h1")
        h2 = self.addHost("h2")
        h3 = self.addHost("h3")

        s1 = self.addSwitch("s1", failMode="standalone")

        self.addLink(h1, s1, cls=TCLink, bw=10)
        self.addLink(h2, s1, cls=TCLink, bw=10)
        self.addLink(h3, s1, cls=TCLink, bw=10)

topo = SmartNetTopo()

net = Mininet(
    topo=topo,
    switch=OVSSwitch,
    controller=None,
    link=TCLink,
    autoSetMacs=True,
    autoStaticArp=True
)

net.start()

h1 = net.get("h1")
h2 = net.get("h2")

print("\nSmart Net AI Simulation Started")

# Start iperf server on h2
h2.cmd("iperf -s -p 5001 > /tmp/iperf_server.txt 2>&1 &")
time.sleep(2)

# Run bandwidth test
iperf_output = h1.cmd(
    f"iperf -c {h2.IP()} -p 5001 -t 5"
)

print("\nBandwidth Test:")
print(iperf_output)

# Run ping test
ping_output = h1.cmd(
    f"ping -c 10 {h2.IP()}"
)

print("\nLatency Test:")
print(ping_output)

# Extract bandwidth in Mbps
bandwidth = 0.0

matches = re.findall(
    r"([\d.]+)\s+(Kbits/sec|Mbits/sec|Gbits/sec)",
    iperf_output
)

if matches:
    value, unit = matches[-1]
    value = float(value)

    if unit == "Kbits/sec":
        bandwidth = value / 1000
    elif unit == "Gbits/sec":
        bandwidth = value * 1000
    else:
        bandwidth = value

# Extract average latency
latency = 0.0

match = re.search(
    r"rtt min/avg/max/mdev = [\d.]+/([\d.]+)/",
    ping_output
)

if match:
    latency = float(match.group(1))

# Extract packet loss percentage
packet_loss = 100.0

match = re.search(
    r"(\d+)% packet loss",
    ping_output
)

if match:
    packet_loss = float(match.group(1))

# Save measurements
df = pd.DataFrame({
    "bandwidth": [bandwidth],
    "packet_rate": [500],
    "latency": [latency],
    "packet_loss": [packet_loss]
})

df.to_csv("dataset/mininet_traffic.csv", index=False)

print("\nSimulation Results:")
print(df)

print("\nDataset saved: dataset/mininet_traffic.csv")

net.stop()
