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
h=json.loads((ROOT/'evaluation/historical_benchmark.json').read_text());c=json.loads((ROOT/'evaluation/threshold_calibration.json').read_text())
assert p and h['param'] and c['heldout_chosen'], 'Completed evidence required'
DEMO='https://satpreet-singh-chadha.github.io/KrishiSignal/'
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
# 1 — title
sl=R.slides.add_slide(R.slide_layouts[6]);sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(D)
rect(sl,.78,.72,.12,.57,LIME);tx(sl,1.03,.77,11.3,.4,'BHARATGEN EMBEDDATHON 2026  /  IIT BOMBAY',14,LIME,True)
tx(sl,.78,1.75,11.7,1.08,'KrishiSignal',60,WHITE,True);tx(sl,.82,3.02,11.3,.65,"Every farmer’s concern. One collective signal.",27,LIME,True)
tx(sl,.84,4.01,11.4,1.1,'Multilingual agricultural incident coordination\nEvidence-linked issue groups. Human-led response.',24,WHITE)
link=tx(sl,.84,6.18,11.4,.42,'Explore the public recorded demo  ›',18,LIME,True);link.click_action.hyperlink.address=DEMO
tx(sl,.84,6.7,11.4,.32,'Working local prototype · Actual participant-run Param 2 experiments',13,WHITE)
# 2 — problem
sl=slide(2,'01 / Problem','Individual reports can hide shared concerns.','Agricultural officers need a way to connect related reports across language and wording.')
card(sl,.65,2.28,3.85,3.8,'Historical scale','Kisan Call Centre query-call records documented by ICAR–IASRI in 2022. Not a current live count.','30M+')
card(sl,4.74,2.28,3.85,3.8,'Language fragmentation','Hindi, Marathi and English reports may describe the same concern without sharing keywords.')
card(sl,8.83,2.28,3.85,3.8,'Operational gap','Extension teams and FPOs need source evidence, crop, region and time context before assigning field work.')
tx(sl,.68,6.47,12,.4,'Source: ICAR–IASRI newsletter, July–September 2022; government KCC catalogue (links in README).',11,MUTED)
# 3 — product flow
sl=slide(3,'02 / Product','From fragmented reports to coordinated action.','A human-led incident workflow, not a chatbot or a diagnostic tool.')
for i,(a,z) in enumerate([('01  Collect','CSV or field text. Retain source, crop, region and date.'),('02  Link','Param 2 represents meaning; deterministic metadata constraints guide grouping.'),('03  Review','Inspect original reports and recent-volume signals. No automatic disease claims.'),('04  Act','Assign a field investigation, persist status and export the review queue.')]):card(sl,.65+3.03*i,2.25,2.87,3.94,a,z)
tx(sl,.68,6.49,12,.32,'KCC-CHAKSHU already analyses call data. Our focus is lightweight multilingual report-to-investigation coordination.',12,G,True)
# 4 — demo
sl=slide(4,'03 / Demonstration','See the evidence, not generated answers.','Actual historical workspace capture, with keyword baseline explicitly selected.')
sl.shapes.add_picture(str(ROOT/'extra/dashboard.png'),Inches(.65),Inches(2.1),width=Inches(6.65))
for i,(a,z) in enumerate([('Local application','Filter by crop/state, inspect source reports and assign persistent investigations.'),('Public evidence explorer','Compare recorded multilingual Param 2 and BM25 results without credentials.'),('Transparent replay','Public demo does not run inference or share the participant-only key.')]):
 y=2.1+i*1.4;rect(sl,7.55,y,5.12,1.27,WHITE,LINE,True);tx(sl,7.76,y+.13,4.7,.34,a,16,G,True);tx(sl,7.76,y+.49,4.7,.65,z,14,INK)
l=tx(sl,7.78,6.42,4.8,.38,'Open interactive public demo  ›',14,G,True);l.click_action.hyperlink.address=DEMO
# 5 — architecture
sl=slide(5,'04 / Architecture','One model. Deterministic operations around it.','Python, NumPy, SQLite WAL, browser HTML/CSS/JS. Local prototype; no additional AI.')
for i,(a,z) in enumerate([('Ingest','Validate inputs\nPartial redaction\nPersist source metadata'),('Embed','Param 2 only\n2,048 dimensions (event)\nCached float32 vectors'),('Match','Exact cosine\nCrop + state + 14 days\nChronological leaders'),('Coordinate','Review evidence\nAssign investigation\nExport queue')]):
 x=.65+i*3.03;rect(sl,x,2.23,2.87,2.5,WHITE,LINE,True);tx(sl,x+.18,2.45,2.5,.4,a,19,G,True);tx(sl,x+.18,3.08,2.49,1.5,z,15,INK)
