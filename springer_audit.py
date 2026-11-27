"""
springer_audit.py — Full Springer Earth Science Informatics compliance audit
Checks REVISED_MANUSCRIPT.pdf, paper/research_paper.pdf, REVISED_MANUSCRIPT.docx,
paper/cover_letter.pdf, and paper/springer_manuscript.tex.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.abspath(__file__))


def read_pdf_text(path):
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages), len(pdf.pages)
    except ImportError:
        pass
    import PyPDF2
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        return "\n".join(page.extract_text() or "" for page in reader.pages), len(reader.pages)


def read_docx_info(path):
    from docx import Document
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for tbl in doc.tables:
        for row in tbl.rows:
            parts.append(" | ".join(c.text for c in row.cells))
    return "\n".join(parts), len(doc.tables), len(doc.inline_shapes)


PASS = "[PASS]"
FAIL = "[FAIL]"
results = []


def check(label, condition, detail=""):
    status = PASS if condition else FAIL
    msg = f"{status} {label}"
    if detail and not condition:
        msg += f"\n       Detail: {detail}"
    results.append((condition, msg))
    print(msg)


pdf_path = os.path.join(REPO, "REVISED_MANUSCRIPT.pdf")
rp_path = os.path.join(REPO, "paper", "research_paper.pdf")
docx_path = os.path.join(REPO, "REVISED_MANUSCRIPT.docx")
cl_path = os.path.join(REPO, "paper", "cover_letter.pdf")
tex_path = os.path.join(REPO, "paper", "springer_manuscript.tex")
bib_path = os.path.join(REPO, "references.bib")

pdf_text, pdf_pages = read_pdf_text(pdf_path)
docx_text, docx_tables, docx_imgs = read_docx_info(docx_path)
cl_text, cl_pages = read_pdf_text(cl_path)
with open(tex_path, encoding="utf-8") as f:
    tex_text = f.read()
with open(bib_path, encoding="utf-8") as f:
    bib_text = f.read()

print("=" * 70)
print("SPRINGER EARTH SCIENCE INFORMATICS — COMPLIANCE AUDIT")
print("=" * 70)

print("\n--- 1. Venue Header & Parity ---")
check("PDF contains 'EARTH SCIENCE INFORMATICS'", "EARTH SCIENCE INFORMATICS" in pdf_text.upper())
check("PDF does NOT contain 'IEEE JSTARS'", "IEEE JSTARS" not in pdf_text.upper())
check("paper/research_paper.pdf byte-identical to REVISED_MANUSCRIPT.pdf",
      open(pdf_path, "rb").read() == open(rp_path, "rb").read())
check("DOCX contains 'Earth Science Informatics'", "Earth Science Informatics" in docx_text)
check(f"DOCX embeds 6 tables & 8 figures ({docx_tables} tables, {docx_imgs} imgs)",
      docx_tables == 6 and docx_imgs == 8)
check("Cover letter addressed to Earth Science Informatics", "Earth Science Informatics" in cl_text)
check("Cover letter includes prior preprint DOI", "10.22541/essoar.15011075/v1" in cl_text)

print("\n--- 2. Author & ORCID ---")
for label, txt in [("PDF", pdf_text), ("DOCX", docx_text), ("Cover Letter", cl_text), ("TeX", tex_text)]:
    check(f"{label} contains author name & ORCID", "Omar" in txt and "0009-0008-1905-7628" in txt)

print("\n--- 3. Keywords Format (semicolons, 4-6) ---")
kw_match = re.search(r"Keywords[:\s]+(.+?)(?:\n|$)", pdf_text)
if kw_match:
    kw_line = kw_match.group(1)
    kw_count = len([k.strip() for k in kw_line.split(";") if k.strip()])
    check(f"PDF keywords use semicolons & have 4-6 items ({kw_count})", ";" in kw_line and 4 <= kw_count <= 6, kw_line)
else:
    check("PDF keywords found", False)

tex_kw = re.search(r"\\keywords\{([^}]+)\}", tex_text)
if tex_kw:
    kw_c2 = len([k.strip() for k in tex_kw.group(1).split(";") if k.strip()])
    check(f"TeX \\keywords use semicolons & have 4-6 items ({kw_c2})", ";" in tex_kw.group(1) and 4 <= kw_c2 <= 6, tex_kw.group(1))
else:
    check("TeX \\keywords found", False)

print("\n--- 4. Abstract Length (150-250 words) ---")
abs_pdf = re.search(r"ABSTRACT\n(.+?)\nKeywords:", pdf_text, re.DOTALL)
w_pdf = len(abs_pdf.group(1).split()) if abs_pdf else 0
check(f"PDF abstract 150-250 words ({w_pdf} words)", 150 <= w_pdf <= 250)

abs_tex = re.search(r"\\abstract\{(.+?)\n\}", tex_text, re.DOTALL)
w_tex = len(abs_tex.group(1).split()) if abs_tex else 0
check(f"TeX abstract 150-250 words ({w_tex} words)", 150 <= w_tex <= 250)

print("\n--- 5. Springer Declarations & Provenance ---")
for label, term in [
    ("Funding", "Funding"),
    ("Competing Interests", "Competing Interest"),
    ("Author Contributions", "Author Contribution"),
    ("Data Availability", "Data Availability"),
    ("Code Availability", "Code Availability"),
    ("Generative AI", "Generative AI"),
    ("Prior Preprint", "essoar.15011075"),
    ("Zippenfenig", "Zippenfenig"),
    ("Copernicus", "Copernicus"),
    ("CC BY 4.0", "CC BY 4.0"),
    ("Open-Meteo", "Open-Meteo"),
]:
    check(f"PDF contains '{label}'", term.lower() in pdf_text.lower())

print("\n--- 6. References & TeX Hygiene ---")
missing_refs = [i for i in range(1, 29) if f"[{i}]" not in pdf_text]
check("All 28 reference numbers [1]-[28] present in PDF", len(missing_refs) == 0, f"Missing: {missing_refs}")

cites = {k.strip() for c in re.findall(r"\\cite\{([^}]+)\}", tex_text) for k in c.split(",")}
bibs = set(re.findall(r"@\w+\{([^,]+),", bib_text))
check("All 28 BibTeX keys cited in TeX & defined in references.bib",
      len(cites) == 28 and cites == bibs, f"missing={cites - bibs}, unused={bibs - cites}")
check("TeX has no literal Markdown bold '**'", "**" not in tex_text)

print("\n--- 7. Banned / Stale Terms ---")
for b in ["V = 1.0", "centroid_validation.csv", "IEEE PSPB", "JSTARS", "pending peer review"]:
    check(f"PDF & TeX do NOT contain '{b}'", (b not in pdf_text) and (b not in tex_text))

print("\n--- 8. Output Deliverables ---")
for label, path, min_kb in [
    ("REVISED_MANUSCRIPT.pdf", pdf_path, 500),
    ("paper/research_paper.pdf", rp_path, 500),
    ("REVISED_MANUSCRIPT.docx", docx_path, 500),
    ("paper/cover_letter.pdf", cl_path, 2),
]:
    kb = os.path.getsize(path) / 1024 if os.path.exists(path) else 0
    check(f"{label} present ({kb:.1f} KB)", kb >= min_kb)

print("\n" + "=" * 70)
passed = sum(1 for ok, _ in results if ok)
failed = sum(1 for ok, _ in results if not ok)
print(f"RESULT: {passed} PASSED  |  {failed} FAILED")
print("=" * 70)
sys.exit(1 if failed else 0)
