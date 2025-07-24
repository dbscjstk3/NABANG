import os
import shutil
import csv

# === 설정 ===
LABEL_DIR = "extracted_image_cnn"              # 이미지 + 라벨 파일들이 있는 디렉토리
DID_DIR = os.path.join(LABEL_DIR, "did")    # 라벨링 완료 파일을 이동할 디렉토리

def has_filled_labels(csv_path):
    """CSV 내부에 하나라도 값이 채워져 있는 경우 True 반환"""
    with open(csv_path, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if any(value.strip() for value in row.values()):
                return True
    return False

def get_image_name_from_label(label_filename):
    """CSV 라벨 파일명에서 원래 이미지 파일명을 추출"""
    if label_filename.endswith("_label.csv"):
        return label_filename.replace("_label.csv", ".png")
    elif label_filename.endswith("_label_did.csv"):
        return label_filename.replace("_label_did.csv", ".png")
    else:
        return None  # 처리 대상 아님

def move_labeled_files(label_dir, did_dir):
    if not os.path.exists(did_dir):
        os.makedirs(did_dir)

    for filename in os.listdir(label_dir):
        file_path = os.path.join(label_dir, filename)

        # 대상은 _label.csv 또는 _label_did.csv
        if filename.endswith("_label.csv") or filename.endswith("_label_did.csv"):
            move_file = False

            # case 1: _label_did.csv → 무조건 이동
            if filename.endswith("_label_did.csv"):
                move_file = True

            # case 2: _label.csv → 값이 하나라도 채워져 있다면 이동
            elif filename.endswith("_label.csv") and has_filled_labels(file_path):
                move_file = True

            if move_file:
                image_filename = get_image_name_from_label(filename)
                image_path = os.path.join(label_dir, image_filename)

                # 라벨 CSV 이동
                shutil.move(file_path, os.path.join(did_dir, filename))

                # 이미지 파일도 같이 이동 (존재하는 경우)
                if image_filename and os.path.exists(image_path):
                    shutil.move(image_path, os.path.join(did_dir, image_filename))

                print(f"[INFO] Moved: {filename} and {image_filename}")

if __name__ == "__main__":
    move_labeled_files(LABEL_DIR, DID_DIR)
