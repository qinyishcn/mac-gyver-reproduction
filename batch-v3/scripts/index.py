from process_results import *
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
z=[]
for p in sorted(Path('raw_data').glob('*/*')):
 if p.is_file():z.append(dict(relative_path=str(p),size=p.stat().st_size,sha256=sha(p)))
save('provenance/raw_sha256.csv',z)
print(len(z),'raw files')
paths=[str(p.resolve()) for dr in ('scripts','experiments','archive','raw_data','logs','processed_data','src','figures','reports','patches','configs','provenance') for p in Path(dr).rglob('*') if p.is_file() and '__pycache__' not in str(p)]
Path('PATHS.txt').write_text('\n'.join(sorted(paths))+'\n')
