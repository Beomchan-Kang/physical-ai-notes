"""
공식 SDG 스크립트(standalone_palletjack_sdg.py, Isaac Sim 4.x용)를 Isaac Sim 5.1에서 돌도록 옮긴 버전.

원본: https://github.com/NVIDIA-AI-IOT/synthetic_data_generation_training_workflow
      palletjack_sdg/standalone_palletjack_sdg.py (MIT License, NVIDIA)

원본과 같은 것
  - 창고 장면, 팔레트잭 3종 x 2대, 방해물 목록(warehouse / additional / None)
  - 카메라·팔레트잭·방해물 위치 랜덤화, 팔레트잭 색, 조명, 바닥·벽 재질(텍스처) 랜덤화
  - KittiWriter, 960 x 544

바꾼 것 (이유)
  1. import 이름: omni.isaac.kit -> isaacsim, omni.isaac.core.utils.* -> isaacsim.core.utils.*,
     get_assets_root_path -> isaacsim.storage.native   (5.x에서 옛 이름이 없어짐)
  2. --headless: type=bool -> store_true   (원본은 "--headless False"도 켜지는 버그)
  3. update_semantics() 삭제: 창고 자체 레이블(floor, wall...)은 kitti_to_yolo.py가 버리므로 불필요.
     또 5.x에서 바뀐 semantics API에 덜 의존하게 함.
  4. --seed 추가 (같은 seed면 같은 데이터 재현), --lights 추가 (official / course)
  5. 실행 마무리: run_until_complete() 사용 (수업 스크립트와 같은 방식)

실행 예 (PC A 호스트 터미널):
  ~/nvidia_dli/isaacsim/python.sh sdg_palletjack_official51.py --num_frames 20 --distractors warehouse --data_dir ~/nvidia_dli/work/day07/sdg/test20
"""
import argparse
import os

from isaacsim import SimulationApp

parser = argparse.ArgumentParser("Palletjack SDG (official workflow, ported to Isaac Sim 5.1)")
parser.add_argument("--headless", action="store_true", help="창 없이 실행 (주면 켜짐)")
parser.add_argument("--height", type=int, default=544)
parser.add_argument("--width", type=int, default=960)
parser.add_argument("--num_frames", type=int, default=1000)
parser.add_argument("--distractors", type=str, default="warehouse", choices=["warehouse", "additional", "None"],
                    help="warehouse: 창고 소품 / additional: 병원·사무실 소품 / None: 방해물 없음")
parser.add_argument("--data_dir", type=str, default=os.path.join(os.getcwd(), "_palletjack_data"))
parser.add_argument("--seed", type=int, default=0)
parser.add_argument("--lights", type=str, default="official", choices=["official", "course"],
                    help="official: 원본 조명 값 / course: 수업 스크립트 조명 값(덜 하얗게 날아감)")
args, _ = parser.parse_known_args()

CONFIG = {"renderer": "RayTracedLighting", "headless": args.headless,
          "width": args.width, "height": args.height}
simulation_app = SimulationApp(launch_config=CONFIG)

# ---- SimulationApp을 만든 다음에야 나머지 Isaac Sim 모듈을 import 할 수 있다 ----
import carb
import omni.replicator.core as rep
from isaacsim.core.utils.stage import open_stage
from isaacsim.storage.native import get_assets_root_path

ENV_URL = "/Isaac/Environments/Simple_Warehouse/warehouse.usd"

PALLETJACKS = [
    "http://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/DigitalTwin/Assets/Warehouse/Equipment/Pallet_Trucks/Scale_A/PalletTruckScale_A01_PR_NVD_01.usd",
    "http://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/DigitalTwin/Assets/Warehouse/Equipment/Pallet_Trucks/Heavy_Duty_A/HeavyDutyPalletTruck_A01_PR_NVD_01.usd",
    "http://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/DigitalTwin/Assets/Warehouse/Equipment/Pallet_Trucks/Low_Profile_A/LowProfilePalletTruck_A01_PR_NVD_01.usd",
]

