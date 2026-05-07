# # class Classifier:

# #     def classify(self, fingerprint):
# #         label, confidence = self.applyRules(fingerprint)
# #         fingerprint["behavior_label"] = label
# #         fingerprint["confidence"]     = confidence
# #         return fingerprint

# #     def applyRules(self, fingerprint):
# #         total_bytes      = fingerprint["total_bytes"]
# #         mean_packet_size = fingerprint["mean_packet_size"]
# #         total_packets    = fingerprint["total_packets"]
# #         unique_ips       = len(fingerprint["unique_ips"])
# #         dns_queries      = len(fingerprint["dns_queries"])
# #         protocols        = fingerprint["protocol_distribution"]

# #         udp_pct   = protocols.get("UDP",   0)
# #         https_pct = protocols.get("HTTPS", 0)

# #         print(f"  bytes={total_bytes}, packets={total_packets}, "
# #             f"mean={mean_packet_size}, ips={unique_ips}, "
# #             f"dns={dns_queries}, udp={udp_pct}%")

# #         # ── Streaming ─────────────────────────────────────────
# #         # Key signals: very high UDP (QUIC) OR very high packets+bytes
# #         # YouTube=5090pkts/72%UDP, Discord=7135pkts/68%UDP
# #         # Netflix=4547pkts/2%UDP, Twitch=4927pkts/2%UDP (TCP streaming)
# #         streaming_score = 0

# #         # UDP/QUIC is the strongest streaming signal
# #         if udp_pct > 60:                    streaming_score += 50  # YouTube/Discord
# #         elif udp_pct > 30:                  streaming_score += 30
# #         elif udp_pct > 10:                  streaming_score += 10

# #         # High packet count
# #         if total_packets > 4000:            streaming_score += 30
# #         elif total_packets > 2500:          streaming_score += 15

# #         # High bytes
# #         if total_bytes > 3000000:           streaming_score += 20
# #         elif total_bytes > 1500000:         streaming_score += 10

# #         # ── Social Media ──────────────────────────────────────
# #         # Key signals: medium-high packets + many unique IPs + low-medium UDP
# #         # Twitter=3943pkts/19IPs, Facebook=3316pkts/24IPs, LinkedIn=2607pkts/32IPs
# #         social_score = 0

# #         if 1500 < total_packets <= 4500:    social_score += 35
# #         elif 800 < total_packets <= 1500:   social_score += 15

# #         if unique_ips > 20:                 social_score += 30
# #         elif unique_ips > 12:               social_score += 15

# #         if dns_queries > 10:                social_score += 20
# #         elif dns_queries > 5:               social_score += 10

# #         # Social media uses moderate UDP, not dominant
# #         if udp_pct < 20:                    social_score += 15

# #         # ── Static Content ────────────────────────────────────
# #         # Key signals: low packets + low bytes + moderate IPs
# #         # example=405pkts/175KB, wikipedia=555pkts/263KB, gnu=453pkts/192KB
# #         static_score = 0

# #         if total_packets < 600:             static_score += 40
# #         elif total_packets < 1000:          static_score += 20

# #         if total_bytes < 300000:            static_score += 35
# #         elif total_bytes < 600000:          static_score += 15

# #         if unique_ips < 15:                 static_score += 15
# #         if dns_queries < 10:                static_score += 10

# #         # ── API-Heavy ─────────────────────────────────────────
# #         # Hard truth: through a browser, API endpoints look like static sites
# #         # We distinguish by: very few DNS + very few IPs + low packets
# #         # api.github.com=410pkts/13IPs/1DNS, httpbin=418pkts/18IPs/8DNS
# #         api_score = 0

# #         if total_packets < 500:             api_score += 30
# #         if total_bytes < 200000:            api_score += 30
# #         if dns_queries <= 2:                api_score += 30  # key differentiator
# #         if unique_ips <= 15:                api_score += 10

# #         scores = {
# #             "Streaming"     : streaming_score,
# #             "Social Media"  : social_score,
# #             "Static Content": static_score,
# #             "API-Heavy"     : api_score,
# #         }

# #         best_label = max(scores, key=lambda x: scores[x])
# #         best_score = scores[best_label]

# #         print(f"  Scores: {scores}")

