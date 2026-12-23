from pathlib import Path
import json
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
REPORT.mkdir(exist_ok=True)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV', FONT))
pdfmetrics.registerFont(TTFont('DV-Bold', FONT_B))
NAVY = colors.HexColor('#172B4D')
GREEN = colors.HexColor('#137C54')
MUTED = colors.HexColor('#58677C')
PALE = colors.HexColor('#EEF4F7')
LINE = colors.HexColor('#DCE4EA')

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='MemoTitle', parent=styles['Title'], fontName='DV-Bold', fontSize=19, leading=23, textColor=NAVY, alignment=TA_LEFT, spaceAfter=4))
styles.add(ParagraphStyle(name='MemoSubtitle', parent=styles['Normal'], fontName='DV', fontSize=9, leading=13, textColor=MUTED, spaceAfter=10))
styles.add(ParagraphStyle(name='Section', parent=styles['Heading2'], fontName='DV-Bold', fontSize=11.3, leading=14, textColor=GREEN, spaceBefore=7, spaceAfter=4))
styles.add(ParagraphStyle(name='BodyMemo', parent=styles['BodyText'], fontName='DV', fontSize=8.35, leading=11.7, textColor=colors.HexColor('#202C3B'), spaceAfter=4))
styles.add(ParagraphStyle(name='SmallMemo', parent=styles['BodyText'], fontName='DV', fontSize=7.4, leading=9.7, textColor=MUTED, spaceAfter=2))
styles.add(ParagraphStyle(name='Cell', parent=styles['BodyText'], fontName='DV', fontSize=7.35, leading=9.2, textColor=colors.HexColor('#243247')))
styles.add(ParagraphStyle(name='CellHead', parent=styles['BodyText'], fontName='DV-Bold', fontSize=7.35, leading=9.2, textColor=colors.white))


def P(text, style='BodyMemo'):
    return Paragraph(text, styles[style])


def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(LINE)
    canvas.line(18*mm, 15*mm, w-18*mm, 15*mm)
    canvas.setFont('DV', 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 10*mm, 'PAYCHEQUE FINDER | PS-01 DECISION MEMO')
    canvas.drawRightString(w-18*mm, 10*mm, f'Page {doc.page} of 2')
    canvas.restoreState()

