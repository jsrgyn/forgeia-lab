import hashlib, json, subprocess, sys, zipfile, os
from pathlib import Path
from tempfile import TemporaryDirectory
assert len(sys.argv)==3
for path in sys.argv[1:]:
    with zipfile.ZipFile(path) as z, TemporaryDirectory(dir='.local/tmp') as tmp:
        files={k:z.read(k) for k in z.namelist()}
        signature=files.pop('signature.bin')
        checks=files.pop('checksums.sha256')
        assert checks==''.join(hashlib.sha256(files[k]).hexdigest()+'  '+k+'\n' for k in sorted(files)).encode()
        sig=Path(tmp)/'sig'
        sig.write_bytes(signature)
        subprocess.run(['openssl','dgst','-sha256','-verify','.local/share/33/simulation/export_pub',
            '-signature',str(sig)],input=checks,check=True)
        manifest=json.loads(files.pop('manifest.json'))
        assert sorted(files)==manifest['files']
        objects={json.loads(v)['id']:json.loads(v) for k,v in files.items() if k.startswith('config/')}
        assert all(set(x['requires'])<=objects.keys() for x in objects.values())
        assert set(manifest['roots'])<=objects.keys()
        assert any(k.endswith('.md') for k in files)
        assert files['assets/indice.txt']
        assert all(s not in b''.join(files.values()) for s in (b'C001',b'Lua Azul',b'SEGREDO_TESTE',b'PRIVATE KEY',b'cookie',b'password'))
        if 'fluxo' in path:
            assert len(manifest['roots'])==1
            assert sum(x['type']=='Fluxos' for x in objects.values())==1
        else:
            assert len(objects)==len(manifest['roots'])
            assert any(x['type']=='Agentes' for x in objects.values())
        print(path,len(objects),'objetos',len(files),'arquivos de conteúdo')
