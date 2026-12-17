"""Editable judge deck generator; requires python-pptx (development only)."""
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
m=json.loads((ROOT/'evaluation/reported_live_summary.json').read_text());b=m['lexical'];p=m['param']
R=Presentation();R.slide_width=Inches(13.333);R.slide_height=Inches(7.5)
D='103C32';G='226C4C';LIGHT='F5F7F2';WHITE='FFFFFF';INK='18352E';MUTED='61746B';LIME='BFE19D';LINE='DCE5DB';AMBER='A56624'
def rgb(v):return RGBColor.from_string(v)
def rect(sl,x,y,w,h,fill,line=None,r=False):
 s=sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));s.fill.solid();s.fill.fore_color.rgb=rgb(fill);s.line.fill.background() if not line else None
 if line:s.line.color.rgb=rgb(line)
 if r:s.adjustments[0]=.08
 return s
def tx(sl,x,y,w,h,text,size=20,color=INK,bold=False,align=None):
 shape=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=shape.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=Inches(0);tf.margin_right=Inches(0);tf.margin_top=Inches(0);tf.margin_bottom=Inches(0)
 for i,ln in enumerate(text.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=ln;p.font.name='Aptos';p.font.size=Pt(size);p.font.color.rgb=rgb(color);p.font.bold=bold;p.space_after=Pt(5)
  if align:p.alignment=align
 return shape
def slide(num,kicker,title,sub=''):
 sl=R.slides.add_slide(R.slide_layouts[6]);sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(LIGHT);rect(sl,0,0,13.333,.09,G);tx(sl,.62,.38,11,.25,kicker.upper(),11,G,True);tx(sl,.62,.79,12.1,.63,title,32,INK,True)
 if sub:tx(sl,.65,1.52,11.8,.55,sub,15,MUTED)
 rect(sl,.62,7.12,12.08,.015,LINE);tx(sl,.62,7.2,9,.2,'KRISHISIGNAL  /  BHARATGEN EMBEDDATHON 2026',9,MUTED,True);tx(sl,12.15,7.18,.55,.23,f'{num:02}',10,MUTED,False,PP_ALIGN.RIGHT);return sl
def card(sl,x,y,w,h,title,body,number=None):
 rect(sl,x,y,w,h,WHITE,LINE,True);tx(sl,x+.21,y+.18,w-.42,.36,title,16,G,True);off=.65
 if number:tx(sl,x+.21,y+.62,w-.42,.72,number,34,INK,True);off=1.43
 tx(sl,x+.21,y+off,w-.42,h-off-.18,body,16,INK)
# 1
sl=R.slides.add_slide(R.slide_layouts[6]);sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(D);rect(sl,.78,.72,.7,.7,LIME,r=True);tx(sl,.93,.8,.42,.48,'✳',26,D,True,PP_ALIGN.CENTER);tx(sl,1.65,.87,9,.4,'BHARATGEN EMBEDDATHON 2026  /  IIT BOMBAY',13,LIME,True);tx(sl,.78,2.0,11.5,1.13,'KrishiSignal',56,WHITE,True);tx(sl,.8,3.2,11.2,.7,"Every farmer’s concern. One collective signal.",27,LIME,True);tx(sl,.83,4.3,9.9,1.25,'Multilingual agricultural extension intelligence\nEvidence-linked issue groups. Human-led response.',24,WHITE);tx(sl,.83,6.65,11.7,.35,('Local prototype • Participant-run live Param 2 evaluation' if p else 'Prototype verified locally • Param live validation pending in packaged build'),12,LIME)
# 2
sl=slide(2,'The problem','Individual calls do not reveal the collective signal.','India already has a massive source of agricultural questions. The operational gap is coordinating review.')
card(sl,.65,2.25,4.0,3.92,'Historical scale','Kisan Call Centre query-call records documented by ICAR–IASRI in 2022. Not a current live count.', '30M+')
card(sl,4.82,2.25,3.77,3.92,'Language fragmentation','Different scripts, phrasing and spelling can make identical concerns look unrelated. Keyword search misses many links.')
card(sl,8.76,2.25,3.92,3.92,'Operational consequence','Officers need original evidence, location, crop and time to decide which concerns merit investigation.')
tx(sl,.66,6.49,12,.42,'Source: ICAR–IASRI newsletter, July–September 2022; Government OGD KCC catalog. See README for links.',11,MUTED)
# 3
sl=slide(3,'The solution','From fragmented reports to accountable actions.','The product is a triage console, not a chatbot or a crop diagnostic system.')
for i,(title,body) in enumerate([('01  Collect','CSV or field intake. Retain original report, date, crop and district.'),('02  Link','Param 2 vectors and deterministic state/crop/time constraints.'),('03  Review','Prioritise groups by recent counts and district coverage; inspect original evidence.'),('04  Act','Assign a team, record investigation and export a response queue.')]):
 card(sl,.65+i*3.03,2.25,2.87,3.9,title,body)
tx(sl,.67,6.48,12,.38,'No LLMs. No external translation. No automatic pesticide advice. Report counts ≠ unique farmers or confirmed outbreaks.',13,G,True)
# 4
sl=slide(4,'Product walkthrough','A working, evidence-linked operations dashboard.','Actual capture: historical KCC excerpt / keyword baseline, not a Param inference screenshot.')
sl.shapes.add_picture(str(ROOT/'extra/dashboard.png'),Inches(.65),Inches(2.06),width=Inches(6.65));
for i,(head,body) in enumerate([('20 historical records','Weather example: 10 records across 7 districts.'),('Human review workflow','Original evidence, district coverage and saved investigations.'),('Transparent workspaces','Historical excerpt, authored scenario, imported reports.')]):
 y=2.06+i*1.47;rect(sl,7.55,y,5.12,1.34,WHITE,LINE,True);tx(sl,7.76,y+.13,4.7,.32,head,16,G,True);tx(sl,7.76,y+.53,4.7,.66,body,14,INK)
# 5
sl=slide(5,'Architecture','One model; everything else is deterministic.','Local prototype: Python, SQLite, NumPy, browser HTML/CSS/JS. No hidden model calls.')
for i,(head,body) in enumerate([('Ingestion','Validate & redact\nScope metadata'),('Param 2','Document / query vectors\nCache normalized float32'),('Grouping','Exact cosine\nCrop + state + 14 days'),('Operations','Review queue\nOriginal evidence\nPersistent actions')]):
 x=.65+i*3.04;rect(sl,x,2.35,2.87,2.1,WHITE,LINE,True);tx(sl,x+.16,2.58,2.55,.46,head,18,G,True);tx(sl,x+.16,3.15,2.55,1.02,body,17,INK)
rect(sl,.65,4.8,12.0,1.55,'E7EFE3',None,True);tx(sl,.88,5.02,11.55,.4,'Model call inventory',17,G,True);tx(sl,.88,5.48,11.55,.57,'Document embeddings (cached) and retrieval-query embeddings (uncached). Evaluation and smoke test use the same endpoint. Explicit BM25 / Jaccard baseline is not AI.',16,INK)
# 6
sl=slide(6,'Evaluation','Make the language gap measurable.','48 authored reports • 24 held-out paraphrases • 3 unrelated queries • 5 languages. Not independent field validation.')
metrics=[('Mixed-language Recall@5',b['recall_at_5'],'Max 83.33%'),('Cross-language-only Recall@5',b['cross_recall_at_5'],'Same-language docs excluded'),('Grouping pairwise F1',b['pair_f1'],'Param pair recall: 68.33%')]
for i,(name,val,descr) in enumerate(metrics):
 x=.65+i*4.04;rect(sl,x,2.27,3.86,2.72,WHITE,LINE,True);tx(sl,x+.19,2.46,3.48,.64,name,16,G,True);tx(sl,x+.19,3.17,3.48,.72,(f'{val*100:.2f}% → {p[["recall_at_5","cross_recall_at_5","pair_f1"][i]]*100:.2f}%' if p else f'{val*100:.2f}%'),(25 if p else 36),INK,True);tx(sl,x+.19,4.08,3.48,.62,('Lexical → Param 2; '+descr if p else descr),12 if p else 13,MUTED)
rect(sl,.65,5.28,12.0,1.15,'FFF3DF',None,True);tx(sl,.88,5.46,11.55,.4,'Param 2: '+('participant-run evaluation • 17 Dec 2026' if p else 'NOT MEASURED in packaged run'),18,AMBER,True);tx(sl,.88,5.88,11.55,.44,('24/24 positive top-1; cross-language 23/24. One of three unrelated queries returned a hit. Authored test only.' if p else 'Run the paired live evaluation before claiming improvement. Actual per-query results are saved to JSON.'),13,INK)
# 7
sl=slide(7,'Scale & economics','Small prototype. A credible path to scale.','Projected 512-dimensional float32 storage; live event native 2,048 dimensions needs 4× these values.')
for i,(n,val,sub) in enumerate([('1K','2.05 MB','raw vector storage'),('100K','204.8 MB','raw vector storage'),('1M','2.05 GB','raw vector storage'),('10M','20.48 GB','raw vector storage')]):
 x=.65+i*3.03;card(sl,x,2.18,2.86,2.75,n+' reports',sub,val)
tx(sl,.67,5.25,12,.43,'Measured local stress test: 5,000 records • 114 ms lexical grouping • 41 ms median lexical retrieval.',17,G,True)
tx(sl,.67,5.87,12,1.0,'Production roadmap: queued embedding workers → region/crop/time partitions → ANN with exact verification → stable group IDs and audit log. Same official Param weights can be self-hosted after event API expires. Hardware and live performance unverified.',16,INK)
# 8
sl=slide(8,'Adoption','Start with a pilot, not a promise.','A focused institutional workflow with measurable outcomes.')
card(sl,.65,2.16,3.9,3.75,'Pilot partner','An FPO, agricultural university or extension team using an authorised historical dataset.')
card(sl,4.72,2.16,3.9,3.75,'Measure impact','Independent bilingual labels, false merges, time spent triaging, investigation closure and operating cost.')
card(sl,8.79,2.16,3.9,3.75,'Next milestone','Independent bilingual evaluation, larger authorised real dataset and secure supervised trial.')
tx(sl,.66,6.27,12,.54,'KrishiSignal makes concerns visible and actionable — without replacing agricultural expertise.',20,G,True)
R.save(ROOT/'extra/KrishiSignal_Pitch.pptx')
