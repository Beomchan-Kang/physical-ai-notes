# 08. Projects & Labs — 실습 기록

직접 해 본 실습: 목표 → 환경 → 과정 → 결과 → 회고. 코드·스크린샷 링크 포함.

| 날짜 | 실습 | 내용 |
|---|---|---|
| 2026-11-30 | [OmniGraph로 Nova Carter 구동하기](2026-11-30_Nova-Carter-OmniGraph-ROS2.md) | ROS 2 통신 개념, 터미널 명령, Action Graph 노드 11개·선 13개, teleop 운전, 문제 해결 |
| 2026-12-01 | [사람을 보면 느려지고 멈추는 로봇](2026-12-01_Person-Aware-Speed-Control/README.md) | 교재 6-5 '해 볼 것': 사람 비율 → `/speed_hint`(GO/SLOW/STOP) → `/cmd_vel` 자동 감속·정지. 터미널 초보 가이드, 줄별 코드 설명, 히스테리시스·정지 거리 등 개념, GPU 없이 연습(가짜 세계), 실제 오류와 해결 |
| 2026-12-02 | [7일차: HIL · 합성 데이터(SDG) · YOLO 미세조정](2026-12-02_Day07-HIL-and-SDG.md) | PC 두 대 HIL(진단 노드, CPU 제한 실험), Replicator 팔레트잭 데이터 생성, KITTI→YOLO, mAP·LOCO 검증, 공식 과정과 다른 점 (7-1~7-6) |
| 2026-12-02 | [공식처럼 5000장으로 학습하기](2026-12-02_Day07-SDG-5000/README.md) | 공식 SDG 스크립트를 Isaac Sim 5.1용으로 옮김(병원·사무실 방해물, 바닥·벽 재질 랜덤화), 2000+2000+1000장 생성 → YOLO11n 학습 → 600장 모델과 교차 비교 · LOCO 오탐 확인 |
| 2026-12-02 | [7일차 용어 사전](2026-12-02_Day07-Terms.md) | Jetson·SSH·네트워크·ROS 2 설정·/diagnostics·NITROS·Replicator·SDG·KITTI/YOLO 형식·미세조정·mAP·LOCO 등 약 100개, 헷갈리는 짝 정리 |
| 2026-12-03 | [8일차: Kit App Streaming](2026-12-03_Day08-Kit-App-Streaming.md) | USD Viewer 앱 만들기·빌드·실행, 브라우저 스트리밍(WebRTC), 웹↔Kit 커스텀 메시지(색 바꾸기·센서 시뮬레이터), 컨테이너 패키징, OKAS(Kubernetes) 구조 (8-1~8-5) |
| 2026-12-03 | [8일차 용어 사전](2026-12-03_Day08-Terms.md) | Kit·확장·.kit, WebRTC·포트, Node.js·npm·Vite·React, JSON·메시지 버스, 재질(MDL), 컨테이너, Kubernetes·OKAS 등 약 130개 |
