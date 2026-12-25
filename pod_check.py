"""Pod에서 실행 예: python pod_check.py /workspace/1209.pdf"""
import argparse
import logging
import signal
import sys
import faulthandler
import time
import handler

log = logging.getLogger("pod-check")


def stopped(number, frame):
    # 운영체제의 종료 요청을 받은 시각과 당시 실행 위치를 남깁니다.
    log.error("SIGTERM received")
    faulthandler.dump_traceback()
    sys.exit(143)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--tokens", type=int, default=512)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, stopped)
    faulthandler.enable()
    # C++ 호출이 길어져도 운영체제 신호 수신 시 즉시 스택을 출력합니다.
    faulthandler.register(signal.SIGTERM, chain=True)
    start = time.monotonic()
    handler.initialize_pipeline()
    log.info("model ready in %.2fs", time.monotonic() - start)
    count = 0
    for page in handler.trace_pages(args.file, args.tokens, handler.parse_tasks("auto")):
        count += 1
    if not count:
        raise RuntimeError("No OCR pages returned")
    log.info("finished pages=%d seconds=%.2f", count, time.monotonic() - start)
