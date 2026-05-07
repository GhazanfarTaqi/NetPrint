# from scapy.all import rdpcap, IP, TCP, UDP, ICMP, ARP, DNS, DNSQR

# class Extract:
#     def FeatureExtraction(self, path):
#         ptks = rdpcap(path)

#         if len(ptks) == 0:
#             print("No packets found in file")
#             return None

#         features = {
#             "totalPackets"          : len(ptks),
#             "totalBytesTransferred" : 0,
#             "meanPtkSzie"           : 0,
#             "minPtkSzie"            : 0,
#             "maxPtkSzie"            : 0,
#             "protocolsPercentages"  : {
#                 "TCP": 0, "UDP": 0, "DNS": 0,
#                 "ICMP": 0, "ARP": 0, "HTTPS": 0, "HTTP": 0,
#             },
#             "uniqueDestIPAddr" : set(),
#             "DNSQuery"         : [],
#             "indiviualPtkSizes": [],
#             "interArrivalTimes": []
#         }

#         for p in ptks:
#             # ✅ Unique destination IPs
#             if p.haslayer(IP):
#                 features["uniqueDestIPAddr"].add(p[IP].dst)

#             # ✅ DNS queries
#             if p.haslayer(DNS) and p[DNS].qd:
#                 try:
#                     name = p[DNS].qd.qname.decode(errors="ignore").rstrip(".")
#                     if name not in features["DNSQuery"]:
#                         features["DNSQuery"].append(name)
#                 except Exception:
#                     pass

#             # ✅ Protocol counting — mutually exclusive
#             if p.haslayer(DNS) and p.haslayer(UDP):
#                 features["protocolsPercentages"]["DNS"] += 1

#             elif p.haslayer(TCP):
#                 if p[TCP].dport == 443 or p[TCP].sport == 443:
#                     features["protocolsPercentages"]["HTTPS"] += 1
#                 elif p[TCP].dport == 80 or p[TCP].sport == 80:
#                     features["protocolsPercentages"]["HTTP"] += 1
#                 else:
#                     features["protocolsPercentages"]["TCP"] += 1

#             elif p.haslayer(UDP):
#                 features["protocolsPercentages"]["UDP"] += 1

#             elif p.haslayer(ICMP):
#                 features["protocolsPercentages"]["ICMP"] += 1

#             elif p.haslayer(ARP):
#                 features["protocolsPercentages"]["ARP"] += 1

#             # Individual packet sizes
#             features["indiviualPtkSizes"].append(len(p))

#         # Protocol percentages
#         total = features["totalPackets"]
#         for proto in features["protocolsPercentages"]:
#             count = features["protocolsPercentages"][proto]
#             features["protocolsPercentages"][proto] = round((count / total) * 100, 2)

#         # Size stats
#         sizes = features["indiviualPtkSizes"]
#         features["meanPtkSzie"]           = round(sum(sizes) / total, 2)
#         features["maxPtkSzie"]            = max(sizes)
#         features["minPtkSzie"]            = min(sizes)
#         features["totalBytesTransferred"] = sum(sizes)

#         # Inter-arrival times
#         for i in range(1, len(ptks)):
#             diff = float(ptks[i].time - ptks[i - 1].time)
#             features["interArrivalTimes"].append(diff)

#         # Convert set to list
#         features["uniqueDestIPAddr"] = list(features["uniqueDestIPAddr"])

#         return features


# if __name__ == "__main__":
#     e = Extract()
#     f = e.FeatureExtraction("captureFiles/temp_capture.pcap")
#     print(f)

import ipaddress
from scapy.all import rdpcap, IP, TCP, UDP, ICMP, ARP, DNS

