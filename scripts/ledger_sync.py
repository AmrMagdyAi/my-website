"""Copy the ledger block (/* ledger:start */ ... /* ledger:end */) from styles.css into assets/site.css.
styles.css holds the source; run this after editing it. tests/check_site.py fails if the copies differ."""
import os, re, sys
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
PAT = re.compile(r'/\* ledger:start.*?/\* ledger:end \*/', re.S)
def block(path):
    m = PAT.search(open(path, encoding='utf-8').read())
    return m.group(0) if m else None
if __name__ == '__main__':
    src = block('styles.css')
    if not src: sys.exit('styles.css has no ledger block')
    t = open('assets/site.css', encoding='utf-8').read()
    t = PAT.sub(lambda m: src, t) if PAT.search(t) else t.rstrip('\n') + '\n\n' + src + '\n'
    open('assets/site.css', 'w', encoding='utf-8').write(t)
    print('assets/site.css ledger block synced')
