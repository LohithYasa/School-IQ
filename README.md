# 🎓 SCHOOL IQ – Smart School Academic Performance & Early Intervention Analytics

### An AWS-Powered School Academic Intelligence Platform

**Project Name:** School IQ  
**Project Domain:** Cloud Computing, Educational Analytics and Data Science  
**Cloud Platform:** Amazon Web Services (AWS)  
**Frontend:** Python Streamlit  
**Backend:** Python  
**Database:** Amazon DynamoDB  
**Storage:** Amazon S3  
**Deployment:** Amazon EC2  

---

## 1. Project Overview

School IQ is a cloud-based academic performance monitoring and early-intervention analytics platform designed for schools, particularly Classes 6 to 10.

The main objective of this project is to help teachers and school administrators monitor students' academic performance, identify learning difficulties, analyse attendance patterns and provide timely academic support.

The platform combines student performance information with AWS cloud services to provide a centralized academic monitoring system.

Teachers can view student performance, analyse subject-wise marks, monitor attendance, compare examination results and identify students who may require additional academic support.

School IQ aims to support data-driven educational decisions while maintaining student privacy and responsible data usage.

## 2. Project Objectives

- Monitor individual student academic performance.
- Analyse average marks across different subjects.
- Track student attendance and academic progress.
- Identify students who may need additional academic support.
- Compare performance across classes and sections.
- Visualize subject-wise performance using charts and heatmaps.
- Monitor examination performance across different examinations.
- Generate digital academic reports.
- Maintain student information in AWS cloud infrastructure.
- Support teachers in making informed academic decisions.
- Protect student information through responsible data handling.

## 3. Key Features

### 3.1 Student Academic Dashboard
- Centralized student performance overview.
- Total number of students.
- Average academic scores.
- Attendance statistics.
- Academic performance distribution.
- Student support-level overview.

### 3.2 Subject-Wise Performance Analysis

The system supports the following seven subjects:

1. Mathematics
2. Physics
3. Hindi
4. English
5. Chemistry
6. Social Studies
7. Science

Teachers can analyse individual student marks and identify subjects where additional attention may be required.

### 3.3 Academic Trajectory Analysis

Monitors student academic progress and identifies performance patterns such as:

- Improving
- Stable
- Declining

This helps teachers understand whether students are progressing academically.

### 3.4 Student Support Classification

Students are categorized into three support levels:

- **Low:** Students requiring routine academic monitoring.
- **Medium:** Students who may benefit from additional academic support.
- **High:** Students requiring priority faculty review.

These classifications are screening indicators and should always be reviewed by teachers before making decisions.

### 3.5 Attendance Intelligence

- Monitor student attendance percentages.
- Identify students with low attendance.
- Compare attendance across academic periods.
- Identify attendance patterns that may affect academic performance.

### 3.6 Subject Performance Heatmap

A visual representation of student performance across different subjects.

Teachers can identify:
- Strong-performing subjects.
- Subjects requiring improvement.
- Students with multiple academic difficulties.

### 3.7 Class and Section Comparison

Supports academic comparisons across school classes and sections.

The system is designed for Classes 6, 7, 8, 9 and 10.

### 3.8 Examination Comparison

Compare student performance across examinations such as:

- Unit Tests
- Mid-Term Examinations
- Final Examinations

This helps teachers understand changes in academic performance.

### 3.9 Digital Student Reports

The platform supports academic reporting to help teachers review individual student performance and academic progress.

### 3.10 Parent Contact Information

Student records include parent contact fields to support school communication.

**Important:** The currently generated parent phone numbers are synthetic demonstration values. They must be replaced with verified and authorized contact details before real-world communication.

---

## 4. AWS Cloud Architecture

School IQ uses the following AWS services:

| AWS Service | Purpose |
|---|---|
| Amazon EC2 | Hosts the School IQ application |
| Amazon S3 | Stores academic datasets and reports |
| Amazon DynamoDB | Stores student academic records |
| AWS IAM | Controls permissions and secure access |

### Architecture Workflow

1. Existing academic performance data is collected.
2. Python backend processes and enriches student records.
3. Academic information is stored in CSV files.
4. Processed datasets are uploaded to Amazon S3.
5. Student records are updated in Amazon DynamoDB.
6. Amazon EC2 hosts the Streamlit application.
7. Teachers access the dashboard through a web browser.
8. The dashboard retrieves available academic information from the configured data sources.

### AWS Configuration

- AWS Region: `ap-south-1`
- DynamoDB Table: `AcademicStudentAnalytics`
- DynamoDB Partition Key: `student_id`
- S3 Bucket: `academic-analytics-lohith-unique`

---

## 5. Technologies Used