# #         if best_score < 30:
# #             return "Unknown", 0.0

# #         total_score = sum(scores.values())
# #         confidence  = round((best_score / total_score) * 100, 2) if total_score > 0 else 0.0

# #         return best_label, confidence

# class Classifier:

#     def classify(self, fingerprint):
#         label, confidence = self.applyRules(fingerprint)
#         fingerprint["behavior_label"] = label
#         fingerprint["confidence"]     = confidence
#         return fingerprint

#     def applyRules(self, fingerprint):
#         total_bytes      = fingerprint["total_bytes"]
#         mean_packet_size = fingerprint["mean_packet_size"]
#         total_packets    = fingerprint["total_packets"]
#         unique_ips       = len(fingerprint["unique_ips"])
#         dns_queries      = len(fingerprint["dns_queries"])
#         protocols        = fingerprint["protocol_distribution"]

#         udp_pct   = protocols.get("UDP",   0)
#         https_pct = protocols.get("HTTPS", 0)
#         tcp_pct   = protocols.get("TCP",   0)

#         print(f"  bytes={total_bytes}, packets={total_packets}, "
#               f"mean={mean_packet_size}, ips={unique_ips}, "
#               f"dns={dns_queries}, udp={udp_pct}%, https={https_pct}%")

#         # ── Streaming ─────────────────────────────────────────
#         # Signals: very high UDP (QUIC/WebRTC) OR very high packets+bytes
#         # YouTube → high UDP, Netflix/Twitch → high TCP, both high volume
#         streaming_score = 0

#         # UDP is strongest streaming signal — YouTube, Discord use QUIC
#         if udp_pct > 60:                    streaming_score += 50
#         elif udp_pct > 30:                  streaming_score += 30
#         elif udp_pct > 10:                  streaming_score += 10

#         # High packet count — streaming generates sustained traffic
#         if total_packets > 4000:            streaming_score += 30
#         elif total_packets > 2500:          streaming_score += 20
#         elif total_packets > 1500:          streaming_score += 10

#         # High total bytes — video/audio data is large
#         if total_bytes > 3_000_000:         streaming_score += 20
#         elif total_bytes > 1_500_000:       streaming_score += 12
#         elif total_bytes > 500_000:         streaming_score += 5

#         # Penalty — streaming CDNs use few IPs, not many
#         if unique_ips > 25:                 streaming_score -= 15
#         if unique_ips > 40:                 streaming_score -= 20

#         # ── Social Media ──────────────────────────────────────
#         # Signals: medium-high packets + MANY unique IPs + lots of DNS
#         # Twitter=19IPs, Facebook=24IPs, LinkedIn=32IPs — all CDN heavy
#         social_score = 0

#         # Packet count range — social media is busy but not as much as streaming
#         if 1500 < total_packets <= 5000:    social_score += 30
#         elif 800 < total_packets <= 1500:   social_score += 15
#         elif 500 < total_packets <= 800:    social_score += 5

#         # Many unique IPs is the strongest social signal — CDN + trackers + APIs
#         if unique_ips > 30:                 social_score += 35
#         elif unique_ips > 20:               social_score += 25
#         elif unique_ips > 12:               social_score += 15
#         elif unique_ips > 8:                social_score += 5

#         # Many DNS queries — loading trackers, analytics, CDN resources
#         if dns_queries > 15:                social_score += 20
#         elif dns_queries > 8:               social_score += 12
#         elif dns_queries > 4:               social_score += 6

#         # Social media has moderate UDP — not dominant like streaming
#         if 5 < udp_pct < 40:               social_score += 10

#         # Penalty — very high UDP means it's more likely streaming
#         if udp_pct > 55:                    social_score -= 20

#         # ── Static Content ────────────────────────────────────
#         # Signals: low packets + low bytes + moderate IPs + moderate DNS
#         # example=405pkts, wikipedia=555pkts, gnu=453pkts
#         static_score = 0

#         # Low packet count — static pages don't generate much traffic
#         if total_packets < 400:             static_score += 40
#         elif total_packets < 700:           static_score += 25
#         elif total_packets < 1000:          static_score += 10

