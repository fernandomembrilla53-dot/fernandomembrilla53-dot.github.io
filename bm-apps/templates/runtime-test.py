import json,pathlib,subprocess,threading,http.server,os
root=pathlib.Path(".").resolve()
tmp=root/".n8n-test";tmp.mkdir(exist_ok=True)
os.chmod(tmp,0o777)
expected={};received={}
for p in sorted((root/"bm-apps/templates").glob("*.json")):
    w=json.loads(p.read_text()); node=w["nodes"][1]; pars=node["parameters"]; slug=p.stem
    assert not w.get("active") and not node.get("retryOnFail") and not node.get("credentials")
    expected[slug]=json.loads(pars["jsonBody"])
    pars["url"]="http://127.0.0.1:18765/"+slug
    node["credentials"]={"httpHeaderAuth":{"id":"BmTestCred000001","name":"BM local test only"}}
    w["id"]=f"BmTestWorkflow{len(expected):02d}"; (tmp/(slug+".json")).write_text(json.dumps(w))
assert len(expected)==8
(tmp/"credential.json").write_text(json.dumps([{"id":"BmTestCred000001","name":"BM local test only","type":"httpHeaderAuth","data":{"name":"Authorization","value":"Bearer test-local-only"}}]))
class Mock(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        slug=self.path.lstrip("/")
        try:
            data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert slug in expected and data==expected[slug] and self.headers["Authorization"]=="Bearer test-local-only"
            received[slug]=received.get(slug,0)+1
            self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers()
            self.wfile.write(json.dumps([{"syntheticTest":True,"actor":slug}]).encode())
        except Exception:
            self.send_error(400)
    def log_message(self,*args): pass
srv=http.server.HTTPServer(("127.0.0.1",18765),Mock);threading.Thread(target=srv.serve_forever,daemon=True).start()
image="docker.n8n.io/n8nio/n8n:2.49.8"
def run(args):
    subprocess.run(["docker","run","--rm","--network=host","-e","N8N_DIAGNOSTICS_ENABLED=false","-e","N8N_VERSION_NOTIFICATIONS_ENABLED=false","-e","N8N_ENCRYPTION_KEY=public-fixture-test-key-not-a-secret","-e","N8N_BLOCK_ENV_ACCESS_IN_NODE=true","-v",str(tmp)+":/work","-v",str(tmp/"state")+":/home/node/.n8n",image,*args],check=True)
(tmp/"state").mkdir();os.chmod(tmp/"state",0o777)
run(["import:credentials","--input=/work/credential.json"])
for i,slug in enumerate(expected,1):
    run(["import:workflow","--input=/work/"+slug+".json"])
    run(["execute",f"--id=BmTestWorkflow{i:02d}"])
    assert received.get(slug)==1,slug
    print("N8N_RUNTIME_TEST_OK",slug,flush=True)
assert len(received)==8
print("N8N_TEST_RESULT 8/8; local mock only; zero Apify runs",flush=True)
srv.shutdown()
