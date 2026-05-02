# from scapy.all import get_if_list, conf

# print("All interfaces:", get_if_list())
# print("Scapy default interface:", conf.iface)
# from scapy.all import get_if_list, get_if_addr

# for iface in get_if_list():
#     ip = get_if_addr(iface)
#     print(f"{iface} → {ip}")

# from scapy.all import sniff

# def test_capture(pkt):
#     print(f"Got packet: {pkt.summary()}")

# print("Sniffing for 10 seconds...")
# sniff(
#     iface=r"\Device\NPF_{B6FA279F-A89F-46A9-9817-81EF12D34FE9}",
#     timeout=10,
#     prn=test_capture        # prints each packet as it arrives
# )
# print("Done")
from scapy.all import sniff, IP
import socket
import requests
import threading
import time

url = "https://www.google.com/"
domain = url.replace("https://", "").replace("http://", "").split("/")[0]
target_ip = socket.gethostbyname(domain)
print(f"Resolved IP: {target_ip}")

def generate_traffic():
    time.sleep(1)
    try:
        requests.get(url, timeout=5)
        print("Request sent")
    except Exception as e:
        print(e)

# Start traffic
t = threading.Thread(target=generate_traffic)
t.start()

# Sniff WITHOUT any filter
packets = sniff(
    iface=r"\Device\NPF_{B6FA279F-A89F-46A9-9817-81EF12D34FE9}",
    timeout=10
)
t.join()

print(f"Total packets captured: {len(packets)}")

# Print unique IPs seen
ips = set()
for pkt in packets:
    if pkt.haslayer(IP):
        ips.add(pkt[IP].dst)

print("Destination IPs seen:")
for ip in ips:
    print(f"  {ip}")

print(f"Resolved IP was: {target_ip}")
print(f"Resolved IP in captured IPs: {target_ip in ips}")