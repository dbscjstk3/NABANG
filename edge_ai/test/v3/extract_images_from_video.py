import os
import cv2
import csv
from tqdm import tqdm

# boredom(0~10), engagement(0~20), eye_closed(0~20)(distraction): engagement + eye_closed는 항상 20
# boredom
"""
0~2	흥미롭고 자연스러운 표정
3~4	무표정하지만 피로한 느낌은 없음
5~6	살짝 입 벌어짐, 고개나 시선이 자주 움직임
7~8	하품, 입 가리기, 안면 근육 이완
9~10	명백한 지루함, 눈 감고 있음, 고개 뒤로 젖힘 등
"""

# engagement
"""
0~3	완전 무관심, 시선이 다른 곳, 고개가 옆/아래로 향함, 눈에 생기가 없음
4~7	관심 없음, 카메라/화면을 보지 않음, 멍한 표정
8~11	기본적인 집중 상태, 정면 응시, 표정에 큰 변화 없음
12~15	적극적인 관심, 눈이 커짐, 고개가 미세하게 앞쪽으로 향함
16~18	몰입 상태, 눈이 또렷하고 움직임이 활발, 화면과의 상호작용
19~20	최고 집중도, 미간 주름, 표정 변화, 무언가를 해석하려는 눈빛

📌 팁: 눈동자의 방향, 고개 각도, 얼굴 근육의 긴장도(특히 미간, 입), 자세 등을 종합적으로 고려
"""

# eye_closed(distraction)
"""
0~3	눈을 크게 뜨고 있음, 산만함 없음, 고정 응시
4~7	약간 피곤한 듯한 눈, 눈 깜빡임 많음, 주변을 흘끗 보는 정도
8~11	시선이 자주 옆/아래로 향함, 눈 감는 빈도 많음
12~15	꾸벅꾸벅, 명확히 한눈 팔림, 눈이 반쯤 감기거나 감기 직전
16~20	거의 눈 감음, 졸음, 명확히 집중하지 않음

📌 팁: 눈꺼풀 위치, 깜빡임 빈도, 시선 흔들림, 머리 움직임 속도 등을 활용
"""
# === 설정 ===
ROOT_DIR = "../assets/DAiSEE/DataSet/Train"  # 영상 루트 디렉토리
OUTPUT_DIR = "extracted_image_cnn"   # 이미지 저장 디렉토리
FRAME_INTERVAL_SEC = 1            # 1초 간격

def extract_images_and_create_csv(root_dir, output_dir, frame_interval_sec=1):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 전체 .avi 파일 경로 수집
    video_files = []
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.lower().endswith(".avi"):
                video_files.append(os.path.join(dirpath, filename))

    print(f"[INFO] 총 {len(video_files)} 개의 영상 파일을 처리합니다.")

    for video_path in tqdm(video_files, desc="전체 영상 처리"):
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            print(f"[WARNING] 영상 열기 실패: {video_path}")
            continue

        fps = cap.get(cv2.CAP_PROP_FPS)
        interval = int(fps * frame_interval_sec)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        frame_idx = 0
        image_count = 0

        pbar = tqdm(total=total_frames, desc=f"{video_name}", leave=False)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_idx % interval == 0:
                image_filename = f"{video_name}_{image_count}.png"
                image_path = os.path.join(output_dir, image_filename)
                cv2.imwrite(image_path, frame)

                # 이미지마다 별도 CSV 파일 생성
                csv_filename = f"{video_name}_{image_count}_label.csv"
                csv_path = os.path.join(output_dir, csv_filename)
                with open(csv_path, mode='w', newline='') as csv_file:
                    writer = csv.DictWriter(csv_file, fieldnames=["boredom", "engagement", "eye_closed"])
                    writer.writeheader()
                    writer.writerow({
                        "boredom": "",
                        "engagement": "",
                        "eye_closed": ""
                    })

                image_count += 1

            frame_idx += 1
            pbar.update(1)

        pbar.close()
        cap.release()

        print(f"[INFO] {video_name}: 이미지 {image_count}장 및 CSV {image_count}개 저장 완료")

if __name__ == "__main__":
    extract_images_and_create_csv(ROOT_DIR, OUTPUT_DIR, FRAME_INTERVAL_SEC)