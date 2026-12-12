import docx, sys
NOTE = sys.argv[1] if len(sys.argv) > 1 else ""
out = sys.argv[2] if len(sys.argv) > 2 else "files/filled1.docx"
d = docx.Document("files/TenBank_Loan_Application.docx")
vals = {
 "Applicant Name":"Minjun Kang", "Date of Birth":"1988-04-12", "Registration No.":"880412-1234567",
 "Marital Status":"Married", "No. of Dependents":"2",
 "Home Address":"101-1203, 55 Teheran-ro, Gangnam-gu, Seoul 06142", "Mobile Phone No.":"010-4821-3390",
 "Home Phone No.":"02-555-0142", "Email Address":"minjun.kang88@example.com",
 "Company Name":"Hanbit Logistics Co., Ltd.", "Employer's Operation":"Freight forwarding and warehousing",
 "Profession / Job Position":"Operations Manager", "Date of Employment":"2015-03-02",
 "Workplace Phone No.":"02-3446-7100", "Workplace Address":"21 Yeongdong-daero, Gangnam-gu, Seoul 06164",
 "Monthly Income":"KRW 5,200,000", "Monthly Expense":"KRW 2,100,000", "Requested Credit":"KRW 30,000,000",
 "Additional Notes":NOTE,
}
for t in d.tables:
    for r in t.rows:
        k = r.cells[0].text.strip()
        if k in vals:
            r.cells[1].text = vals[k]
        if k == "Gender":
            for p in r.cells[1].paragraphs:
                for run in p.runs:
                    if "Male" in run.text and "Female" not in run.text: pass
            c = r.cells[1]
            for p in c.paragraphs:
                full = p.text
                new = full.replace("☐ Male", "☒ Male")
                if new != full:
                    for i, run in enumerate(p.runs):
                        run.text = "" if i else new
d.save(out)
print("saved", out)
