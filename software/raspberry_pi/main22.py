import os
import time
import cv2
import numpy as np
import serial
import datetime
import tflite_runtime.interpreter as tflite

# --
# DISPLAY / HEADLESS
# --
NO_CONSOLE = False
if NO_CONSOLE:
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
else:
    os.environ["DISPLAY"] = ":0"
    os.environ["XAUTHORITY"] = "/home/admin/.Xauthority"
    os.environ["QT_QPA_PLATFORM"] = "xcb"

# --
# CONFIG
# --
CAMERA_INDEX = 0
SERIAL_PORT  = "/dev/ttyUSB0"
BAUD         = 115200

FRAME_W, FRAME_H = 640, 640
GAMMA = 1.0

# Control logic (steering)
CENTER_DEADBAND  = 0.16
GENTLE_THRESHOLD = 0.56

# Control logic (distance via box-area fraction of ROI)
TARGET_AREA = 0.08
AREA_TOL    = 0.03

SEND_EVERY_MS = 120

# ROI (fraction of full frame)
ROI_X0, ROI_Y0 = 0.00, 0.15
ROI_X1, ROI_Y1 = 1.00, 1.00

# Locking / smoothing
CONFIRM_FRAMES = 3
SMOOTH_ALPHA   = 0.75
MAX_JUMP_FRAC  = 0.12

# Hold behavior (prevents instant stop)
HOLD_FRAMES_AFTER_LOST = 8   # keep tracking/commanding this many frames after last detection
MIN_CMD_HOLD_FRAMES    = 3   # resist switching commands too fast
SWITCH_PENALTY         = 6e5 # higher = harder to switch targets

# AI (TFLite detect: output (1,5,8400))
AI_MODEL_PATH = "/home/admin/models/best_float16.tflite"
AI_IMGSZ      = 640
AI_CONF       = 0.35
AI_EVERY_N    = 3
AI_NMS_IOU    = 0.45
AI_TOPK       = 100

# Recording
RECORD_VIDEO = True
RECORD_FPS   = 20
RECORD_DIR   = "/home/admin/recordings"

cmd_word = "NONE"

# --
# MOTOR DECISION
# --
def pick_cmd_char(cx_norm, area_frac):
    """
    cx_norm: -1..+1 (left..right)
    area_frac: fraction of ROI area covered by target bbox
    """
    global cmd_word

    err = cx_norm
    aerr = abs(err)

    # steering
    if aerr > GENTLE_THRESHOLD:
        cmd_word = "Steer R" if err > 0 else "Steer L"
        turn = 'r' if err > 0 else 'l'
    elif aerr > CENTER_DEADBAND:
        cmd_word = "Soft R" if err > 0 else "Soft L"
        turn = 'e' if err > 0 else 'q'
    else:
        turn = None

    # distance
    if area_frac <= 1e-6:
        move = 's'
    elif area_frac < TARGET_AREA - AREA_TOL:
        move = 'f'
    elif area_frac > TARGET_AREA + AREA_TOL:
        move = 'b'
    else:
        move = 's'

    return turn or move

# --
# HELPERS
# --
def crop_roi(frame):
    h, w = frame.shape[:2]
    x0 = int(ROI_X0 * w); y0 = int(ROI_Y0 * h)
    x1 = int(ROI_X1 * w); y1 = int(ROI_Y1 * h)
    roi = frame[y0:y1, x0:x1]
    return roi, (x0, y0)

