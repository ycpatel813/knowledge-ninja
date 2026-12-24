"""Convert the color table from the real generated MASTER.md into CSS."""
from pathlib import Path
import re
root=Path(__file__).parent
master=root/'design-system/parcel-pulse/MASTER.md'
rows=re.findall(r'\|[^\n|]+\|\s*`(#[0-9A-Fa-f]{6})`\s*\|\s*`(--color-[a-z-]+)`\s*\|',master.read_text())
assert len(rows)>=8 and len({v for h,v in rows})==len(rows)
(root/'tokens.css').write_text(':root {\n'+''.join(f'  {v}: {h};\n' for h,v in rows)+'}\n')
print(f'Extracted {len(rows)} CSS color tokens from MASTER.md')