#         # Low bytes — mostly HTML/CSS/JS, no heavy media
#         if total_bytes < 200_000:           static_score += 35
#         elif total_bytes < 400_000:         static_score += 20
#         elif total_bytes < 700_000:         static_score += 8

#         # Moderate IPs — static sites load from a few servers
#         if unique_ips < 10:                 static_score += 15
#         elif unique_ips < 20:               static_score += 8

#         # Moderate DNS — loads some external resources but not many
#         if 2 < dns_queries < 12:            static_score += 10

#         # ── API-Heavy ─────────────────────────────────────────
#         # Signals: very few DNS + very few IPs + low packets + fast response
#         # api.github.com=410pkts/13IPs/1DNS, httpbin=418pkts/18IPs/8DNS
#         api_score = 0

#         # Very low DNS is strongest API signal — hitting one endpoint
#         if dns_queries == 0:                api_score += 40
#         elif dns_queries <= 2:              api_score += 28
#         elif dns_queries <= 5:              api_score += 12

#         # Low-medium packets — request + response, not streaming
#         if total_packets < 300:             api_score += 30
#         elif total_packets < 600:           api_score += 18
#         elif total_packets < 1000:          api_score += 8

#         # Low bytes — JSON responses are small
#         if total_bytes < 150_000:           api_score += 25
#         elif total_bytes < 300_000:         api_score += 12

#         # Few unique IPs — talking to one API server
#         if unique_ips <= 8:                 api_score += 5
#         elif unique_ips <= 15:              api_score += 3

#         # ── Determine winner ──────────────────────────────────
#         scores = {
#             "Streaming"     : max(streaming_score, 0),
#             "Social Media"  : max(social_score,    0),
#             "Static Content": max(static_score,    0),
#             "API-Heavy"     : max(api_score,        0),
#         }

#         print(f"  Scores: {scores}")

#         sorted_scores = sorted(scores.values(), reverse=True)
#         best_score    = sorted_scores[0]
#         second_score  = sorted_scores[1]

#         best_label = max(scores, key=lambda x: scores[x])

#         # Unknown if no clear winner
#         if best_score < 30:
#             return "Unknown", 0.0

#         # Confidence based on gap between first and second place
#         # Gap=0 → 50%, Gap=50+ → 100%
#         gap        = best_score - second_score
#         confidence = round(min(50 + gap, 100), 2)

#         return best_label, confidence

