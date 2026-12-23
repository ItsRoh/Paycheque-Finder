from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'report' / 'deck.pptx'
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
NAVY = RGBColor(23, 43, 77)
GREEN = RGBColor(19, 124, 84)
MINT = RGBColor(226, 243, 234)
PALE = RGBColor(243, 247, 251)
WHITE = RGBColor(255,255,255)
TEXT = RGBColor(37, 50, 68)
MUTED = RGBColor(93, 109, 130)
RED = RGBColor(179, 78, 59)
AMBER = RGBColor(166, 112, 24)


def bg(slide, color=PALE):
    fill = slide.background.fill
    fill.solid(); fill.fore_color.rgb = color


def add_text(slide, x, y, w, h, text, size=18, color=TEXT, bold=False, font='Aptos', align=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(.02); tf.margin_right = Inches(.02)
    tf.margin_top = Inches(.02); tf.margin_bottom = Inches(.02)
    p = tf.paragraphs[0]
    if align is not None: p.alignment = align
    r = p.add_run(); r.text = text
    r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return box


def rect(slide, x, y, w, h, color, radius=True, line=None):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.color.rgb = line or color
    if radius:
        try: sh.adjustments[0] = 0.12
        except Exception: pass
    return sh


def header(slide, title, sub=None, num=None):
    add_text(slide, .65, .38, 12, .55, title, 25, NAVY, True)
    if sub: add_text(slide, .68, .98, 11.9, .42, sub, 11, MUTED)
    rect(slide, .68, 1.48, .55, .055, GREEN, False)
    if num is not None:
        add_text(slide, 12.3, 7.12, .45, .2, str(num), 9, MUTED, False, align=PP_ALIGN.RIGHT)


def bullets(slide, x, y, w, h, lines, size=16, color=TEXT, gap=10):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(.05); tf.margin_right = Inches(.05)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = '•  ' + line
        p.font.name = 'Aptos'; p.font.size = Pt(size); p.font.color.rgb = color
        p.space_after = Pt(gap)
    return box

# 1 Cover
s = prs.slides.add_slide(BLANK); bg(s, NAVY)
rect(s, .7, .65, .78, .78, GREEN)
add_text(s, .86, .73, .48, .55, '₹', 33, WHITE, True, align=PP_ALIGN.CENTER)
add_text(s, .78, 2.0, 11.8, .8, 'PAYCHEQUE FINDER', 35, WHITE, True)
add_text(s, .82, 2.95, 11.1, .8, 'Income estimation and EMI capacity from transaction histories', 21, RGBColor(212,226,239), False)
rect(s, .82, 4.15, 6.9, 1.0, RGBColor(36,61,95))
add_text(s, 1.08, 4.38, 6.5, .45, 'PS-01  |  Deterministic + statistical  |  No ML model', 15, WHITE, True)
add_text(s, .82, 6.65, 10, .32, 'Build for Billions AI Hackathon • 22 December 2026', 10, RGBColor(185,203,222))

# 2 Problem
s=prs.slides.add_slide(BLANK); bg(s); header(s,'A bank statement records money movement - not income','The estimator must infer economic meaning from a limited transaction schema.',2)
items=[('Salary / wages','Earned income',GREEN),('Loan disbursal','Borrowed funds',RED),('Own-account transfer','Movement of existing funds',AMBER),('Customer receipt','Business turnover; costs may remain',GREEN),('Supplier refund','Return of prior payment',RED),('Cash deposit','Source uncertain',AMBER)]
for i,(a,b,c) in enumerate(items):
    col=i%3; row=i//3; x=.75+col*4.15; y=2.05+row*2.1
    rect(s,x,y,3.72,1.55,WHITE,line=RGBColor(223,231,239))
    add_text(s,x+.2,y+.23,3.25,.35,a,16,NAVY,True)
    add_text(s,x+.2,y+.77,3.25,.45,b,12,c,True)
add_text(s,.8,6.55,11.7,.35,'Core principle: classify the transaction before aggregating its amount.',15,GREEN,True)

# 3 Pipeline
s=prs.slides.add_slide(BLANK); bg(s); header(s,'A transparent pipeline replaces one black-box prediction','Each stage produces auditable evidence for the next stage.',3)
steps=[('1','Parse','PS-01 JSONL'),('2','Classify','Income / transfer / refund / EMI'),('3','Detect','Weekly and monthly patterns'),('4','Estimate','Stable income + lower bound'),('5','Assess','Existing EMI + total EMI ceiling'),('6','Explain','English / Hindi evidence')]
for i,(n,t,d) in enumerate(steps):
    x=.55+i*2.12
    rect(s,x,2.55,1.82,2.0,WHITE,line=RGBColor(220,229,237))
    rect(s,x+.13,2.72,.48,.48,GREEN)
    add_text(s,x+.13,2.77,.48,.27,n,14,WHITE,True,align=PP_ALIGN.CENTER)
    add_text(s,x+.15,3.37,1.52,.35,t,16,NAVY,True)
    add_text(s,x+.15,3.85,1.52,.53,d,10,MUTED)
    if i<5: add_text(s,x+1.83,3.24,.28,.4,'→',18,GREEN,True,align=PP_ALIGN.CENTER)
rect(s,1.05,5.25,11.2,.77,MINT)
add_text(s,1.32,5.47,10.7,.28,'Inference never reads the truth block; only the offline evaluator uses it.',15,GREEN,True,align=PP_ALIGN.CENTER)

# 4 Rules
s=prs.slides.add_slide(BLANK); bg(s); header(s,'The rules are deliberately asymmetric','Count strong evidence, discount ambiguous inflows, and avoid double counting.',4)
rect(s,.75,2.05,5.7,3.75,WHITE,line=RGBColor(220,229,237))
add_text(s,1.02,2.28,5.1,.35,'Count or partially count',17,GREEN,True)
bullets(s,1.02,2.85,5.0,2.6,[
    'Salary / payroll, wages and platform payouts',
    'Customer, merchant and service receipts',
    'Cash deposits only as weak corroboration when business receipts exist',
    'Business receipts net of identified supplier / material inputs'
],13)
rect(s,6.85,2.05,5.7,3.75,WHITE,line=RGBColor(220,229,237))
add_text(s,7.12,2.28,5.1,.35,'Exclude or keep separate',17,RED,True)
bullets(s,7.12,2.85,5.0,2.6,[
    'Loan proceeds and app-loan disbursals',
    'Refunds, reversals and chargebacks',
    'Own-account / internal transfers',
    'Unclassified credits and ordinary household debits'
],13)
add_text(s,.82,6.28,11.7,.35,'Narration is evidence, not proof: ambiguous transactions stay uncertain.',14,NAVY,True)

# 5 Thin data & affordability
s=prs.slides.add_slide(BLANK); bg(s); header(s,'Thin-data handling and an explicit affordability rule','Stable income is separated from confidence and repayment capacity.',5)
rect(s,.75,2.05,5.55,3.8,WHITE,line=RGBColor(220,229,237))
add_text(s,1.02,2.3,5.0,.35,'Evidence window',17,NAVY,True)
for i,(lab,val) in enumerate([('1 month','Low confidence'),('2-3 months','Pattern evidence'),('4-6 months','More stable history')]):
    y=3.0+i*.77
    add_text(s,1.07,y,1.5,.3,lab,13,NAVY,True)
    add_text(s,2.85,y,2.6,.3,val,12,MUTED)
    rect(s,1.07,y+.37,4.5,.065,RGBColor(224,233,240),False)
    rect(s,1.07,y+.37,4.5*(i+1)/3,.065,GREEN,False)
rect(s,6.72,2.05,5.82,3.8,WHITE,line=RGBColor(220,229,237))
add_text(s,7.0,2.3,5.2,.35,'Affordability convention',17,NAVY,True)
add_text(s,7.02,2.95,5.15,.48,'max_emi = 40% × income_lower_bound',18,GREEN,True)
add_text(s,7.02,3.72,5.1,.42,'New-loan headroom = max(0, max_emi − existing_emi)',13,NAVY,True)
add_text(s,7.02,4.48,5.0,.95,'max_emi is the total monthly EMI ceiling. The 40% ratio is a benchmark assumption, not a universal lending rule.',12,MUTED)
add_text(s,.82,6.28,11.6,.35,'A partial month is not automatically scaled up to a full month.',14,GREEN,True)

# 6 Generator and case testing
s=prs.slides.add_slide(BLANK); bg(s); header(s,'The generator exercises eight borrower types','100 deterministic cases, each with 1-6 calendar months and at least 15 transactions per month.',6)
profiles=['Salaried + side gigs','Delivery partner','Home-based tailor','Kirana shop','Seasonal labour','Commission sales','Small trader','Service provider']
for i,p in enumerate(profiles):
    col=i%4; row=i//4; x=.72+col*3.15; y=2.18+row*1.35
    rect(s,x,y,2.8,.92,WHITE,line=RGBColor(220,229,237))
    add_text(s,x+.16,y+.27,2.45,.35,p,13,NAVY,True)
rect(s,.9,5.2,11.6,.72,MINT)
add_text(s,1.15,5.42,11.1,.3,'Seeded synthetic histories include UPI, cash, NEFT, IMPS, bills, EMI, refunds and transfers.',13,GREEN,True,align=PP_ALIGN.CENTER)
add_text(s,.85,6.35,11.7,.35,'Truth is created by the generator and removed before inference.',14,NAVY,True)

# 7 Results and caveats
s=prs.slides.add_slide(BLANK); bg(s); header(s,'Local checks pass - hidden-case performance remains unknown','Results below are local checks on the supplied five-case sample and our own synthetic generator.',7)
metrics=[('100/100','Own synthetic score'),('100/100','Official sample score'),('0%','Over-lending on local sets'),('100%','Lower-bound coverage on local sets')]
for i,(v,l) in enumerate(metrics):
    col=i%2; row=i//2; x=.78+col*6.0; y=2.05+row*1.45
    rect(s,x,y,5.55,1.08,WHITE,line=RGBColor(220,229,237))
    add_text(s,x+.22,y+.17,2.3,.5,v,25,GREEN,True)
    add_text(s,x+2.6,y+.32,2.65,.34,l,12,MUTED,True)
rect(s,.82,5.25,11.7,.97,RGBColor(255,246,227),line=RGBColor(238,222,184))
add_text(s,1.05,5.47,11.2,.55,'The generated data follows known simulator assumptions. Real statements have ambiguous narrations, missing counterparties, cash activity and multi-account transfers. Independent validation is required before lending use.',11,AMBER,True)

prs.save(OUT)
print(OUT)
