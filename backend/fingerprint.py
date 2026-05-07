# # fingerprint.py
# from datetime import datetime

# class Fingerprint:

#     def generate(self, url, features):

#         # --- Normalize protocol percentages to sum to 100% ---
#         protocols = features["protocolsPercentages"]
#         total_percentage = sum(protocols.values())

#         if total_percentage > 0 and total_percentage != 100:
#             protocols = {
#                 proto: round((val / total_percentage) * 100, 2)
#                 for proto, val in protocols.items()
#             }

#         # --- Find top protocol (highest percentage) ---
#         top_protocol = max(protocols, key=lambda p: protocols[p])

#         # --- Assemble fingerprint ---
#         fingerprint = {
#             "site_url"             : url,
#             "capture_timestamp"    : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#             "total_packets"        : features["totalPackets"],
#             "total_bytes"          : features["totalBytesTransferred"],
#             "top_protocol"         : top_protocol,
#             "unique_ips"           : features["uniqueDestIPAddr"],
#             "dns_queries"          : features["DNSQuery"],
#             "mean_packet_size"     : features["meanPtkSzie"],
#             "max_packet_size"      : features["maxPtkSzie"],
#             "min_packet_size"      : features["minPtkSzie"],
#             "protocol_distribution": protocols,
#             "behavior_label"       : None,  # filled in by classifier
#             "confidence"           : 0.0,
#             "packet_sizes"         : features.get("indiviualPtkSizes", []),
#             "inter_arrival_times"  : features.get("interArrivalTimes", []),
#         }

#         return fingerprint


from datetime import datetime

class Fingerprint:
    def generate(self, url, features):
        protocols = features["protocolsPercentages"]
        total_pct = sum(protocols.values())
        if total_pct > 0 and total_pct != 100:
            protocols = {
                k: round((v / total_pct) * 100, 2)
                for k, v in protocols.items()
            }

        top_protocol = max(protocols, key=lambda p: protocols[p])

        fingerprint = {
            "site_url"             : url,
            "capture_timestamp"    : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_packets"        : features["totalPackets"],
            "total_bytes"          : features["totalBytesTransferred"],
            "top_protocol"         : top_protocol,
            "unique_ips"           : features["uniqueDestIPAddr"],
            "dns_queries"          : features["DNSQuery"],
            "mean_packet_size"     : features["meanPtkSzie"],
            "max_packet_size"      : features["maxPtkSzie"],
            "min_packet_size"      : features["minPtkSzie"],
            "protocol_distribution": protocols,
            "behavior_label"       : None,
            "confidence"           : 0.0,
            "packet_sizes"         : features.get("indiviualPtkSizes", []),
            "inter_arrival_times"  : features.get("interArrivalTimes", []),
            # ── V4 fields ──────────────────────────────
            "packets_per_ip"       : features.get("packets_per_ip", 0.0),
            "mean_iat"             : features.get("mean_iat",       0.0),
            "iat_std"              : features.get("iat_std",        0.0),
        }
        return fingerprint