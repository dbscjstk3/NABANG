import os
import cv2
import csv
from tqdm import tqdm

# boredom, engagement, eye_closed: 0~20값 세개 합쳐서 항상 20이 나와야함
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