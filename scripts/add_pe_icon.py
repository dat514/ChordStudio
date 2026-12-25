"""Append a conventional PE .rsrc directory containing RT_ICON/RT_GROUP_ICON.
The existing code, imports, relocation data and embedded app ZIP are unchanged.
"""
import struct
from pathlib import Path

def add_icon(exe, ico):
    b=bytearray(Path(exe).read_bytes()); icon=Path(ico).read_bytes()
    reserved,kind,count=struct.unpack_from('<HHH',icon,0)
    assert (reserved,kind)==(0,1) and count>0
    entries=[]; group=bytearray(struct.pack('<HHH',0,1,count))
    for i in range(count):
        w,h,c,r,planes,bits,n,off=struct.unpack_from('<BBBBHHII',icon,6+16*i)
        assert off+n<=len(icon)
        entries.append((i+1,icon[off:off+n]));group.extend(struct.pack('<BBBBHHIH',w,h,c,r,planes,bits,n,i+1))
    tree={3:{i:{1033:payload} for i,payload in entries},14:{1:{1033:bytes(group)}}}
    e=struct.unpack_from('<I',b,60)[0];opt=e+24
    assert b[e:e+4]==b'PE\0\0' and struct.unpack_from('<H',b,opt)[0]==0x20b
    n=struct.unpack_from('<H',b,e+6)[0];sh=opt+struct.unpack_from('<H',b,e+20)[0];sa,fa=struct.unpack_from('<II',b,opt+32);headers=struct.unpack_from('<I',b,opt+60)[0]
    align=lambda x,a:(x+a-1)//a*a
    assert sh+(n+1)*40<=headers and struct.unpack_from('<II',b,opt+112+16)==(0,0)
    # Refuse binaries with an existing resource section or certificate.
    assert struct.unpack_from('<II',b,opt+112+32)==(0,0)
    last=sh+(n-1)*40;vs,va,rs,ro=struct.unpack_from('<IIII',b,last+8)
    assert ro+rs==len(b)
    newva=align(va+max(vs,rs),sa);ra=align(len(b),fa)
    buf=bytearray();leaves=[]
    def alloc(length):
        off=len(buf);buf.extend(b'\0'*length);return off
    def directory(nodes):
        off=alloc(16+8*len(nodes));struct.pack_into('<HH',buf,off+12,0,len(nodes))
        for j,(ident,value) in enumerate(sorted(nodes.items())):
            entry=off+16+8*j
            if isinstance(value,dict):sub=directory(value)|0x80000000
            else:sub=alloc(16);leaves.append((sub,value))
            struct.pack_into('<II',buf,entry,ident,sub)
        return off
    assert directory(tree)==0
    for off,payload in leaves:
        buf.extend(b'\0'*(align(len(buf),4)-len(buf)));pos=alloc(len(payload));buf[pos:pos+len(payload)]=payload
        struct.pack_into('<IIII',buf,off,newva+pos,len(payload),0,0)
    vsize=len(buf);rsize=align(vsize,fa)
    b.extend(b'\0'*(ra-len(b)));b.extend(buf);b.extend(b'\0'*(rsize-vsize))
    struct.pack_into('<8sIIIIIIHHI',b,sh+n*40,b'.rsrc\0\0\0',vsize,newva,rsize,ra,0,0,0,0,0x40000040)
    struct.pack_into('<H',b,e+6,n+1);struct.pack_into('<I',b,opt+56,align(newva+vsize,sa));struct.pack_into('<I',b,opt+8,struct.unpack_from('<I',b,opt+8)[0]+rsize)
    struct.pack_into('<II',b,opt+112+16,newva,vsize);struct.pack_into('<I',b,opt+64,0)
    # Verify tree and resource payloads against the original icon.
    def read_dir(off):
        nn,ni=struct.unpack_from('<HH',buf,off+12);assert nn==0
        out={}
        for i in range(ni):
            ident,v=struct.unpack_from('<II',buf,off+16+i*8)
            if v&0x80000000:out[ident]=read_dir(v&0x7fffffff)
            else:
                addr,size,_,_=struct.unpack_from('<IIII',buf,v);off2=addr-newva;out[ident]=bytes(buf[off2:off2+size])
        return out
    assert read_dir(0)==tree
    Path(exe).write_bytes(b)
    print('PE RT_ICON / RT_GROUP_ICON verified:',count,'sizes; resource RVA',hex(newva))

if __name__=='__main__':
    import sys
    add_icon(*sys.argv[1:3])
