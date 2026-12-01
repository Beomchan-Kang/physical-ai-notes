#!/usr/bin/env python3
"""
reason_critic.py — Cosmos Reason 2 를 '판정관(critic)'으로 써서 영상들을 keep / reject 로 나눈다

쓰임: Isaac Lab 데모 영상, Cosmos Transfer/Predict 로 만든 합성 영상을 학습에 넣기 전에 걸러내기.
프롬프트 형식은 Cosmos Cookbook "Prompt Guide (Reason 2)" 를 따른다:
  - system: "You are a helpful assistant."
  - user content 순서: 영상(video_url) 먼저, 그 다음 텍스트
  - 추론(reasoning)을 켜려면 질문 뒤에 <think> 형식 안내문을 붙인다
  - 샘플링(추론 켬): temperature 0.6, top_p 0.95, top_k 20, presence_penalty 0.0

서버: OpenAI 호환 API(예: vLLM)로 Cosmos-Reason2 를 띄워 둔 상태를 가정한다.
      서버 띄우는 정확한 명령은 https://github.com/nvidia-cosmos/cosmos-reason2 README 를 따른다.
      (예: vllm serve nvidia/Cosmos-Reason2-2B --port 8000  ← 버전에 따라 옵션이 다를 수 있음)

실행 (Ubuntu 24.04, 표준 라이브러리만 사용):
  # 1) GPU/서버 없이 요청 내용만 확인
  python3 reason_critic.py --dry-run --task "stack the red cube on the blue cube" videos/*.mp4
  # 2) 실제 판정 → results.csv
  python3 reason_critic.py --server http://localhost:8000 --model nvidia/Cosmos-Reason2-2B \
      --task "stack the red cube on the blue cube" videos/*.mp4
"""
import argparse
import base64
import csv
import json
import os
import re
import sys
import urllib.request

THINK_SUFFIX = (
    "\n\nAnswer the question using the following format:\n\n<think>\nYour reasoning.\n</think>\n\n"
    "Write your final answer immediately after the </think> tag."
)

QUESTIONS = {
    # 1) 물리적 타당성: 생성 영상의 '물리 버그' 거르기
    "physics": ("Watch the video carefully. Does anything violate physics, such as objects passing through each other, "
                "floating without support, sudden teleporting, or shapes changing? "
                "Reply with 'Yes' or 'No' first, then one sentence."),
    # 2) 과제 성공: 데모/생성 궤적이 과제를 끝냈는지
    "task": ("The robot's task is: '{task}'. Has the robot successfully completed this task by the end of the video? "
             "Reply with 'Yes' or 'No' first, then one sentence."),
}


def build_messages(video_path, question, reasoning=True, use_file_url=False):
    if use_file_url:
        url = "file://" + os.path.abspath(video_path)
    else:
        with open(video_path, "rb") as f:
            url = "data:video/mp4;base64," + base64.b64encode(f.read()).decode()
    text = question + (THINK_SUFFIX if reasoning else "")
    return [
        {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
        {"role": "user", "content": [
            {"type": "video_url", "video_url": {"url": url}},  # 영상이 텍스트보다 먼저 (Cookbook 권장)
            {"type": "text", "text": text},
        ]},
    ]


def sampling(reasoning=True):
    if reasoning:
        return {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "presence_penalty": 0.0, "repetition_penalty": 1.0}
    return {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "presence_penalty": 1.5, "repetition_penalty": 1.0}


def split_answer(text):
    """'<think>...</think> Yes, ...' → (생각, 최종 답)"""
    m = re.search(r"</think\\?>", text)
    if not m:
        return "", text.strip()
    return text[:m.start()].replace("<think>", "").strip(), text[m.end():].strip()


def yes_no(answer):
    a = answer.strip().lower()
    return "yes" if a.startswith("yes") else "no" if a.startswith("no") else "?"


def ask(server, model, messages, params, max_tokens=1024):
    body = json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens, **params}).encode()
    req = urllib.request.Request(server.rstrip("/") + "/v1/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def decide(physics_ans, task_ans):
    """keep 규칙: 물리 위반 없음(No) + 과제 성공(Yes)"""
    return "keep" if yes_no(physics_ans) == "no" and yes_no(task_ans) == "yes" else "reject"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--task", required=True, help="로봇 과제 설명 (영어 권장)")
    ap.add_argument("--server", default="http://localhost:8000")
    ap.add_argument("--model", default="nvidia/Cosmos-Reason2-2B")
    ap.add_argument("--no-reasoning", action="store_true", help="<think> 끄기 (빠름)")
    ap.add_argument("--file-url", action="store_true", help="base64 대신 file:// 경로 전달 (서버가 같은 PC일 때)")
    ap.add_argument("--dry-run", action="store_true", help="서버에 보내지 않고 요청만 출력")
    ap.add_argument("--out", default="results.csv")
    a = ap.parse_args()
    reasoning = not a.no_reasoning
    params = sampling(reasoning)

    rows = []
    for v in a.videos:
        qs = {"physics": QUESTIONS["physics"], "task": QUESTIONS["task"].format(task=a.task)}
        if a.dry_run:
            msgs = build_messages(v, qs["task"], reasoning, use_file_url=True)
            print(json.dumps({"model": a.model, "messages": msgs, **params}, indent=2, ensure_ascii=False))
            continue
        ans = {}
        for k, q in qs.items():
            raw = ask(a.server, a.model, build_messages(v, q, reasoning, a.file_url), params)
            think, final = split_answer(raw)
            ans[k] = final
            print(f"--- {os.path.basename(v)} [{k}]\n  think: {think[:200]}{'...' if len(think) > 200 else ''}\n  answer: {final}")
        verdict = decide(ans["physics"], ans["task"])
        print(f"==> {verdict.upper()}\n")
        rows.append({"video": v, "physics_violation": yes_no(ans["physics"]), "task_done": yes_no(ans["task"]),
                     "verdict": verdict, "physics_answer": ans["physics"], "task_answer": ans["task"]})

    if rows:
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        kept = sum(r["verdict"] == "keep" for r in rows)
        print(f"[OK] {a.out}: keep {kept} / {len(rows)} ({100 * kept / len(rows):.0f}%)")


if __name__ == "__main__":
    sys.exit(main())
