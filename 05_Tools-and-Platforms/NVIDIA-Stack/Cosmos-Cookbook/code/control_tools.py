#!/usr/bin/env python3
"""
control_tools.py — Cosmos Transfer 2.5 입력(제어 영상 + spec JSON)을 만드는 도구 모음 (GPU 불필요)

Isaac Sim / Isaac Lab 에서 녹화한 RGB · depth · segmentation 영상을
Cosmos Transfer 2.5 가 읽는 형태로 바꾼다.

  edge   : RGB 영상 → Canny 엣지 영상 (Cosmos Cookbook "Control Modalities" 문서의 전처리와 같은 방식)
  depth  : 미터 단위 depth(.npy) → 0~255 흑백 영상 (가까울수록 밝게)
  spec   : 제어 가중치를 넣은 spec JSON 생성 + 가중치 정규화 결과 출력
  from-npz : isaaclab_record_controls.py 가 저장한 .npz → 위 영상들 + spec.json 한 번에
  demo   : Isaac 없이 연습용 "시뮬레이터 같은" 합성 영상 + depth + seg 를 만들고 위 과정을 전부 실행

실행 (Ubuntu 24.04, 저장소 최상위에서, 먼저 ./tools/setup_linux.sh):
  .venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code/control_tools.py demo --out /tmp/cosmos_demo
  .venv/bin/python .../control_tools.py edge  --rgb rgb.mp4 --out edge.mp4 --bright 50
  .venv/bin/python .../control_tools.py depth --npy depth.npy --out depth.mp4 --near 0.3 --far 10
  .venv/bin/python .../control_tools.py spec  --video rgb.mp4 --prompt "..." --edge edge.mp4:0.5 --depth depth.mp4:0.3 --out spec.json
"""
import argparse
import json
import os
import sys

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    sys.exit("[ERROR] OpenCV 가 없습니다: .venv/bin/pip install opencv-python-headless  (또는 ./tools/setup_linux.sh)")


# ----------------------------------------------------------------------------- video I/O
def read_video(path):
    """mp4 → (frames[N,H,W,3] uint8 BGR, fps)"""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f"[ERROR] 영상을 열 수 없습니다: {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cap.release()
    return np.stack(frames), fps


def write_video(path, frames, fps):
    """frames: [N,H,W] (흑백) 또는 [N,H,W,3] (BGR) uint8 → mp4"""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    h, w = frames.shape[1:3]
    color = frames.ndim == 4
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h), isColor=color)
    for f in frames:
        out.write(f)
    out.release()
    print(f"[OK] {path}  ({len(frames)} frames, {w}x{h}, {fps:.0f} fps)")


# ----------------------------------------------------------------------------- controls
def make_edge(frames_bgr, bright=50, contrast=1.0, low=10, high=50):
    """Cookbook 의 generate_edges() 와 같은 순서: 밝기/대비 → 흑백 → 가우시안 블러 → Canny."""
    edges = []
    for f in frames_bgr:
        f = cv2.convertScaleAbs(f, alpha=contrast, beta=bright)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        g = cv2.GaussianBlur(g, (3, 3), 1.4)
        edges.append(cv2.Canny(g, low, high))
    return np.stack(edges)


def seg_edges(seg_ids):
    """시뮬레이터만 할 수 있는 깨끗한 엣지: 분할 id 가 이웃 픽셀과 다른 곳 = 경계(255).

    색이 비슷해 Canny 가 놓치는 경계(회색 로봇 + 회색 바닥)도 정확히 나온다.
    """
    s = seg_ids
    e = np.zeros(s.shape, bool)
    e[:, 1:, :] |= s[:, 1:, :] != s[:, :-1, :]
    e[:, :, 1:] |= s[:, :, 1:] != s[:, :, :-1]
    return np.where(e, 255, 0).astype(np.uint8)


