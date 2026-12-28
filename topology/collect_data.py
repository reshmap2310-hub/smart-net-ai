from mininet.net import Mininet
from mininet.topo import Topo
from mininet.link import TCLink
from mininet.node import OVSSwitch
from functools import partial
import pandas as pd
import time
import re

results = []

configurations = [
    (10, 1, 0, 2),
    (8, 5, 0, 5),
    (5, 10, 1, 8),
    (3, 20, 2, 10),
    (2, 30, 5, 12),
    (10, 2, 0, 4),
    (6, 15, 3, 9),
    (4, 25, 4, 12),
    (8, 10, 1, 7),
    (2, 40, 6, 15),
]

for bw, delay, loss, packet_rate in configurations:

    print(
        f"\nRunning simulation: BW={bw}Mbps, "
        f"Delay={delay}ms, Loss={loss}%"
    )

    class MyTopo(Topo):
        def build(self):
            h1 = self.addHost("h1")
            h2 = self.addHost("h2")
            s1 = self.addSwitch("s1")

            self.addLink(
                h1, s1,
                cls=TCLink,
                bw=bw,
                delay=f"{delay}ms",
                loss=loss
            )

            self.addLink(
                h2, s1,
                cls=TCLink,
                bw=10
            )

    topo = MyTopo()

    net = Mininet(
        topo=topo,
        switch=partial(
            OVSSwitch,
            failMode="standalone"
        ),
        controller=None,
        link=TCLink,
        autoStaticArp=True
    )

    try:
        net.start()

        h1 = net.get("h1")
        h2 = net.get("h2")

        # Check connectivity first
        ping_output = h1.cmd(
            "ping -c 5 -W 2 10.0.0.2"
        )

        if "0 received" in ping_output:
            print("ERROR: Hosts are not connected.")
            print(ping_output)
            continue

        # Start UDP iperf server
        h2.cmd(
            "iperf -s -u -p 5001 "
            "> /tmp/iperf_server.txt 2>&1 &"
        )

        time.sleep(2)

        # Generate UDP traffic
        output = h1.cmd(
            f"iperf -c 10.0.0.2 "
            f"-u -b {packet_rate}M "
            f"-t 3 -p 5001"
        )

        bandwidth = 0.0
        packet_loss = 0.0
        latency = 0.0

        # Extract bandwidth
        match = re.findall(
            r"([\d.]+)\s+([KMG])bits/sec",
            output
        )

        if match:
            value, unit = match[-1]
            bandwidth = float(value)

            if unit == "K":
                bandwidth /= 1000

            elif unit == "G":
                bandwidth *= 1000

        # Extract packet loss from ping
        loss_match = re.search(
            r"([\d.]+)% packet loss",
            ping_output
        )

        if loss_match:
            packet_loss = float(loss_match.group(1))

        # Extract average ping latency
        latency_match = re.search(
            r"=\s*[\d.]+/([\d.]+)/",
            ping_output
        )

        if latency_match:
            latency = float(latency_match.group(1))

        # Rule-based congestion label
        congestion = int(
            bandwidth < 4
            or latency > 30
            or packet_loss > 2
        )

        results.append({
            "bandwidth": bandwidth,
            "packet_rate": packet_rate,
            "latency": latency,
            "packet_loss": packet_loss,
            "congestion": congestion
        })

        print("Sample collected successfully!")
        print(f"Bandwidth: {bandwidth} Mbps")
        print(f"Latency: {latency} ms")
        print(f"Packet loss: {packet_loss}%")
        print(f"Congestion: {congestion}")

    finally:
        net.stop()

# Save collected data
df = pd.DataFrame(results)

df.to_csv(
    "dataset/mininet_traffic.csv",
    index=False
)

print("\nDATA COLLECTION COMPLETED!")
print(df)

print(
    "\nDataset saved to "
    "dataset/mininet_traffic.csv"
)
