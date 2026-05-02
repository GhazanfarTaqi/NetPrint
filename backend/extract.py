from scapy.all import rdpcap, IP, TCP, UDP, ICMP, ARP, DNS, DNSQR

class Extract:
    def FeatureExtraction(self, path):
        ptks = rdpcap(path)
        features = {
            "totalPackets" : len(ptks),
            "totalBytesTransferred" : 0,
            "meanPtkSzie": 0, 
            "minPtkSzie": 0, 
            "maxPtkSzie": 0,
            "protocolsPercentages": {
                "TCP": 0,
                "UDP": 0, 
                "DNS": 0,
                "ICMP": 0, 
                "ARP": 0, 
                "HTTPS": 0,
                "HTTP":0,
            },
            "uniqueDestIPAddr" : set(),
            "DNSQuery" : [],
            "indiviualPtkSizes" : [],
            "interArrivalTimes": []
        }
        if len(ptks) > 0:
            try:
                print(ptks[0].summary())
            except Exception:
                pass

        for p in ptks:
            #calulate unique dest addr
            if p.haslayer(IP):
                features["uniqueDestIPAddr"].add(p[IP].dst)

            #calulate dns quries
            if p.haslayer(DNS) and p[DNS].qd:
                features["DNSQuery"].append(p[DNS].qd.qname.decode())

            # calculate protocol counts
            if p.haslayer(DNS) and p.haslayer(UDP):
                features["protocolsPercentages"]["DNS"] += 1

            if p.haslayer(TCP):  #checks if a protocol is used and return 0 or 1
                features["protocolsPercentages"]["TCP"] += 1
                if p[TCP].dport == 443 or p[TCP].sport == 443:
                    features["protocolsPercentages"]["HTTPS"] += 1
                elif p[TCP].dport == 80 or p[TCP].sport == 80:
                    features["protocolsPercentages"]["HTTP"] += 1

            elif p.haslayer(UDP):
                features["protocolsPercentages"]["UDP"] += 1

            elif p.haslayer(DNS):
                features["protocolsPercentages"]["DNS"] += 1

            elif p.haslayer(ICMP):
                features["protocolsPercentages"]["ICMP"] += 1

            elif p.haslayer(ARP):
                features["protocolsPercentages"]["ARP"] += 1
            
            # calulating indiviual packet sizes
            features["indiviualPtkSizes"].append(len(p))


        #calculating Protocol percentages
        features["protocolsPercentages"]["TCP"] = (features["protocolsPercentages"]["TCP"]  / features["totalPackets"]) * 100
        features["protocolsPercentages"]["UDP"] = (features["protocolsPercentages"]["UDP"]  / features["totalPackets"]) * 100
        features["protocolsPercentages"]["DNS"] = (features["protocolsPercentages"]["DNS"]  / features["totalPackets"]) * 100
        features["protocolsPercentages"]["ICMP"] = (features["protocolsPercentages"]["ICMP"]  / features["totalPackets"]) * 100
        features["protocolsPercentages"]["ARP"] = (features["protocolsPercentages"]["ARP"]  / features["totalPackets"]) * 100
        features["protocolsPercentages"]["HTTP"] = (features["protocolsPercentages"]["HTTP"]  / features["totalPackets"]) * 100
        features["protocolsPercentages"]["HTTPS"] = (features["protocolsPercentages"]["HTTPS"]  / features["totalPackets"]) * 100

        #calulating mean max and min
        features["meanPtkSzie"] = sum(features["indiviualPtkSizes"])/ features["totalPackets"]
        features["maxPtkSzie"] = max(features["indiviualPtkSizes"])
        features["minPtkSzie"] = min(features["indiviualPtkSizes"])

        #caluculating total bytes Transfered
        features["totalBytesTransferred"] = sum(features["indiviualPtkSizes"])

        # calculating inter Arival time
        for i in range(1, len(ptks)):
            diff = float(ptks[i].time - ptks[i-1].time)
            features["interArrivalTimes"].append(diff)
        #convert set to list
        features["uniqueDestIPAddr"] = list(features["uniqueDestIPAddr"])
        return features


    

if __name__ == "__main__":
    e = Extract()
    f = e.FeatureExtraction("captureFiles/temp_capture.pcap")
    print(f)