def iou_xyxy(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    sect_x1 = max(ax1, bx1)
    sect_y1 = max(ay1, by1)
    sect_x2 = min(ax2, bx2)
    sect_y2 = min(ay2, by2)
    iw = max(0.0, sect_x2 - sect_x1)
    ih = max(0.0, sect_y2 - sect_y1)
    inter = iw * ih
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter + 1e-9
    return inter / union

def nms(dets, iou_thr=0.45, max_det=50):
    dets = sorted(dets, key=lambda d: d["conf"], reverse=True)
    keep = []
    for d in dets:
        if len(keep) >= max_det:
            break
        ok = True
        for k in keep:
            if iou_xyxy(d["box"], k["box"]) > iou_thr:
                ok = False
                break
        if ok:
            keep.append(d)
    return keep

def preprocess_for_tflite(roi_bgr, input_detail):
    img = cv2.resize(roi_bgr, (AI_IMGSZ, AI_IMGSZ), interpolation=cv2.INTER_LINEAR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    x = (img.astype(np.float32) / 255.0)[None, ...]  # NHWC

    dtype = input_detail["dtype"]
    if dtype == np.uint8:
        scale, zero = input_detail.get("quantization", (0.0, 0))
        if scale and scale != 0.0:
            x = (x / scale + zero).astype(np.uint8)
        else:
            x = (x * 255.0).astype(np.uint8)
    elif dtype == np.int8:
        scale, zero = input_detail.get("quantization", (0.0, 0))
        if scale and scale != 0.0:
            x = (x / scale + zero).astype(np.int8)
        else:
            x = (x * 127.0).astype(np.int8)
    else:
        x = x.astype(dtype)

    return x

def decode_yolo_1x5x8400(y, conf_thr, iou_thr, topk):
    # y: (1,5,8400) -> (8400,5)
    y = y[0].T.astype(np.float32)
    cx = y[:, 0]; cy = y[:, 1]; w = y[:, 2]; h = y[:, 3]; conf = y[:, 4]

    m = conf >= conf_thr
    if not np.any(m):
        return []

    cx, cy, w, h, conf = cx[m], cy[m], w[m], h[m], conf[m]

    if conf.size > topk:
        sel = np.argsort(conf)[-topk:]
        cx, cy, w, h, conf = cx[sel], cy[sel], w[sel], h[sel], conf[sel]

    # coords may be normalized (0..1-ish)
    if (cx.max() <= 1.5 and cy.max() <= 1.5 and w.max() <= 1.5 and h.max() <= 1.5):
        cx *= AI_IMGSZ; cy *= AI_IMGSZ; w *= AI_IMGSZ; h *= AI_IMGSZ

    x1 = np.clip(cx - w / 2.0, 0, AI_IMGSZ)
    y1 = np.clip(cy - h / 2.0, 0, AI_IMGSZ)
    x2 = np.clip(cx + w / 2.0, 0, AI_IMGSZ)
    y2 = np.clip(cy + h / 2.0, 0, AI_IMGSZ)

    dets = []
    for i in range(x1.shape[0]):
        if x2[i] <= x1[i] or y2[i] <= y1[i]:
            continue
        dets.append({
            "box": np.array([float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])], dtype=np.float32),
            "conf": float(conf[i]),
        })

    return nms(dets, iou_thr=iou_thr, max_det=50)

