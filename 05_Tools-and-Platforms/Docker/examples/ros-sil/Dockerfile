# SIL 실습 코드(가짜 로봇 + 정사각형 주행 노드)를 ROS 2 Jazzy 컨테이너 이미지로 만드는 Dockerfile
#
# 빌드 (저장소 최상위에서, 빌드 컨텍스트 = SIL 코드 폴더):
#   docker build -f 05_Tools-and-Platforms/Docker/examples/ros-sil/Dockerfile \
#                -t sil-demo:jazzy 04_Simulation-and-Data/SIL-HIL/code
# 실행 예:
#   docker run --rm -it --network host sil-demo:jazzy python3 fake_robot_sim.py
#   docker run --rm -it --network host sil-demo:jazzy python3 square_driver.py

# 1) 시작 이미지: ROS 2 Jazzy 공식 이미지 (Ubuntu 24.04 + rclpy + 기본 메시지 포함)
ARG ROS_IMAGE=ros:jazzy
FROM ${ROS_IMAGE}

# 2) 이후 명령이 실행될 폴더
WORKDIR /sil

# 3) 빌드 컨텍스트(SIL 코드 폴더)의 파일을 이미지 안 /sil 로 복사
#    (자주 바뀌는 코드 복사는 맨 아래 쪽에 두어야 캐시가 잘 먹는다)
COPY *.py ./

# 4) 컨테이너가 시작될 때 기본으로 실행할 명령 (docker run 뒤에 명령을 주면 덮어씀)
#    ros 공식 이미지의 ENTRYPOINT(ros_entrypoint.sh)가 /opt/ros/jazzy/setup.bash 를 자동으로 source 한다
CMD ["python3", "fake_robot_sim.py"]
