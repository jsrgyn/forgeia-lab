"""Serviço de sugestão somente em socket Unix. Nenhum download ou chamada de ferramenta."""
import hashlib
import os
from pathlib import Path
import signal
import socketserver

from providers import PROMPT, REV, SOCKET, LIMIT_IN, LIMIT_OUT, TIMEOUT, context, encode, decode

WEIGHTS = (
    "e7bd4c8ba52177a815aee5929cb458a116a65799688d3e51402500a1cb77023c",
    "ea92aa0499a2ca02400e5d87324009e172bdbfb9809f2ac501485d8224382328",
    "d50f95e4f2ec5fc4fbce6217cbf54fd1d700928b05e5550c8ee08bf4ba948925",
)


def load():
    root=Path("/pesos")/REV
    limit=Path("/sys/fs/cgroup/memory.max").read_text().strip()
    if limit=="max" or int(limit)<20*1024**3:
        raise SystemExit("Memória abaixo da reserva de ensaio")
    files=sorted(root.glob("*.safetensors"))
    if len(files)!=3:
        raise SystemExit("Pesos locais ausentes")
    for i,(path,expected) in enumerate(zip(files,WEIGHTS),1):
        if path.is_symlink() or path.name!=f"model-{i:05d}-of-00003.safetensors":
            raise SystemExit("Arquivo inesperado")
        with path.open("rb") as inp:
            if hashlib.file_digest(inp,"sha256").hexdigest()!=expected:
                raise SystemExit("Hash divergente")
    import torch
    from transformers import AutoTokenizer, Olmo3ForCausalLM
    options=dict(local_files_only=True,trust_remote_code=False)
    tokenizer=AutoTokenizer.from_pretrained(root,**options)
    model=Olmo3ForCausalLM.from_pretrained(root,**options,use_safetensors=True,dtype=torch.bfloat16)
    model.eval()
    return tokenizer,model


def generate(data):
    if (set(data)!={"projeto","bloqueado","regra","pedido","documento"} or data["bloqueado"]
        or context(data["projeto"],data["pedido"],data["regra"],data["documento"])!=data):
        raise ValueError
    messages=[{"role":"system","content":PROMPT},{"role":"user","content":encode(data).decode()}]
    x=tokenizer.apply_chat_template(messages,add_generation_prompt=True,tokenize=True,
                                    return_dict=True,return_tensors="pt")
    size=x["input_ids"].shape[1]
    if size>LIMIT_IN:
        raise ValueError
    out=model.generate(**x,max_new_tokens=LIMIT_OUT,do_sample=False,max_time=TIMEOUT-2)[0,size:]
    return encode(dict(revisao=REV,entrada=size,saida=len(out),
                       texto=tokenizer.decode(out,skip_special_tokens=True)))


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(3)
        signal.alarm(TIMEOUT)
        try:
            result=generate(decode(self.rfile.readline(3100)))
            if len(result)<=4095:
                self.wfile.write(result+b"\n")
        except Exception:
            # Nunca registrar a entrada, resposta ou exceções com conteúdo do usuário.
            return
        finally:
            signal.alarm(0)


if __name__=="__main__":
    os.umask(0o077)
    tokenizer,model=load()
    with socketserver.UnixStreamServer(SOCKET,Handler) as server:
        server.serve_forever()
