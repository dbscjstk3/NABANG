import os
import cv2
import shutil

def convert_jpg_to_png_with_labels(input_dir, base_label_path):
    jpg_files = sorted([f for f in os.listdir(input_dir) if f.lower().endswith('.jpg')])
    
    if not os.path.exists(base_label_path):
        raise FileNotFoundError(f"❌ base label file not found: {base_label_path}")

    for idx, jpg_file in enumerate(jpg_files):
        jpg_path = os.path.join(input_dir, jpg_file)
        new_base_name = f"sleep_{idx}"
        png_path = os.path.join(input_dir, f"{new_base_name}.png")
        label_path = os.path.join(input_dir, f"{new_base_name}_label.csv")

        # 이미지 변환
        image = cv2.imread(jpg_path)
        if image is None:
            print(f"⚠️ Failed to read image: {jpg_path}")
            continue
        cv2.imwrite(png_path, image)

        # 라벨 복사
        shutil.copy(base_label_path, label_path)

        print(f"✅ {jpg_file} → {os.path.basename(png_path)}, {os.path.basename(label_path)}")

# === 사용 예시 ===
if __name__ == "__main__":
    input_dir = "sleep_image"           # 이미지 + 라벨 저장할 디렉토리
    base_label_path = "sleep_template.csv"     # 복사할 라벨 템플릿

    convert_jpg_to_png_with_labels(input_dir, base_label_path)