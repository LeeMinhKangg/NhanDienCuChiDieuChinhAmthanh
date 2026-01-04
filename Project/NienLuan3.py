from tkinter import *
from tkinter import messagebox
import math
import cv2
import time
import numpy as np
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import hand as htm
import os
import re
from tkinter import Toplevel, Label, Entry, Frame, Button, Checkbutton, BooleanVar, messagebox


def run_volume_control(callback):
    ptime = 0
    cap = cv2.VideoCapture(0)
    detector = htm.handDetector(detectionCon=0.7)
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volRange = volume.GetVolumeRange()
    minVol = volRange[0]
    maxVol = volRange[1]

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Không thể truy cập camera")
            break

        frame = cv2.resize(frame, (800, 600))
        frame = detector.findHands(frame)
        lmlist = detector.findPosition(frame, draw=False)

        if len(lmlist) != 0:
            x1, y1 = lmlist[4][1], lmlist[4][2]
            x2, y2 = lmlist[8][1], lmlist[8][2]
            cv2.circle(frame, (x1, y1), 15, (153, 102, 255), -1)
            cv2.circle(frame, (x2, y2), 15, (153, 102, 255), -1)
            cv2.line(frame, (x1, y1), (x2, y2), (153, 102, 255), 3)
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            cv2.circle(frame, (cx, cy), 15, (153, 102, 255), -1)
            length = math.hypot(x2 - x1, y2 - y1)
            vol = np.interp(length, [20, 260], [minVol, maxVol])
            volume.SetMasterVolumeLevel(vol, None)
            volBar = np.interp(length, [20, 260], [400, 150])
            vol_tyle = np.interp(length, [20, 260], [0, 100])

            if length < 20:
                cv2.circle(frame, (cx, cy), 15, (144, 238, 144), -1)

            cv2.rectangle(frame, (50, 150), (100, 400), (0, 255, 255), 3)
            cv2.rectangle(frame, (50, int(volBar)), (100, 400), (0, 255, 255), -1)
            cv2.putText(frame, f"{int(vol_tyle)} %", (50, 130), cv2.FONT_HERSHEY_PLAIN, 3, (255, 165, 0), 3)

        cTime = time.time()
        fps = 1 / (cTime - ptime)
        ptime = cTime

        cv2.putText(frame, f"FPS: {int(fps)}", (30, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
        cv2.imshow("Adjust Volume", frame)

        if cv2.waitKey(1) == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    callback()

def run_finger_recognition(callback):
    cap = cv2.VideoCapture(0)
    FolderPath = "Fingers"
    lst = os.listdir(FolderPath)
    lst_2 = [cv2.imread(f"{FolderPath}/{i}") for i in lst]
    pTime = 0
    detector = htm.handDetector(detectionCon=0.55)
    fingerid = [4, 8, 12, 16, 20]

    while True:
        ret, frame = cap.read()
        frame = detector.findHands(frame)
        lmList = detector.findPosition(frame, draw=False)

        if len(lmList) != 0:
            fingers = []
            if lmList[fingerid[0]][1] < lmList[fingerid[0] - 1][1]:
                fingers.append(1)
            else:
                fingers.append(0)

            for id in range(1, 5):
                if lmList[fingerid[id]][2] < lmList[fingerid[id] - 2][2]:
                    fingers.append(1)
                else:
                    fingers.append(0)

            songontay = fingers.count(1)
            h, w, c = lst_2[songontay - 1].shape
            frame[0:h, 0:w] = lst_2[songontay - 1]
            cv2.rectangle(frame, (0, 200), (150, 400), (0, 255, 0), -1)
            cv2.putText(frame, str(songontay), (30, 390), cv2.FONT_HERSHEY_PLAIN, 10, (255, 0, 0), 5)

        cTime = time.time()
        fps = 1 / (cTime - pTime)
        pTime = cTime
        cv2.putText(frame, f"FPS: {int(fps)}", (150, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
        cv2.imshow("finger_recognition", frame)

        if cv2.waitKey(1) == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    callback()

def open_finger_recognition(main_window):
    main_window.withdraw()
    run_finger_recognition(lambda: show_main_form(main_window))

def open_volume_control(main_window):
    main_window.withdraw()
    run_volume_control(lambda: show_main_form(main_window))

def show_custom_message(title, message):
    messagebox.showinfo(title, message)

def signin():
    username = user.get()  # Lấy tên người dùng từ ô nhập liệu
    password = code.get()  # Lấy mật khẩu từ ô nhập liệu

    # Kiểm tra tài khoản admin mặc định
    if username == 'admin' and password == 'admin123':
        show_custom_message('Success', 'Login successful. Role: admin')  # Hiển thị thông báo đăng nhập thành công với vai trò admin
        manage_users(root)  # Chuyển đến trang quản lý nếu người dùng là admin
        return  # Kết thúc hàm

    try:
        with open('users.txt', 'r') as file:  # Mở file chứa thông tin người dùng để đọc
            users = file.readlines()  # Đọc tất cả các dòng từ file
            for line in users:  # Duyệt từng dòng trong danh sách người dùng
                parts = line.strip().split(',')  # Tách tên người dùng và mật khẩu từ dòng

                if len(parts) != 2:  # Nếu dòng không chứa đúng hai phần, bỏ qua
                    print(f"Warning: Bỏ qua dòng không đúng định dạng: {line.strip()}")  # Cảnh báo về dòng không đúng định dạng
                    continue  # Chuyển sang dòng tiếp theo

                stored_user, stored_pass = parts  # Lấy tên người dùng và mật khẩu đã lưu

                if stored_user == username and stored_pass == password:  # Kiểm tra xem thông tin đăng nhập có khớp không
                    with open('roles.txt', 'r') as role_file:  # Mở file chứa vai trò người dùng để đọc
                        roles = role_file.readlines()  # Đọc tất cả các dòng từ file vai trò
                        for role_line in roles:  # Duyệt từng dòng trong file vai trò
                            role_parts = role_line.strip().split(',')  # Tách tên người dùng và vai trò từ dòng

                            if role_parts[0] == username:  # Kiểm tra nếu tên người dùng khớp
                                user_role = role_parts[1]  # Lấy vai trò của người dùng
                                show_custom_message('Success', f'Login successful. Role: {user_role}')  # Hiển thị thông báo đăng nhập thành công với vai trò người dùng
                                show_main_form(root, user_role)  # Chuyển đến form chính với vai trò người dùng
                                return  # Kết thúc hàm
                    show_custom_message('Error', 'Role not found')  # Hiển thị thông báo lỗi nếu không tìm thấy vai trò
                    return  # Kết thúc hàm
            show_custom_message('Error', 'Invalid username or password')  # Hiển thị thông báo lỗi nếu tên người dùng hoặc mật khẩu không hợp lệ
    except FileNotFoundError:  # Xử lý trường hợp không tìm thấy file người dùng
        show_custom_message('Error', 'User database not found')  # Hiển thị thông báo lỗi nếu không tìm thấy cơ sở dữ liệu người dùng
    except Exception as e:  # Xử lý các lỗi khác
        show_custom_message('Error', f"An error occurred: {str(e)}")  # Hiển thị thông báo lỗi với thông điệp lỗi

def signup():
    def register():
        new_user = user_entry.get()  # Lấy tên người dùng từ ô nhập liệu
        new_pass = pass_entry.get()  # Lấy mật khẩu từ ô nhập liệu
        confirm_pass = confirm_entry.get()  # Lấy mật khẩu xác nhận từ ô nhập liệu

        if new_pass != confirm_pass:  # Kiểm tra xem mật khẩu và mật khẩu xác nhận có khớp không
            show_custom_message('Error', 'Passwords do not match')  # Hiển thị thông báo lỗi nếu mật khẩu không khớp
            return  # Kết thúc hàm

        if len(new_pass) < 6:  # Kiểm tra xem mật khẩu có ít nhất 6 ký tự không
            show_custom_message('Error', 'Password must be at least 6 characters long')  # Hiển thị thông báo lỗi nếu mật khẩu quá ngắn
            return  # Kết thúc hàm

        if not re.search("[a-zA-Z]", new_pass) or not re.search("[0-9]", new_pass):  # Kiểm tra xem mật khẩu có chứa cả chữ cái và số không
            show_custom_message('Error', 'Password must contain both letters and numbers')  # Hiển thị thông báo lỗi nếu mật khẩu không chứa cả chữ cái và số
            return  # Kết thúc hàm

        if new_user == new_pass:  # Kiểm tra xem mật khẩu có giống với tên người dùng không
            show_custom_message('Error', 'Password cannot be the same as the username')  # Hiển thị thông báo lỗi nếu mật khẩu giống tên người dùng
            return  # Kết thúc hàm

        try:
            with open('users.txt', 'r') as file:  # Mở file chứa thông tin người dùng để đọc
                users = file.readlines()  # Đọc tất cả các dòng từ file
                for line in users:  # Duyệt từng dòng trong danh sách người dùng
                    print(f"Debug: Đọc dòng: {line.strip()}")  # In ra dòng đọc được để debug

                    parts = line.strip().split(',')  # Tách tên người dùng và mật khẩu từ dòng

                    if len(parts) != 2:  # Nếu dòng không chứa đúng hai phần, bỏ qua
                        print(f"Warning: Bỏ qua dòng không đúng định dạng: {line.strip()}")  # Cảnh báo về dòng không đúng định dạng
                        continue  # Chuyển sang dòng tiếp theo

                    stored_user, stored_pass = parts  # Lấy tên người dùng và mật khẩu đã lưu

                    if stored_user == new_user:  # Kiểm tra xem tên người dùng đã tồn tại chưa
                        show_custom_message('Error', 'Username already exists')  # Hiển thị thông báo lỗi nếu tên người dùng đã tồn tại
                        return  # Kết thúc hàm

            with open('users.txt', 'a') as file:  # Mở file chứa thông tin người dùng để ghi thêm
                file.write(f"{new_user},{new_pass}\n")  # Ghi tên người dùng và mật khẩu vào file

            with open('roles.txt', 'a') as role_file:  # Mở file chứa vai trò người dùng để ghi thêm
                role_file.write(f"{new_user},user\n")  # Ghi tên người dùng và vai trò "user" vào file

            show_custom_message('Success', 'Account created successfully')  # Hiển thị thông báo đăng ký thành công
            show_login_form()  # Hiển thị form đăng nhập
        except FileNotFoundError:  # Xử lý trường hợp không tìm thấy file
            with open('users.txt', 'w') as file:  # Mở file chứa thông tin người dùng để ghi mới
                file.write(f"{new_user},{new_pass}\n")  # Ghi tên người dùng và mật khẩu vào file
            with open('roles.txt', 'w') as role_file:  # Mở file chứa vai trò người dùng để ghi mới
                role_file.write(f"{new_user},user\n")  # Ghi tên người dùng và vai trò "user" vào file
            show_custom_message('Success', 'Account created successfully')  # Hiển thị thông báo đăng ký thành công
            show_login_form()  # Hiển thị form đăng nhập
        except Exception as e:  # Xử lý các lỗi khác
            show_custom_message('Error', str(e))  # Hiển thị thông báo lỗi với thông điệp lỗi

    for widget in frame.winfo_children():  # Duyệt tất cả các widget hiện có trong frame
        widget.destroy()  # Xóa tất cả các widget hiện có

    # Thay đổi kích thước frame
    frame.config(width=350, height=600)  # Đặt kích thước mới cho frame

    heading = Label(frame, text='Sign Up', fg='#57a1f8', bg='white', font=('Microsoft YaHei UI Light', 23, 'bold'))
    heading.place(x=100, y=5)  # Đặt tiêu đề "Sign Up" vào frame

    Label(frame, text='Username:', bg='white', font=('Microsoft YaHei UI Light', 11)).place(x=30, y=80)  # Đặt nhãn "Username:" vào frame
    user_entry = Entry(frame, width=25, fg='black', border=0, bg="white", font=('Microsoft YaHei UI Light', 11))
    user_entry.place(x=30, y=110)  # Đặt ô nhập liệu tên người dùng vào frame
    Frame(frame, width=295, height=2, bg='black').place(x=25, y=137)  # Đặt đường kẻ dưới ô nhập liệu tên người dùng

    Label(frame, text='Password:', bg='white', font=('Microsoft YaHei UI Light', 11)).place(x=30, y=150)  # Đặt nhãn "Password:" vào frame
    pass_entry = Entry(frame, width=25, fg='black', border=0, bg="white", font=('Microsoft YaHei UI Light', 11), show='*')
    pass_entry.place(x=30, y=180)  # Đặt ô nhập liệu mật khẩu vào frame
    Frame(frame, width=295, height=2, bg='black').place(x=25, y=207)  # Đặt đường kẻ dưới ô nhập liệu mật khẩu

    Label(frame, text='Confirm Password:', bg='white', font=('Microsoft YaHei UI Light', 11)).place(x=30, y=220)  # Đặt nhãn "Confirm Password:" vào frame
    confirm_entry = Entry(frame, width=25, fg='black', border=0, bg="white", font=('Microsoft YaHei UI Light', 11), show='*')
    confirm_entry.place(x=30, y=250)  # Đặt ô nhập liệu xác nhận mật khẩu vào frame
    Frame(frame, width=295, height=2, bg='black').place(x=25, y=277)  # Đặt đường kẻ dưới ô nhập liệu xác nhận mật khẩu

    show_password = BooleanVar(value=False)  # Biến để lưu trạng thái hiển thị mật khẩu

    def toggle_password():  # Hàm để thay đổi trạng thái hiển thị mật khẩu
        if show_password.get():  # Nếu trạng thái hiện tại là hiển thị mật khẩu
            pass_entry.config(show='')  # Hiển thị mật khẩu trong ô nhập liệu mật khẩu
            confirm_entry.config(show='')  # Hiển thị mật khẩu trong ô nhập liệu xác nhận mật khẩu
        else:  # Nếu trạng thái hiện tại là ẩn mật khẩu
            pass_entry.config(show='*')  # Ẩn mật khẩu trong ô nhập liệu mật khẩu
            confirm_entry.config(show='*')  # Ẩn mật khẩu trong ô nhập liệu xác nhận mật khẩu

    check_button = Checkbutton(frame, text="Show Password", variable=show_password, command=toggle_password, bg="white",
                               font=('Microsoft YaHei UI Light', 9))
    check_button.place(x=30, y=300)  # Đặt nút kiểm tra "Show Password" vào frame

    Button(frame, width=39, pady=7, text='Register', bg='#57a1f8', fg='white', border=0, command=register).place(x=35, y=340)  # Đặt nút "Register" vào frame và gán hàm `register` cho sự kiện nhấp chuột

    # Thêm nút Back và đặt ở góc dưới cùng bên phải
    back_button = Button(frame, text='Back to Login', bg='#57a1f8', fg='white', border=0, command=show_login_form)
    back_button.place(relx=1.0, rely=1.0, x=-10, y=-10, anchor='se')  # Đặt nút "Back to Login" vào góc dưới cùng bên phải của frame và gán hàm `show_login_form` cho sự kiện nhấp chuột

def show_login_form():
    global user, code, show_password  # Định nghĩa các biến toàn cục để sử dụng trong hàm này

    for widget in frame.winfo_children():  # Xóa tất cả các widget hiện có trong frame
        widget.destroy()

    heading = Label(frame, text='Sign in', fg='#57a1f8', bg='white', font=('Microsoft YaHei UI Light', 23, 'bold'))
    heading.place(x=100, y=5)  # Đặt tiêu đề "Sign in" vào frame

    def on_enter_user(e):
        user.delete(0, 'end')  # Xóa văn bản trong ô nhập liệu tên người dùng khi ô được chọn

    def on_leave_user(e):
        name = user.get()  # Lấy giá trị hiện tại của ô nhập liệu tên người dùng
        if name == '':
            user.insert(0, 'Username')  # Nếu ô nhập liệu trống, chèn lại văn bản "Username"

    user = Entry(frame, width=25, fg='black', border=0, bg="white", font=('Microsoft YaHei UI Light', 11))
    user.place(x=30, y=80)  # Đặt ô nhập liệu tên người dùng vào frame
    user.insert(0, 'Username')  # Chèn văn bản mặc định "Username" vào ô nhập liệu
    user.bind('<FocusIn>', on_enter_user)  # Gán sự kiện khi ô nhập liệu được chọn
    user.bind('<FocusOut>', on_leave_user)  # Gán sự kiện khi ô nhập liệu bị bỏ qua
    Frame(frame, width=295, height=2, bg='black').place(x=25, y=107)  # Đặt đường kẻ dưới ô nhập liệu tên người dùng

    def on_enter_code(e):
        if show_password.get():  # Nếu trạng thái hiển thị mật khẩu là True
            code.config(show='')  # Hiển thị mật khẩu trong ô nhập liệu mật khẩu
        else:
            code.config(show='*')  # Ẩn mật khẩu trong ô nhập liệu mật khẩu
        code.delete(0, 'end')  # Xóa văn bản trong ô nhập liệu mật khẩu khi ô được chọn

    def on_leave_code(e):
        if show_password.get():  # Nếu trạng thái hiển thị mật khẩu là True
            code.config(show='')  # Hiển thị mật khẩu trong ô nhập liệu mật khẩu
        else:
            code.config(show='*')  # Ẩn mật khẩu trong ô nhập liệu mật khẩu
        if code.get() == '':
            code.insert(0, 'Password')  # Nếu ô nhập liệu trống, chèn lại văn bản "Password"

    code = Entry(frame, width=25, fg='black', border=0, bg="white", font=('Microsoft YaHei UI Light', 11), show='*')
    code.place(x=30, y=150)  # Đặt ô nhập liệu mật khẩu vào frame
    code.insert(0, 'Password')  # Chèn văn bản mặc định "Password" vào ô nhập liệu
    code.bind('<FocusIn>', on_enter_code)  # Gán sự kiện khi ô nhập liệu mật khẩu được chọn
    code.bind('<FocusOut>', on_leave_code)  # Gán sự kiện khi ô nhập liệu mật khẩu bị bỏ qua
    Frame(frame, width=295, height=2, bg='black').place(x=25, y=177)  # Đặt đường kẻ dưới ô nhập liệu mật khẩu

    show_password = BooleanVar(value=False)  # Biến để lưu trạng thái hiển thị mật khẩu

    def toggle_password():  # Hàm để thay đổi trạng thái hiển thị mật khẩu
        if show_password.get():  # Nếu trạng thái hiển thị mật khẩu là True
            code.config(show='')  # Hiển thị mật khẩu trong ô nhập liệu mật khẩu
        else:
            code.config(show='*')  # Ẩn mật khẩu trong ô nhập liệu mật khẩu

    check_button = Checkbutton(frame, text="Show Password", variable=show_password, command=toggle_password, bg="white", font=('Microsoft YaHei UI Light', 9))
    check_button.place(x=30, y=190)  # Đặt nút kiểm tra "Show Password" vào frame

    Button(frame, width=39, pady=7, text='Sign in', bg='#57a1f8', fg='white', border=0, command=signin).place(x=35, y=220)  # Đặt nút "Sign in" vào frame và gán hàm `signin` cho sự kiện nhấp chuột

    label = Label(frame, text="Don't have an account?", fg='black', bg='white', font=('Microsoft YaHei UI Light', 9))
    label.place(x=75, y=270)  # Đặt nhãn "Don't have an account?" vào frame

    sign_up = Button(frame, width=6, text='Sign up', border=0, bg='white', cursor='hand2', fg='#57a1f8', command=signup)
    sign_up.place(x=215, y=270)  # Đặt nút "Sign up" vào frame và gán hàm `signup` cho sự kiện nhấp chuột

def show_main_form(previous_window, user_role):
    previous_window.withdraw()  # Ẩn cửa sổ trước đó (cửa sổ đăng nhập hoặc đăng ký)

    main_window = Toplevel()  # Tạo cửa sổ mới (cửa sổ chính)
    main_window.title("Main Form")  # Đặt tiêu đề cho cửa sổ chính
    main_window.geometry("925x500+300+200")  # Đặt kích thước và vị trí cho cửa sổ chính
    main_window.configure(bg="#fff")  # Đặt màu nền cho cửa sổ chính
    main_window.resizable(False, False)  # Ngăn không cho người dùng thay đổi kích thước cửa sổ

    def on_close():
        main_window.destroy()  # Đóng cửa sổ chính
        previous_window.deiconify()  # Hiển thị lại cửa sổ trước đó

    main_window.protocol("WM_DELETE_WINDOW", on_close)  # Gán hàm on_close cho sự kiện đóng cửa sổ

    heading = Label(main_window, text="Main Form", fg="#57a1f8", bg="white",
                    font=("Microsoft YaHei UI Light", 23, "bold"))
    heading.pack(pady=20)  # Đặt tiêu đề vào cửa sổ chính với khoảng cách bên trên và bên dưới

    # Nút Run Finger Recognition hiển thị cho tất cả người dùng
    run_finger_recognition_button = Button(main_window, width=39, pady=7, text="Run Finger Recognition", bg="#57a1f8", fg="white",
                                           border=0, command=lambda: run_finger_recognition(main_window))
    run_finger_recognition_button.pack(pady=20)  # Đặt nút Run Finger Recognition vào cửa sổ chính với khoảng cách bên trên và bên dưới

    # Nút Run Volume Control hiển thị cho vai trò manager
    if user_role == "manager":
        run_volume_control_button = Button(main_window, width=39, pady=7, text="Run Volume Control", bg="#57a1f8", fg="white",
                                           border=0, command=lambda: run_volume_control(main_window))
        run_volume_control_button.pack(pady=20)  # Đặt nút Run Volume Control vào cửa sổ chính nếu vai trò là manager

    # Nút Thoát hiển thị cho tất cả người dùng và có màu đỏ
    logout_button = Button(main_window, width=39, pady=7, text="Thoát", bg="red", fg="white",
                           border=0, command=on_close)
    logout_button.pack(pady=20)  # Đặt nút Thoát vào cửa sổ chính với khoảng cách bên trên và bên dưới

    main_window.mainloop()  # Bắt đầu vòng lặp chính của cửa sổ chính

def manage_users(previous_window):
    previous_window.withdraw()  # Ẩn cửa sổ trước đó (cửa sổ chính)

    manage_window = Toplevel()  # Tạo cửa sổ mới (cửa sổ quản lý người dùng)
    manage_window.title("Manage Users")  # Đặt tiêu đề cho cửa sổ quản lý người dùng
    manage_window.geometry("500x400")  # Đặt kích thước cho cửa sổ quản lý người dùng
    manage_window.configure(bg="#fff")  # Đặt màu nền cho cửa sổ quản lý người dùng
    manage_window.resizable(False, False)  # Ngăn không cho người dùng thay đổi kích thước cửa sổ

    # Đặt form ở giữa màn hình
    manage_window.update_idletasks()  # Cập nhật thông tin kích thước cửa sổ để tính toán chính xác
    width = manage_window.winfo_width()  # Lấy chiều rộng của cửa sổ
    height = manage_window.winfo_height()  # Lấy chiều cao của cửa sổ
    x = (manage_window.winfo_screenwidth() // 2) - (width // 2)  # Tính toán tọa độ x để căn giữa
    y = (manage_window.winfo_screenheight() // 2) - (height // 2)  # Tính toán tọa độ y để căn giữa
    manage_window.geometry('{}x{}+{}+{}'.format(width, height, x, y))  # Đặt kích thước và vị trí cho cửa sổ

    def on_close():
        manage_window.destroy()  # Đóng cửa sổ quản lý người dùng
        previous_window.deiconify()  # Hiển thị lại cửa sổ trước đó

    manage_window.protocol("WM_DELETE_WINDOW", on_close)  # Gán hàm on_close cho sự kiện đóng cửa sổ

    heading = Label(manage_window, text="Manage Users", fg="#57a1f8", bg="white",
                    font=("Microsoft YaHei UI Light", 23, "bold"))
    heading.pack(pady=20)  # Đặt tiêu đề vào cửa sổ quản lý người dùng với khoảng cách bên trên và bên dưới

    # Treeview to show users and their roles
    tree = ttk.Treeview(manage_window, columns=("Username", "Role"), show='headings')  # Tạo treeview để hiển thị người dùng và vai trò
    tree.heading("Username", text="Username")  # Đặt tiêu đề cột "Username"
    tree.heading("Role", text="Role")  # Đặt tiêu đề cột "Role"
    tree.pack(pady=20, padx=20, fill='x')  # Đặt treeview vào cửa sổ với khoảng cách bên trên, bên trái và bên phải

    def load_users():
        tree.delete(*tree.get_children())  # Xóa tất cả các mục hiện có trong treeview
        try:
            with open('roles.txt', 'r') as role_file:  # Mở file roles.txt để đọc dữ liệu
                for line in role_file:
                    username, role = line.strip().split(',')  # Tách tên người dùng và vai trò
                    tree.insert('', 'end', values=(username, role))  # Thêm người dùng và vai trò vào treeview
        except FileNotFoundError:
            messagebox.showerror("Error", "roles.txt file not found")  # Hiển thị lỗi nếu file không được tìm thấy

    def on_user_select(event):
        selected_item = tree.selection()  # Lấy mục được chọn trong treeview
        if not selected_item:
            return  # Nếu không có mục nào được chọn, thoát khỏi hàm

        selected_user, selected_role = tree.item(selected_item, 'values')  # Lấy tên người dùng và vai trò của mục được chọn
        is_manager_var.set(selected_role == "manager")  # Cập nhật trạng thái của checkbox dựa trên vai trò

    tree.bind('<<TreeviewSelect>>', on_user_select)  # Gán hàm on_user_select cho sự kiện chọn mục trong treeview

    is_manager_var = BooleanVar()  # Khởi tạo biến Boolean để theo dõi trạng thái của checkbox
    frame = tk.Frame(manage_window, bg="white")  # Tạo khung để chứa checkbox và nút
    frame.pack(pady=10)  # Đặt khung vào cửa sổ với khoảng cách bên trên

    manager_checkbutton = Checkbutton(frame, text="Manager", variable=is_manager_var, onvalue=True,
                                      offvalue=False,
                                      bg="white", font=('Microsoft YaHei UI Light', 11))  # Tạo checkbox để chọn vai trò "manager"
    manager_checkbutton.pack(side="left", padx=10)  # Đặt checkbox vào khung với khoảng cách bên trái

    def show_custom_message(title, message):
        messagebox.showinfo(title, message)  # Hiển thị thông báo

    def update_role():
        selected_item = tree.selection()  # Lấy mục được chọn trong treeview
        if not selected_item:
            show_custom_message('Error', 'No user selected')  # Hiển thị lỗi nếu không có mục nào được chọn
            return

        selected_user = tree.item(selected_item, 'values')[0]  # Lấy tên người dùng của mục được chọn
        new_role = "manager" if is_manager_var.get() else "user"  # Xác định vai trò mới dựa trên trạng thái của checkbox

        try:
            with open('roles.txt', 'r') as role_file:  # Mở file roles.txt để đọc dữ liệu
                roles = role_file.readlines()  # Đọc tất cả các dòng từ file

            with open('roles.txt', 'w') as role_file:  # Mở file roles.txt để ghi dữ liệu
                for role_line in roles:
                    username, role = role_line.strip().split(',')  # Tách tên người dùng và vai trò
                    if username == selected_user:
                        role_file.write(f"{username},{new_role}\n")  # Cập nhật vai trò của người dùng được chọn
                    else:
                        role_file.write(role_line)  # Ghi các dòng không thay đổi

            load_users()  # Tải lại danh sách người dùng
            show_custom_message('Success', f'Role for {selected_user} updated to {new_role}')  # Hiển thị thông báo thành công
        except FileNotFoundError:
            show_custom_message('Error', 'roles.txt file not found')  # Hiển thị lỗi nếu file không được tìm thấy
        except Exception as e:
            show_custom_message('Error', str(e))  # Hiển thị lỗi nếu có ngoại lệ xảy ra

    Button(frame, width=20, text='Update Role', bg='#57a1f8', fg='white', border=0,
           command=update_role).pack(side="left", padx=10)  # Tạo nút để cập nhật vai trò và đặt vào khung với khoảng cách bên trái

    load_users()  # Tải danh sách người dùng khi cửa sổ quản lý người dùng được mở

    manage_window.mainloop()  # Bắt đầu vòng lặp chính của cửa sổ quản lý người dùng

root = Tk()  # Tạo đối tượng cửa sổ chính của ứng dụng
root.title('Login')  # Đặt tiêu đề cửa sổ chính là 'Login'
root.geometry('925x500+300+200')  # Đặt kích thước và vị trí của cửa sổ chính (width x height + x_offset + y_offset)
root.configure(bg='#fff')  # Đặt màu nền của cửa sổ chính là trắng
root.resizable(False, False)  # Ngăn không cho người dùng thay đổi kích thước cửa sổ chính

img = Image.open("login.png")  # Mở file hình ảnh 'login.png'
img = img.resize((300, 300), Image.LANCZOS)  # Thay đổi kích thước hình ảnh thành 300x300 pixel
img = ImageTk.PhotoImage(img)  # Chuyển đổi hình ảnh thành định dạng có thể sử dụng trong Tkinter
Label(root, image=img, bg='white').place(x=50, y=50)  # Đặt hình ảnh vào cửa sổ chính ở vị trí (50, 50) với nền trắng

frame = Frame(root, width=350, height=350, bg='white')  # Tạo khung (frame) để chứa các widget khác với kích thước 350x350 pixel và nền trắng
frame.place(x=480, y=70)  # Đặt khung vào cửa sổ chính ở vị trí (480, 70)

show_login_form()  # Gọi hàm để hiển thị form đăng nhập trong khung

root.mainloop()  # Bắt đầu vòng lặp chính của ứng dụng để xử lý các sự kiện
