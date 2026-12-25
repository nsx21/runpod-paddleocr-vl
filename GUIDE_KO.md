# PaddleOCR-VL 1.8 로컬 검증 안내

이 브랜치의 실행 기준은 이 문서입니다. 기존 README와 .runpod 폴더는 1.6 원본 참고용입니다. master에 배포된 1.6은 변경하지 않았습니다.

## 1. 변경한 부분

- Dockerfile과 requirements.txt에서 CUDA 12.6.3, PaddlePaddle GPU 3.3.1을 유지하고 PaddleOCR 및 PaddleX를 3.8.0으로 고정합니다.
- handler.py는 모델을 워커 시작 시 한 번 준비합니다. 모델 다운로드 시간이 길면 초기화 제한도 확인하세요.
- PDF와 레이아웃을 한 장씩 처리합니다. predict_iter로 페이지가 반환될 때마다 시간을 기록합니다. GPU 메모리는 그 순간 Paddle이 할당한 양으로, 최고 사용량과 다릅니다.
- 기본 생성 한도는 512입니다. 긴 표가 잘리면 해당 페이지만 1024와 비교하세요. 한도를 낮추면 품질에 영향을 줄 수 있습니다.
- 1.6 노트북과 같은 input.image 또는 input.pdf에 Base64 데이터 URI를 넣습니다. 이전 실험용 pdf_base64 필드와 다릅니다. 입력 원문을 반복 전송하지 않도록 응답 source는 null로 설정합니다. 외부 URL에 HF 토큰을 보내지 않습니다.
- 120초마다 출력되는 Python 호출 스택은 진행 위치를 알려 주는 진단 정보입니다. 이 기능은 작업을 취소하지 않습니다.

## 2. 검증 순서

로컬에서 requests가 설치된 Python으로 실행합니다. 이 테스트는 가짜 모델을 사용합니다.

    python -m unittest test_vl18

아래 명령은 향후 Docker 및 NVIDIA GPU가 준비된 환경에서 실행하는 예입니다. 현재 실행하지 않았습니다. PowerShell에서 이 폴더에 테스트용 samples 폴더를 만들고 첫 장 PDF를 first.pdf, 전체 PDF를 document.pdf로 준비합니다.

    docker build -t paddle-vl:1.8 .
    docker run --rm --gpus all -v "${PWD}/samples:/samples:ro" paddle-vl:1.8 python -u pod_check.py /samples/first.pdf --tokens 512
    docker run --rm --gpus all -v "${PWD}/samples:/samples:ro" paddle-vl:1.8 python -u pod_check.py /samples/document.pdf --tokens 512

같은 GPU와 입력에서 한 번에 한 조건만 바꿉니다. model ready까지는 초기화 시간입니다. page=1부터 page=5까지 출력되는지 확인합니다. finished pages=5는 반환 수를 의미하며 표의 정확성을 보장하지 않습니다. 원본과 표의 마지막 행을 비교하세요. 종료 시각과 플랫폼의 작업 시작 시각, 작업 ID, 종료 이벤트를 함께 보관하세요.
