import logging
import time

def setup_logging(log_file: str):
    """공통 로깅 설정: 지정된 로그 파일 및 콘솔에 로그 기록"""
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    stream_handler = logging.StreamHandler()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[file_handler, stream_handler]
    )

def log_resource_usage(start_time, start_cpu, start_mem, process, file_path: str, tool_name: str):
    """CPU, 메모리, 시간 사용량 로깅"""
    end_time = time.time()
    end_cpu = process.cpu_times()
    end_mem = process.memory_info().rss

    elapsed_time = end_time - start_time
    cpu_user = end_cpu.user - start_cpu.user
    cpu_system = end_cpu.system - start_cpu.system
    mem_used = (end_mem - start_mem) / (1024 * 1024)

    logging.info(
        f"{tool_name} Parsed {file_path} | Time: {elapsed_time:.2f}s | "
        f"CPU(user): {cpu_user:.2f}s | CPU(system): {cpu_system:.2f}s | "
        f"Memory Δ: {mem_used:.2f}MB"
    )