"""Create a COFF resource object for Go's Windows linker from the existing ICO."""
import struct, pathlib
root=pathlib.Path(__file__).resolve().parent
ico=(root.parent/'app/web/favicon.ico').read_bytes()
_,_,count=struct.unpack_from('<HHH',ico)
icons={};group=bytearray(struct.pack('<HHH',0,1,count))
for i in range(count):
 w,h,c,r,pl,bi,n,off=struct.unpack_from('<BBBBHHII',ico,6+16*i)
 icons[i+1]={1033:ico[off:off+n]};group.extend(struct.pack('<BBBBHHIH',w,h,c,r,pl,bi,n,i+1))
b=bytearray();leaves=[];rel=[]
def alloc(n):
 o=len(b);b.extend(bytes(n));return o
def directory(tree):
 o=alloc(16+8*len(tree));struct.pack_into('<HH',b,o+12,0,len(tree))
 for i,(k,v) in enumerate(sorted(tree.items())):
  if isinstance(v,dict):p=directory(v)|0x80000000
  else:p=alloc(16);leaves.append((p,v))
  struct.pack_into('<II',b,o+16+i*8,k,p)
 return o
assert directory({3:icons,14:{1:{1033:bytes(group)}}})==0
for o,data in leaves:
 b.extend(bytes((-len(b))%4));p=len(b);b.extend(data);struct.pack_into('<IIII',b,o,p,len(data),0,0);rel.append(o)
# Standard AMD64 COFF resource object, one section, image-relative relocations.
raw=60;rp=raw+len(b);symp=rp+10*len(rel)
header=struct.pack('<HHIIIHH',0x8664,1,0,symp,1,0,0)
section=struct.pack('<8sIIIIIIHHI',b'.rsrc\0\0\0',0,0,len(b),raw,rp,0,len(rel),0,0x40300040)
symbol=struct.pack('<8sIhHBB',b'.rsrc\0\0\0',0,1,0,3,0)
(root/'icon_windows_amd64.syso').write_bytes(header+section+b+b''.join(struct.pack('<IIH',o,0,3) for o in rel)+symbol+struct.pack('<I',4))
print('COFF icon object',count,'images')
