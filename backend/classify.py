import os
import json
import joblib
import numpy as np


class Classifier:

    def __init__(self):
        self.model      = None
        self.meta       = None
        self.model_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "models", "classifier.pkl"
        )
        self.meta_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "models", "model_meta.json"
        )
        self._load_model()

    def _load_model(self):
        """Load the trained Random Forest model and metadata from disk."""
        try:
            self.model = joblib.load(self.model_path)
            with open(self.meta_path, "r") as f:
                self.meta = json.load(f)
            print(f"[✓] ML classifier loaded  "
                  f"(accuracy={self.meta['test_accuracy']*100:.1f}%  "
                  f"labels={self.meta['labels']})")
        except FileNotFoundError:
            print("[!] Model not found — falling back to rule-based classifier")
            print(f"    Expected: {self.model_path}")
            print(f"    Run train_model.py first to generate the model.")
            self.model = None
            self.meta  = None

    # ───────────────────────────────────────────────────────
    #  PUBLIC INTERFACE — same as old classify.py
    # ───────────────────────────────────────────────────────

    def classify(self, fingerprint):
        """
        Accepts the fingerprint dict from fingerprint.py,
        adds behavior_label and confidence, returns it.
        Same interface as the old rule-based classifier.
        """
        if self.model is not None:
            label, confidence, probabilities = self._ml_classify(fingerprint)
        else:
            # Fallback to rule-based if model not loaded
            label, confidence = self._rule_based_classify(fingerprint)
            probabilities = {}

        fingerprint["behavior_label"]  = label
        fingerprint["confidence"]      = confidence
        fingerprint["probabilities"]   = probabilities   # new — per-class scores
        fingerprint["classifier_mode"] = "ml" if self.model else "rules"

        return fingerprint

    # ───────────────────────────────────────────────────────
    #  ML CLASSIFICATION
    # ───────────────────────────────────────────────────────

    def _build_feature_vector(self, fingerprint):
        """
        Convert fingerprint dict → numpy feature vector.
        Order must match FEATURE_COLS in train_model.py.
        """
        protocols = fingerprint.get("protocol_distribution", {})
        sizes     = fingerprint.get("packet_sizes", [])
        iats      = fingerprint.get("inter_arrival_times", [])

        total_bytes   = fingerprint.get("total_bytes",   0)
        total_packets = fingerprint.get("total_packets", 0)

        # bytes per second
        duration       = sum(iats) if iats else 0
        bytes_per_sec  = round(total_bytes / duration, 2) if duration > 0 else 0

        features = [
            total_packets,
            total_bytes,
            fingerprint.get("mean_packet_size", 0),
            min(sizes) if sizes else 0,
            max(sizes) if sizes else 0,
            len(fingerprint.get("unique_ips", [])),
            len(fingerprint.get("dns_queries", [])),
            fingerprint.get("packets_per_ip", 0.0),
            fingerprint.get("mean_iat",       0.0),
            fingerprint.get("iat_std",        0.0),
            protocols.get("HTTPS", 0),
            protocols.get("HTTP",  0),
            protocols.get("TCP",   0),
            protocols.get("UDP",   0),
            protocols.get("DNS",   0),
            protocols.get("ICMP",  0),
            protocols.get("ARP",   0),
            bytes_per_sec,
        ]

        return np.array(features, dtype=float).reshape(1, -1)

    def _ml_classify(self, fingerprint):
        """Run the trained Random Forest model."""
        try:
            X      = self._build_feature_vector(fingerprint)
            label  = self.model.predict(X)[0]
            proba  = self.model.predict_proba(X)[0]
            labels = self.model.classes_

            # Build per-class probability dict
            probabilities = {
                cls: round(float(prob) * 100, 1)
                for cls, prob in zip(labels, proba)
            }

            # Confidence = probability of the predicted class
            confidence = probabilities[label]

            print(f"  [ML] Prediction: {label}  ({confidence}% confident)")
            print(f"  [ML] Probabilities: {probabilities}")

            return label, confidence, probabilities

        except Exception as e:
            print(f"  [!] ML classification failed: {e} — falling back to rules")
            label, confidence = self._rule_based_classify(fingerprint)
            return label, confidence, {}

    # ───────────────────────────────────────────────────────
    #  RULE-BASED FALLBACK (your original logic, unchanged)
    # ───────────────────────────────────────────────────────

    def _rule_based_classify(self, fingerprint):
        total_bytes    = fingerprint["total_bytes"]
        total_packets  = fingerprint["total_packets"]
        unique_ips     = len(fingerprint["unique_ips"])
        dns_queries    = len(fingerprint["dns_queries"])
        protocols      = fingerprint["protocol_distribution"]
        udp_pct        = protocols.get("UDP",   0)
        https_pct      = protocols.get("HTTPS", 0)

        packets_per_ip = fingerprint.get("packets_per_ip", 0.0)
        mean_iat       = fingerprint.get("mean_iat",       0.0)
        iat_std        = fingerprint.get("iat_std",        0.0)

        print(f"  [Rules] bytes={total_bytes}, packets={total_packets}, "
              f"ips={unique_ips}, dns={dns_queries}, udp={udp_pct}%")

        streaming_score = 0
        social_score    = 0
        static_score    = 0
        api_score       = 0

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

        if mean_iat < 0.003:
            streaming_score += 45
        elif mean_iat < 0.008:
            streaming_score += 25
            social_score    += 10
        elif mean_iat < 0.03:
            social_score    += 35
        elif mean_iat < 0.08:
            static_score    += 30
            social_score    += 10
        elif mean_iat < 0.2:
            static_score    += 45
        else:
            api_score       += 45
            static_score    += 20

        if iat_std < 0.01:
            streaming_score += 20
        elif iat_std < 0.05:
            social_score    += 10
        elif iat_std > 0.2:
            static_score    += 15
            api_score       += 10

        if udp_pct > 55:
            streaming_score += 35
        elif udp_pct > 30:
            streaming_score += 20
        elif udp_pct > 15:
            streaming_score += 10

        if unique_ips > 25:
            social_score    += 20
        elif unique_ips > 15:
            social_score    += 10

        if unique_ips <= 3 and dns_queries <= 2:
            api_score       += 25

        if total_bytes > 4000000:
            streaming_score += 20
        elif total_bytes > 2000000:
            streaming_score += 10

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

        if best_score == 0:
            return "Unknown", 0.0

        total_score = sum(scores.values())
        confidence  = round((best_score / total_score) * 100, 2) if total_score > 0 else 0.0

        return best_label, confidence