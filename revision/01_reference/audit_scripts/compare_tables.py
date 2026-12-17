from pathlib import Path
import csv,hashlib,zipfile,sys
fn=Path(sys.argv[1])
with zipfile.ZipFile(fn) as z, open('../table_hashes.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['name','original_sha256','regenerated_sha256','equal'])
    nd=0
    for name in sorted(z.namelist()):
        if name.startswith('RB_v2/results_v2/tables/') and not name.endswith('/'):
            source=z.read(name)
            output=Path(name.split('/',1)[1]).read_bytes()
            w.writerow([name,hashlib.sha256(source).hexdigest(),hashlib.sha256(output).hexdigest(),int(source==output)])
            assert source==output, name
            nd+=1
    assert nd==24
    print(nd,'matching table files')
