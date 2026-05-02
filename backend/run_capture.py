# run_capture.py
import sys
import json
from packetsCapturing import PacketsCapturing
from extract import Extract
from fingerprint import Fingerprint
from classify import Classifier

def main():
    args = json.loads(sys.argv[1])
    url      = args["url"]
    duration = args["duration"]
    filename = args["filename"]

    pc = PacketsCapturing()
    fe = Extract()
    fp = Fingerprint()
    cl = Classifier()

    pc.capture(url, int(duration), filename)
    feature = fe.FeatureExtraction(f"captureFiles/{filename}.pcap")

    if feature is None:
        print(json.dumps({"error": f"No packets captured for {url}"}))
        sys.exit(1)

    signature = fp.generate(url, feature)
    result    = cl.classify(signature)
    print(json.dumps(result))

if __name__ == "__main__":
    main()