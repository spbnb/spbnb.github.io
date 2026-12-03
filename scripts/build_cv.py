"""Build reference-inspired bilingual academic CVs from shared profile data."""
from pathlib import Path
from tempfile import gettempdir
import json
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/profile.json').read_text(encoding='utf-8'))
OUT=Path(gettempdir())/'peibo-academic-cv'

def font(run,size=None,bold=None,italic=None,cjk='SimSun'):
    run.font.name='Times New Roman'
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),cjk)
    run.font.color.rgb=RGBColor(0,0,0)
    if size is not None: run.font.size=Pt(size)
    if bold is not None: run.bold=bold
    if italic is not None: run.italic=italic
    return run

def link(p,text,url,size=9.5):
    h=OxmlElement('w:hyperlink')
    h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement('w:r')
    props=parse_xml(f'<w:rPr {nsdecls("w")}><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="SimSun"/><w:color w:val="000000"/><w:sz w:val="{int(size*2)}"/><w:u w:val="single"/></w:rPr>')
    run.append(props)
    node=OxmlElement('w:t');node.text=text
    run.append(node);h.append(run);p._p.append(h)

def para(doc,text='',after=4,keep=False,style=None,size=10.5):
    p=doc.add_paragraph(style=style);pf=p.paragraph_format
    pf.space_after=Pt(after);pf.keep_together=keep;pf.line_spacing=1.06
    snap=OxmlElement('w:snapToGrid');snap.set(qn('w:val'),'0')
    p._p.get_or_add_pPr().append(snap)
    if text: font(p.add_run(text),size)
    return p

def heading(doc,text,sub=False):
    p=para(doc,after=5 if not sub else 3,style='Heading 2' if sub else 'Heading 1')
    p.paragraph_format.space_before=Pt(10 if not sub else 5)
    p.paragraph_format.keep_with_next=True
    font(p.add_run(text),11 if sub else 13,bold=True,cjk='SimHei')
    if not sub:
        borders=OxmlElement('w:pBdr');bottom=OxmlElement('w:bottom')
        for key,value in {'val':'single','sz':'4','space':'4','color':'000000'}.items(): bottom.set(qn('w:'+key),value)
        borders.append(bottom);p._p.get_or_add_pPr().append(borders)
    return p

def portrait(p):
    inline=p.add_run().add_picture(str(ROOT/'images/peibosun.jpeg'),width=Inches(.86))._inline
    anchor=parse_xml(f'<wp:anchor {nsdecls("wp")} distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="251658240" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="margin"><wp:align>right</wp:align></wp:positionH><wp:positionV relativeFrom="paragraph"><wp:posOffset>0</wp:posOffset></wp:positionV></wp:anchor>')
    for name in ['extent','effectExtent']:
        child=inline.find(qn('wp:'+name))
        if child is not None: anchor.append(child)
    anchor.append(OxmlElement('wp:wrapNone'))
    for name in ['docPr','cNvGraphicFramePr']:
        child=inline.find(qn('wp:'+name))
        if child is not None:
            if name=='docPr': child.set('descr','Portrait of Peibo Sun')
            anchor.append(child)
    anchor.append(inline.find(qn('a:graphic')))
    inline.getparent().replace(inline,anchor)

def citation(doc,paper,zh):
    p=para(doc,after=1,keep=True);p.paragraph_format.keep_with_next=True
    font(p.add_run(paper['title']),10.7,bold=True)
    meta=para(doc,after=4,keep=True);meta.paragraph_format.line_spacing=1.02
    for i,author in enumerate(paper['authors']):
        if i: font(meta.add_run(', '),9.3,italic=True)
        font(meta.add_run(author),9.3,bold=author.startswith('Peibo Sun'),italic=True)
    if paper['kind'] == 'conference':
        venue = paper['short_venue']
    else:
        venue = f"{paper['venue']}, {paper['year']}"
    if paper.get('track'):
        venue += ' · ' + paper['track']
    if paper.get('citation_detail'):
        venue += ', ' + paper['citation_detail']
    status = paper['status']
    if status != 'Published':
        labels = {'Published online': '已在线发表', 'Under review': '在审', 'Accepted': '已录用'}
        venue += ' · ' + (labels.get(status, status) if zh else status)
    font(meta.add_run('. ' + venue + '.'),9.3,italic=True)
    if paper['url']:
        font(meta.add_run(' '),9.3)
        label = paper['link_label']
        if zh and label == 'Conference program':
            label = '会议日程'
        link(meta,'[' + label + ']',paper['url'],9.3)

def bullet(doc,text):
    p=para(doc,after=3,keep=True)
    p.paragraph_format.left_indent=Inches(.13);p.paragraph_format.first_line_indent=Inches(-.13)
    font(p.add_run('• '),10.5);font(p.add_run(text),10.5)
    return p