def depth_to_gray(depth_m, near=0.3, far=10.0):
    """미터 depth[N,H,W] → uint8. 가까울수록 밝게(255), far 이상·inf 는 0.

    중요: 학습할 때와 추론할 때 **같은 near/far 정규화**를 써야 한다
    (Cookbook agtec 레시피의 'Depth distribution matching').
    """
    d = np.nan_to_num(depth_m.astype(np.float32), nan=far, posinf=far, neginf=far)
    d = np.clip(d, near, far)
    inv = (far - d) / (far - near)  # near→1, far→0
    return (inv * 255.0).round().astype(np.uint8)


def normalize_weights(weights):
    """Transfer 2.5 규칙: 합이 1.0 이하면 그대로, 1.0 보다 크면 합이 1이 되도록 비율대로 줄인다."""
    total = sum(weights.values())
    if total <= 1.0:
        return dict(weights), False
    return {k: v / total for k, v in weights.items()}, True


def make_spec(video, prompt, controls, out_dir="outputs/sim2real", guidance=3.0):
    """controls: {"edge": ("edge.mp4", 0.5), "vis": (None, 0.2), ...}

    Cookbook 레시피의 JSON 모양(prompt/video_path/output_dir + 모달리티별 control_path, control_weight)을 따른다.
    필드 이름은 Transfer 2.5 버전에 따라 조금씩 다를 수 있으니, 실제 실행 전에
    cosmos-transfer2.5 저장소의 docs/inference.md 예제 JSON 과 한 번 비교한다.
    """
    spec = {"prompt": prompt, "video_path": video, "output_dir": out_dir, "guidance": guidance}
    for name, (path, w) in controls.items():
        entry = {"control_weight": w}
        if path:  # vis 는 control_path 가 필요 없다 (원본 영상에서 자동 생성)
            entry["control_path"] = path
        spec[name] = entry
    return spec


# ----------------------------------------------------------------------------- demo scene
def synth_sim_scene(n=60, w=320, h=180, fps=15):
    """Isaac Sim 의 '단순한 렌더링' 같은 합성 장면: 바닥, 선반 2개, 오른쪽으로 움직이는 상자(로봇).

    반환: rgb[N,H,W,3] BGR, depth[N,H,W] (m), seg[N,H,W] (0=바닥,1=선반,2=로봇,3=하늘/벽)
    """
    rgb = np.zeros((n, h, w, 3), np.uint8)
    depth = np.zeros((n, h, w), np.float32)
    seg = np.zeros((n, h, w), np.uint8)
    horizon = int(h * 0.45)
    rows = np.arange(h)[:, None].repeat(w, 1).astype(np.float32)
    floor_depth = np.where(rows > horizon, 1.5 * h / np.maximum(rows - horizon, 1), 20.0)  # 원근: 아래일수록 가깝다
    for i in range(n):
        img = np.full((h, w, 3), (200, 190, 180), np.uint8)  # 벽 (BGR)
        img[horizon:] = (120, 120, 120)  # 바닥
        d = floor_depth.copy()
        s = np.where(rows > horizon, 0, 3).astype(np.uint8)
        for x0, x1, dist in [(20, 90, 6.0), (230, 300, 6.0)]:  # 선반
            img[40:horizon + 25, x0:x1] = (60, 90, 160)
            d[40:horizon + 25, x0:x1] = dist
            s[40:horizon + 25, x0:x1] = 1
        x = int(40 + (w - 120) * i / (n - 1))  # 로봇이 왼쪽 → 오른쪽
        img[horizon + 30:horizon + 75, x:x + 50] = (40, 40, 40)
        d[horizon + 30:horizon + 75, x:x + 50] = 2.5
        s[horizon + 30:horizon + 75, x:x + 50] = 2
        rgb[i], depth[i], seg[i] = img, d, s
    return rgb, depth, seg, fps


SEG_COLORS = np.array([[128, 128, 128], [40, 120, 220], [30, 200, 60], [230, 230, 230]], np.uint8)  # BGR


