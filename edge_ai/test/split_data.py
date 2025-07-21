import pandas as pd
from sklearn.model_selection import train_test_split

# CSV 파일 경로
input_csv = 'assets/preprocessed/landmarks_with_label.csv'

# CSV 파일 불러오기
df = pd.read_csv(input_csv)

# 라벨은 마지막 열에 있다고 가정 ('label' 컬럼)
labels = df['label']

# Stratified split (라벨 비율 유지)
train_df, test_df = train_test_split(
    df,
    test_size=0.3,
    random_state=42,
    stratify=labels
)

# 저장 경로 지정
train_csv = 'assets/preprocessed/train_set.csv'
test_csv = 'assets/preprocessed/test_set.csv'

print(f"✅ Train set will be saved to {train_csv} with {len(train_df)} samples")
print(f"✅ Test set will be saved to {test_csv} with {len(test_df)} samples")

# 분할된 CSV 저장
train_df.to_csv(train_csv, index=False)
test_df.to_csv(test_csv, index=False)

# 분포 확인 출력
print(f"✅ Train set saved to {train_csv} with {len(train_df)} samples")
print(f"✅ Test set saved to {test_csv} with {len(test_df)} samples")

print("\n🎯 Label distribution:")
print("Train:\n", train_df['label'].value_counts(normalize=True))
print("Test:\n", test_df['label'].value_counts(normalize=True))