_WH = "/Isaac/Environments/Simple_Warehouse/Props/"
DISTRACTORS_WAREHOUSE = 2 * [_WH + n for n in [
    "S_TrafficCone.usd", "S_WetFloorSign.usd",
    "SM_BarelPlastic_A_01.usd", "SM_BarelPlastic_A_02.usd", "SM_BarelPlastic_A_03.usd",
    "SM_BarelPlastic_B_01.usd", "SM_BarelPlastic_B_01.usd", "SM_BarelPlastic_B_03.usd", "SM_BarelPlastic_C_02.usd",
    "SM_BottlePlasticA_02.usd", "SM_BottlePlasticB_01.usd", "SM_BottlePlasticA_02.usd", "SM_BottlePlasticA_02.usd",
    "SM_BottlePlasticD_01.usd", "SM_BottlePlasticE_01.usd", "SM_BucketPlastic_B.usd",
    "SM_CardBoxB_01_1262.usd", "SM_CardBoxB_01_1268.usd", "SM_CardBoxB_01_1482.usd", "SM_CardBoxB_01_1683.usd",
    "SM_CardBoxB_01_291.usd", "SM_CardBoxD_01_1454.usd", "SM_CardBoxD_01_1513.usd",
    "SM_CratePlastic_A_04.usd", "SM_CratePlastic_B_03.usd", "SM_CratePlastic_B_05.usd",
    "SM_CratePlastic_C_02.usd", "SM_CratePlastic_E_02.usd",
    "SM_PushcartA_02.usd", "SM_RackPile_04.usd", "SM_RackPile_03.usd",
]]

_HO = "/Isaac/Environments/Hospital/Props/"
_OF = "/Isaac/Environments/Office/Props/"
DISTRACTORS_ADDITIONAL = [_HO + n for n in [
    "Pharmacy_Low.usd", "SM_BedSideTable_01b.usd", "SM_BooksSet_26.usd", "SM_BottleB.usd", "SM_BottleA.usd",
    "SM_BottleC.usd", "SM_Cart_01a.usd", "SM_Chair_02a.usd", "SM_Chair_01a.usd", "SM_Computer_02b.usd",
    "SM_Desk_04a.usd", "SM_DisposalStand_02.usd", "SM_FirstAidKit_01a.usd", "SM_GasCart_01c.usd",
    "SM_Gurney_01b.usd", "SM_HospitalBed_01b.usd", "SM_MedicalBag_01a.usd", "SM_Mirror.usd",
    "SM_MopSet_01b.usd", "SM_SideTable_02a.usd", "SM_SupplyCabinet_01c.usd", "SM_SupplyCart_01e.usd",
    "SM_TrashCan.usd", "SM_Washbasin.usd", "SM_WheelChair_01a.usd",
]] + [_OF + n for n in [
    "SM_WaterCooler.usd", "SM_TV.usd", "SM_TableC.usd", "SM_Recliner.usd", "SM_Personenleitsystem_Red1m.usd",
    "SM_Lamp02_162.usd", "SM_Lamp02.usd", "SM_HandDryer.usd", "SM_Extinguisher.usd",
]]

_TX = "/Isaac/Materials/Textures/Patterns/"
TEXTURES = [_TX + n for n in [
    "nv_asphalt_yellow_weathered.jpg", "nv_tile_hexagonal_green_white.jpg", "nv_rubber_woven_charcoal.jpg",
    "nv_granite_tile.jpg", "nv_tile_square_green.jpg", "nv_marble.jpg", "nv_brick_reclaimed.jpg",
    "nv_concrete_aged_with_lines.jpg", "nv_wooden_wall.jpg", "nv_stone_painted_grey.jpg",
    "nv_wood_shingles_brown.jpg", "nv_tile_hexagonal_various.jpg", "nv_carpet_abstract_pattern.jpg",
    "nv_wood_siding_weathered_green.jpg", "nv_animalfur_pattern_greys.jpg", "nv_artificialgrass_green.jpg",
    "nv_bamboo_desktop.jpg", "nv_brick_reclaimed.jpg", "nv_brick_red_stacked.jpg", "nv_fireplace_wall.jpg",
    "nv_fabric_square_grid.jpg", "nv_granite_tile.jpg", "nv_marble.jpg", "nv_gravel_grey_leaves.jpg",
    "nv_plastic_blue.jpg", "nv_stone_red_hatch.jpg", "nv_stucco_red_painted.jpg", "nv_rubber_woven_charcoal.jpg",
    "nv_stucco_smooth_blue.jpg", "nv_wood_shingles_brown.jpg", "nv_wooden_wall.jpg",
]]


def with_root(relative_path):
    """'/Isaac/...' 상대 경로 앞에 에셋 서버 주소를 붙인다."""
    root = get_assets_root_path()
    if root is None:
        raise RuntimeError("에셋 서버(Nucleus/S3)를 찾지 못했습니다. 인터넷 연결을 확인하세요.")
    return root + relative_path