def run_demo(out):
    os.makedirs(out, exist_ok=True)
    rgb, depth, seg, fps = synth_sim_scene()
    write_video(f"{out}/rgb.mp4", rgb, fps)
    write_video(f"{out}/edge.mp4", make_edge(rgb), fps)
    write_video(f"{out}/depth.mp4", depth_to_gray(depth, near=0.3, far=10.0), fps)
    write_video(f"{out}/seg.mp4", SEG_COLORS[seg], fps)
    # 로봇(클래스 2)만 바꾸고 싶을 때 쓰는 이진 마스크: 흰색(255)=바꿀 곳
    write_video(f"{out}/mask_robot.mp4", np.where(seg == 2, 255, 0).astype(np.uint8), fps)

    weights = {"edge": 0.6, "depth": 0.4, "seg": 0.4, "vis": 0.2}
    normed, changed = normalize_weights(weights)
    print("\n[가중치] 입력:", weights, f"(합 {sum(weights.values()):.2f})")
    print("[가중치] 실제 적용:", {k: round(v, 3) for k, v in normed.items()}, "← 정규화됨" if changed else "← 그대로")

    prompt = ("A real warehouse aisle with metal shelves full of cardboard boxes, a black mobile robot "
              "driving on a polished concrete floor, fluorescent lighting, realistic camera footage.")
    spec = make_spec("rgb.mp4", prompt, {
        "edge": ("edge.mp4", weights["edge"]),
        "depth": ("depth.mp4", weights["depth"]),
        "seg": ("seg.mp4", weights["seg"]),
        "vis": (None, weights["vis"]),
    })
    with open(f"{out}/spec.json", "w") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
    print(f"[OK] {out}/spec.json")

    # 한 장으로 비교 그림 (frame 30)
    k = len(rgb) // 2
    panels = [rgb[k], cv2.cvtColor(make_edge(rgb[k:k + 1])[0], cv2.COLOR_GRAY2BGR),
              cv2.cvtColor(depth_to_gray(depth[k:k + 1])[0], cv2.COLOR_GRAY2BGR), SEG_COLORS[seg[k]]]
    labels = ["RGB (sim)", "edge", "depth", "seg"]
    for p, t in zip(panels, labels):
        cv2.putText(p, t, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
    cv2.imwrite(f"{out}/controls_preview.png", np.hstack(panels))
    print(f"[OK] {out}/controls_preview.png")


def run_from_npz(npz_path, out, prompt, near, far, mask_label, edge_from="canny"):
    """isaaclab_record_controls.py 의 .npz → rgb/edge/depth/seg(+mask) mp4 + spec.json

    edge_from: "canny" (실제 카메라와 같은 방법) 또는 "seg" (분할 경계, 시뮬레이터 전용)
    """
    z = np.load(npz_path, allow_pickle=False)
    fps = float(z["fps"])
    rgb_bgr = z["rgb"][..., ::-1].copy()  # Isaac 은 RGB, OpenCV 는 BGR
    seg = z["seg"]
    labels = str(z["id_to_labels"]) if "id_to_labels" in z else "{}"
    print("[INFO] semantic ids:", labels)
    os.makedirs(out, exist_ok=True)
    write_video(f"{out}/rgb.mp4", rgb_bgr, fps)
    edge = seg_edges(seg) if edge_from == "seg" else make_edge(rgb_bgr)
    write_video(f"{out}/edge.mp4", edge, fps)
    write_video(f"{out}/depth.mp4", depth_to_gray(z["depth"], near, far), fps)
    palette = np.random.default_rng(0).integers(40, 255, (int(seg.max()) + 1, 3), dtype=np.uint8)
    write_video(f"{out}/seg.mp4", palette[seg], fps)
    controls = {"edge": ("edge.mp4", 0.5), "depth": ("depth.mp4", 0.3), "vis": (None, 0.2)}
    if mask_label is not None:  # 특정 클래스만 바꾸기: 흰색 = 바꿀 곳
        write_video(f"{out}/mask.mp4", np.where(seg == mask_label, 255, 0).astype(np.uint8), fps)
        print("[INFO] mask.mp4 = seg id", mask_label, "→ spec 의 seg 항목에 mask_path 로 넣어 쓴다 (Transfer 2.5 문서의 필드 이름 확인)")
    with open(f"{out}/spec.json", "w") as f:
        json.dump(make_spec("rgb.mp4", prompt, controls), f, indent=2, ensure_ascii=False)
    print(f"[OK] {out}/spec.json  (edge 0.5 + depth 0.3 + vis 0.2 = 1.0, 정규화 없음)")


# ----------------------------------------------------------------------------- CLI
def parse_ctrl(s):
    path, _, w = s.rpartition(":")
    return path, float(w)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo"); d.add_argument("--out", default="outputs/cosmos_demo")
    e = sub.add_parser("edge"); e.add_argument("--rgb", required=True); e.add_argument("--out", required=True)
    e.add_argument("--bright", type=int, default=50); e.add_argument("--contrast", type=float, default=1.0)
    p = sub.add_parser("depth"); p.add_argument("--npy", required=True, help="[N,H,W] 미터 depth"); p.add_argument("--out", required=True)
    p.add_argument("--near", type=float, default=0.3); p.add_argument("--far", type=float, default=10.0); p.add_argument("--fps", type=float, default=30)
    s = sub.add_parser("spec"); s.add_argument("--video", required=True); s.add_argument("--prompt", required=True)
    s.add_argument("--out", default="spec.json")
    for m in ["edge", "depth", "seg"]:
        s.add_argument(f"--{m}", type=parse_ctrl, help=f"{m}.mp4:가중치")
    s.add_argument("--vis", type=float, help="vis 가중치 (영상 경로 불필요)")
    z = sub.add_parser("from-npz", help="isaaclab_record_controls.py 결과 변환")
    z.add_argument("--npz", required=True); z.add_argument("--out", required=True)
    z.add_argument("--prompt", default="A real warehouse aisle with metal shelves, a black mobile robot driving on a "
                   "concrete floor, realistic CCTV footage, natural lighting.")
    z.add_argument("--near", type=float, default=0.3); z.add_argument("--far", type=float, default=30.0)
    z.add_argument("--mask_label", type=int, default=None, help="이 seg id 만 흰색인 mask.mp4 도 만든다")
    z.add_argument("--edge_from", choices=["canny", "seg"], default="canny", help="엣지 계산 방법")
    a = ap.parse_args()

    if a.cmd == "demo":
        run_demo(a.out)
    elif a.cmd == "from-npz":
        run_from_npz(a.npz, a.out, a.prompt, a.near, a.far, a.mask_label, a.edge_from)
    elif a.cmd == "edge":
        frames, fps = read_video(a.rgb)
        write_video(a.out, make_edge(frames, a.bright, a.contrast), fps)
    elif a.cmd == "depth":
        write_video(a.out, depth_to_gray(np.load(a.npy), a.near, a.far), a.fps)
    elif a.cmd == "spec":
        ctrls = {m: getattr(a, m) for m in ["edge", "depth", "seg"] if getattr(a, m)}
        if a.vis is not None:
            ctrls["vis"] = (None, a.vis)
        normed, changed = normalize_weights({k: w for k, (_, w) in ctrls.items()})
        print("[가중치] 실제 적용:", {k: round(v, 3) for k, v in normed.items()}, "(정규화됨)" if changed else "(그대로)")
        with open(a.out, "w") as f:
            json.dump(make_spec(a.video, a.prompt, ctrls), f, indent=2, ensure_ascii=False)
        print(f"[OK] {a.out}")


if __name__ == "__main__":
    main()
