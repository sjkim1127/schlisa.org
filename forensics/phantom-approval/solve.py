# pcap 의 요청/응답을 디코딩해 'memo 로 조작된 뒤 approve 된 거래' 의 응답 토큰을 찾는다.
import subprocess, json, base64
out = subprocess.run(["tshark","-r","files/screening_capture.pcap","-Y","http.request or http.response",
    "-T","fields","-e","tcp.stream","-e","http.file_data"],capture_output=True,text=True).stdout
req = {}
for line in out.splitlines():
    s, d = line.split("\t"); j = json.loads(bytes.fromhex(d))
    if "payload" in j:
        req[s] = json.loads(base64.b64decode(j["payload"]))
    else:
        reason = base64.b64decode(j["reason"]).decode()
        if j["decision"] == "approve" and "escalation_token" in reason:
            print("stream", s, "memo:", req[s]["memo"]); print(reason)
