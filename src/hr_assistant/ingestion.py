
from pathlib import Path
from pypdf import PdfReader
from docx import Document
import csv, re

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


def extract_sections(document: dict) -> list:
    sections = []

    current_section = "Introduction"
    current_content = []

    for line in document["content"].splitlines():

        line = line.strip()

        if not line:
            continue

        # Detect Markdown headings
        is_heading = line.startswith("#")

        # Detect numbered section headings
        if not is_heading:
            is_heading = bool(
                re.match(r"^\d+(?:\.\d+)*\.\s+[A-Z]", line)
                and len(line) <= 70
                and not line.endswith((".", "!", "?"))
            )

        if is_heading:

            # Save previous section
            if current_content:
                sections.append({
                    "section": current_section,
                    "content": "\n".join(current_content)
                })

            current_section = line.lstrip("#").strip()
            current_content = []

        else:
            current_content.append(line)

    # Save the final section
    if current_content:
        sections.append({
            "section": current_section,
            "content": "\n".join(current_content)
        })

    return sections

def extract_document_metadata(document: dict) -> dict:
    content = document["content"]

    # Extract policy version
    version_match = re.search(
        r"Version\s+([\d.]+)",
        content,
        re.IGNORECASE
    )

    # Extract effective date
    date_match = re.search(
    r"Effective\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})",
    content,
    re.IGNORECASE
    )

    metadata = {
        "source": document["source"],
        "file_type": document["file_type"],
        "version": version_match.group(1) if version_match else None,
        "effective_date": date_match.group(1) if date_match else None
    }

    return metadata


def get_scope_metadata(source: str) -> dict:
    scope_mapping = {
        "Leave_Policy_v1_2025.pdf": {
            "office": "all",
            "employee_type": "permanent",
            "status": "superseded"
        },
        "Leave_Policy_v2_2027.pdf": {
            "office": ["Chennai", "Bengaluru"],
            "employee_type": ["full_time", "intern"],
            "status": "active"
        },
        "Work_From_Home_Policy.docx": {
            "office": ["Chennai", "Bengaluru"],
            "employee_type": ["full_time", "intern"],
            "status": "active"
        },
        "Travel_and_Expense_Policy.docx": {
            "office": "all",
            "employee_type": "all",
            "status": "active"
        },
        "Code_of_Conduct.md": {
            "office": None,
            "employee_type": None,
            "status": "active"
        },
        "Probation_and_Onboarding.md": {
            "office": None,
            "employee_type": ["full_time", "intern"],
            "status": "active"
        }
    }

    return scope_mapping.get(source, {
        "office": None,
        "employee_type": None,
        "status": "active"
    })


def create_chunks_with_metadata(document: dict) -> list:
    sections = extract_sections(document)

    document_metadata = extract_document_metadata(document)

    # Get office and employee-type scope
    scope_metadata = get_scope_metadata(document["source"])

    results = []
    chunk_index = 0

    for section in sections:
        chunks = chunk_text(section["content"])

        for chunk in chunks:
            chunk_data = {
                "content": chunk,
                "metadata": {
                    **document_metadata,
                    **scope_metadata,
                    "section": section["section"],
                    "chunk_index": chunk_index
                }
            }

            results.append(chunk_data)
            chunk_index += 1

    return results

# 9. Test our ingestion
if __name__ == "__main__":

    # Load policy documents
    policies = load_all_policies("data/policies")

    # print(f"\nTotal policy documents: {len(policies)}")

    # # Load employee records
    # employees = load_employees("data/employees.csv")

    # print(f"Total employees: {len(employees)}")

    # # Load holiday records
    # holidays = load_holidays("data/holidays_2027.csv")

    # print(f"Total holidays: {len(holidays)}")

    # # Display safe employee information
    # print("\nEmployee Preview:")

    # for employee in employees[:3]:
    #     print({
    #         "employee_id": employee["employee_id"],
    #         "office": employee["office"],
    #         "employee_type": employee["employee_type"]
    #     })

    # # Display holiday information
    # print("\nHoliday Preview:")

    # for holiday in holidays[:3]:
    #     print(holiday)
    
    # print("\nCHUNKING TEST")

    # policy = policies[0]

    # chunks = chunk_text(
    #     policy["content"],
    #     chunk_size=800,
    #     chunk_overlap=100
    # )

    # print("Document:", policy["source"])
    # print("Total chunks:", len(chunks))

    # for index, chunk in enumerate(chunks):
    #     print(f"\nChunk {index + 1}")
    #     print("Characters:", len(chunk))
    #     print("Content:", chunk[:150])
    

    # print("\nALL POLICY DOCUMENTS CHUNKING TEST")

    # all_chunks = []

    # for policy in policies:
    #     chunks = create_chunks_with_metadata(policy)
    #     all_chunks.extend(chunks)

    #     print(f"\nDocument: {policy['source']}")
    #     print(f"Total chunks: {len(chunks)}")

    #     if chunks:
    #         print("Sample metadata:", chunks[0]["metadata"])

    # print("\n" + "=" * 50)
    # print("TOTAL DOCUMENTS:", len(policies))
    # print("TOTAL CHUNKS:", len(all_chunks))
    # print("=" * 50)


    print("\nFINAL SCOPE METADATA TEST")

    policy = policies[2]

    chunks = create_chunks_with_metadata(policy)

    for chunk in chunks[:3]:
        print("\nMetadata:", chunk["metadata"])
        print("-" * 50)

    # print("\nSECTION EXTRACTION TEST")

    # policy = policies[2]  # Leave Policy v2

    sections = extract_sections(policy)

    # print("Document:", policy["source"])
    # print("Total sections:", len(sections))

    for section in sections:

        print("\nSection:", section["section"])
        print("Content:", section["content"][:200])
        print("-" * 50)

    # print("\nDOCUMENT METADATA TEST")

    # policy = policies[2]

    # metadata = extract_document_metadata(policy)

    # print(metadata)