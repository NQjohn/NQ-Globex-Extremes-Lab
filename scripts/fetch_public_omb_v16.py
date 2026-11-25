"""Fetch only public advance calendars, never market data or final-test prices."""
from pathlib import Path
import hashlib,json,urllib.request
import fitz

ROOT=Path(__file__).resolve().parents[1]
SOURCES={
  2019:'https://trumpwhitehouse.archives.gov/wp-content/uploads/2018/09/pfei_schedule_releasedates_2019.pdf',
  2021:'https://trumpwhitehouse.archives.gov/wp-content/uploads/2020/09/pfei_schedule_release_dates_2021.pdf',
  2022:'https://bidenwhitehouse.archives.gov/wp-content/uploads/2021/09/pfei_schedule_release_dates_2022.pdf',
}


def main():
    folder=ROOT/'data/raw/public_omb_v16';folder.mkdir(parents=True,exist_ok=True)
    tmp=ROOT/'tmp/pdfs/omb_v16';tmp.mkdir(parents=True,exist_ok=True)
    entries=[]
    for year,url in SOURCES.items():
        pdf=folder/f'omb_advance_{year}.pdf'
        if not pdf.exists():
            request=urllib.request.Request(url,headers={'User-Agent':'NQ-Globex-Extremes-Lab research'})
            with urllib.request.urlopen(request,timeout=60) as response:
                data=response.read()
            assert data.startswith(b'%PDF')
            pdf.write_bytes(data)
        doc=fitz.open(pdf)
        alltext='\n'.join(page.get_text() for page in doc)
        (tmp/f'omb_{year}.txt').write_text(alltext,encoding='utf-8')
        pages=[]
        for i,page in enumerate(doc):
            text=' '.join(page.get_text().split())
            if 'Employment Situation' in text and 'Consumer Price Index' in text:
                dest=tmp/f'omb_{year}_labor.png';page.get_pixmap(matrix=fitz.Matrix(1.7,1.7)).save(dest)
                pages.append(dict(page=i+1,render=str(dest.relative_to(ROOT))))
        entries.append(dict(year=year,url=url,file=str(pdf.relative_to(ROOT)),
            sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),metadata=doc.metadata,
            labor_pages=pages,retrieved_date='2026-11-25',used_in_forecasts=False))
    out=ROOT/'data/manifests/public_omb_v16.json'
    if out.exists():raise FileExistsError('Immutable source manifest')
    out.write_text(json.dumps(dict(sources=entries,holdout_price_rows_read=0),indent=2)+'\n')
    print(json.dumps(entries,indent=2))


if __name__=='__main__':main()
