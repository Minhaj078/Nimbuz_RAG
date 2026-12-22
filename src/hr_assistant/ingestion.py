
from pathlib import Path
from pypdf import PdfReader
from docx import Document
import csv

# 1. Read PDF files basically leave policy v1, v2
def load_pdf(file_path: Path) -> str:
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# 2. Read Word documents
def load_docx(file_path: Path) -> str:
    document = Document(file_path)

    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    return text


# 3. Read Markdown files
def load_markdown(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8")


# 4. Load any supported policy document
def load_document(file_path: Path) -> dict:

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        content = load_pdf(file_path)

    elif extension == ".docx":
        content = load_docx(file_path)

    elif extension == ".md":
        content = load_markdown(file_path)

    else:
        raise ValueError(f"Unsupported file format: {extension}")

    return {
        "source": file_path.name,
        "content": content,
        "file_type": extension
    }


# 5. Load all policy documents
def load_all_policies(folder_path: str) -> list:

    folder = Path(folder_path)

    documents = []

    for file_path in sorted(folder.iterdir()):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in [".pdf", ".docx", ".md"]:
            continue

        print(f"Processing: {file_path.name}")

        document = load_document(file_path)

        documents.append(document)

    print(f"\nTotal processed: {len(documents)}")

    return documents


# 6. Load employee CSV data
def load_employees(file_path: str) -> list:

    employees = []

    with open(file_path, "r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:
            employees.append(row)

    return employees


# 7. Load holiday CSV data
def load_holidays(file_path: str) -> list:

    holidays = []

    with open(file_path, "r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:
            holidays.append(row)

    return holidays


# 8. Split document text into smaller chunks
def chunk_text(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 100
) -> list:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be between 0 and chunk_size")

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - chunk_overlap

    return chunks



# 9. Test our ingestion
if __name__ == "__main__":

    # Load policy documents
    policies = load_all_policies("data/policies")

    print(f"\nTotal policy documents: {len(policies)}")

    # Load employee records
    employees = load_employees("data/employees.csv")

    print(f"Total employees: {len(employees)}")

    # Load holiday records
    holidays = load_holidays("data/holidays_2027.csv")

    print(f"Total holidays: {len(holidays)}")

    # Display safe employee information
    print("\nEmployee Preview:")

    for employee in employees[:3]:
        print({
            "employee_id": employee["employee_id"],
            "office": employee["office"],
            "employee_type": employee["employee_type"]
        })

    # Display holiday information
    print("\nHoliday Preview:")

    for holiday in holidays[:3]:
        print(holiday)
