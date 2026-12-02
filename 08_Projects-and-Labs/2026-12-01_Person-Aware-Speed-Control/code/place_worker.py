# place_worker.py — Isaac Sim 의 Script Editor 에 붙여 넣어 실행하는 스크립트 (터미널에서 실행하는 파일이 아님!)
#
# 하는 일: Worker(사람)를 로봇 앞 정해진 자리에 세운다. 매번 같은 조건으로 시험하려고 쓴다.
#
# 쓰는 법:
#   1) Isaac Sim 메뉴  Window > Script Editor  열기
#   2) 이 파일 내용을 전부 복사해 붙여 넣기
#   3) WORKER 경로를 내 장면에 맞게 바꾸기:
#        Stage 창에서 Worker 프림을 마우스 오른쪽 클릭 > Copy Prim Path → 아래 "..." 안에 붙여 넣기
#   4) XYZ 를 원하는 위치로 (로봇 정면 방향이 +X 라고 가정. 아니면 축을 바꿀 것)
#   5) Run 버튼 (Ctrl+Enter). Play 전이든 중이든 됨
import omni.usd
from pxr import Gf, UsdGeom

WORKER = "/World/Worker"      # ← 내 Stage 의 경로로 바꿀 것
XYZ = (4.0, 0.0, 0.0)          # 로봇 앞 4 m

stage = omni.usd.get_context().get_stage()
prim = stage.GetPrimAtPath(WORKER)
if not prim.IsValid():
    raise RuntimeError(f"no prim at {WORKER} — Stage 창에서 경로를 다시 복사하세요")

xf = UsdGeom.Xformable(prim)
# 이미 있는 '이동(translate)' 값을 찾아서 바꾼다. 없으면 새로 만든다.
op = next((o for o in xf.GetOrderedXformOps() if o.GetOpType() == UsdGeom.XformOp.TypeTranslate), None)
if op is None:
    op = xf.AddTranslateOp()
# translate 값의 정밀도(double / float)에 맞춰 넣음
val = Gf.Vec3d(*XYZ) if op.GetPrecision() == UsdGeom.XformOp.PrecisionDouble else Gf.Vec3f(*XYZ)
op.Set(val)
print("moved", WORKER, "to", XYZ)