| Technology | Application |
|---|---|
| Python | Backend development and data processing |
| Pandas | Dataset processing and analysis |
| NumPy | Numerical calculations |
| Streamlit | Interactive frontend |
| Plotly | Interactive charts and visualizations |
| Boto3 | AWS service integration |
| Amazon S3 | Cloud storage |
| Amazon DynamoDB | NoSQL database |
| Amazon EC2 | Application deployment |
| Linux | Cloud server environment |
| GitHub | Source code management |

---

## 6. Project Folder Structure

```text
School-IQ/
│
├── backend/
│   ├── __init__.py
│   └── school_data.py
│
├── frontend/
│   └── app.py
│
├── scripts/
│   └── upgrade_school_data.py
│
├── data/
│   └── school_students.csv
│
├── reports/
│   ├── school_students.csv
│   └── student_analytics.csv
│
├── requirements.txt
│
├── README.md
│
└── .gitignore
```

### Folder Explanation

**backend/**

Contains the backend Python modules responsible for processing academic information, generating school records and communicating with AWS services.

**frontend/**

Contains the Streamlit application that provides the interactive teacher dashboard.

**scripts/**

Contains scripts used to prepare and migrate existing academic records into the upgraded School IQ format.

**data/**

Stores the processed school student dataset.

**reports/**

Stores academic analytics datasets and generated reports.

**requirements.txt**

Contains the Python libraries required to execute the project.

**README.md**

Contains project documentation and execution instructions.

---

## 7. Prerequisites

Before executing the project, ensure that the following are available:

1. Python 3.10 or later.
2. pip package manager.
3. AWS account.
4. AWS EC2 instance running Amazon Linux.
5. AWS S3 bucket.
6. AWS DynamoDB table.
7. IAM role with the required AWS permissions.
8. SSH access to the EC2 instance.
9. Git installed (optional, for source-code management).

---

## 8. Installation and Execution

### Step 1: Download the Project

Clone the GitHub repository:

```bash
git clone https://github.com/LohithYasa/School-IQ.git
```

Move into the project directory:

```bash
cd School-IQ
```

### Step 2: Create a Python Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

Activate it on Linux:

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
```

Install all required packages:

```bash
pip install -r requirements.txt
```

**Note:** Use Python 3.10 or later for compatibility with newer ReportLab versions if PDF reporting dependencies are included.

### Step 4: Configure AWS Environment Variables

On Linux:

```bash
export AWS_REGION=ap-south-1
export DYNAMODB_TABLE=AcademicStudentAnalytics
export S3_BUCKET=academic-analytics-lohith-unique
```

On Windows Command Prompt:

```cmd
set AWS_REGION=ap-south-1
set DYNAMODB_TABLE=AcademicStudentAnalytics
set S3_BUCKET=academic-analytics-lohith-unique
```

### Step 5: Configure AWS Authentication

For EC2 deployment, attach an IAM role to the EC2 instance.

The role must have the permissions required for:

- Reading and updating DynamoDB student records.
- Reading and uploading objects to the required S3 locations.
- Listing the required S3 bucket objects.

Do not place AWS access keys or secret keys directly inside Python source files.

### Step 6: Prepare the School Dataset

Execute the backend data preparation script:

```bash
python scripts/upgrade_school_data.py
```

The script:

1. Loads the existing academic analytics dataset.
2. Identifies individual student records.
3. Generates school-specific demonstration attributes.
4. Creates subject-wise score fields.
5. Adds attendance and examination information.
6. Assigns class and section information.
7. Generates demonstration parent contact fields.
8. Calculates support-level indicators.
9. Saves the upgraded dataset locally.
10. Attempts to migrate the records into DynamoDB and upload the processed dataset to S3.

Expected local output files:

```text
data/school_students.csv
reports/school_students.csv
```

**Important:** The current upgrade script generates synthetic subject scores and parent phone values. These must not be interpreted as verified real student examination results or real parent contact information.

### Step 7: Verify AWS Data Storage

Check DynamoDB:

```bash
aws dynamodb scan \
--table-name AcademicStudentAnalytics \
--select COUNT \
--region ap-south-1
```

Check S3:

```bash
aws s3 ls \
s3://academic-analytics-lohith-unique/processed-data/ \
--region ap-south-1
```

Expected processed dataset:

```text
school_students.csv
```

If an AWS permission error occurs, check the IAM role attached to the EC2 instance.

### Step 8: Execute the Frontend

Navigate to the project directory:

```bash
cd School-IQ
```

Run the Streamlit application:

```bash
streamlit run frontend/app.py \
--server.address 0.0.0.0 \
--server.port 8501
```

The terminal should display that the Streamlit application is running.

Open the application using:

```text
http://YOUR_EC2_PUBLIC_IP:8501
```

Replace `YOUR_EC2_PUBLIC_IP` with the current public IPv4 address of your EC2 instance.

**AWS Security Group requirement:**

Allow inbound TCP traffic on port `8501` from your own public IP address for demonstration purposes.

Keep SSH port `22` restricted to authorized IP addresses.

For production deployment, use HTTPS through a properly configured reverse proxy rather than exposing the application directly over HTTP.

---

## 9. How to Use School IQ

After opening the application:

1. Access the School IQ dashboard.
2. Review the overall academic statistics.
3. Select the relevant student or class using the available filters.
4. Analyse subject-wise academic scores.
5. Review attendance information.
6. Check academic trajectory.
7. Identify the student support level.
8. Compare class and section performance.
9. Review examination comparisons.
10. Access the available student reports.

Teachers should use the displayed information as decision-support information rather than as an automatic replacement for professional academic judgement.

---

## 10. Dataset Information

The upgraded demonstration dataset was created from the existing Academic Performance Analytics project.

The existing source contained:

- 200 unique students.
- 1,200 monthly academic records.

The school upgrade script produces one enriched school record per student.

The upgraded demonstration dataset contains fields such as:

| Field | Description |
|---|---|
| student_id | Unique student identifier |
| student_name | Demonstration student name |
| class_grade | School class |
| section | Student section |
| parent_phone | Synthetic parent contact number |
| average_score | Overall academic score |
| average_attendance | Average attendance |
| overall_trajectory | Academic progress indicator |
| support_need_tier | Student support classification |
| mathematics_score | Mathematics score |
| physics_score | Physics score |
| hindi_score | Hindi score |
| english_score | English score |
| chemistry_score | Chemistry score |
| social_studies_score | Social Studies score |
| science_score | Science score |

Additional fields support attendance and examination comparisons.

**Dataset limitation:** The seven subject marks, class and section assignments, examination extensions and parent phone values are generated demonstration information. They are not verified school records. The original academic dataset's available aggregate performance and attendance indicators are used where supported.

---

## 11. Security and Privacy

School IQ is designed with privacy and responsible academic data handling in mind.

Important considerations:

- Use authorized student information only.
- Avoid exposing sensitive student details publicly.
- Restrict AWS permissions using IAM.
- Do not upload private credentials to GitHub.
- Protect parent contact information.
- Use synthetic information for demonstrations.
- Review support classifications before taking academic action.
- Do not use automated support classifications as the sole basis for decisions about students.

The project should be deployed with suitable authentication and access controls before being used with actual school records.

---

## 12. Troubleshooting

### Problem 1: AWS Access Denied

**Possible reason:** The EC2 IAM role does not have the required permissions.

**Solution:** Check the attached IAM policy for the required DynamoDB and S3 operations.

### Problem 2: Dataset Not Found

**Possible reason:** The source CSV is missing.

**Solution:** Check whether the file exists:

```bash
ls -lh reports/student_analytics.csv
```

Ensure the source dataset is available in the expected project location.

### Problem 3: Streamlit Command Not Found

**Solution:**

```bash
pip install streamlit
```

### Problem 4: ReportLab Import Error

**Possible reason:** The installed ReportLab version is incompatible with the Python version.

**Solution:** Use a Python 3.10 or later environment and reinstall the requirements.

### Problem 5: Website Not Opening

Check:

1. Whether the EC2 instance is running.
2. Whether Streamlit is running.
3. Whether the correct public IPv4 address is being used.
4. Whether TCP port 8501 is allowed in the EC2 Security Group.
5. Whether the application terminal displays any errors.

---

## 13. Future Enhancements

The following features can be added in future versions:

- Secure teacher and administrator login.
- Role-based access control.
- Direct student admission and data-entry forms.
- CSV and Excel student data import.
- Verified parent communication integration.
- SMS and email notifications.
- Automated report card generation.
- Academic performance prediction using machine learning.
- More detailed attendance analysis.
- Academic year and term comparisons.
- School-wide performance benchmarking.
- Secure audit logs and activity tracking.

---

## 14. Conclusion

School IQ demonstrates how cloud computing and academic analytics can be combined to improve school-level student performance monitoring.

By integrating Python, Streamlit, Amazon EC2, Amazon S3 and Amazon DynamoDB, the project provides a centralized platform for analysing academic performance and identifying students who may benefit from additional support.

The platform aims to help teachers make informed decisions, improve academic monitoring and encourage timely educational intervention.

**School IQ – Making School Academic Monitoring Smarter, Simpler and More Effective.**

---

## 15. Project Information

**Project:** School IQ  
**Developer:** Yasa Lohith  
**GitHub:** https://github.com/LohithYasa  
**Domain:** Educational Analytics and Cloud Computing  
**Cloud Provider:** Amazon Web Services  
**Application Type:** Cloud-Based Academic Intelligence Dashboard  

