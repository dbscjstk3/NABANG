import cv2
import mediapipe as mp
import numpy as np
import datetime
import csv

# --- Matplotlib: 화면 없이 렌더해서 버퍼 추출 ---
import matplotlib
try:
    matplotlib.use('Agg')  # 창 없이 그리기(영상 프레임 생성용)
except Exception:
    pass
import matplotlib.pyplot as plt

# ======== 스타일 설정 (미니멀 HUD) ========
CONTOUR_COLOR = (255, 255, 255)
CONTOUR_THICKNESS = 1

FONT_MAIN = cv2.FONT_HERSHEY_SIMPLEX
FONT_ACC  = cv2.FONT_HERSHEY_DUPLEX

TXT_SCALE_SMALL  = 0.5
TXT_SCALE_NORMAL = 0.6
TXT_SCALE_SCORE  = 0.9

TXT_THIN   = 1
TXT_NORMAL = 1

COLOR_TEXT_PRIMARY   = (235, 235, 235)
COLOR_TEXT_SECONDARY = (200, 200, 200)
COLOR_SCORE          = (80, 220, 160)

PANEL_BG   = (15, 15, 15)
PANEL_ALPHA = 0.25
PANEL_PAD_X = 12
PANEL_PAD_Y = 10
LINE_STEP   = 22

WINDOW_TITLE = "FaceMesh — Minimal HUD"

# --- 점 렌더 스타일 ---
VERTEX_COLOR = (0, 255, 0)
VERTEX_RADIUS = 1
VERTEX_ALPHA  = 0.3

# ======== 유틸 함수 ========
def draw_text(img, text, org, font, scale, color, thick, right_align=False):
    if right_align:
        (w, h), _ = cv2.getTextSize(text, font, scale, thick)
        org = (org[0] - w, org[1])
    cv2.putText(img, text, org, font, scale, color, thick, cv2.LINE_AA)

def draw_panel_bottom_right(img, lines, title=None):
    all_lines = ([title] if title else []) + lines
    max_w = 0
    for s in all_lines:
        (w, h), _ = cv2.getTextSize(s, FONT_MAIN, TXT_SCALE_NORMAL, TXT_THIN)
        max_w = max(max_w, w)
    panel_w = max_w + PANEL_PAD_X * 2
    panel_h = PANEL_PAD_Y * 2 + LINE_STEP * len(all_lines)

    H, W = img.shape[:2]
    x1, y1 = W - panel_w - 12, H - panel_h - 12
    x2, y2 = W - 12, H - 12

    overlay = img.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), PANEL_BG, -1)
    cv2.addWeighted(overlay, PANEL_ALPHA, img, 1 - PANEL_ALPHA, 0, img)

    y = y1 + PANEL_PAD_Y + 4
    if title:
        draw_text(img, title, (x1 + PANEL_PAD_X, y), FONT_MAIN, TXT_SCALE_NORMAL, COLOR_TEXT_SECONDARY, TXT_THIN)
        y += LINE_STEP
    for line in lines:
        draw_text(img, line, (x1 + PANEL_PAD_X, y), FONT_MAIN, TXT_SCALE_NORMAL, COLOR_TEXT_PRIMARY, TXT_THIN)
        y += LINE_STEP

def clamp_ui_score(x):
    return max(1, min(10, int(round(x))))

# ======== 계산 유틸 ========
def distance(pt1, pt2, shape):
    h, w = shape
    x1, y1 = int(pt1[0] * w), int(pt1[1] * h)
    x2, y2 = int(pt2[0] * w), int(pt2[1] * h)
    return np.linalg.norm([x2 - x1, y2 - y1])

def calculate_area(landmarks, indices, shape):
    h, w = shape
    points = [(int(landmarks[i][0] * w), int(landmarks[i][1] * h)) for i in indices]
    return cv2.contourArea(np.array(points))

def normalize(value, min_val, max_val, inverse=False):
    norm = np.clip((value - min_val) / (max_val - min_val + 1e-6), 0, 1)
    score = int(norm * 9 + 1)  # 1 ~ 10
    return 10 - score + 1 if inverse else score

def get_face_bbox(landmarks):
    xs = [pt[0] for pt in landmarks]
    ys = [pt[1] for pt in landmarks]
    return min(xs), min(ys), max(xs), max(ys)

def compute_iris_centering_normalized(landmarks, eye_indices, iris_idx, face_bbox):
    x_min, y_min, x_max, y_max = face_bbox
    box_w = x_max - x_min
    box_h = y_max - y_min

    eye_cx = (landmarks[eye_indices["inner"]][0] + landmarks[eye_indices["outer"]][0]) / 2
    eye_cy = (landmarks[eye_indices["top"]][1] + landmarks[eye_indices["bottom"]][1]) / 2

    iris = landmarks[iris_idx]

    rel_cx = (eye_cx - x_min) / (box_w + 1e-6)
    rel_cy = (eye_cy - y_min) / (box_h + 1e-6)
    rel_iris_x = (iris[0] - x_min) / (box_w + 1e-6)
    rel_iris_y = (iris[1] - y_min) / (box_h + 1e-6)

    dx = abs(rel_iris_x - rel_cx)
    dy = abs(rel_iris_y - rel_cy)

    return normalize((dx + dy) / 2, 0.0, 0.025, inverse=True)