def main():
    rep.set_global_seed(args.seed)

    print(f"[SDG] 장면 열기: {ENV_URL}")
    open_stage(with_root(ENV_URL))
    for i in range(100):  # 에셋이 다 올라올 때까지 앱을 몇 번 돌려 준다 (원본과 같음)
        simulation_app.update()

    textures = [with_root(t) for t in TEXTURES]

    # ① 팔레트잭: 레이블 "palletjack" (이 한 줄이 정답 자동 생성의 핵심)
    jacks = rep.create.group([rep.create.from_usd(p, semantics=[("class", "palletjack")], count=2)
                              for p in PALLETJACKS])

    # ① 방해물: 레이블 없음 → "팔레트잭이 아닌 것"
    if args.distractors == "warehouse":
        dist_paths = DISTRACTORS_WAREHOUSE
    elif args.distractors == "additional":
        dist_paths = DISTRACTORS_ADDITIONAL
    else:
        dist_paths = []
    distractors = rep.create.group([rep.create.from_usd(with_root(p), count=1) for p in dist_paths]) if dist_paths else None
    print(f"[SDG] 방해물 종류: {args.distractors} ({len(dist_paths)}개)")

    cam = rep.create.camera(clipping_range=(0.1, 1000000))

    # ② 매 프레임 랜덤화
    with rep.trigger.on_frame(num_frames=args.num_frames):
        with cam:
            rep.modify.pose(position=rep.distribution.uniform((-9.2, -11.8, 0.4), (7.2, 15.8, 4)),
                            look_at=(0, 0, 0))

        with rep.get.prims(path_pattern="SteerAxles"):
            rep.randomizer.color(colors=rep.distribution.uniform((0, 0, 0), (1, 1, 1)))

        with jacks:
            rep.modify.pose(position=rep.distribution.uniform((-6, -6, 0), (6, 12, 0)),
                            rotation=rep.distribution.uniform((0, 0, 0), (0, 0, 360)),
                            scale=0.01)  # 에셋이 cm 단위

        if distractors is not None:
            with distractors:
                rep.modify.pose(position=rep.distribution.uniform((-6, -6, 0), (6, 12, 0)),
                                rotation=rep.distribution.uniform((0, 0, 0), (0, 0, 360)),
                                scale=rep.distribution.uniform(1, 1.5))

        with rep.get.prims(path_pattern="RectLight"):
            if args.lights == "official":
                rep.modify.attribute("color", rep.distribution.uniform((0, 0, 0), (1, 1, 1)))
                rep.modify.attribute("intensity", rep.distribution.normal(100000.0, 600000.0))
                rep.modify.visibility(rep.distribution.choice([True, False, False, False, False, False, False]))
            else:
                rep.modify.attribute("color", rep.distribution.uniform((0.3, 0.3, 0.3), (1, 1, 1)))
                rep.modify.attribute("intensity", rep.distribution.uniform(3000.0, 25000.0))
                rep.modify.visibility(rep.distribution.choice([True, True, False]))

        # 바닥·벽 재질 랜덤화 (수업 스크립트에는 없던 부분)
        floor_mat = rep.create.material_omnipbr(diffuse_texture=rep.distribution.choice(textures),
                                                roughness=rep.distribution.uniform(0, 1),
                                                metallic=rep.distribution.choice([0, 1]),
                                                emissive_texture=rep.distribution.choice(textures),
                                                emissive_intensity=rep.distribution.uniform(0, 1000))
        with rep.get.prims(path_pattern="SM_Floor"):
            rep.randomizer.materials(floor_mat)

        wall_mat = rep.create.material_omnipbr(diffuse_texture=rep.distribution.choice(textures),
                                               roughness=rep.distribution.uniform(0, 1),
                                               metallic=rep.distribution.choice([0, 1]),
                                               emissive_texture=rep.distribution.choice(textures),
                                               emissive_intensity=rep.distribution.uniform(0, 1000))
        with rep.get.prims(path_pattern="SM_Wall"):
            rep.randomizer.materials(wall_mat)

    # ③ 기록
    print(f"[SDG] 저장 위치: {args.data_dir}")
    writer = rep.WriterRegistry.get("KittiWriter")
    writer.initialize(output_dir=args.data_dir, omit_semantic_type=True)
    writer.attach(rep.create.render_product(cam, (args.width, args.height)))

    rep.orchestrator.run_until_complete(num_frames=args.num_frames)
    print(f"[SDG] 완료: {args.num_frames}장")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # 에러를 화면에 남기고 Isaac Sim은 깔끔하게 닫는다
        carb.log_error(f"Exception: {e}")
        import traceback
        traceback.print_exc()
    finally:
        simulation_app.close()
