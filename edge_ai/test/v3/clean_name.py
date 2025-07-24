import os

# === 설정 ===
ROOT_DIR = "extracted_image_cnn/did"  # 루트 디렉토리 (하위 폴더 포함)

def rename_did_to_label(root_dir):
    count = 0
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith("_label_did.csv"):
                old_path = os.path.join(dirpath, filename)
                new_filename = filename.replace("_label_did.csv", "_label.csv")
                new_path = os.path.join(dirpath, new_filename)

                os.rename(old_path, new_path)
                count += 1
                print(f"[RENAMED] {old_path} → {new_path}")

    print(f"\n✅ 총 {count}개의 파일 이름이 변경되었습니다.")

if __name__ == "__main__":
    rename_did_to_label(ROOT_DIR)