# ======== 특징 추출 ========
def extract_features(landmarks, image_shape):
    features = {}

    left_eye_outline  = [33, 133, 159, 158, 157, 173, 144, 145, 153, 154, 155, 35, 124, 46, 121, 188]
    right_eye_outline = [263, 362, 386, 385, 384, 398, 373, 374, 380, 381, 382, 265, 294, 276, 300, 417]
    left_eye_inner    = [159, 158, 157, 173, 144, 145]
    right_eye_inner   = [386, 385, 384, 398, 373, 374]

    left_outer_area  = calculate_area(landmarks, left_eye_outline, image_shape)
    right_outer_area = calculate_area(landmarks, right_eye_outline, image_shape)
    left_inner_area  = calculate_area(landmarks, left_eye_inner, image_shape)
    right_inner_area = calculate_area(landmarks, right_eye_inner, image_shape)

    left_ratio  = left_inner_area  / (left_outer_area  + 1e-6)
    right_ratio = right_inner_area / (right_outer_area + 1e-6)

    features["Left Eye Open"]  = normalize(left_ratio, 0.1, 0.45)
    features["Right Eye Open"] = normalize(right_ratio, 0.1, 0.45)

    mouth_length  = distance(landmarks[61],  landmarks[291], image_shape)
    mouth_opening = distance(landmarks[13],  landmarks[14],  image_shape)
    mouth_ratio   = mouth_opening / (mouth_length + 1e-6)
    features["Mouth Closed"]   = normalize(mouth_ratio, 0.15, 0.6, inverse=True)

    # LR 회전 + 요우 결합
    top_point    = landmarks[10]
    bottom_point = landmarks[152]
    dx = bottom_point[0] - top_point[0]
    dy = bottom_point[1] - top_point[1]
    angle_rad = np.arctan2(dy, dx)
    angle_deg = np.degrees(angle_rad)
    rot_component = abs(angle_deg - 90 if angle_deg > 0 else angle_deg + 90)
    rot_score = normalize(rot_component, 0, 20, inverse=True)

    left_z  = landmarks[234][2]
    right_z = landmarks[454][2]
    z_diff  = right_z - left_z
    yaw_score = normalize(abs(z_diff), 0.0, 0.04, inverse=True)

    head_rotation_score = int((rot_score + yaw_score) / 2)
    features["Head Rotation (LR)"] = head_rotation_score

    z_diff_ud = landmarks[10][2] - landmarks[152][2]
    features["Head Tilt (Up/Down)"] = normalize(z_diff_ud, -0.05, 0.05)

    face_bbox = get_face_bbox(landmarks)
    left_eye_indices  = {"inner": 133, "outer": 33,  "top": 159, "bottom": 145}
    right_eye_indices = {"inner": 362, "outer": 263, "top": 386, "bottom": 374}
    iris_l_score = compute_iris_centering_normalized(landmarks, left_eye_indices,  468, face_bbox)
    iris_r_score = compute_iris_centering_normalized(landmarks, right_eye_indices, 473, face_bbox)
    features["Iris Centering"] = int((iris_l_score + iris_r_score) / 2)

    return features

def render_vertices_with_alpha(frame, landmarks):
    H, W = frame.shape[:2]
    overlay = frame.copy()
    for (x, y, z) in landmarks:
        px, py = int(x * W), int(y * H)
        cv2.circle(overlay, (px, py), VERTEX_RADIUS, VERTEX_COLOR, -1, lineType=cv2.LINE_AA)
    cv2.addWeighted(overlay, VERTEX_ALPHA, frame, 1.0 - VERTEX_ALPHA, 0, frame)

# ======== MediaPipe 초기화 ========
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ======== 웹캠 및 녹화 초기화 ========
cap = cv2.VideoCapture(0)

frame_width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))
if fps == 0:
    fps = 24  # 기본값

fourcc = cv2.VideoWriter_fourcc(*'mp4v')

now = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = f"engagement_recording_{now}.mp4"
plot_output_path = f"engagement_recording_{now}_with_plot.mp4"

out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))
out_plot = cv2.VideoWriter(plot_output_path, fourcc, fps, (frame_width, frame_height))

# ======== CSV 로깅 초기화 ========
csv_path = f"engagement_metrics_{now}.csv"
csv_file = open(csv_path, "w", newline="", encoding="utf-8")
csv_writer = csv.writer(csv_file)
csv_writer.writerow([
    "frame_index", "timestamp_iso", "face_detected",
    "ui_eye", "ui_mouth", "ui_head", "ui_iris",
    "engagement_score"
])

# ======== Matplotlib 플롯(1회 생성, 재사용) ========
plot_dpi = 100
fig, ax = plt.subplots(figsize=(frame_width / plot_dpi, frame_height / plot_dpi), dpi=plot_dpi)
(line,) = ax.plot([], [], lw=1)   # 재사용할 선
ax.set_ylim(0, 10)                # 요청: Y 범위 고정
ax.set_title("Engagement (0~10)")
ax.set_xlabel("Frame")
ax.set_ylabel("Score")
fig.tight_layout()

