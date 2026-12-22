"""UE-side Arctic Embed XS server. UDP response body is the raw 384-float CLS vector."""
import os,sys,socket,time,select,hashlib
import builtins, threading
stdout_lock=threading.Lock()
def print(*args,**kw):
 with stdout_lock:builtins.print(*args,**kw)
import tokenizers,onnxruntime as ort,numpy as np
import builtins, threading
stdout_lock=threading.Lock()
def print(*args,**kw):
 with stdout_lock:builtins.print(*args,**kw)
from concurrent.futures import ThreadPoolExecutor
opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
ort.set_default_logger_severity(3)
s=ort.InferenceSession('/model/xs.onnx',opts,providers=['CPUExecutionProvider'])
tok=tokenizers.Tokenizer.from_file('/model/tokenizer.json..')
if not hasattr(tok,'encode'):tok=tok.compile()
def embed(msg):
 ids=np.array([tok.encode(msg.decode()).ids],dtype=np.int64)
 return s.run(None,dict(input_ids=ids,attention_mask=np.ones_like(ids),token_type_ids=np.zeros_like(ids)))[0][0,0,:].astype('<f4').tobytes()
def process(i,sock,msg,peer,arrival):
 begin=time.time()
 data=embed(msg)
 finish=time.time()
 assert len(data)==1536 and sock.sendto(data,peer)==1536
 print(i,peer[1],arrival,begin,finish,len(msg),len(data),hashlib.sha256(data).hexdigest()[:16],flush=True)
socks={}
for i,ip in enumerate(sys.argv[1].split(',')):
 sk=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sk.bind((ip,5500));socks[sk]=i
assert len(embed(b'hello world'))==1536
pool=ThreadPoolExecutor(5)
print('READY',flush=True)
while True:
 for sk in select.select(list(socks),[],[])[0]:
  data,peer=sk.recvfrom(8192)
  pool.submit(process,socks[sk],sk,data,peer,time.time())