def draw_guides(frame, roi_w, roi_h, ox, oy, cx_smooth, area_smooth):
    # ROI outline
    cv2.rectangle(frame, (ox, oy), (ox + roi_w, oy + roi_h), (255, 255, 255), 1)

    # Vertical steering boundaries (in ROI pixel coords)
    center = roi_w / 2.0
    left_soft  = center - CENTER_DEADBAND  * center
    right_soft = center + CENTER_DEADBAND  * center
    left_hard  = center - GENTLE_THRESHOLD * center
    right_hard = center + GENTLE_THRESHOLD * center

    for x in [left_hard, left_soft, center, right_soft, right_hard]:
        X = int(x) + ox
        cv2.line(frame, (X, oy), (X, oy + roi_h), (255, 255, 255), 1)

    far_thr  = TARGET_AREA - AREA_TOL
    near_thr = TARGET_AREA + AREA_TOL
    cv2.putText(frame, f"cx_norm:{cx_smooth:+.2f}", (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
    cv2.putText(frame, f"area:{area_smooth:.3f}  far<{far_thr:.3f}  ok~{TARGET_AREA:.3f}  near>{near_thr:.3f}",
                (10, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

def make_writer():
    """
    Timestamped writer + codec fallback + open-check.
    Returns (writer, path) or (None, None).
    """
    if not RECORD_VIDEO:
        return None, None

    os.makedirs(RECORD_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(RECORD_DIR, f"run_{stamp}_overlay.mp4")

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    w = cv2.VideoWriter(out_path, fourcc, RECORD_FPS, (FRAME_W, FRAME_H))

    if not w.isOpened():
        print("[REC] mp4v failed, trying AVI/XVID fallback")
        out_path = os.path.join(RECORD_DIR, f"run_{stamp}_overlay.avi")
        fourcc = cv2.VideoWriter_fourcc(*"XVID")
        w = cv2.VideoWriter(out_path, fourcc, RECORD_FPS, (FRAME_W, FRAME_H))

    if not w.isOpened():
        print("[REC] ERROR: VideoWriter could not open. Recording disabled.")
        return None, None

    print("[REC] Recording to:", out_path)
    return w, out_path

# --
# MAIN
# --
def main():
    global cmd_word

    # Serial
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD, timeout=0)
        time.sleep(2)
        ser.write(b't')
        ser.write(b']')
    except Exception as e:
        print("[SER] serial failed:", e)
        ser = None

    # Camera
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)

    # Gamma LUT
    table = np.array([(i / 255.0) ** (1 / GAMMA) * 255 for i in range(256)]).astype("uint8")

    # Video writer (FIXED)
    writer, rec_path = make_writer()

    # Load TF Lite
    print("[AI] Loading TF Lite…")
    interpreter = tflite.Interpreter(model_path=AI_MODEL_PATH)
    interpreter.allocate_tensors()
    inp = interpreter.get_input_details()[0]
    out0 = interpreter.get_output_details()[0]
    print("[AI] Input:", inp["shape"], inp["dtype"], "quant", inp.get("quantization", None))
    print("[AI] Output:", out0["shape"], out0["dtype"], "quant", out0.get("quantization", None))
    print("[AI] Ready.")

    # Tracking state
    have_lock = False
    lock_cx = None
    lock_age = 0

    cx_smooth = 0.0
    area_smooth = 0.0

    last_cmd = 's'
    last_send_ms = 0.0
    cmd_hold = 0

    frame_i = 0
    last_seen_frame = -999999
    last_best = None  # (cx, cy, area, conf, (x1,y1,x2,y2), roi_w, roi_h, ox, oy)

    try:
        while True:
            frame_i += 1
            ret, frame = cap.read()
            if not ret:
                break

            # DEBUG: print raw camera size once
            if frame_i == 1:
                print("[CAM] raw frame size:", frame.shape[1], "x", frame.shape[0])

            # FIX: force exact size for writer + model
            if frame.shape[1] != FRAME_W or frame.shape[0] != FRAME_H:
                frame = cv2.resize(frame, (FRAME_W, FRAME_H), interpolation=cv2.INTER_AREA)

            frame = cv2.LUT(frame, table)
            roi, (ox, oy) = crop_roi(frame)
            roi_h, roi_w = roi.shape[:2]
            if roi.size == 0:
                continue

            best = None  # (score, cx, cy, area, conf, (x1,y1,x2,y2))

            # Run AI occasionally
            if frame_i % AI_EVERY_N == 0:
                x_in = preprocess_for_tflite(roi, inp)
                interpreter.set_tensor(inp["index"], x_in)
                interpreter.invoke()
                y = interpreter.get_tensor(out0["index"])

                # Dequantize output if needed
                if y.dtype in (np.uint8, np.int8):
                    scale, zero = out0.get("quantization", (0.0, 0))
                    if scale and scale != 0.0:
                        y = (y.astype(np.float32) - zero) * scale
                    else:
                        y = y.astype(np.float32)

                dets = decode_yolo_1x5x8400(y, AI_CONF, AI_NMS_IOU, AI_TOPK)

                sx = roi_w / AI_IMGSZ
                sy = roi_h / AI_IMGSZ

                for d in dets:
                    x1m, y1m, x2m, y2m = d["box"]
                    conf = d["conf"]

                    x1 = x1m * sx; y1 = y1m * sy
                    x2 = x2m * sx; y2 = y2m * sy

                    cx = (x1 + x2) / 2.0
                    cy = (y1 + y2) / 2.0
                    area = max(0.0, (x2 - x1)) * max(0.0, (y2 - y1))

                    # Prefer lower (bigger y2), bigger box, higher conf
                    score = (y2 * 1e6) + area + conf * 1e5

                    # Resist switching targets
                    if last_best is not None:
                        prev_cx = last_best[0]
                        jump = abs(cx - prev_cx) / max(1.0, roi_w)
                        score -= jump * SWITCH_PENALTY

                    # Prevent absurd jumps while locked
                    if have_lock and lock_cx is not None:
                        jump2 = abs(cx - lock_cx) / max(1.0, roi_w)
                        if jump2 > MAX_JUMP_FRAC:
                            continue

                    if best is None or score > best[0]:
                        best = (score, cx, cy, area, conf, (x1, y1, x2, y2))

                if best:
                    last_seen_frame = frame_i
                    _, cx, cy, area, conf, box = best
                    last_best = (cx, cy, area, conf, box, roi_w, roi_h, ox, oy)

            # Decide whether we use current best or hold last best
            using_hold = (last_best is not None) and ((frame_i - last_seen_frame) <= HOLD_FRAMES_AFTER_LOST)

            if best:
                _, cx, cy, area, conf, (x1, y1, x2, y2) = best
                using = True
            elif using_hold:
                cx, cy, area, conf, (x1, y1, x2, y2), roi_w2, roi_h2, ox2, oy2 = last_best
                ox, oy = ox2, oy2
                roi_w, roi_h = roi_w2, roi_h2
                using = True
            else:
                using = False

            # Compute commands
            cmd = last_cmd
            if using:
                if not have_lock:
                    have_lock = True
                    lock_cx = cx
                    lock_age = 1
                else:
                    lock_cx = 0.7 * lock_cx + 0.3 * cx
                    lock_age += 1

                cx_norm = (cx - roi_w / 2.0) / (roi_w / 2.0)
                area_frac = area / (roi_w * roi_h)

                cx_smooth = SMOOTH_ALPHA * cx_smooth + (1 - SMOOTH_ALPHA) * cx_norm
                area_smooth = SMOOTH_ALPHA * area_smooth + (1 - SMOOTH_ALPHA) * area_frac

                new_cmd = last_cmd
                if lock_age >= CONFIRM_FRAMES:
                    new_cmd = pick_cmd_char(cx_smooth, area_smooth)

                # Resist quick toggling
                if new_cmd != last_cmd and cmd_hold < MIN_CMD_HOLD_FRAMES:
                    cmd_hold += 1
                    cmd = last_cmd
                else:
                    cmd_hold = 0
                    cmd = new_cmd

                # Draw our detection box
                cv2.rectangle(frame, (int(x1) + ox, int(y1) + oy), (int(x2) + ox, int(y2) + oy), (255, 255, 255), 2)
                cv2.circle(frame, (int(cx) + ox, int(cy) + oy), 4, (255, 255, 255), -1)
                cv2.putText(frame, f"AI {conf:.2f}", (10, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            else:
                # Fully lost
                cmd = 's'
                have_lock = False
                lock_cx = None
                lock_age = 0

            # Always draw guides
            draw_guides(frame, roi_w, roi_h, ox, oy, cx_smooth, area_smooth)

            # Send serial command
            now_ms = time.time() * 1000.0
            if ser and (cmd != last_cmd or (now_ms - last_send_ms) > SEND_EVERY_MS):
                ser.write(cmd.encode())
                last_cmd = cmd
                last_send_ms = now_ms

            cv2.putText(frame, f"cmd:{cmd}  {cmd_word}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            if writer:
                writer.write(frame)
                if frame_i % 60 == 0:
                    print("[REC] wrote", frame_i, "frames")

            cv2.imshow("plastic-targeter", frame)
            if cv2.waitKey(1) & 0xFF in (27, ord('q')):
                break

    finally:
        cap.release()
        if writer:
            writer.release()
        cv2.destroyAllWindows()

        if ser:
            try:
                ser.write(b's')
                ser.write(b't')
            except Exception:
                pass
            ser.close()

        if rec_path:
            print("[REC] Finished:", rec_path)

if __name__ == "__main__":
    main()