rect(sl,.65,5.12,12,1.28,'E7EFE3',None,True);tx(sl,.88,5.32,11.55,.35,'Complete model-call inventory in README',17,G,True);tx(sl,.88,5.77,11.4,.45,'Probes, corpus and query embeddings only; no generation, learned reranking or translation.',15,INK)
# 6 — controlled results
sl=slide(6,'05 / Controlled evaluation','Param 2 closes the language gap.','48 authored reports · 24 positive queries · 3 unrelated queries · five tested languages.')
for i,(a,k) in enumerate([('Cross-language top-1','cross_top1'),('Cross-language Recall@5','cross_recall_at_5'),('Pairwise grouping F1','pair_f1')]):
 x=.65+i*4.04;rect(sl,x,2.23,3.85,2.62,WHITE,LINE,True);tx(sl,x+.18,2.45,3.48,.55,a,17,G,True);tx(sl,x+.18,3.13,3.48,.7,f'{b[k]:.2%} → {p[k]:.2%}',25,INK,True);tx(sl,x+.18,4.07,3.45,.41,'Keyword baseline → Param 2',12,MUTED)
rect(sl,.65,5.16,12,1.31,'E7EFE3',None,True);tx(sl,.89,5.34,11.55,.43,'48 reports → 14 groups; 68.33% pair recall; 1/3 unrelated queries returned a hit.',17,INK,True);tx(sl,.89,5.92,11.5,.35,'Authored, same-author test set. Not field accuracy or measured officer time savings.',13,MUTED)
# 7 — historical
sl=slide(7,'06 / Historical evaluation','A harder test on historical agricultural records.','100,000 source rows processed · 1,000 reference reports · 100 held-out queries · 20 states.')
for i,(a,k) in enumerate([('Top-1 label agreement','top1'),('Precision@5','precision_at_5'),('Recall@5','recall_at_5'),('MRR@5','mrr_at_5')]):
 y=2.25+i*.75;tx(sl,.7,y,3.65,.43,a,15,INK,True);tx(sl,4.65,y,2.4,.43,f'{h["lexical"][k]:.2%}',17,MUTED);tx(sl,7.35,y,2.5,.43,f'{h["param"][k]:.2%}',17,G,True)
tx(sl,4.65,1.94,2.4,.23,'BM25',11,MUTED,True);tx(sl,7.35,1.94,2.5,.23,'PARAM 2',11,G,True)
rect(sl,.65,5.53,12,1.14,'E7EFE3',None,True);tx(sl,.86,5.7,11.55,.8,'Modest improvement: +4 percentage points top-1. Crop + query type is a weak source-label proxy, including noisy codes; not verified same-incident accuracy.',16,INK)
# 8 — threshold
sl=slide(8,'07 / Reliability experiment','Reject unrelated queries without losing positives.','Cutoff selected on development examples, then checked on 24 separate authored held-out queries.')
for i,(label,value,body) in enumerate([('Existing cutoff 0.55','7 / 12','Unrelated queries accepted'),('Experimental cutoff 0.80','0 / 12','Unrelated queries accepted'),('Correct positives','12 / 12','Accepted under either cutoff')]):card(sl,.65+i*4.04,2.23,3.85,3.28,label,body,value)
tx(sl,.69,5.89,11.95,.83,'Small controlled stress test; not a deployed safety guarantee. Production retrieval cutoff remains 0.55. Validate on independent field data before changing it.',16,INK)
# 9 — scale
sl=slide(9,'08 / Feasibility & scale','Measured locally. Designed for a supervised pilot.','Separate actual prototype measurements from future infrastructure projections.')
card(sl,.65,2.23,3.85,3.3,'Local p95 retrieval','1,000 precomputed vectors; excludes model API and index creation.','1.514 ms')
card(sl,4.74,2.23,3.85,3.3,'Measured matrix','1,000 × 2,048 float32 vectors; excludes metadata and index overhead.','8.192 MB')
card(sl,8.83,2.23,3.85,3.3,'Projected at 1M','8.192 GB raw at native dimensions. 2.048 GB at 512 dimensions, untested quality.','8.192 GB')
tx(sl,.69,5.85,11.92,.94,'Next: independent FPO evaluation → authorised ingestion + stable reviewed groups → background workers + regional ANN indexes → official Param 2 self-hosting. No national-scale deployment claimed.',16,INK)
# 10 — close
sl=R.slides.add_slide(R.slide_layouts[6]);sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(D);rect(sl,.78,.76,.12,.55,LIME);tx(sl,1.03,.82,11.4,.4,'09 / ADOPTION & IMPACT',13,LIME,True)
tx(sl,.8,1.64,11.75,1.45,'Understand together.\nInvestigate with evidence.',39,WHITE,True)
tx(sl,.84,3.61,11.4,1.5,'Start with an FPO or extension team. Validate bilingual report matches, measure review time and false merges, and secure a pilot using authorised data.',23,WHITE)
l=tx(sl,.84,5.7,11.4,.5,'Public interactive demo  ›',20,LIME,True);l.click_action.hyperlink.address=DEMO
l=tx(sl,.84,6.31,11.4,.45,'Source code, full evidence and reproducibility  ›',17,LIME,True);l.click_action.hyperlink.address='https://github.com/Satpreet-Singh-Chadha/KrishiSignal'
R.save(ROOT/'extra/KrishiSignal_Pitch.pptx')
