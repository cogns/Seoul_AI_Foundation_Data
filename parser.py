import os
import logging
import time
import psutil
import fitz

from typing import Literal, List, Callable
from langchain_upstage import UpstageDocumentParseLoader
from llama_parse import LlamaParse

from load_config import UPSTAGE_API_KEY, LLAMA_MY_API_KEY, OPENAI_API_KEY
from utils import get_enum_by_value, split_pdf, save_docs_to_files, loader_files
from logger import setup_logging, log_resource_usage


def measure_and_log_resources(func: Callable, file_path: str, parser_name: str):
    process = psutil.Process()
    cpu_start = process.cpu_times()
    mem_start = process.memory_info().rss
    time_start = time.time()

    result = func()

    log_resource_usage(
      time_start,
      cpu_start,
      mem_start,
      process, 
      file_path,
      parser_name
    )
    return result


def parse_and_save_docs(
    parser_name: str,
    file_path: str,
    result_dir: str,
    parse_func: Callable,
    output_type: str,
):
    logging.info(f"[{parser_name}] Start Parsing: {file_path}")

    def _parse():
        doc_list = parse_func(file_path)
        prefix = os.path.splitext(os.path.basename(file_path))[0]

        for i, doc in enumerate(doc_list):
            file_path_md = os.path.join(result_dir, f"{prefix}_part_{i+1}.md")
            with open(file_path_md, "w", encoding="utf-8") as f:
                f.write(doc.text)
            logging.info(f"[{parser_name}] Saved: {file_path_md}")

    measure_and_log_resources(_parse, file_path=file_path, parser_name=parser_name)


def parse_with_upstage(
        
    pdf_files: List[str],
    max_pages: int,
    output_type: Literal["html", "markdown", "text"],
    split_mode: Literal["none", "page", "element"],
    output_root: str = "./output",
    ocr_mode: Literal["auto", "force"] = "auto",
):
    parser_name="Upstage"

    for pdf_path in pdf_files:
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]        
        result_dir = os.path.join(output_root, f"upstage/{base_name}_{output_type}")

        input_pdf = fitz.open(pdf_path)
        num_pages = len(input_pdf)
        print(f"Total number of pages: {num_pages}")

        # 총 페이지 수가 max_pages 초과이면 문서 분할
        if num_pages > max_pages:
            input_files = split_pdf(pdf_path, result_dir, max_pages)
        else:
            input_files = [pdf_path]
        os.makedirs(result_dir, exist_ok=True)

        for file_path in input_files:
            def _parse():
                logging.info(f"[{parser_name}] Start Parsing: {file_path}")

                loader = UpstageDocumentParseLoader(
                    file_path=file_path,
                    split=split_mode,
                    output_format=output_type,
                    ocr=ocr_mode,
                    api_key=UPSTAGE_API_KEY
                )
                docs = loader.load()
                prefix = os.path.splitext(os.path.basename(file_path))[0]
                save_docs_to_files(docs=docs, output_dir=result_dir, file_type=output_type, prefix=prefix)

            measure_and_log_resources(_parse, file_path=file_path, parser_name=parser_name)

    logging.info("[Upstage] 전체 문서 파싱 완료")


def parse_with_llama_base(
    pdf_files: List[str],
    output_type: str,
    output_root: str,
    parser_name: str,
    use_multimodal: bool = False
):
    for file_path in pdf_files:
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        folder_name = "llama_multimodal" if use_multimodal else "llama"
        result_dir = os.path.join(output_root, f"{folder_name}/{base_name}_{output_type}")
        os.makedirs(result_dir, exist_ok=True)

        parser = LlamaParse(
            api_key=LLAMA_MY_API_KEY,
            result_type=get_enum_by_value(output_type),
            disable_ocr=False,
            take_screenshot=True,
            language="ko",
            do_not_unroll_columns=True,
            skip_diagonal_text=True,
            verbose=True,
            use_vendor_multimodal_model=use_multimodal,
            vendor_multimodal_api_key=OPENAI_API_KEY if use_multimodal else None,
            vendor_multimodal_model_name="openai-gpt4o" if use_multimodal else None,
            page_prefix="`START OF PAGE: {pageNumber}`\n",
            page_suffix="\n`END OF PAGE: {pageNumber}`",
            page_header_prefix="`[PAGE Header]`",
            page_header_suffix="`[/PAGE Header]`",
            page_footer_prefix="`[PAGE Footer]`",
            page_footer_suffix="`[/PAGE Footer]`",
            page_separator="\n\n---------- {pageNumber} ------------\n\n",
            preserve_layout_alignment_across_pages=True
        )

        parse_and_save_docs(
            parser_name=parser_name,
            file_path=file_path,
            result_dir=result_dir,
            parse_func=parser.load_data,
            output_type=output_type
        )

    logging.info(f"[{parser_name}] 전체 문서 파싱 완료")


def parse_with_llama(*args, **kwargs):
    parse_with_llama_base(*args, parser_name="Llama", use_multimodal=False, **kwargs)

def parse_with_llama_multimodal(*args, **kwargs):
    parse_with_llama_base(*args, parser_name="Llama Multimodal", use_multimodal=True, **kwargs)

# 실행 예시
if __name__ == "__main__":
    input_dir = "./data"
    max_pages = 100
    output_type = "markdown"
    output_root = "./output"

    pdf_files = loader_files(input_dir)  # directory 내 모든 pdf 파일 load
    setup_logging("parse.log") # log 파일명 정의

    parse_with_upstage(
        pdf_files=pdf_files,
        max_pages=max_pages,
        output_type=output_type,
        output_root=output_root,
        ocr_mode="force",
        split_mode="none",
    )

    parse_with_llama(
        pdf_files=pdf_files,
        output_type=output_type,
        output_root=output_root,
    )

    parse_with_llama_multimodal(
        pdf_files=pdf_files,
        output_type=output_type,
        output_root=output_root,
    )