# ======== 실시간 상태 ========
frame_idx = 0
xs = []
ys = []
WINDOW = 600  # 최근 프레임만 스크롤 표시

# ======== 메인 루프 ========
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    image_shape = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    # 기본 기록값
    timestamp_iso = datetime.datetime.now().isoformat(timespec="milliseconds")
    face_detected = 0
    ui_eye = ui_mouth = ui_head = ui_iris = None
    engagement_score = None

    if results.multi_face_landmarks:
        landmarks_obj = results.multi_face_landmarks[0]  # 최대 1개
        landmarks = [(pt.x, pt.y, pt.z) for pt in landmarks_obj.landmark]

        render_vertices_with_alpha(frame, landmarks)

        features = extract_features(landmarks, image_shape)

        w_eye = 0.35
        w_mouth = 0.175
        w_head_rot = 0.275
        w_iris = 0.20

        eye_score       = (features["Left Eye Open"] + features["Right Eye Open"]) / 2.0
        mouth_score     = features["Mouth Closed"]
        head_score_rot  = features["Head Rotation (LR)"]
        head_score_tilt = features["Head Tilt (Up/Down)"]
        iris_score      = features["Iris Centering"]

        # 페널티
        if eye_score < 3.0:
            iris_score = -2
        if head_score_rot < 5.0:
            head_score_rot -= 7.5
        if mouth_score < 3.0:
            mouth_score -= 6.0

        engagement_score = (
            w_eye * eye_score +
            w_mouth * mouth_score +
            w_head_rot * head_score_rot +
            w_iris * iris_score
        )

        # HUD 점수 표시
        draw_text(frame, f"{engagement_score:.2f}", (frame.shape[1]-16, 34),
                  FONT_ACC, TXT_SCALE_SCORE, COLOR_SCORE, TXT_NORMAL, right_align=True)
        draw_text(frame, "Engagement", (frame.shape[1]-16, 58),
                  FONT_MAIN, TXT_SCALE_SMALL, COLOR_TEXT_SECONDARY, TXT_THIN, right_align=True)

        # 패널 점수
        ui_eye   = clamp_ui_score(eye_score)
        ui_mouth = clamp_ui_score(mouth_score)
        ui_head  = clamp_ui_score(head_score_rot)
        ui_iris  = clamp_ui_score(iris_score)

        info_lines = [
            f"Eyes  : {ui_eye}/10",
            f"Mouth : {ui_mouth}/10",
            f"Head  : {ui_head}/10",
            f"Iris  : {ui_iris}/10",
        ]
        draw_panel_bottom_right(frame, info_lines, title="Features")
        face_detected = 1
    else:
        draw_text(frame, "No face detected", (16, 26),
                  FONT_MAIN, TXT_SCALE_SMALL, COLOR_TEXT_SECONDARY, TXT_THIN)

    # ======== CSV 기록 ========
    csv_writer.writerow([
        frame_idx, timestamp_iso, face_detected,
        "" if ui_eye   is None else ui_eye,
        "" if ui_mouth is None else ui_mouth,
        "" if ui_head  is None else ui_head,
        "" if ui_iris  is None else ui_iris,
        "" if engagement_score is None else round(engagement_score, 2)
    ])

    # ======== 플롯 데이터 갱신 & 버퍼 추출 ========
    xs.append(frame_idx)
    ys.append(np.nan if engagement_score is None else float(engagement_score))
    xs_view = xs[-WINDOW:]
    ys_view = ys[-WINDOW:]

    # 선 데이터 갱신
    line.set_data(xs_view, ys_view)

    # x축 설정(포인트 0/1개 케이스 안전처리)
    if not xs_view:
        ax.set_xlim(0, WINDOW)
    elif len(xs_view) == 1:
        x = xs_view[0]
        ax.set_xlim(x - 1, x + 1)  # identical low/high 방지
    else:
        ax.set_xlim(xs_view[0], xs_view[-1])

    # 캔버스 드로우 & RGBA 버퍼 추출
    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    plot_rgba = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8).reshape(h, w, 4)
    plot_bgr  = cv2.cvtColor(plot_rgba, cv2.COLOR_RGBA2BGR)

    # 안전 리사이즈
    if (plot_bgr.shape[1], plot_bgr.shape[0]) != (frame_width, frame_height):
        plot_bgr = cv2.resize(plot_bgr, (frame_width, frame_height), interpolation=cv2.INTER_AREA)

    # ======== 영상 저장 ========
    out.write(frame)        # HUD 원본 영상
    out_plot.write(plot_bgr)  # 플롯 영상

    # 미리보기(HUD만)
    cv2.imshow(WINDOW_TITLE, frame)
    frame_idx += 1

    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

# ======== 자원 해제 ========
cap.release()
out.release()
out_plot.release()
cv2.destroyAllWindows()
csv_file.close()
plt.close(fig)  # 한 번만 만든 Figure 정리

print(f"Video saved to: {output_path}")
print(f"Plot video saved to: {plot_output_path}")
print(f"CSV saved to: {csv_path}")