def build(language, *, out_dir=OUT, phone=None):
    out_dir = Path(out_dir).resolve()
    if phone and out_dir.is_relative_to(ROOT):
        raise ValueError("Save private copies outside the public website repository.")
    out_dir.mkdir(exist_ok=True, parents=True)
    zh=language=='ZH';doc=Document();section=doc.sections[0]
    section.page_width,section.page_height=Cm(21),Cm(29.7)
    section.top_margin,section.bottom_margin=Cm(1.35),Cm(1.35)
    section.left_margin,section.right_margin=Cm(1.7),Cm(1.7)
    section.header_distance,section.footer_distance=Cm(.5),Cm(.5)
    for name in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
        st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(10.5);st.font.color.rgb=RGBColor(0,0,0);st.font.italic=False
        st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'SimSun')
        st.paragraph_format.space_before=Pt(0);st.paragraph_format.space_after=Pt(4);st.paragraph_format.line_spacing=1.06
    for root in [doc.styles.element,doc.element]:
        for item in root.xpath('.//w:pBdr'): item.getparent().remove(item)
    for grid in doc.element.xpath('.//w:docGrid'): grid.getparent().remove(grid)
    title=para(doc,after=8,style='Title');title.alignment=WD_ALIGN_PARAGRAPH.CENTER
    font(title.add_run('孙培博' if zh else 'Peibo Sun'),25,bold=True,cjk='SimHei');portrait(title)
    p=para(doc,'上海交通大学 · 生物医学工程学院 · 博士研究生' if zh else 'Ph.D. Student · Biomedical Engineering · Shanghai Jiao Tong University',after=4,size=10)
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    contact=para(doc,after=4 if phone else 22);contact.alignment=WD_ALIGN_PARAGRAPH.CENTER
    if phone:
        font(contact.add_run((phone if zh else '+86 '+phone) + '  ·  '),10)
    link(contact,DATA['email'],'mailto:'+DATA['email'],10)
    if phone:
        web=para(doc,after=11);web.alignment=WD_ALIGN_PARAGRAPH.CENTER
        link(web,'spbnb.github.io',DATA['website'],10);font(web.add_run('  ·  '),10);link(web,'github.com/spbnb',DATA['github'],10)
    heading(doc,'教育背景' if zh else 'Education')
    for entry in DATA['education']:
        p=para(doc,after=2,keep=True);p.paragraph_format.keep_with_next=True
        p.paragraph_format.tab_stops.add_tab_stop(Cm(17.6),WD_TAB_ALIGNMENT.RIGHT)
        font(p.add_run(entry['school_zh'] if zh else entry['school']),11,bold=True)
        font(p.add_run('\t'+(entry['dates_zh'] if zh else entry['dates'])),10.5)
        detail=entry['degree_zh'] if zh else entry['degree']
        if entry['department']: detail+=' · '+(entry['department_zh'] if zh else entry['department'])
        para(doc,detail,after=2)
        if 'rank' in entry: para(doc,'专业排名：1/36；全国大学英语六级考试：554 分' if zh else 'Class rank: 1/36; College English Test Band 6 (CET-6): 554',after=4,size=10)
    heading(doc,'学术成果' if zh else 'Publications')
    para(doc,'* 共同第一作者；† 通讯作者。' if zh else '* Equal contribution; † Corresponding author.',after=3,size=9)
    groups=[('journal','期刊论文','Journal Articles'),('conference','会议论文','Conference Papers'),('preprint','预印本','Preprints')]
    for kind,label_zh,label_en in groups:
        heading(doc,label_zh if zh else label_en,sub=True)
        papers = (paper for paper in DATA['publications'] if paper['kind'] == kind)
        for paper in sorted(papers, key=lambda paper: paper['year'], reverse=True):
            citation(doc,paper,zh)
    heading(doc,'科研项目经历' if zh else 'Research Projects')
    for project in DATA['projects']:
        p=para(doc,after=2,keep=True);p.paragraph_format.space_before=Pt(6);p.paragraph_format.keep_with_next=True
        font(p.add_run(project['title_zh'] if zh else project['title']),11.3,bold=True)
        p=para(doc,after=3,keep=True);p.paragraph_format.keep_with_next=True
        font(p.add_run((project['role_zh'] if zh else project['role'])+' · '+project['venue']),9.5,italic=not zh)
        for text in project['bullets_zh'] if zh else project['bullets']: bullet(doc,text)
    heading(doc,'荣誉与竞赛奖项' if zh else 'Honors and Competition Awards')
    for award in DATA['awards']:
        p=para(doc,after=3,keep=True);p.paragraph_format.left_indent=Cm(2.05);p.paragraph_format.first_line_indent=Cm(-2.05)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(2.05));font(p.add_run(award['year']+'\t'),10)
        title=award['title_zh'] if zh else award['title'];detail=award['detail_zh'] if zh else award['detail']
        font(p.add_run(title),10.5,bold=True)
        if detail: font(p.add_run(' · '+detail),10.5)
    p=para(doc,after=0);p.paragraph_format.space_before=Pt(7)
    font(p.add_run('学术组织：' if zh else 'Professional membership: '),10.5,bold=True)
    font(p.add_run('IEEE 学生会员' if zh else DATA['membership']),10.5)
    footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    font(footer.add_run('Peibo Sun  |  '),8.5)
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    doc.core_properties.author=DATA['name'];doc.core_properties.title='孙培博学术简历' if zh else 'Peibo Sun Academic CV'
    doc.core_properties.subject='Academic applications and research positions';doc.core_properties.comments=''
    path=out_dir/f'Peibo_Sun_CV_{language}.docx';doc.save(path);print(path)

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    for language in ['EN','ZH']: build(language)
