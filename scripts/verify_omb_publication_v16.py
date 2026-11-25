"""Evidence of advance-calendar publication from dated primary Census releases."""
from pathlib import Path
import json,hashlib,urllib.request,re,unicodedata
import fitz

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE={2019:('2018/sep18adv.pdf','OCTOBER 25, 2018'),
          2021:('2020/sep20adv.pdf','OCTOBER 27, 2020'),
          2022:('2021/sep21adv.pdf','OCTOBER 27, 2021')}


def normalize(text):
    text=unicodedata.normalize('NFKC',text).lower()
    for c in ['\u2010','\u2011','\u2013','\u2014']:text=text.replace(c,'-')
    return re.sub(r'\s+','',text)


def main():
    cfg=json.loads((ROOT/'configs/macro_omb_additions_v16.json').read_text())
    folder=ROOT/'data/raw/public_omb_v16';tmp=ROOT/'tmp/pdfs/omb_publication_v16'
    tmp.mkdir(parents=True,exist_ok=True); entries=[]
    for year,(suffix,date) in EVIDENCE.items():
        url='https://www.census.gov/manufacturing/m3/historical_data/pressreleases/adv/'+suffix
        pdf=folder/f'census_publication_{year}.pdf'
        if not pdf.exists():
            with urllib.request.urlopen(url,timeout=45) as response:data=response.read()
            assert data.startswith(b'%PDF');pdf.write_bytes(data)
        doc=fitz.open(pdf);first=doc[0].get_text()
        assert normalize(date) in normalize(first),'Dated release header missing'
        expected=cfg['years'][str(year)]['source'].split('/wp-content/')[1]
        found=[]
        for i,page in enumerate(doc):
            text=page.get_text();links=[x.get('uri','') for x in page.get_links()]
            matched=normalize(expected) in normalize(text) or any(normalize(expected) in normalize(x) for x in links)
            if matched:
                dest=tmp/f'census_{year}_citation.png';page.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(dest)
                found.append(dict(page=i+1,calendar_uri=[x for x in links if normalize(expected) in normalize(x)],render=str(dest.relative_to(ROOT))))
        doc[0].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(tmp/f'census_{year}_header.png')
        entries.append(dict(year=year,url=url,file=str(pdf.relative_to(ROOT)),
            sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),release_date=date,
            calendar_url_reference_found=bool(found),citations=found))
    out=ROOT/'data/manifests/omb_publication_evidence_v16.json'
    if out.exists():raise FileExistsError('Immutable evidence manifest')
    out.write_text(json.dumps(dict(sources=entries,holdout_price_rows_read=0),indent=2)+'\n')
    print(json.dumps(entries,indent=2))


if __name__=='__main__':main()