class Extract:
    def FeatureExtraction(self, path):
        ptks = rdpcap(path)

        if len(ptks) == 0:
            print("No packets found in file")
            return None

        features = {
            "totalPackets"          : len(ptks),
            "totalBytesTransferred" : 0,
            "meanPtkSzie"           : 0,
            "minPtkSzie"            : 0,
            "maxPtkSzie"            : 0,
            "protocolsPercentages"  : {
                "TCP": 0, "UDP": 0, "DNS": 0,
                "ICMP": 0, "ARP": 0, "HTTPS": 0, "HTTP": 0,
            },
            "uniqueDestIPAddr"  : set(),
            "DNSQuery"          : [],
            "indiviualPtkSizes" : [],
            "interArrivalTimes" : [],
            # ── V4 Metrics ──────────────────
            "packets_per_ip"    : 0.0,
            "mean_iat"          : 0.0,
            "iat_std"           : 0.0,
        }

        ip_packet_counts = {}

        for p in ptks:
            if p.haslayer(IP):
                dst = p[IP].dst
                src = p[IP].src
                if not self.isNoiseIP(dst):
                    features["uniqueDestIPAddr"].add(dst)
                    ip_packet_counts[dst] = ip_packet_counts.get(dst, 0) + 1
                if not self.isNoiseIP(src):
                    ip_packet_counts[src] = ip_packet_counts.get(src, 0) + 1

            # DNS queries — filter mDNS noise
            if p.haslayer(DNS) and p[DNS].qd:
                try:
                    name = p[DNS].qd.qname.decode(errors="ignore").rstrip(".")
                    if (name and
                        not name.endswith(".local") and
                        not name.endswith(".arpa") and
                        name not in features["DNSQuery"]):
                        features["DNSQuery"].append(name)
                except Exception:
                    pass

            # Protocol counting — mutually exclusive
            if p.haslayer(DNS) and p.haslayer(UDP):
                features["protocolsPercentages"]["DNS"] += 1
            elif p.haslayer(TCP):
                if p[TCP].dport == 443 or p[TCP].sport == 443:
                    features["protocolsPercentages"]["HTTPS"] += 1
                elif p[TCP].dport == 80 or p[TCP].sport == 80:
                    features["protocolsPercentages"]["HTTP"] += 1
                else:
                    features["protocolsPercentages"]["TCP"] += 1
            elif p.haslayer(UDP):
                features["protocolsPercentages"]["UDP"] += 1
            elif p.haslayer(ICMP):
                features["protocolsPercentages"]["ICMP"] += 1
            elif p.haslayer(ARP):
                features["protocolsPercentages"]["ARP"] += 1

            features["indiviualPtkSizes"].append(len(p))

        # Protocol percentages
        total = features["totalPackets"]
        for proto in features["protocolsPercentages"]:
            count = features["protocolsPercentages"][proto]
            features["protocolsPercentages"][proto] = round((count / total) * 100, 2)

        # Size stats
        sizes = features["indiviualPtkSizes"]
        features["meanPtkSzie"]           = round(sum(sizes) / total, 2)
        features["maxPtkSzie"]            = max(sizes)
        features["minPtkSzie"]            = min(sizes)
        features["totalBytesTransferred"] = sum(sizes)

        # Inter-arrival times
        iats = []
        for i in range(1, len(ptks)):
            diff = float(ptks[i].time - ptks[i-1].time)
            if diff >= 0:
                iats.append(diff)
        features["interArrivalTimes"] = iats

        # ── V4 Metric 1: IAT stats ────────────────────────
        if iats:
            mean_iat = sum(iats) / len(iats)
            variance = sum((x - mean_iat) ** 2 for x in iats) / len(iats)
            std_iat  = variance ** 0.5
            features["mean_iat"] = round(mean_iat, 6)
            features["iat_std"]  = round(std_iat,  6)

        # ── V4 Metric 2: Connection ratio ─────────────────
        unique_count = len(features["uniqueDestIPAddr"])
        if unique_count > 0:
            features["packets_per_ip"] = round(total / unique_count, 2)

        features["uniqueDestIPAddr"] = list(features["uniqueDestIPAddr"])
        return features

    def isNoiseIP(self, ip):
        try:
            addr = ipaddress.ip_address(ip)
            return (addr.is_private   or addr.is_multicast or
                    addr.is_loopback  or addr.is_link_local or
                    addr.is_reserved)
        except:
            return True