class Classifier:

    def classify(self, fingerprint):
        label, confidence = self.applyRules(fingerprint)
        fingerprint["behavior_label"] = label
        fingerprint["confidence"]     = confidence
        return fingerprint

    def applyRules(self, fingerprint):
        total_bytes    = fingerprint["total_bytes"]
        total_packets  = fingerprint["total_packets"]
        unique_ips     = len(fingerprint["unique_ips"])
        dns_queries    = len(fingerprint["dns_queries"])
        protocols      = fingerprint["protocol_distribution"]
        udp_pct        = protocols.get("UDP",   0)
        https_pct      = protocols.get("HTTPS", 0)

        # ── V4 Behavioral Metrics ─────────────────────────
        packets_per_ip = fingerprint.get("packets_per_ip", 0.0)
        mean_iat       = fingerprint.get("mean_iat",       0.0)
        iat_std        = fingerprint.get("iat_std",        0.0)

        print(f"  bytes={total_bytes}, packets={total_packets}, "
              f"ips={unique_ips}, dns={dns_queries}, udp={udp_pct}%")
        print(f"  packets_per_ip={packets_per_ip}, "
              f"mean_iat={mean_iat}s, iat_std={iat_std}s")

        streaming_score = 0
        social_score    = 0
        static_score    = 0
        api_score       = 0

        # ══════════════════════════════════════════════════
        # V4 SIGNAL 1 — CONNECTION RATIO (packets_per_ip)
        #
        # Streaming  = FIREHOSE
        #   Few IPs, massive packet count per IP
        #   YouTube contacts ~5 Google Video IPs
        #   and sends thousands of packets to each
        #   packets_per_ip > 200
        #
        # Social     = SCATTERSHOT
        #   Many IPs, few packets to each
        #   Reddit contacts 20+ CDN/tracker IPs
        #   but only a handful of packets per IP
        #   packets_per_ip < 100
        #
        # Static     = SINGLE SHOT
        #   Few IPs, few packets total
        #   Wikipedia contacts 2-3 IPs
        #   downloads the page and stops
        #   packets_per_ip < 60
        #
        # API        = PRECISION SHOT
        #   1-3 IPs, tiny number of packets
        #   One request, one response
        #   packets_per_ip < 30
        # ══════════════════════════════════════════════════

        if packets_per_ip > 400:
            streaming_score += 50
        elif packets_per_ip > 200:
            streaming_score += 35
        elif packets_per_ip > 100:
            streaming_score += 15
            social_score    += 10
        elif packets_per_ip > 60:
            social_score    += 30
        elif packets_per_ip > 30:
            social_score    += 15
            static_score    += 20
        elif packets_per_ip > 10:
            static_score    += 30
            api_score       += 20
        else:
            api_score       += 40
            static_score    += 20

        # ══════════════════════════════════════════════════
        # V4 SIGNAL 2 — INTER-ARRIVAL TIME (mean_iat)
        #
        # Streaming  = CONTINUOUS FLOW
        #   Packets arrive constantly with almost no gap
        #   Video buffer refills every few milliseconds
        #   mean_iat < 0.005s, low iat_std
        #
        # Social     = BURST + BURST
        #   Multiple download bursts as you scroll
        #   Moderate mean_iat, high iat_std (uneven)
        #   mean_iat 0.005 - 0.05s
        #
        # Static     = BURST + HUMAN READ PAUSE
        #   Downloads the page quickly then silence
        #   while the user reads the content
        #   mean_iat > 0.05s, very high iat_std
        #
        # API        = REQUEST + WAIT + RESPONSE
        #   Few packets, then a gap waiting for server
        #   then a small response burst
        #   mean_iat > 0.1s (round trip latency dominates)
        # ══════════════════════════════════════════════════

        if mean_iat < 0.003:
            # Very tight packet spacing = continuous stream
            streaming_score += 45
        elif mean_iat < 0.008:
            streaming_score += 25
            social_score    += 10
        elif mean_iat < 0.03:
            # Moderate spacing = social media bursts
            social_score    += 35
        elif mean_iat < 0.08:
            # Wider spacing = static page load then pause
            static_score    += 30
            social_score    += 10
        elif mean_iat < 0.2:
            # Large gaps = human read pause = static
            static_score    += 45
        else:
            # Very large gaps = API request/response cycle
            api_score       += 45
            static_score    += 20

        # IAT standard deviation gives additional shape info
        # Low std  = uniform continuous flow (streaming)
        # High std = bursty uneven flow (social/static)
        if iat_std < 0.01:
            streaming_score += 20
        elif iat_std < 0.05:
            social_score    += 10
        elif iat_std > 0.2:
            static_score    += 15
            api_score       += 10

        # ══════════════════════════════════════════════════
        # SUPPORTING SIGNALS — Reinforce behavioral verdict
        # ══════════════════════════════════════════════════

        # UDP/QUIC is a strong streaming confirmation
        if udp_pct > 55:
            streaming_score += 35
        elif udp_pct > 30:
            streaming_score += 20
        elif udp_pct > 15:
            streaming_score += 10

        # Many unique IPs confirms social scattershot
        if unique_ips > 25:
            social_score    += 20
        elif unique_ips > 15:
            social_score    += 10

        # Very few IPs + very few DNS confirms API
        if unique_ips <= 3 and dns_queries <= 2:
            api_score       += 25

        # Large total traffic confirms streaming
        if total_bytes > 4000000:
            streaming_score += 20
        elif total_bytes > 2000000:
            streaming_score += 10

        # Very low traffic confirms static or API
        if total_bytes < 200000:
            static_score    += 15
            api_score       += 15

        scores = {
            "Streaming"     : streaming_score,
            "Social Media"  : social_score,
            "Static Content": static_score,
            "API-Heavy"     : api_score,
        }

        best_label = max(scores, key=lambda x: scores[x])
        best_score = scores[best_label]

        print(f"  Scores: {scores}")

        if best_score == 0:
            return "Unknown", 0.0

        total_score = sum(scores.values())
        confidence  = round((best_score / total_score) * 100, 2) if total_score > 0 else 0.0

        return best_label, confidence