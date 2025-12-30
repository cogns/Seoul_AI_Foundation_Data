import os
import fitz
from langchain_core.documents import Document
from llama_parse import ResultType
from typing import List

def loader_files(input_dir: str) -> List[str]:
    pdf_files = []
    for root, _, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(root, file))
    return pdf_files

def split_pdf(input_path:str, output_dir:str, batch_size:int):
    os.makedirs(output_dir, exist_ok=True)

    # Open input_pdf
    input_pdf = fitz.open(input_path)
    num_pages = len(input_pdf)
    print(f"Total number of pages: {num_pages}")

    # Split input_pdf
    for start_page in range(0, num_pages, batch_size):
        end_page = min(start_page + batch_size, num_pages) - 1
 
        # Write output_pdf to file
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_filename = f"{base_name}_{start_page}_{end_page}.pdf"
        output_file_path = os.path.join(output_dir, output_filename)
        
        print(f"Saving: {output_file_path}")
        with fitz.open() as output_pdf:
            output_pdf.insert_pdf(input_pdf, from_page=start_page, to_page=end_page)
            output_pdf.save(output_file_path)

    # Close input_pdf
    input_pdf.close()
    return loader_files(output_dir)


def save_docs_to_files(docs:List[Document], output_dir:str, file_type:str="html", prefix="page"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    if file_type == "markdown":
        file_type = "md"
    elif file_type == "text":
        file_type = "txt"

    for i, doc in enumerate(docs):
        file_path = os.path.join(output_dir, f"{prefix}_{i}.{file_type}")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(doc.page_content)
        print(f"Saved: {file_path}")

def get_enum_by_value(value: str) -> ResultType:
    # Enum 멤버들의 값(value)만을 사용하여 해당하는 Enum 항목 찾기
    for item in ResultType:
        if item.value == value:
            return item
    raise ValueError(f"Invalid value: {value}")

