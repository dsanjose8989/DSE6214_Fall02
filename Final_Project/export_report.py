"""Render the matching notebook source without executing code or calling Azure."""
import json,sys,re,html,base64,io
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyProject',fontName='Helvetica',fontSize=10,leading=13.1,spaceAfter=9,textColor=colors.HexColor('#25323C')))
styles.add(ParagraphStyle(name='CaptionProject',fontName='Helvetica-Oblique',fontSize=9,leading=12,spaceAfter=12,textColor=colors.HexColor('#465461')))
styles['Heading1'].textColor=colors.HexColor('#722438');styles['Heading1'].fontSize=23;styles['Heading1'].leading=28
styles['Heading2'].textColor=colors.HexColor('#722438');styles['Heading2'].fontSize=16;styles['Heading2'].leading=20;styles['Heading2'].spaceAfter=16
styles.add(ParagraphStyle(name='TableProject',fontName='Helvetica',fontSize=8.5,leading=11,wordWrap='CJK'))
def fmt(t):
 links=[]
 def mdlink(m):
  links.append('<link href="'+html.escape(m[2],quote=True)+'" color="#176593">'+html.escape(m[1])+'</link>')
  return 'LINKTOKEN'+str(len(links)-1)+'END'
 t=re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',mdlink,t)
 t=html.escape(t).replace('  \n','<br/>')
 t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
 t=re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)',r'<i>\1</i>',t)
 t=re.sub(r'`(.+?)`',r'<font name="Courier">\1</font>',t)
 t=re.sub(r'(?<![\w])https?://[^\s<>]+',lambda m:'<link href="'+m[0]+'" color="#176593">'+m[0]+'</link>',t)
 for i,link in enumerate(links):t=t.replace('LINKTOKEN'+str(i)+'END',link)
 return t
def render(notebook,path):
 doc=SimpleDocTemplate(str(path),pagesize=(612,792),rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=45,title='Predicting Student Outcomes at Enrollment - Draft',author='David L. San Jose')
 story=[]
 for c in notebook['cells']:
  t=c['source']
  if t=='<!-- PAGEBREAK -->': story.append(PageBreak());continue
  if c.get('attachments'):
   f,blob=next(iter(c['attachments'].items())); raw=base64.b64decode(next(iter(blob.values())))
   w,h=ImageReader(io.BytesIO(raw)).getSize(); mw=c['metadata'].get('figure_width_inches',7)*72;mh=c['metadata'].get('figure_max_height',310)
   scale=min(mw/w,mh/h)
   figure=Image(io.BytesIO(raw),width=w*scale,height=h*scale)
   cap=t.split('\n\n',1)[1].strip('*')
   story.append(KeepTogether([figure,Paragraph(fmt(cap),styles['CaptionProject'])]));continue
  if t.startswith('| '):
   rows=[[x.strip() for x in line.strip('|').split('|')] for line in t.splitlines() if not re.match(r'^\| [\- ]+\|',line)]
   rows=[r for r in rows if not all(re.fullmatch('-+',v) for v in r)]
   nc=len(rows[0]); widths=([120,396] if nc==2 else [145,65,306] if nc==3 else [100,226,100,90] if nc==4 else [130,90,90,110,96])
   if nc==3: widths=[130,130,256]
   if nc==3 and rows[0][0]=='Attempt': widths=[105,235,176]
   if nc==2 and rows[0][0]=='Field': widths=[230,286]
   if nc==3 and rows[0][0]=='Test path': widths=[140,150,226]
   if nc==3 and len(rows)>1 and 'Points' in rows[0]: widths=[150,45,321]
   if nc==3 and 'Candidate' in rows[0]: widths=[110,280,126]
   tbl=Table([[Paragraph(fmt(v),styles['TableProject']) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
   tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EDF1')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F6F7F8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#B5BDC3'))]));story.extend([tbl,Spacer(1,10)]);continue
  for p in t.split('\n\n'):
   if p.startswith('# '): story.append(Paragraph(fmt(p[2:]),styles['Heading1']))
   elif p.startswith('### '): story.append(Paragraph(fmt(p[4:]),styles['Heading3']))
   elif p.startswith('## '): story.append(Paragraph(fmt(p[3:]),styles['Heading2']))
   else: story.append(Paragraph(fmt(p),styles['BodyProject']))
 def footer(canvas,doc):
  canvas.setStrokeColor(colors.HexColor('#D4D8DC'));canvas.line(48,35,564,35)
  canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#56616A'));canvas.drawString(48,23,'DSE6214 | David L. San Jose | December 2026 | DRAFT');canvas.drawRightString(564,23,str(doc.page))
 doc.build(story,onFirstPage=footer,onLaterPages=footer)

if __name__=='__main__':
 if len(sys.argv)!=3: raise SystemExit('Usage: python export_report.py source.ipynb output.pdf')
 render(json.load(open(sys.argv[1])),sys.argv[2])
