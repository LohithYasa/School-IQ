import os, io, json
from datetime import datetime, date
from decimal import Decimal
import boto3
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(page_title="School IQ | Academic Intelligence", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")
REGION=os.getenv("AWS_REGION","ap-south-1")
TABLE=os.getenv("DYNAMODB_TABLE","AcademicStudentAnalytics")
BUCKET=os.getenv("S3_BUCKET","academic-analytics-lohith-unique")
SUBJECTS=["Mathematics","Physics","Hindi","English","Chemistry","Social Studies","Science"]
SUBJECT_COLS={s:s.lower().replace(" ","_")+"_score" for s in SUBJECTS}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
.stApp{background:#f4f7fc;color:#17243b;font-family:'DM Sans',sans-serif}
.block-container{max-width:1540px;padding-top:1.35rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1930,#132d4b);border-right:1px solid #203b5b}
[data-testid="stSidebar"] *{color:#edf4ff!important}
[data-testid="stMetric"]{background:white;border:1px solid #e3eaf3;border-radius:16px;padding:17px 19px;box-shadow:0 5px 18px #19375b0a}
[data-testid="stMetricLabel"]{font-size:.76rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#6d7d92!important}
[data-testid="stMetricValue"]{font-family:Manrope,sans-serif;font-weight:800;color:#142a45!important}
h1,h2,h3{font-family:Manrope,sans-serif!important;color:#172b46!important;letter-spacing:-.03em}
.hero{background:linear-gradient(115deg,#10233e 0%,#164c70 56%,#087f83 100%);border-radius:23px;padding:30px 34px;color:white;margin-bottom:20px;box-shadow:0 15px 35px #12345622}
.hero h1{color:white!important;font-size:2.25rem!important;margin:0}
.hero p{color:#d7e8f5;margin:.4rem 0 0;font-size:1rem}
.hero .eyebrow{font-size:.7rem;letter-spacing:.17em;font-weight:800;color:#9de5dc;margin-bottom:9px}
.panel{background:white;border:1px solid #e3eaf3;border-radius:17px;padding:17px 19px;margin:8px 0}
.smallmuted{color:#728198;font-size:.83rem}
div[data-testid="stTabs"] button{font-weight:700}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:700}
</style>
""",unsafe_allow_html=True)

def hero(title,sub,tag="SCHOOL ACADEMIC INTELLIGENCE"):
    st.markdown(f'<div class="hero"><div class="eyebrow">{tag}</div><h1>{title}</h1><p>{sub}</p></div>',unsafe_allow_html=True)
def section(title,sub=None):
    st.subheader(title)
    if sub: st.caption(sub)
def chart(fig,h=350):
    fig.update_layout(height=h,margin=dict(l=12,r=12,t=38,b=12),paper_bgcolor="white",plot_bgcolor="white",
      font=dict(family="DM Sans",color="#52647b"),legend=dict(orientation="h",y=1.12,x=0))
    fig.update_xaxes(showgrid=False,linecolor="#e6edf5")
    fig.update_yaxes(gridcolor="#edf1f6",zeroline=False)
    return fig
def scan_table():
    dynamo=boto3.resource("dynamodb",region_name=REGION).Table(TABLE)
    rows=[]; resp=dynamo.scan()
    rows.extend(resp.get("Items",[]))
    while resp.get("LastEvaluatedKey"):
        resp=dynamo.scan(ExclusiveStartKey=resp["LastEvaluatedKey"]); rows.extend(resp.get("Items",[]))
    return pd.DataFrame(rows)
@st.cache_data(ttl=180)
def load_data():
    for p in ["data/school_students.csv","reports/school_students.csv","../data/school_students.csv"]:
        if os.path.isfile(p): return pd.read_csv(p),"Local school CSV"
    try:
        df=scan_table()
        if not df.empty and "mathematics_score" in df: return df,"Amazon DynamoDB"
    except Exception as e: err=str(e)
    try:
        obj=boto3.client("s3",region_name=REGION).get_object(Bucket=BUCKET,Key="processed-data/school_students.csv")
        return pd.read_csv(io.BytesIO(obj["Body"].read())),"Amazon S3"
    except Exception as e: err=str(e)
    raise RuntimeError("School dataset not found. Run scripts/upgrade_school_data.py first. "+str(locals().get("err","")))
def to_num(df,cols):
    for c in cols:
        if c in df: df[c]=pd.to_numeric(df[c],errors="coerce")
    return df
def safe(v):
    return "" if pd.isna(v) else str(v)
def pdf_report(row):
    buf=io.BytesIO(); c=canvas.Canvas(buf,pagesize=A4); w,h=A4
    c.setFillColorRGB(.06,.16,.28); c.rect(0,h-105,w,105,fill=1,stroke=0)
    c.setFillColorRGB(1,1,1); c.setFont("Helvetica-Bold",22); c.drawString(42,h-53,"SCHOOL IQ")
    c.setFont("Helvetica",10); c.drawString(42,h-75,"INDIVIDUAL STUDENT ACADEMIC REPORT")
    y=h-135; c.setFillColorRGB(.08,.16,.25); c.setFont("Helvetica-Bold",15); c.drawString(42,y,safe(row.get("student_name")))
    y-=24; c.setFont("Helvetica",10)
    for label,key in [("Student ID","student_id"),("Class / Section","class_grade"),("Parent phone (synthetic demo)","parent_phone"),("Overall average","average_score"),("Attendance","average_attendance"),("Trajectory","overall_trajectory"),("Support level","support_need_tier")]:
        value=safe(row.get(key))
        if key=="class_grade": value=f"Class {value} / {safe(row.get('section'))}"
        c.drawString(42,y,f"{label}: {value}"); y-=18
    y-=10; c.setFont("Helvetica-Bold",12); c.drawString(42,y,"Subject performance"); y-=22
    c.setFont("Helvetica",10)
    for s,col in SUBJECT_COLS.items():
        c.drawString(52,y,f"{s}: {safe(row.get(col))}%"); y-=17
    y-=12; c.setFont("Helvetica-Bold",11); c.drawString(42,y,"Recommended action"); y-=18
    c.setFont("Helvetica",9); c.drawString(42,y,safe(row.get("recommended_action")))
    y-=35; c.setFont("Helvetica-Oblique",8); c.drawString(42,y,"Subject marks and contact number are synthetic demonstration values. Faculty validation is required.")
    c.save(); buf.seek(0); return buf.getvalue()

try:
    df,source=load_data()
except Exception as exc:
    hero("Welcome to School IQ","School-wide academic monitoring, subject insights and early support.")
    st.error(str(exc))
    st.info("Run the migration command from the project root after activating your EC2 virtual environment.")
    st.code("python scripts/upgrade_school_data.py")
    st.stop()

df=df.copy()
numeric=list(SUBJECT_COLS.values())+["average_score","average_attendance"]+[f"attendance_{i}" for i in range(1,4)]
df=to_num(df,numeric)
for c,default in [("student_name","Student"),("class_grade",8),("section","A"),("parent_phone","DEMO-NOT-SET"),("overall_trajectory","Stable"),("support_need_tier","Medium")]:
    if c not in df: df[c]=default
df["class_grade"]=pd.to_numeric(df["class_grade"],errors="coerce").fillna(8).astype(int)
df["support_need_tier"]=df["support_need_tier"].fillna("Medium").astype(str).str.title()
df["overall_trajectory"]=df["overall_trajectory"].fillna("Stable").astype(str).str.title()
df["subject_average"]=df[list(SUBJECT_COLS.values())].mean(axis=1)
df["lowest_subject"]=df.apply(lambda r: min(SUBJECTS,key=lambda s: r.get(SUBJECT_COLS[s],100) if pd.notna(r.get(SUBJECT_COLS[s])) else 100),axis=1)

with st.sidebar:
    st.markdown("## 🎓 SCHOOL IQ")
    st.caption("ACADEMIC INTELLIGENCE PLATFORM")
    st.divider()
    page=st.radio("WORKSPACE",["School Overview","Subject Analytics","Student Directory","Attendance Intelligence","Class & Section Insights","Report Cards","Parent Follow-up","Examination Comparison","Data & Responsible Use"])
    st.divider()
    st.caption(f"Data source · {source}")
    st.caption(f"AWS Region · {REGION}")
    if st.button("↻ Refresh data",use_container_width=True):
        st.cache_data.clear(); st.rerun()
    st.caption("Demo subject marks and parent numbers are synthetic. Not for real-world contact.")
    st.caption("Screening support only; decisions require teacher review.")

total=len(df); high=int((df.support_need_tier=="High").sum()); med=int((df.support_need_tier=="Medium").sum()); low=int((df.support_need_tier=="Low").sum())
avg=float(df.average_score.mean()) if df.average_score.notna().any() else float(df.subject_average.mean())
att=float(df.average_attendance.mean()) if df.average_attendance.notna().any() else np.nan
decl=int((df.overall_trajectory=="Declining").sum())

if page=="School Overview":
    hero("School performance, at a glance","A unified view of student achievement, attendance and support priorities.","PRINCIPAL / SCHOOL ADMINISTRATOR")
    st.caption(f"{total} student records · Classes 6–10 · Source: {source} · Updated {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    a,b,c,d,e=st.columns(5)
    a.metric("Students",f"{total:,}"); b.metric("Overall average",f"{avg:.1f}%"); c.metric("Avg attendance",f"{att:.1f}%" if pd.notna(att) else "N/A")
    d.metric("High support",f"{high:,}"); e.metric("Declining",f"{decl:,}")
    l,r=st.columns([1,1.35])
    with l:
        section("Student support profile","Current rule-based screening tier")
        ct=df.support_need_tier.value_counts().rename_axis("Support").reset_index(name="Students")
        st.plotly_chart(chart(px.pie(ct,names="Support",values="Students",hole=.64,color="Support",color_discrete_map={"High":"#dc6262","Medium":"#e7b24c","Low":"#26a184"})),use_container_width=True)
    with r:
        section("Average by subject","Synthetic demonstration estimates derived around the existing overall score.")
        sub=pd.DataFrame([{"Subject":s,"Average":df[SUBJECT_COLS[s]].mean()} for s in SUBJECTS])
        st.plotly_chart(chart(px.bar(sub,x="Subject",y="Average",text="Average",color="Average",color_continuous_scale="Tealgrn")),use_container_width=True)
    section("Immediate attention","Students with High support or declining trajectory")
    priority=df[(df.support_need_tier=="High")|(df.overall_trajectory=="Declining")]
    st.dataframe(priority[["student_id","student_name","class_grade","section","average_score","average_attendance","overall_trajectory","support_need_tier","lowest_subject"]],use_container_width=True,hide_index=True)
    st.download_button("Download school snapshot CSV",df.to_csv(index=False).encode(), "school_iq_snapshot.csv","text/csv")

elif page=="Subject Analytics":
    hero("Subject intelligence","Explore subject averages and identify learners who may benefit from targeted support.","SUBJECT PERFORMANCE")
    s=st.selectbox("Select subject",SUBJECTS); col=SUBJECT_COLS[s]
    f1,f2,f3=st.columns(3)
    with f1: grades=st.multiselect("Class",sorted(df.class_grade.unique()),default=sorted(df.class_grade.unique()))
    with f2: tr=st.multiselect("Trajectory",sorted(df.overall_trajectory.unique()),default=sorted(df.overall_trajectory.unique()))
    with f3: tiers=st.multiselect("Support level",["High","Medium","Low"],default=["High","Medium","Low"])
    x=df[df.class_grade.isin(grades)&df.overall_trajectory.isin(tr)&df.support_need_tier.isin(tiers)].copy()
    x=x[x[col].notna()]
    q1,q2,q3=st.columns(3); q1.metric("Subject average",f"{x[col].mean():.1f}%" if len(x) else "N/A")
    q2.metric("Below 40%",int((x[col]<40).sum())); q3.metric("Students matched",len(x))
    left,right=st.columns(2)
    with left: st.plotly_chart(chart(px.histogram(x,x=col,nbins=12,title=f"{s} score distribution")),use_container_width=True)
    with right:
        ca=x.groupby("class_grade")[col].mean().reset_index()
        st.plotly_chart(chart(px.bar(ca,x="class_grade",y=col,title=f"{s} average by class",text_auto=".1f")),use_container_width=True)
    section("Subject heatmap","Rows are students; columns are subjects. Values are synthetic estimates.")
    heat=x[["student_id"]+list(SUBJECT_COLS.values())].set_index("student_id")
    heat.columns=SUBJECTS
    st.plotly_chart(chart(px.imshow(heat,aspect="auto",color_continuous_scale="RdYlGn",zmin=0,zmax=100)),use_container_width=True)
    section("Filtered students")
    st.dataframe(x[["student_id","student_name","class_grade","section",col,"overall_trajectory","support_need_tier"]].sort_values(col),use_container_width=True,hide_index=True)
    st.download_button("Export filtered subject list",x.to_csv(index=False).encode(),"subject_filtered_students.csv","text/csv")

elif page=="Student Directory":
    hero("Student directory","Search student records and filter by grade, section, trajectory and support need.","STUDENT SERVICES")
    query=st.text_input("Search student ID or name")
    a,b,c=st.columns(3)
    with a: grades=st.multiselect("Class",sorted(df.class_grade.unique()),default=sorted(df.class_grade.unique()))
    with b: sections=st.multiselect("Section",sorted(df.section.unique()),default=sorted(df.section.unique()))
    with c: tiers=st.multiselect("Support level",["High","Medium","Low"],default=["High","Medium","Low"])
    x=df[df.class_grade.isin(grades)&df.section.isin(sections)&df.support_need_tier.isin(tiers)]
    if query: x=x[x.student_id.astype(str).str.contains(query,case=False)|x.student_name.astype(str).str.contains(query,case=False)]
    st.caption(f"{len(x)} matching students")
    st.dataframe(x[["student_id","student_name","class_grade","section","parent_phone","average_score","average_attendance","overall_trajectory","support_need_tier","lowest_subject"]],use_container_width=True,hide_index=True)
    st.download_button("Export directory",x.to_csv(index=False).encode(),"school_student_directory.csv","text/csv")
    st.warning("Parent numbers shown here are fictional demonstration values. Do not call or message them.")

elif page=="Attendance Intelligence":
    hero("Attendance intelligence","Spot attendance concerns and review how attendance relates to academic outcomes.","STUDENT ENGAGEMENT")
    threshold=st.slider("Attendance alert threshold (%)",50,95,75)
    x=df.copy(); x["attendance_flag"]=x.average_attendance<threshold
    a,b,c=st.columns(3); a.metric("Below threshold",int(x.attendance_flag.sum())); b.metric("Average attendance",f"{att:.1f}%"); c.metric("Declining + low attendance",int(((x.overall_trajectory=="Declining")&x.attendance_flag).sum()))
    l,r=st.columns(2)
    with l: st.plotly_chart(chart(px.histogram(x,x="average_attendance",nbins=15,title="Attendance distribution")),use_container_width=True)
    with r: st.plotly_chart(chart(px.scatter(x,x="average_attendance",y="average_score",color="support_need_tier",hover_data=["student_id","class_grade"],title="Attendance vs overall score")),use_container_width=True)
    section("Attendance follow-up list")
    st.dataframe(x[x.attendance_flag][["student_id","student_name","class_grade","section","parent_phone","average_attendance","average_score","overall_trajectory","support_need_tier"]].sort_values("average_attendance"),use_container_width=True,hide_index=True)
    st.caption("Attendance records are inherited from the existing dataset where available. Parent phone values are synthetic.")

elif page=="Class & Section Insights":
    hero("Classroom performance","Compare academic outcomes across classes and sections.","COHORT INTELLIGENCE")
    metric1,metric2=st.columns(2)
    with metric1: st.plotly_chart(chart(px.bar(df.groupby("class_grade").agg(Students=("student_id","count"),Average=("average_score","mean")).reset_index(),x="class_grade",y="Average",text_auto=".1f",title="Average score by class")),use_container_width=True)
    with metric2:
        sec=df.groupby(["class_grade","section"]).average_score.mean().reset_index()
        st.plotly_chart(chart(px.bar(sec,x="class_grade",y="average_score",color="section",barmode="group",title="Class and section comparison")),use_container_width=True)
    section("Subject comparison by class")
    long=df.melt(id_vars=["class_grade","section"],value_vars=list(SUBJECT_COLS.values()),var_name="Subject",value_name="Score")
    long["Subject"]=long.Subject.map({v:k for k,v in SUBJECT_COLS.items()})
    st.plotly_chart(chart(px.line(long.groupby(["class_grade","Subject"]).Score.mean().reset_index(),x="class_grade",y="Score",color="Subject",markers=True)),use_container_width=True)
    st.dataframe(sec,use_container_width=True,hide_index=True)

elif page=="Report Cards":
    hero("Digital report cards","Generate an individual PDF report with subject scores and academic indicators.","STUDENT REPORTING")
    opts=df.student_id.astype(str).tolist()
    sid=st.selectbox("Select student",opts,format_func=lambda v:f"{v} · {df.loc[df.student_id.astype(str)==v,'student_name'].iloc[0]}")
    row=df[df.student_id.astype(str)==sid].iloc[0]
    a,b,c=st.columns(3); a.metric("Overall score",f"{row.average_score:.1f}%"); b.metric("Attendance",f"{row.average_attendance:.1f}%"); c.metric("Support",row.support_need_tier)
    st.dataframe(pd.DataFrame([{"Subject":s,"Score (%)":row[col]} for s,col in SUBJECT_COLS.items()]),use_container_width=True,hide_index=True)
    st.download_button("Download PDF report card",pdf_report(row),f"report_card_{sid}.pdf","application/pdf")
    st.caption("The PDF marks and parent phone are labelled as synthetic demonstration data.")

elif page=="Parent Follow-up":
    hero("Parent communication tracker","Record faculty follow-up activity. The demo phone numbers are not real and cannot be contacted.","STUDENT SUPPORT")
    sid=st.selectbox("Student",df.student_id.astype(str).tolist(),format_func=lambda v:f"{v} · {df.loc[df.student_id.astype(str)==v,'student_name'].iloc[0]}")
    row=df[df.student_id.astype(str)==sid].iloc[0]
    st.info(f"Demo contact number: {row.parent_phone} · SYNTHETIC — DO NOT CALL")
    with st.form("contact_log"):
        contact_date=st.date_input("Follow-up date",date.today())
        method=st.selectbox("Contact method",["Meeting at school","Phone call (simulation only)","Email (simulation only)","Message (simulation only)"])
        status=st.selectbox("Follow-up status",["Planned","Attempted","Completed","Reschedule required"])
        notes=st.text_area("Discussion / action notes",placeholder="Record only necessary academic follow-up notes.")
        submitted=st.form_submit_button("Save follow-up record")
    if submitted:
        os.makedirs("reports",exist_ok=True)
        path="reports/parent_contact_log.csv"
        item=pd.DataFrame([{"date":str(contact_date),"student_id":sid,"student_name":row.student_name,"method":method,"status":status,"notes":notes,"phone_synthetic":True}])
        if os.path.exists(path): item=pd.concat([pd.read_csv(path),item],ignore_index=True)
        item.to_csv(path,index=False)
        try:
            boto3.client("s3",region_name=REGION).put_object(Bucket=BUCKET,Key="reports/parent_contact_log.csv",Body=item.to_csv(index=False).encode(),ContentType="text/csv")
        except Exception as e: st.warning(f"Saved locally; S3 sync not available: {e}")
        st.success("Follow-up entry saved.")
    section("Communication history")
    path="reports/parent_contact_log.csv"
    if os.path.exists(path): st.dataframe(pd.read_csv(path),use_container_width=True,hide_index=True)
    else: st.info("No follow-up entries recorded yet.")

elif page=="Examination Comparison":
    hero("Examination comparison","Compare Unit Test, Mid Term and Final Exam scores by subject.","ASSESSMENT INTELLIGENCE")
    exams=["Unit Test","Mid Term","Final Exam"]
    rows=[]
    for exam in exams:
        for s in SUBJECTS:
            col=f"{exam.lower().replace(' ','_')}_{SUBJECT_COLS[s].replace('_score','')}"
            if col in df: rows.append({"Examination":exam,"Subject":s,"Average":df[col].mean()})
    ex=pd.DataFrame(rows)
    if len(ex):
        st.plotly_chart(chart(px.line(ex,x="Examination",y="Average",color="Subject",markers=True,title="Subject performance across examinations")),use_container_width=True)
        st.dataframe(ex,use_container_width=True,hide_index=True)
    else: st.info("Examination comparison data is not available.")
    st.caption("Examination scores are synthetic demo estimates generated from existing student averages.")

elif page=="Data & Responsible Use":
    hero("Data governance and model transparency","Understand the source, assumptions and safe use of the school analytics.","TRUST & RESPONSIBLE USE")
    st.metric("Records loaded",len(df))
    st.write(f"**Source:** {source}")
    st.write("**Existing data preserved:** student IDs, existing overall score, attendance and trajectory where available.")
    st.write("**Synthetic demo fields:** student names, class/section assignment, seven subject estimates, parent phone numbers and examination estimates.")
    st.write("**Support tiers:** transparent screening heuristic based on overall score, attendance, trajectory and lowest subject score.")
    st.warning("Synthetic subject marks are not actual examination results. Do not use them for real student grading, promotion, disciplinary decisions or parent contact.")
    st.markdown("**Responsible-use checklist**")
    st.markdown("- Restrict access to authorised school staff.\n- Replace demo phone numbers only with verified, consented school data.\n- Review all support flags with teachers.\n- Keep only data necessary for educational support.\n- Audit access and follow applicable school privacy policies.")
    st.download_button("Download enriched dataset",df.to_csv(index=False).encode(),"school_students.csv","text/csv")

st.divider()
st.caption("SCHOOL IQ · Streamlit + Amazon DynamoDB + Amazon S3 · Academic decision support only · Human review required")
