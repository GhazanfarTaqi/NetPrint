from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import uuid

from packetsCapturing import PacketsCapturing
from extract import Extract
from fingerprint import Fingerprint
from classify import Classifier

app = Flask(__name__, static_folder='../frontend')
CORS(app)

pc = PacketsCapturing()
fe = Extract()
fp = Fingerprint()
cl = Classifier()

# ── Serve Frontend ────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('../frontend', path)

# ── Shared capture + analyze logic ───────────────────────
def captureAndAnalyze(url, duration, filename):
    pc.capture(url, int(duration), filename)

    feature = fe.FeatureExtraction(f'captureFiles/{filename}.pcap')
    if feature is None:
        return None

    signature = fp.generate(url, feature)
    result = cl.classify(signature)
    return result

# ── /api/analyze ──────────────────────────────────────────
@app.route("/api/analyze", methods=["POST"])
def analyzeWebsite():
    try:
        data     = request.get_json()
        url      = data.get("url")
        duration = data.get("duration")

        if not url:
            return jsonify({"error": "URL is required"}), 400
        if not duration:
            return jsonify({"error": "Duration is required"}), 400

        print(f"Analyzing: {url} for {duration}s")

        filename = "temp_capture"
        result = captureAndAnalyze(url, duration, filename)

        if result is None:
            return jsonify({"error": "No packets captured — check admin privileges"}), 500

        print("Response keys:", list(result.keys()))
        return jsonify(result)

    except Exception as e:
        print(f"Server error: {e}")
        return jsonify({"error": str(e)}), 500

# ── /api/compare ──────────────────────────────────────────
@app.route('/api/compare', methods=['POST'])
def compareWebsites():
    try:
        data     = request.get_json()
        url1     = data.get('url1')
        url2     = data.get('url2')
        duration = data.get('duration', 10)

        if not url1 or not url2:
            return jsonify({'error': 'Both URLs are required'}), 400

        print(f'Comparing: {url1} vs {url2}')
    

        print("=== Capturing Site A ===")
        result1 = captureAndAnalyze(url1, duration, "web1.pcap")
        if result1 is None:
            return jsonify({'error': f'No packets captured for {url1}'}), 500
        print("=== Site A done ===")

        print("=== Capturing Site B ===")
        result2 = captureAndAnalyze(url2, duration, "web2.pcap")
        if result2 is None:
            return jsonify({'error': f'No packets captured for {url2}'}), 500
        print("=== Site B done ===")

        diff = buildDiff(result1, result2)

        return jsonify({
            'site_a': result1,
            'site_b': result2,
            'diff'  : diff
        })

    except Exception as e:
        print(f'Compare error: {e}')
        return jsonify({'error': str(e)}), 500

# ── Diff builder ──────────────────────────────────────────
def buildDiff(a, b):
    def compare(valA, valB, label):
        if valA > valB:
            return {'label': label, 'winner': 'a', 'a': valA, 'b': valB}
        elif valB > valA:
            return {'label': label, 'winner': 'b', 'a': valA, 'b': valB}
        else:
            return {'label': label, 'winner': 'tie', 'a': valA, 'b': valB}

    return {
        'total_bytes'     : compare(a['total_bytes'],      b['total_bytes'],      'Total Bytes'),
        'unique_ips'      : compare(len(a['unique_ips']),  len(b['unique_ips']),  'Unique IPs'),
        'mean_packet_size': compare(a['mean_packet_size'], b['mean_packet_size'], 'Mean Packet Size'),
        'total_packets'   : compare(a['total_packets'],    b['total_packets'],    'Total Packets'),
        'behavior_a'      : a['behavior_label'],
        'behavior_b'      : b['behavior_label'],
    }

# ── Run ───────────────────────────────────────────────────
if __name__ == "__main__":
    from waitress import serve
    print("Server running on http://0.0.0.0:5000")
    serve(app, host="0.0.0.0", port=5000)