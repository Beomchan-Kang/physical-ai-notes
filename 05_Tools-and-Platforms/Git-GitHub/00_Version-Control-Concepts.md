---
title: 버전 관리 시스템(VCS)이란?
aliases: [Version Control System, VCS, 형상 관리]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 01. Version Control System]
updated: 2026-11-28
---

# 버전 관리 시스템 (Version Control System, VCS)

## 한 줄 정의
소스 코드와 그 **변경 이력(History)**을 함께 저장해서, 협업·작업 추적·복구를 할 수 있게 해 주는 시스템이다.
형상 관리 시스템(Configuration Management System)이라고도 부른다.

> **VCS = Source Data + History**

## 왜 필요한가?
프로젝트 개발에서는 다음이 필요하다.
- 하나의 프로젝트를 **여러 명이 동시에** 개발한다.
- 문제가 생기면 전후 상황을 파악하고 **특정 시점의 버전으로 되돌아갈** 수 있어야 한다.
- 소스가 **버전별로** 관리되어야 한다.
- 여러 개발 시스템(빌드, 배포, 테스트)과 연동되어야 한다.

## VCS의 3세대

| 종류 | 구조 | 장점 | 한계 | 예 |
|---|---|---|---|---|
| **Local VCS** | 내 컴퓨터 안에서만 버전 관리 | 간단함 | 하드디스크가 고장 나면 전체 코드가 사라짐. 협업이 어려움. | RCS |
| **Centralized VCS (CVCS)** | 중앙 서버 하나에 모든 이력 저장 | 협업 가능 | commit이 곧바로 서버에 반영돼 다른 사람에게 버그를 퍼뜨릴 수 있음. 인터넷이 끊기면 작업 불가. 나만의 이력을 가질 수 없음. | CVS, SVN |
| **Distributed VCS (DVCS)** | 모든 사람이 전체 이력을 가진 개인 저장소를 가짐 | commit은 내 저장소에만 적용(남에게 영향 없음). 원하는 때 push로 공유. 오프라인 작업 가능. 나만의 이력 보유. | 개념이 조금 더 복잡함 | **Git**, Mercurial |

```
Local VCS          Centralized VCS              Distributed VCS
[내 PC]            [중앙 서버]                  [원격 저장소 (GitHub)]
  └ 이력            ↑commit ↓checkout           ↑push ↓pull   ↑push ↓pull
                  [PC A] [PC B]               [PC A: 전체 이력] [PC B: 전체 이력]
                                                └ commit은 로컬에서
```

## 간단한 역사
- **CVS** (1980년대): 초기 형상 관리 도구. commit 중 오류가 나도 롤백이 안 되는 등의 문제가 있어 SVN으로 대체됨.
- **SVN (Subversion)** (2000년대): 지금도 일부에서 사용. https://subversion.apache.org/
- **Git** (2005): SVN보다 빠르고 기능이 많음. https://git-scm.com/
- **현재**: 대부분의 기업과 오픈소스가 Git을 쓴다. Isaac Lab, ROS 2, MuJoCo 등도 모두 Git(GitHub)으로 관리된다.

## 연결된 개념
- 다음에 볼 것: [[01_Git-Basics]], [[02_GitHub-Basics]]
