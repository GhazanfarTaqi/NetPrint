# classify.py

class Classifier:

    def classify(self, fingerprint):
        label, confidence = self.applyRules(fingerprint)

        fingerprint["behavior_label"] = label
        fingerprint["confidence"]     = confidence

        return fingerprint

    def applyRules(self, fingerprint):

        # Extract values from fingerprint for easy access
        total_bytes       = fingerprint["total_bytes"]
        mean_packet_size  = fingerprint["mean_packet_size"]
        total_packets     = fingerprint["total_packets"]
        unique_ips        = len(fingerprint["unique_ips"])
        dns_queries       = len(fingerprint["dns_queries"])
        protocols         = fingerprint["protocol_distribution"]

        tcp_pct           = protocols.get("TCP",   0)
        udp_pct           = protocols.get("UDP",   0)
        https_pct         = protocols.get("HTTPS", 0)
        dns_pct           = protocols.get("DNS",   0)

    
        streaming_score = 0

        if total_bytes > 500000:          # more than 500KB transferred
            streaming_score += 30
        if mean_packet_size > 800:        # large average packet size
            streaming_score += 30
        if tcp_pct + https_pct > 70:      # mostly TCP or HTTPS traffic
            streaming_score += 25
        if total_packets > 300:           # high packet count
            streaming_score += 15


        social_score = 0

        if mean_packet_size < 500:        # frequent small packets
            social_score += 30
        if unique_ips > 10:               # many unique IPs (CDN heavy)
            social_score += 30
        if dns_queries > 5:               # lots of DNS lookups
            social_score += 20
        if dns_pct + https_pct + tcp_pct > 60:   # mixed protocols
            social_score += 20


        static_score = 0

        if total_packets < 100:           # low packet count
            static_score += 35
        if total_bytes < 100000:          # low data volume
            static_score += 30
        if dns_queries <= 2:              # minimal DNS queries
            static_score += 20
        if unique_ips <= 3:              # few unique IPs
            static_score += 15

    
        api_score = 0

        if mean_packet_size < 300:        # very small packets
            api_score += 35
        if https_pct > 70:                # HTTPS dominant
            api_score += 35
        if unique_ips <= 5:               # few endpoints
            api_score += 15
        if dns_queries <= 3:              # minimal DNS
            api_score += 15

        scores = {
            "Streaming"     : streaming_score,
            "Social Media"  : social_score,
            "Static Content": static_score,
            "API-Heavy"     : api_score
        }

        best_label = max(scores, key=lambda x: scores[x])
        best_score = scores[best_label]

        # If no label scored above 40, return Unknown
        if best_score < 40:
            return "Unknown", 0.0

        # Confidence = best score as a percentage of 100
        confidence = round(best_score, 2)

        return best_label, confidence