"""Build the complete Appendix B from the exact supplied 2018 source.
Reflow ordinary text; preserve original vector figures and complex notation.
Do not substitute another edition or silently drop numbered statements.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from hashlib import sha256
import fitz, re, sys, xml.etree.ElementTree as ET

URL = 'https://curriculumonline.ie/getmedia/ed7de7ab-2376-44f0-9c7c-b511e470c0a7/Appendix_B_English.pdf'
HASH = 'e9bb4bab1d96a980a9f99ed313db3ff6d5e0ca626efae67582fd0fffc2cbf7ba'
source = Path(sys.argv[1]) if len(sys.argv)>1 else Path('assets/syllabus/Appendix_B_English.pdf')
if not source.exists():
    source.parent.mkdir(parents=True,exist_ok=True)
    source.write_bytes(urlopen(Request(URL,headers={'User-Agent':'Well Connected Maths educational reference'}),timeout=90).read())
assert sha256(source.read_bytes()).hexdigest()==HASH, 'Source PDF differs from supplied edition'
doc=fitz.open(source)
assert len(doc)==50
out=Path('source/appendix-b-geometry.ptx'); assets=Path('assets/geometry-appendix-b'); assets.mkdir(parents=True,exist_ok=True); out.parent.mkdir(parents=True,exist_ok=True)
xmlid='{http://www.w3.org/XML/1998/namespace}id'
# The checked-in semantic transcription must survive the build.
native=ET.parse(out).getroot() if out.exists() else None
root=ET.Element('appendix',{xmlid:'geometry-appendix-b'}); ET.SubElement(root,'title').text='Geometry for Post-primary School Mathematics'
intro=ET.SubElement(root,'introduction'); p=ET.SubElement(intro,'p');p.text='Updated for the 2018 Junior Cycle Mathematics Specification. '; ET.SubElement(p,'url',{'href':URL,'visual':'Official source PDF (NCCA)'})
slugs={'1':'introduction','2':'system','3':'guiding-principles','4':'outline','5':'terms','6':'theory','6.1':'length-distance','6.2':'angles','6.3':'degrees','6.4':'congruent-triangles','6.5':'parallels','6.6':'perpendicular-lines','6.7':'quadrilaterals','6.8':'ratios-similarity','6.9':'pythagoras','6.10':'area','6.11':'circles','6.12':'special-triangle-points','7':'constructions','8':'teaching-approaches','9':'jcol','10':'jchl','11':'lcfl','12':'lcol','13':'lchl'}
figures=set(); counts={}; serial=0; headings=[]; main=None; current=intro; block=None

def norm(t):
    return t.translate(str.maketrans({'ﬁ':'fi','ﬂ':'fl','ﬀ':'ff','ﬃ':'ffi','ﬄ':'ffl','\u00ad':''})).replace('◦','°')
def plain(b):
    return norm(' '.join(''.join(s['text'] for s in l['spans']).strip() for l in b['lines'])).strip()
def target(): return block if block is not None else current
def para(parent,t):
    ET.SubElement(parent,'p').text=t

def svg(parent,page,rect,name,description,width=None,mask=None):
    clip=fitz.Rect(rect)&page.rect
    if clip.is_empty: raise ValueError(name)
    temp=fitz.open();new=temp.new_page(width=clip.width,height=clip.height)
    new.draw_rect(new.rect,fill=(1,1,1),color=None)
    new.show_pdf_page(new.rect,doc,page.number,clip=clip)
    if mask is not None:
        rr=fitz.Rect(mask);rr-= (clip.x0,clip.y0,clip.x0,clip.y0)
        new.draw_rect(rr,fill=(1,1,1),color=None,overlay=True)
    (assets/(name+'.svg')).write_text(new.get_svg_image(text_as_path=True),encoding='utf8');temp.close()
    sb=ET.SubElement(parent,'sidebyside',{'widths':width or str(min(100,max(12,round(clip.width/389*100))))+'%'})
    im=ET.SubElement(sb,'image',{'source':'geometry-appendix-b/'+name+'.svg'}); ET.SubElement(im,'description').text=description

def heading(number,title):
    global main,current,block
    slug=slugs.get(number,number.replace('.','-')); ident='geometry-app-b-'+slug
    if '.' not in number:
        main=ET.SubElement(root,'section',{xmlid:ident}); current=main
    else:
        if main is None:raise RuntimeError(number)
        if not any(e.tag=='subsection' for e in main):
            children=list(main)[1:]
            if children:
                lead=ET.Element('introduction'); main.insert(1,lead)
                for c in children:main.remove(c);lead.append(c)
        current=ET.SubElement(main,'subsection',{xmlid:ident})
    ET.SubElement(current,'title').text=number+' '+title;headings.append((number,title,ident));block=None

def cleaned(t):
    t=re.sub(r'-\s+(?=[a-z])','-',t)
    for a,b in (('commit-tees','committees'),('Certifi-cate','Certificate'),('Profes-sor','Professor'),('ac-cepted','accepted'),('Isosce-les','Isosceles'),('Pythago-ras','Pythagoras'),('The-orem','Theorem'),('Theo-rem','Theorem'),('an-gles','angles'),('circumfer-ence','circumference'),('com-plete','complete'),('con-tact','contact'),('cor-respondence','correspondence'),('corol-lary','corollary'),('de-finable','definable'),('dif-ferences','differences'),('equilat-eral','equilateral'),('foun-dation','foundation'),('hy-potenuse','hypotenuse'),('in-centre','incentre'),('num-ber','number'),('paral-lel','parallel'),('per-pendicular','perpendicular'),('pre-scribed','prescribed'),('pre-sented','presented'),('pro-gramme','programme'),('prop-erties','properties'),('pur-poses','purposes'),('quadri-lateral','quadrilateral'),('reg-ular','regular'),('rela-tionship','relationship'),('sev-eral','several'),('sid-edness','sidedness'),('stu-dents','students'),('supplemen-tary','supplementary'),('syl-labuses','syllabuses'),('touch-ing','touching'),('transver-sal','transversal'),('tri-angle','triangle'),('trian-gles','triangles')):
        t=t.replace(a,b)
    return t

def body_group(page,group):
    global block,serial
    t=' '.join(plain(b) for b in group); t=cleaned(t)
    if not t:return
    if any(ord(c)<32 for c in t):risk=True
    else:
        spans=[s for b in group for l in b['lines'] for s in l['spans']]
        risk=(len(group)>1 or any((s['size']<10 and s['text'].strip() not in ('′','′′','◦','°','')) or s['font'].startswith('CMEX') for s in spans) or (group[0]['bbox'][0]>183 and page.number>=9))
    m=re.match(r'^(Definition|Axiom|Theorem|Corollary|Proposition|Notation|Remark)\s+(\d+)\b',t)
    if m:
        k,n=m.groups();ident=f'geometry-app-b-{k.lower()}-{n}'
        counts.setdefault(k,set()).add(int(n));block=ET.SubElement(current,'paragraphs',{xmlid:ident})
        if risk:
            serial+=1; r=fitz.Rect(group[0]['bbox']);[r.include_rect(fitz.Rect(b['bbox'])) for b in group[1:]]
            first=group[0]['lines'][0]['spans'][0]; label=norm(first['text']).strip(); assert label.startswith(k+' '+n),(label,k,n)
            ET.SubElement(block,'title').text=label
            svg(block,page,(r.x0-1,r.y0-1,r.x1+1,r.y1+1),f'math-block-{serial}',k+' '+n+' — original text and notation', '100%',mask=first['bbox']);return
        label=re.match(r'^(?:Definition|Axiom|Theorem|Corollary|Proposition|Notation|Remark)\s+\d+(?:\s*\([^)]*\))?\.?',t).group(0)
        ET.SubElement(block,'title').text=label; rest=t[len(label):].strip()
        if rest:para(block,rest)
        return
    if risk:
        serial+=1; r=fitz.Rect(group[0]['bbox']);[r.include_rect(fitz.Rect(b['bbox'])) for b in group[1:]]; svg(target(),page,(r.x0-1,r.y0-1,r.x1+1,r.y1+1),f'math-block-{serial}', 'Original mathematical notation and layout from source page '+str(page.number+1),'100%')
    else:para(target(),t)

index=ET.SubElement(root,'section',{xmlid:'geometry-app-b-at-a-glance'}); ET.SubElement(index,'title').text='Contents'

for i in range(3,49):
    page=doc[i]; blocks=[b for b in page.get_text('dict')['blocks'] if b['type']==0 and b['bbox'][0]>=130 and b['bbox'][1]<720 and plain(b)]
    groups=[];pending=[]
    for b in blocks:
        if pending and b['bbox'][1]>=max(c['bbox'][3] for c in pending)-2:groups.append(pending);pending=[]
        pending.append(b)
    if pending:groups.append(pending)
    previous=100; j=0
    while j<len(groups):
        g=groups[j];t=' '.join(plain(b) for b in g); r=fitz.Rect(g[0]['bbox']);[r.include_rect(fitz.Rect(b['bbox'])) for b in g[1:]]
        f=re.fullmatch(r'Figure (\d+)\.',t)
        if re.fullmatch(r'\(a\)\s+\(b\)',t) and j+1<len(groups) and re.fullmatch(r'Figure 8\.', ' '.join(plain(b) for b in groups[j+1])):j+=1;g=groups[j];t=' '.join(plain(b) for b in g);r=fitz.Rect(g[0]['bbox']);f=re.fullmatch(r'Figure (\d+)\.',t)
        if f:
            n=int(f.group(1));figures.add(n); block=None; section=ET.SubElement(current,'paragraphs',{xmlid:f'geometry-app-b-figure-{n}'});ET.SubElement(section,'title').text='Figure '+str(n)+'.'
            # Crop the actual vector artwork, not the whole text-column width.
            artwork=[d['rect'] for d in page.get_drawings() if d['rect'].x0>=130 and d['rect'].y0>=previous-1 and d['rect'].y1<r.y0]
            assert artwork, f'No vector artwork found for Figure {n}'
            bounds=fitz.Rect(artwork[0])
            for ar in artwork[1:]: bounds.include_rect(ar)
            pad=5
            clip=fitz.Rect(bounds.x0-pad,bounds.y0-pad,bounds.x1+pad,bounds.y1+pad)
            if n==8: clip.y1=r.y0-1  # retain both original panel labels
            svg(section,page,clip,f'figure-{n}',f'Original Figure {n}');previous=r.y1;j+=1;continue
        spans=[s for b in g for l in b['lines'] for s in l['spans']]
        if spans[0]['size']>=14 and spans[0]['font'].startswith('CMBX') and re.match(r'^\d+(?:\.\d+)?\s',t):
            number,title=t.split(' ',1);heading(number,cleaned(title))
        elif t=='References':
            current=ET.SubElement(root,'section',{xmlid:'geometry-app-b-references'});ET.SubElement(current,'title').text='References';headings.append(('','References','geometry-app-b-references'));block=None
        else:body_group(page,g)
        previous=r.y1;j+=1
assert figures==set(range(1,32)),figures
assert counts.get('Definition')==set(range(1,47)),counts.get('Definition')
assert counts.get('Axiom')==set(range(1,6)),counts.get('Axiom')
assert counts.get('Theorem')==set(range(1,22)),counts.get('Theorem')
assert counts.get('Proposition')==set(range(1,21)),counts.get('Proposition')
assert counts.get('Corollary')==set(range(1,7)),counts.get('Corollary')
assert set(slugs).issubset({n for n,_,_ in headings}),headings
def toc_entry(parent,label,ident):
    item=ET.SubElement(parent,'li')
    p=ET.SubElement(item,'p')
    ET.SubElement(p,'xref',{'ref':ident,'text':'custom'}).text=label
    return item

toc_list=ET.SubElement(index,'ul')
toc_items={}
toc_children={}
for n,title,ident in headings:
    label=(n+' '+title).strip()
    if '.' in n:
        parent_number=n.rsplit('.',1)[0]
        if parent_number not in toc_items:
            raise RuntimeError(f'Missing contents parent {parent_number} for {n}')
        if parent_number not in toc_children:
            toc_children[parent_number]=ET.SubElement(toc_items[parent_number],'ul')
        toc_items[n]=toc_entry(toc_children[parent_number],label,ident)
    else:
        toc_items[n]=toc_entry(toc_list,label,ident)
para(current,'© 2017 Government of Ireland')
# Restore the reviewed native opening, including footnotes and LaTeX.
# Keep the generated remainder, rather than replacing the complete appendix
# with the incomplete checked-in transcription.
if native is not None:
    import copy
    replace_ids={'geometry-app-b-'+x for x in ('introduction','system','guiding-principles','outline','terms','length-distance','angles','degrees','congruent-triangles')}
    native_by_id={e.get(xmlid):e for e in native.iter() if e.get(xmlid)}
    def restore(parent):
        for idx, child in enumerate(list(parent)):
            ident=child.get(xmlid)
            if ident in replace_ids and ident in native_by_id:
                replacement=copy.deepcopy(native_by_id[ident])
                # Give the three source figures stable, native block anchors.
                for holder in list(replacement.iter()):
                    for image in list(holder):
                        if image.tag!='image' or not (image.get(xmlid) or '').startswith('geometry-app-b-figure-'): continue
                        fig_id=image.attrib.pop(xmlid)
                        pos=list(holder).index(image)
                        holder.remove(image)
                        wrapper=ET.Element('sidebyside',{'widths':image.attrib.pop('width','40%')})
                        wrapper.append(image)
                        holder.insert(pos,wrapper)
                        # PreTeXt sidebyside does not emit its own HTML id.
                        # Anchor the original caption, which is a native paragraph.
                        caption=holder[pos+1] if pos+1<len(holder) else None
                        expected='Figure '+fig_id.rsplit('-',1)[-1]+'.'
                        assert caption is not None and caption.tag=='p' and ''.join(caption.itertext()).strip()==expected, fig_id
                        caption.set(xmlid,fig_id)
                for holder in list(replacement.iter()):
                    if holder.tag=='p': continue
                    for pos, el in enumerate(list(holder)):
                        if el.tag in ('me','md','men','mdn'):
                            holder.remove(el)
                            pp=ET.Element('p'); pp.append(el); holder.insert(pos,pp)
                parent.remove(child);parent.insert(idx,replacement)
            else: restore(child)
    restore(root)
    # Restore the original opening of Section 6, before 6.1.
    theory=root.find("./section[@"+xmlid+"='geometry-app-b-theory']")
    native_theory=native.find("./section[@"+xmlid+"='geometry-app-b-theory']")
    if theory is not None and native_theory is not None and native_theory.find('introduction') is not None:
        lead=theory.find('introduction')
        if lead is not None: theory.remove(lead)
        theory.insert(1,copy.deepcopy(native_theory.find('introduction')))
ET.indent(root);ET.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)
ids=[e.get(xmlid) for e in root.iter() if e.get(xmlid)];assert len(ids)==len(set(ids))
print('Complete Appendix B:',len(headings),'headings,',len(figures),'figures,',serial,'notation panels;', {k:len(v) for k,v in counts.items()})