memo = REPORT / 'memo.pdf'
doc = SimpleDocTemplate(str(memo), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=15*mm, bottomMargin=21*mm)
story = []
story += [P('Paycheque Finder: Decision Memo', 'MemoTitle'),
          P('PS-01 | Deterministic transaction intelligence and conservative affordability estimation | 22 December 2026', 'MemoSubtitle'),
          P('1. Decision objective', 'Section'),
          P('The system estimates sustainable monthly income from one to six months of bank transaction history, identifies existing EMI commitments, and reports a maximum total EMI ceiling. The central distinction is between <b>money movement</b> and <b>earned income</b>: a loan disbursement, refund or transfer can increase account credits without increasing a borrower\'s capacity to repay.'),
          P('2. What is counted as income', 'Section'),
          P('The deterministic classifier uses direction, narration and transaction mode. Credits explicitly labelled as salary/payroll, delivery or ride payouts, wages, commissions, customer payments, stitching, QR sales, repair, tuition or service receipts are treated as income evidence. Salary and platform/wage receipts are counted at face value. Business receipts are treated as gross turnover until identified supplier, stock, fabric or raw-material debits are deducted in the same month. Monthly business income is floored at zero after these visible input costs.'),
          P('Cash deposits are ambiguous because the statement does not identify their source. The estimator does not count an unsupported cash deposit. When a month also contains identifiable customer/business receipts, it includes only 20% of that deposit as weak corroborating evidence. This is a deliberately conservative heuristic, not proof that the deposit is new earnings.'),
          P('3. What is deliberately ignored', 'Section'),
          P('Refunds, reversals, chargebacks, loan proceeds, app-loan disbursements, own-account transfers and unclassified credits are excluded. Household debits such as rent, groceries, transport and utilities are not subtracted from income: they are not business input costs, and the supplied schema does not define a full household budget. Only clearly signalled business inputs reduce gross business receipts. EMI is estimated separately from explicit EMI/NACH/ACH/loan-repayment debit narrations; other recurring debits are not automatically treated as debt.'),
          P('4. Stable income and uncertainty', 'Section'),
          P('For each calendar month, eligible wage/salary/gig/commission inflows are combined with net identifiable business receipts. Stable monthly income is a blend of the mean (65%) and median (35%) of the monthly estimates. This retains some seasonal earning information while reducing sensitivity to one unusually large month. The lower bound applies a month-count factor (0.84 for one month, rising to 0.92 for six months), then reduces it for observed month-to-month variability, a potentially partial window, and ambiguous credits. One month is explicitly marked low-confidence; the estimator does not mechanically double a 15-day period or claim to infer annual seasonality from six months.'),
          PageBreak(),
          P('Affordability, generator and limitations', 'MemoTitle'),
          P('5. EMI rule and output interpretation', 'Section'),
          P('The output <b>max_emi</b> is defined as the borrower\'s total monthly EMI ceiling, not the incremental instalment for a new loan. It is calculated as 40% of the conservative income lower bound. Existing EMI is reported separately; the additional monthly headroom for a new facility is max(0, max_emi - existing_emi). This keeps the affordability ceiling comparable with the rubric\'s 20%-40% of true-income thresholds. The 40% value is a contest modelling assumption, not a universal regulatory limit or a loan approval policy.'),
          P('The explanation screen shows the estimated stable income, lower bound, existing EMI, total EMI ceiling, remaining headroom, month-by-month estimates and transaction-level inclusion/exclusion reasons. English and Hindi labels are generated from the same estimator evidence, so the display does not introduce a second set of financial rules.'),
          P('6. Synthetic generator assumptions', 'Section'),
          P('The included seeded generator creates 100 synthetic borrowers across eight profiles: salaried worker with side gigs, delivery partner, home-based tailor, kirana shop, seasonal labourer, commission salesperson, small trader and service provider. Each record spans one to six consecutive calendar months, contains at least 15 transactions per month, and includes synthetic UPI, cash, NEFT, IMPS and household/business debit events. Some cases include refunds, transfers and loan disbursements as confusing credits. Hidden truth is written only to the case file; the parser deliberately drops it before estimation. The generator uses an explicit latent monthly earning process and profile-specific gross-to-net assumptions, rather than real customer data.'),
          P('7. Where the generator and estimator are unrealistic', 'Section'),
          P('Narrations are more informative and consistent than many real bank narrations. Real records may have abbreviated merchant strings, multiple accounts, incomplete counterparty identifiers, cash income that never enters the bank, multiple transfers between a person\'s accounts, reversals days later, debt repayment through generic UPI descriptions, credit-card bills that mix purchases and revolving debt, and business expenses paid in cash. The simulator does not model household composition, tax, working capital cycles, seasonality across a full year, overdrafts, missed EMI, or account-to-account transaction linkage. Its profile ratios are simplifying assumptions, not population estimates.'),
          P('8. Evaluation and responsible use', 'Section'),
          P('The local checker passed the five official sample cases and the generated 100-case set with deterministic, byte-identical output. The local synthetic-set score was 100/100; it reflects a known simulator and must not be interpreted as evidence of hidden-case performance. Additional 500-case seed sweeps showed stable results under the same generator family, but are not independent real-world validation. Hidden cases and other teams\' cases may contain different narration styles and cash-flow structures.'),
          P('This prototype is decision support only. A low-confidence or ambiguous case should be routed for human review or additional evidence rather than treated as a guaranteed income estimate. Before real lending use, the rules, affordability policy and lower-bound coverage must be validated on representative, consented and legally governed data, with bias, privacy, explainability and model-risk review.', 'BodyMemo')]
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(memo)
