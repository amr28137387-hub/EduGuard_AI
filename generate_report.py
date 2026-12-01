"""Generate project_report.pdf from exported experiment results.
Usage: python generate_report.py --colab-url 'https://colab.research.google.com/drive/NOTEBOOK_ID?usp=sharing'
The team’s direct Colab URL is used by default.
"""
import argparse, json, re
from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent
R=ROOT/'results'
NAVY=colors.HexColor('#17334A'); TEAL=colors.HexColor('#087F83'); INK=colors.HexColor('#253A48'); MUTED=colors.HexColor('#596D79'); LIGHT=colors.HexColor('#E9F3F3'); BORDER=colors.HexColor('#D2DFE4')
W,H=A4; CW=W-86

def build(colab_url=''):
    if colab_url and not re.fullmatch(r'https://colab\.research\.google\.com/(?:drive/|github/)[^\s<>"\']+',colab_url):
        raise ValueError('Provide a direct Google Colab notebook URL, not the Colab homepage.')
    s=json.loads((R/'summary.json').read_text()); profile=pd.read_csv(R/'cluster_profile.csv'); el=pd.read_csv(R/'elbow_results.csv')
    reg=s['regression']['Linear Regression']; base=s['regression']['Mean baseline']; clf=s['classification']; best=s['preferred']; bestm=clf[best]
    styles={
      'title':ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=25,leading=30,textColor=NAVY,spaceAfter=14),
      'eyebrow':ParagraphStyle('eyebrow',fontName='Helvetica-Bold',fontSize=9,leading=13,textColor=TEAL,spaceAfter=5),
      'h2':ParagraphStyle('h2',fontName='Helvetica-Bold',fontSize=13,leading=17,textColor=TEAL,spaceBefore=10,spaceAfter=5),
      'body':ParagraphStyle('body',fontName='Helvetica',fontSize=10.5,leading=15,textColor=INK,spaceAfter=8),
      'small':ParagraphStyle('small',fontName='Helvetica',fontSize=9,leading=13,textColor=MUTED,spaceAfter=5),
      'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=9.5,leading=13,textColor=INK),
      'headcell':ParagraphStyle('headcell',fontName='Helvetica-Bold',fontSize=9.5,leading=13,textColor=colors.white),
      'cover':ParagraphStyle('cover',fontName='Helvetica-Bold',fontSize=45,leading=50,textColor=NAVY,spaceAfter=14),
      'subtitle':ParagraphStyle('subtitle',fontName='Helvetica',fontSize=20,leading=25,textColor=TEAL,spaceAfter=16),
      'coverbody':ParagraphStyle('coverbody',fontName='Helvetica',fontSize=13,leading=20,textColor=INK,spaceAfter=8),
    }
    story=[]
    def p(t,style='body'): story.append(Paragraph(t,styles[style]))
    def gap(h=8): story.append(Spacer(1,h))
    def section(n,title): p(n,'eyebrow'); p(title,'title')
    def h(t): p(t,'h2')
    def page(): story.append(PageBreak())
    def table(rows,widths):
        arr=[[Paragraph(escape(str(v)),styles['headcell' if i==0 else 'cell']) for v in row] for i,row in enumerate(rows)]
        t=Table(arr,colWidths=[CW*w for w in widths],repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,-1),.35,BORDER)]))
        story.append(t); gap(9)
    def image(name,maxh=230,caption=''):
        path=R/name; iw,ih=ImageReader(str(path)).getSize(); scale=min(CW/iw,maxh/ih)
        im=Image(str(path),width=iw*scale,height=ih*scale); im.hAlign='CENTER';story.append(im)
        if caption:p(caption,'small')
        gap(5)
    def foot(canvas,doc):
        canvas.saveState(); canvas.setFillColor(TEAL);canvas.rect(0,H-9,W,9,fill=1,stroke=0)
        canvas.setStrokeColor(BORDER);canvas.line(43,38,W-43,38)
        canvas.setFillColor(MUTED);canvas.setFont('Helvetica',8);canvas.drawString(43,24,'EDUGUARD AI  /  MACHINE LEARNING CAPSTONE');canvas.drawRightString(W-43,24,f'{doc.page:02d}');canvas.restoreState()
    # 1 Cover
    gap(40); p('BADR UNIVERSITY IN ASSIUT','eyebrow'); p('Faculty of Artificial Intelligence and Data Management','coverbody'); gap(63)
    p('EduGuard AI','cover'); p('Intelligent Academic Success<br/>and Early Warning System','subtitle'); p('Machine Learning Capstone Project','coverbody'); gap(35)
    table([['Task','Observed test / analysis result'],['Grade estimation',f"RMSE {reg['RMSE']:.3f} / 20; R2 {reg['R2']:.3f}"],['Dropout classification',f"{best}: F1 {bestm['F1']:.2%}"],['Academic profiles',f"{s['K']} clusters; silhouette {s['silhouette']:.3f}"]],[.40,.60])
    gap(18); p('<b>Prepared by</b><br/>Amr Ahmed Abu El-Soud<br/>Abdelgawad Atef','coverbody'); gap(10); p('<b>Teaching Assistant:</b> Ms. Walaa','coverbody'); p('Fall Semester | Academic Year 2026-2027','small'); page()
    # 2 Introduction
    section('01 / INTRODUCTION','Problem, objectives and data')
    p('Universities can benefit from identifying students who may need academic support before their final academic outcome is known. This project explores semester-one records to estimate subsequent grades, distinguish recorded dropout from graduation, and identify academic patterns. It is an educational decision-support prototype, not a system for automated decisions about students.')
    h('Three learning tasks')
    table([['Task','Model and target'],['Regression','Linear Regression: recorded semester-two grade, conditional on having a positive grade and an approved unit.'],['Classification','Logistic Regression and Decision Tree: Dropout (1) vs Graduate (0), excluding unresolved Enrolled records.'],['Clustering','K-Means: five semester-one academic measures, with no outcome labels.']],[.28,.72])
    h('Dataset and provenance')
    p('The UCI Predict Students\' Dropout and Academic Success dataset contains historical records from a higher-education institution in Portugal. It includes enrollment characteristics and academic performance for the first two semesters. The source is attributed to Realinho et al. (2021), CC BY 4.0.')
    table([['Property','Observed value'],['Raw dimensions',f"{s['raw_rows']:,} records / {s['raw_columns']} columns (36 features + Target)"],['Missing / duplicates',f"{s['missing']} / {s['duplicates']}"],['Outcome counts',f"Graduate {s['outcomes']['Graduate']:,}; Dropout {s['outcomes']['Dropout']:,}; Enrolled {s['outcomes']['Enrolled']:,}"],['Source / DOI','UCI dataset 697 / 10.24432/C5MC89']],[.34,.66])
    p('Source records are provided unchanged in data/data.csv. The cleaned CSV uses normalized column headings and comma delimiters. No records were removed during cleaning.','small'); page()
    # 3 EDA
    section('02 / EXPLORATORY DATA ANALYSIS','What the records reveal')
    image('outcome_distribution.png',195,'Figure 1. Original outcomes. Enrolled records are unresolved and must not be treated as graduates.')
    image('correlation_matrix.png',240,'Figure 2. Pearson correlations among selected academic and descriptive features.')
    p(f"First- and second-semester grades have a Pearson correlation of {s['corr_grades']:.3f} across the full dataset. This descriptive relationship includes recorded zero grades and is not causal. Dropout accounts for {s['outcomes']['Dropout']/s['raw_rows']:.2%} of the full dataset. The histograms and boxplots in the notebook and results folder reveal skewed counts and unusual values; valid extreme observations were retained.")
    page()
    # 4 Methods
    section('03 / DATA PREPARATION','A leakage-aware workflow')
    table([['Step','Implementation'],['Cleaning','Trim column names, check missing values and duplicates, retain valid extreme values.'],['Prediction time','End of semester one; exclude semester-two predictors and final outcome.'],['Inputs','Admission grade, previous qualification grade, application order, six semester-one unit measures, course and attendance mode.'],['Encoding','One-hot encode course and attendance codes; ignore unseen categories.'],['Missing values','Median for numeric inputs; most frequent for categorical inputs, fitted inside pipelines.'],['Splitting','80/20 with random seed 42; stratified classification split.'],['Scaling','StandardScaler for numeric regression/logistic inputs and five K-Means inputs; no scaling needed for Decision Tree.'],['Tuning','Five-fold stratified cross-validation on training data only; optimize dropout F1.']],[.27,.73])
    h('Cohorts and evaluation')
    table([['Task','Records','Train / test'],['Conditional grade estimation',s['regression_rows'],f"{s['reg_train']} / {s['reg_test']}"],['Resolved binary classification',s['classification_rows'],f"{s['clf_train']} / {s['clf_test']}"],['Unsupervised clustering',s['clean_rows'],'Full dataset; descriptive']],[.47,.17,.36])
    p('Regression excludes students without a positive recorded semester-two grade and an approved unit. This is outcome-based cohort selection, so the result describes grades among eligible records only and does not predict whether students will earn a grade. Classification excludes 794 unresolved Enrolled cases. The analysis avoids demographic and financial predictors; this does not establish fairness.')
    page()
    # 5 Regression
    section('04 / MODELING AND RESULTS','Linear Regression | grade estimation')
    p('The regression pipeline estimates the recorded semester-two grade (0-20 scale) using semester-one and enrollment information. A training-mean predictor provides a simple baseline. Evaluation uses the 711 held-out eligible students.')
    table([['Metric','Mean baseline','Linear Regression']]+[[k,f'{base[k]:.4f}',f'{reg[k]:.4f}'] for k in ['MSE','RMSE','MAE','R2']],[.34,.33,.33])
    image('regression_results.png',218,'Figure 3. Actual vs predicted grades (left); residuals vs predicted grades (right).')
    h('Interpretation')
    p(f"Linear Regression explains {reg['R2']:.2%} of the grade variance in the test cohort; R2 is not classification accuracy. The RMSE is {reg['RMSE']:.3f} grade points, down from {base['RMSE']:.3f} for the mean baseline (a {(1-reg['RMSE']/base['RMSE']):.1%} reduction). MAE is {reg['MAE']:.3f} points. There were {s['out_of_range']} predictions outside 0-20 in this test set.")
    p('A substantial share of grade variation remains unexplained. Academic performance is affected by factors not captured by the dataset. The conditional cohort does not cover students who lack a later recorded grade. A nonlinear regressor and prospective validation are reasonable future comparisons.')
    page()
    # 6 Classification
    section('05 / MODELING AND RESULTS','Classification | dropout detection')
    p('The positive class is Dropout. Both models are tuned using training-only five-fold stratified cross-validation. The preferred classifier is chosen by CV F1 before examining the held-out test set. A majority baseline predicts Graduate for every case.')
    table([['Model','Accuracy','Precision','Recall','F1']]+[[name]+[f"{clf[name][m]:.2%}" for m in ['Accuracy','Precision','Recall','F1']] for name in clf],[.30,.175,.175,.175,.175])
    table([['Model','TN','FP','FN','TP']]+[[name]+[str(int(clf[name][m])) for m in ['TN','FP','FN','TP']] for name in ['Logistic Regression','Decision Tree']],[.40,.15,.15,.15,.15])
    image('confusion_matrices.png',178,'Figure 4. Held-out confusion matrices; rows are actual classes, columns are predictions.')
    h('Model selection and trade-off')
    p(f"Logistic Regression CV F1 = {s['logistic_cv']:.4f}; Decision Tree CV F1 = {s['tree_cv']:.4f}. Logistic Regression (C=0.1, balanced weights) is preferred. The tuned tree uses depth 8, minimum leaf size 5 and balanced weights.")
    p(f"Logistic Regression detects {int(clf['Logistic Regression']['TP'])} of 284 actual dropouts and misses {int(clf['Logistic Regression']['FN'])}; it flags {int(clf['Logistic Regression']['FP'])} graduates incorrectly. The tree makes five fewer false alerts but misses nine more dropouts. Higher recall can support outreach, while false alerts consume adviser time. These scores are retrospective and cannot establish future performance.")
    page()
    # 7 Clustering
    section('06 / MODELING AND RESULTS','K-Means | academic profiles')
    p('K-Means uses standardized semester-one grade, approved units, enrolled units, evaluations and units without evaluations. Final outcome and semester-two information are excluded from fitting. K=1-10 was evaluated using inertia; a fixed 2,000-record sample was used for the silhouette comparison.')
    image('elbow_method.png',210,'Figure 5. Elbow and sampled silhouette comparison. Dashed lines identify the elbow and selected K.')
    table([['Metric','Value'],['Elbow heuristic / selected K',f"{s['elbow_k']} / {s['K']}"],['Final inertia',f"{s['inertia']:.4f}"],['Full-dataset silhouette',f"{s['silhouette']:.4f}"]],[.55,.45])
    image('clusters.png',210,'Figure 6. Two-dimensional view of the five-feature clustering, colored by cluster.')
    p(f"The elbow heuristic suggested K={s['elbow_k']}. Among nearby candidates, K={s['K']} had the best sampled silhouette. The final silhouette of {s['silhouette']:.3f} indicates useful separation in standardized feature space, but it does not prove the groups correspond to naturally occurring student types.",'small'); page()
    # 8 Profile
    section('07 / INTERPRETATION','Cluster profiles and observed outcomes')
    rows=[['Cluster','Students','Mean grade','Approved units','Dropout','Observed %']]
    for _,row in profile.iterrows():
        rows.append([int(row.Cluster),int(row.Students),f"{row['Curricular units 1st sem (grade)']:.2f}",f"{row['Curricular units 1st sem (approved)']:.2f}",int(row.Dropout),f"{row['Observed dropout %']:.2f}%"])
    table(rows,[.12,.16,.19,.19,.15,.19])
    image('cluster_risk.png',205,'Figure 7. Recorded dropout fraction in each cluster, including unresolved students in the denominator.')
    h('Academic interpretation')
    p('Cluster 0 contains the largest group with an average grade of about 12.71 and 5.14 approved units. Cluster 1 contains students with nearly zero approved units and recorded grades and the highest observed dropout fraction (79.51%). Cluster 2 has higher unit loads and approvals; cluster 3 is small and has many units without evaluations.')
    p('These descriptions use labels only after clustering. They indicate associations in the historical data, not individual risk probabilities or proof of causes. A small cluster may have unstable estimates; any outreach should be supportive, voluntary and reviewed by an adviser.')
    page()
    # 9 Summary
    section('08 / CONCLUSION','Combined results and next steps')
    image('combined_models.png',180,'Figure 8. Regression, selected classifier and K-Means visualized together; the metrics are not directly comparable.')
    p(f"EduGuard AI implements all three requested learning tasks. Linear Regression achieves an RMSE of {reg['RMSE']:.3f} grade points; {best} has a test F1 of {bestm['F1']:.2%}; K-Means identifies {s['K']} profiles with a silhouette of {s['silhouette']:.3f}. Saved pipelines were reloaded and verified against their original predictions.")
    h('Limitations and future work')
    p('One institution, retrospective data, unresolved outcomes, and outcome-conditioned regression limit generalizability. The split is random rather than chronological because the supplied file lacks explicit cohort timestamps. Fairness and calibration are not established. Future work: compare nonlinear regression and gradient boosting, validate by institution and cohort, audit subgroup performance, and test PCA or alternative clustering. Do not use the prototype for admissions, grading, or punitive decisions.')
    h('References and submission links')
    p('Realinho, V., Vieira Martins, M., Machado, J., &amp; Baptista, L. (2021). <i>Predict Students\' Dropout and Academic Success</i> [Dataset]. UCI Machine Learning Repository. <link href="https://doi.org/10.24432/C5MC89" color="#087F83">doi:10.24432/C5MC89</link>. <link href="https://creativecommons.org/licenses/by/4.0/" color="#087F83">CC BY 4.0</link>.')
    p('Scikit-learn documentation: <link href="https://scikit-learn.org/stable/" color="#087F83">scikit-learn.org/stable/</link>.')
    if colab_url:
        p(f'<b>Google Colab notebook:</b> <link href="{escape(colab_url)}" color="#087F83"><u>Open EduGuard AI notebook</u></link>'); p(escape(colab_url),'small')
    else:
        p('<b>Google Colab notebook:</b> PENDING - upload EduGuard_AI.ipynb to Colab, enable Anyone with the link / Viewer, then regenerate this PDF with its direct URL. This is required before submission.','small')
    doc=SimpleDocTemplate(str(ROOT/'project_report.pdf'),pagesize=A4,rightMargin=43,leftMargin=43,topMargin=48,bottomMargin=50,title='EduGuard AI | Machine Learning Capstone Project',author='Amr Ahmed Abu El-Soud; Abdelgawad Atef')
    doc.build(story,onFirstPage=foot,onLaterPages=foot)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--colab-url',default='https://colab.research.google.com/drive/13mKEh0s5qnZ04rYNFAhCoaZ13Ue-USkB?usp=sharing');args=parser.parse_args();build(args.colab_url)
    print('Report written:',ROOT/'project_report.pdf')
