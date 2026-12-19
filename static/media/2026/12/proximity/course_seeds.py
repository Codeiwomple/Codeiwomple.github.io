"""Freeze Episode 4's 30 original probes and 178 fresh courses."""
from pathlib import Path
import hashlib
base=Path(__file__).resolve().parents[1]
qa={1997,37,91,92,421,73,1337,777,2026}|{37+193*i for i in range(16)}
def seed(s):return 10_000_000+int.from_bytes(hashlib.sha256(s.encode()).digest()[:4],'little')%2_000_000_000
phase0=[seed(f'proximity-phase0-v1-{i}') for i in range(100)]
new=[seed(f'proximity-ep4-v1-{i}') for i in range(178)]
assert not set(phase0)&set(new)
seeds=phase0[:30]+new
assert len(set(seeds))==208 and not qa&set(seeds)
if __name__=='__main__':
    target=base/'lab/native/seeds.txt'
    target.parent.mkdir(parents=True,exist_ok=True)
    content=''.join(str(v)+'\n' for v in seeds)
    if target.exists():assert target.read_text()==content
    else:target.write_text(content)
