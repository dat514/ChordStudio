"""Repack the exact approved v2.3.13 TEST binary into the v2.4.0 release without modifying its executable code.
For normal builds, overlay the source on the original repo and compile the Go launcher.
"""
import argparse,hashlib,io,json,struct,tempfile,zipfile
from pathlib import Path
from build_payload import build_app,ROOT
BASE_SHA='79ae4dcd3fb0379324529ec5c180eaa54f857ff54cf64b0f8b3507d82a8a93fd'
def repack(base,out):
    old=base.read_bytes()
    if hashlib.sha256(old).hexdigest()!=BASE_SHA:raise ValueError('Only the approved 2.3.13 TEST EXE is supported.')
    b=bytearray(old);e=struct.unpack_from('<I',b,60)[0];opt=e+24
    if b[e:e+4]!=b'PE\0\0' or struct.unpack_from('<H',b,opt)[0]!=0x20b:raise ValueError('Not PE32+')
    sh=opt+struct.unpack_from('<H',b,e+20)[0];n=struct.unpack_from('<H',b,e+6)[0]
    image=struct.unpack_from('<Q',b,opt+24)[0];sa,fa=struct.unpack_from('<II',b,opt+32)
    align=lambda x,a:(x+a-1)//a*a
    sec=sh+(n-1)*40
    name,vs,va,rs,ro=struct.unpack_from('<8sIIII',b,sec)
    assert name.rstrip(b'\0')==b'.cszip' and ro+rs==len(b)
    with zipfile.ZipFile(io.BytesIO(b[ro:ro+vs])) as z:assert z.testzip() is None and json.loads(z.read('version.json'))['version']=='2.3.13'
    oldneedle=struct.pack('<QQQ',image+va,vs,vs);ptr=b.find(oldneedle)
    assert 0<=ptr<ro and b.find(oldneedle,ptr+1)<0
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'app.zip';build_app(p);payload=p.read_bytes()
    size=len(payload);newrs=align(size,fa)
    struct.pack_into('<I',b,sec+8,size);struct.pack_into('<I',b,sec+16,newrs)
    struct.pack_into('<I',b,opt+56,align(va+size,sa));struct.pack_into('<I',b,opt+8,struct.unpack_from('<I',b,opt+8)[0]-rs+newrs)
    struct.pack_into('<QQQ',b,ptr,image+va,size,size)
    del b[ro:];b.extend(payload);b.extend(b'\0'*(newrs-size))
    # Original PE executable section, read-only data and relocation table must remain unchanged.
    for i in range(n-1):
        s=sh+i*40;_,_,r,o=struct.unpack_from('<IIII',b,s+8)
        if o<=ptr<o+r:
            assert b[o:ptr]==old[o:ptr] and b[ptr+24:o+r]==old[ptr+24:o+r]
        else:assert b[o:o+r]==old[o:o+r]
    with zipfile.ZipFile(io.BytesIO(b[ro:ro+size])) as z:
        assert z.testzip() is None
        for file in z.namelist():assert z.read(file)==(ROOT/file).read_bytes()
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
    print(out, len(b), hashlib.sha256(b).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('approved_test',type=Path);p.add_argument('output',type=Path);a=p.parse_args();repack(a.approved_test,a.output)
