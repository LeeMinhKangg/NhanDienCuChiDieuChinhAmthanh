import cv2
import mediapipe as mp
import time

class handDetector():
    def __init__(self, mode=False, maxHands=2, detectionCon=0.5, trackCon=0.5):
        # Khởi tạo các tham số cho bộ phát hiện bàn tay
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        # Khởi tạo đối tượng MediaPipe để phát hiện bàn tay
        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(static_image_mode=self.mode,
                                        max_num_hands=self.maxHands,
                                        min_detection_confidence=self.detectionCon,
                                        min_tracking_confidence=self.trackCon)
        # Khởi tạo công cụ vẽ của MediaPipe
        self.mpDraw = mp.solutions.drawing_utils

    def findHands(self, img, draw=True):
        # Chuyển đổi ảnh từ BGR sang RGB
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # Xử lý ảnh để phát hiện bàn tay
        self.results = self.hands.process(imgRGB)

        # Nếu phát hiện thấy bàn tay
        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    # Vẽ các điểm mốc và kết nối lên ảnh
                    self.mpDraw.draw_landmarks(img, handLms, self.mpHands.HAND_CONNECTIONS)
        return img

    def findPosition(self, img, handNo=0, draw=True):
        lmList = []
        # Nếu phát hiện thấy bàn tay
        if self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[handNo]
            for id, lm in enumerate(myHand.landmark):
                # Lấy kích thước ảnh
                h, w, c = img.shape
                # Tính toán vị trí (x, y) của từng điểm mốc
                cx, cy = int(lm.x * w), int(lm.y * h)
                # Thêm điểm mốc vào danh sách
                lmList.append([id, cx, cy])
                if draw:
                    # Vẽ điểm tròn tại vị trí điểm mốc
                    cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)
        return lmList

def main():
    pTime = 0  # Thời gian trước đó
    cTime = 0  # Thời gian hiện tại
    cap = cv2.VideoCapture(0)  # Mở camera (chỉ số camera có thể là 0 hoặc 1 tùy hệ thống)
    detector = handDetector()  # Tạo đối tượng phát hiện bàn tay
    while True:
        success, img = cap.read()  # Đọc một khung hình từ camera
        if not success:
            break
        img = detector.findHands(img)  # Phát hiện và vẽ bàn tay trên ảnh
        lmList = detector.findPosition(img)  # Lấy vị trí các điểm mốc trên bàn tay
        if len(lmList) != 0:
            print(lmList[4])  # In ra vị trí của điểm mốc thứ 4 (đầu ngón tay cái)

        cTime = time.time()  # Lấy thời gian hiện tại
        fps = 1 / (cTime - pTime)  # Tính FPS
        pTime = cTime  # Cập nhật thời gian trước đó

        cv2.putText(img, str(int(fps)), (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)  # Hiển thị FPS lên ảnh

        cv2.imshow("Image", img)  # Hiển thị ảnh
        if cv2.waitKey(1) & 0xFF == ord('q'):  # Thoát vòng lặp nếu nhấn phím 'q'
            break

    cap.release()  # Giải phóng camera
    cv2.destroyAllWindows()  # Đóng tất cả các cửa sổ OpenCV

if __name__ == "__main__":
    main()  # Gọi hàm main nếu đây là file chạy chính
