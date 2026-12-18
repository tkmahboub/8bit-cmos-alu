"""Uniform-delay gate model only: not extracted electrical simulation."""
from pathlib import Path
import re,csv
root=Path(__file__).resolve().parent
src=(root/'ALU8_Microwind.txt').read_text()
gates=[(op,y,[x.strip() for x in a.split(',')]) for op,y,a in re.findall(r'\b(nand|not)\s+G\d+\s*\(\s*(\w+)\s*,\s*([^;]+?)\s*\);',src)]
assert len(gates)==520
pins=[f'A{i}' for i in range(8)]+[f'B{i}' for i in range(8)]+[f'S{i}' for i in range(3)]
outs=[f'R{i}' for i in range(8)]+['Carry','Zero','Overflow']
names=pins+[y for _,y,_ in gates]; idx={n:i for i,n in enumerate(names)}
assert len(idx)==len(names)
compiled=[(op,idx[y],[idx[x] for x in a]) for op,y,a in gates]
def bits(a,b,s):return [(x>>i)&1 for x,n in [(a,8),(b,8),(s,3)] for i in range(n)]
def expected(a,b,s):
 r=[a+b,a-b,a&b,a|b,a^b,~a,0,0][s]&255
 c=int(a+b>255) if s==0 else int(a>=b) if s==1 else 0
 sa=a if a<128 else a-256; sb=b if b<128 else b-256
 v=int(not -128 <= (sa+sb if s==0 else sa-sb) <=127) if s<2 else 0
 return r,c,int(r==0),v
state=[0]*len(names)
def step(st):
 nxt=st.copy()
 for op,y,a in compiled:nxt[y]=1-st[a[0]] if op=='not' else 1-(st[a[0]]&st[a[1]])
 return nxt
def output(st):return (sum(st[idx[f'R{i}']]<<i for i in range(8)),*(st[idx[o]] for o in outs[8:]))
# Settle precondition, then launch 22 vectors at 10 ns intervals.
for _ in range(100): state=step(state)
seq=[(0,0,0),(255,0,0),(255,1,0),(255,0,0)]+[(60,15,s) for s in range(6)]+[(127,1,0),(128,128,0),(0,1,1),(85,85,1),(128,1,1),(127,255,1),(240,15,2),(0,0,3),(170,170,4),(255,0,5),(123,45,6),(255,255,7)]
trace=[]; results=[]
for k,(a,b,s) in enumerate(seq):
 state[:19]=bits(a,b,s); prev=output(state); last=0
 for t in range(1,101):
  state=step(state); o=output(state)
  if o!=prev:last=t;prev=o
  trace.append([k*100+t, a,b,s,*o])
  if t==99:sample=o
 ex=expected(a,b,s); assert sample==ex and output(state)==ex
 results.append([k+1, f'{a:02X}',f'{b:02X}',f'{s:03b}',f'{ex[0]:02X}',*ex[1:],f'{last/10:.1f}','PASS'])
with (root/'timed_logic_results.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Cycle','A_hex','B_hex','Opcode','R_hex','Carry','Zero','Overflow','Last_output_change_ns_model','Sample_at_9.9ns']);w.writerows(results)
with (root/'timed_logic_trace.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Time_100ps_ticks','A_decimal','B_decimal','Opcode_decimal','R_decimal','Carry','Zero','Overflow']);w.writerows(trace)
with (root/'microwind_stimulus.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Cycle','Start_ns','Sample_ns',*pins,'Expected_R_hex','Carry','Zero','Overflow']);
 for k,(a,b,s) in enumerate(seq):
  r,c,z,v=expected(a,b,s);w.writerow([k+1,k*10,k*10+9.9,*bits(a,b,s),f'{r:02X}',c,z,v])
# Input sequences by pin, for manual pulse/PWL assignment; time slots 10 ns.
with (root/'microwind_pin_sequences.txt').open('w') as f:
 f.write('22 input slots, each 10 ns. 0 = VSS, 1 = process VDD.\nAssign the sequences to corresponding pins using Pulse/PWL properties if available.\nThese are stimuli, not measured physical waveforms. Observe all outputs.\n\n')
 for i,p in enumerate(pins):f.write(f'{p:4s}: '+''.join(str(bits(a,b,s)[i]) for a,b,s in seq)+'\n')
print(f'{len(seq)} cycles passed at 9.9 ns (100 ps uniform gate delay model).')
print(f'Max observed final output transition: {max(float(r[-2]) for r in results):.1f} ns (model only).')
print('Not a measured CMOS delay, power or sign-off result.')
