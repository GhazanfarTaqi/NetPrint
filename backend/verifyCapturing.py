# verify_capture.py
from scapy.all import rdpcap, IP
import socket

# Test all news pcaps
import os

pcap_folder = "dataset/news"

for filename in os.listdir(pcap_folder):
    if not filename.endswith(".pcap"):
        continue
    
    pcap_path = os.path.join(pcap_folder, filename)
    packets = rdpcap(pcap_path)
    
    ip_counts = {}
    for pkt in packets:
        if pkt.haslayer(IP):
            for ip in [pkt[IP].src, pkt[IP].dst]:
                ip_counts[ip] = ip_counts.get(ip, 0) + 1

    print(f"\n{'='*60}")
    print(f"File    : {filename}")
    print(f"Packets : {len(packets)}")
    print(f"Unique IPs: {len(ip_counts)}")
    print(f"{'IP':<20} {'Pkts':<8} {'Hostname'}")
    print("-" * 60)

    for ip, count in sorted(ip_counts.items(), key=lambda x: -x[1])[:15]:
        try:
            hostname = socket.gethostbyaddr(ip)[0]
        except:
            hostname = "unknown"
        print(f"{ip:<20} {count:<8} {hostname}")