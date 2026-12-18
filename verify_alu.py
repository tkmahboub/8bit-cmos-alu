from pathlib import Path
import re, csv
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parent
src=(root/'ALU8_Microwind.txt').read_text()
gates=[(op,y,[x.strip() for x in a.split(',')]) for op,y,a in re.findall(r"\b(nand|not)\s+G\d+\s*\(\s*(\w+)\s*,\s*([^;]+?)\s*\);",src)]
assert gates
A=np.repeat(np.arange(256,dtype=np.int32),256); B=np.tile(np.arange(256,dtype=np.int32),256)
SA=np.where(A<128,A,A-256); SB=np.where(B<128,B,B-256)
results={}; summary=[]
for s in range(8):
 d={f'A{i}':((A>>i)&1).astype(bool) for i in range(8)};d.update({f'B{i}':((B>>i)&1).astype(bool) for i in range(8)})
 d.update({f'S{i}':np.full(A.shape,bool((s>>i)&1)) for i in range(3)})
 for op,y,a in gates:d[y]=~d[a[0]] if op=='not' else ~(d[a[0]]&d[a[1]])
 r=sum(d[f'R{i}'].astype(np.int32)<<i for i in range(8)); c=d['Carry']; z=d['Zero']; v=d['Overflow']
 ex=[A+B,A-B,A&B,A|B,A^B,~A,np.zeros_like(A),np.zeros_like(A)][s]&255
 ec=A+B>255 if s==0 else A>=B if s==1 else np.zeros_like(A,dtype=bool)
 sv=SA+SB if s==0 else SA-SB if s==1 else np.zeros_like(A)
 ev=(sv>127)|(sv< -128); ez=ex==0
 ok=(r==ex)&(c==ec)&(z==ez)&(v==ev)
 summary.append((s,int(ok.sum()),len(ok)-int(ok.sum())))
 assert ok.all(),f'Opcode {s}: verification failed'
 results[s]=(r,c,z,v)
print('Opcode | passed | failed')
for s,p,f in summary:print(f'{s:03b} | {p} | {f}')
print(f'Total: {sum(x[1] for x in summary):,} passed; {sum(x[2] for x in summary)} failed')
examples=[(s,0x3c,0x0f) for s in range(6)]+[(0,255,1),(0,127,1),(0,128,128),(1,0,1),(1,0x55,0x55),(1,128,1),(1,127,255),(2,0xf0,0x0f),(3,0,0),(4,0xaa,0xaa),(5,255,0),(6,123,45),(7,255,255)]
with (root/'verification_vectors.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Opcode','A_hex','B_hex','Actual_R_hex','Carry','Zero','Overflow','Status'])
 for s,a,b in examples:
  r,c,z,v=results[s];i=a*256+b;w.writerow([f'{s:03b}',f'{a:02X}',f'{b:02X}',f'{r[i]:02X}',int(c[i]),int(z[i]),int(v[i]),'PASS'])
print('Gate count:',dict(Counter(x[0] for x in gates)))
