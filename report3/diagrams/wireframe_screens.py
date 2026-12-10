"""The screen layout wireframe of every use case of the SRS (section 2, "a. Screen Layouts"), as data.

Drawn from the app itself (the running frontend and its source, December 2026): the same pages, menus, titles,
labels, buttons and table columns, in plain boxes. Where a decided SRS override changes a screen that the app does not
follow yet, the wireframe shows the decided version; the comment above such a screen names the override. Things the
app has but the SRS leaves out (demo sign-in accounts, the "other request" tab, menu and dish libraries) are not drawn.

SCREENS maps a use case number to its Screen (wireframe.py). Sample data (names, codes, dates) is made up; person names
are plain names (the app's demo accounts carry the role in the name, e.g. "Cô Phạm Thu Hà (Giáo vụ)", which would
show the role twice next to the role label).
"""
from __future__ import annotations

from wireframe import (Button, Buttons, Card, Columns, Dialog, Field, Fields, Heading, Link, Menu, Notice, PageHeader,
                       Panel, Placeholder, Screen, Stats, Table, Tabs, Text)

# --- the left menus of the portals, as in the app (layouts/MainLayout.tsx) ------------------------------------------
KITCHEN_GROUP = ("Báo cáo suất ăn Bếp", ["Tổng hợp & Chốt suất", "Danh sách nhận suất", "Nhật ký biến động",
                                         "Báo cáo thống kê"])
# OVR-25: "Yêu cầu cấp tài khoản" becomes "Tài khoản phụ huynh" (Office Staff create the accounts).
OFFICE = Menu([KITCHEN_GROUP,
               ("Giáo vụ & Văn phòng", ["Hồ sơ học sinh", "Lớp học & Xếp lớp", "Tài khoản phụ huynh",
                                        "Xử lý đơn hành chính", "Theo dõi chuyên cần", "Lịch năm học & Học bù",
                                        "Nhật ký hệ thống", "Phát thông báo trường"])],
              user="Phạm Thu Hà", role="Giáo vụ")
BOARD = Menu([("Ban giám hiệu", ["Hồ sơ học sinh", "Lớp học & Xếp lớp", "Phê duyệt đơn cấp trường",
                                 "Duyệt đơn xin nghỉ", "Theo dõi chuyên cần", "Danh sách bán trú", "Báo cáo bán trú",
                                 "Danh sách nhân sự", "Nhật ký hệ thống", "Phát thông báo trường"])],
             user="Trần Đức Minh", role="Ban Giám hiệu")
TEACHER = Menu([("Giáo viên chủ nhiệm", ["Lớp chủ nhiệm", "Bán trú lớp học", "Điểm danh & Chuyên cần",
                                         "Duyệt đơn xin nghỉ", "Sổ liên lạc lớp"])],
               user="Nguyễn Mai Hương", role="Giáo viên")
PARENT = Menu([("Cổng phụ huynh", ["Hồ sơ các con", "Sổ liên lạc điện tử", "Đăng ký bán trú", "Đơn xin nghỉ học",
                                   "Chuyên cần của con", "Gửi đơn & Giấy tờ"])],
              user="Trần Văn Nam", role="Phụ huynh")
SERVICE = Menu([KITCHEN_GROUP], user="Lê Thị Bích", role="Nhân viên bếp")
# OVR-25: "Duyệt yêu cầu cấp tài khoản" becomes the read-only "Tài khoản phụ huynh" list.
ADMIN = Menu([("Quản trị hệ thống", ["Quản lý tài khoản", "Danh sách nhân sự", "Tài khoản phụ huynh",
                                     "Cấu hình hệ thống", "Nhật ký hệ thống"])],
             user="Đỗ Minh Quân", role="Quản trị viên")

PASSWORD_RULE = "Tối thiểu 8 ký tự, gồm chữ hoa, thường, số, ký tự đặc biệt"
PAGER = Text("Hiển thị 1–10 / 34      ← Trang trước    Trang 1 / 4    Trang sau →")

SCREENS: dict[int, Screen] = {}


def screen(number: int, s: Screen) -> None:
    SCREENS[number] = s


# === 2.1 Authentication & Profile ===================================================================================
# OVR-09: sign in with the email address. The app's demo "sample accounts" block is left out.
screen(1, Screen("Đăng nhập", "/login", body=[
    Card(width=420, blocks=[
        Placeholder("SAWP Platform"),
        Heading("Đăng nhập", size=18),
        Text("Hệ thống Quản lý Hành chính & Bán trú Tiểu học"),
        Fields([Field("EMAIL", "vd: ten@truong.edu.vn")]),
        Fields([Field("MẬT KHẨU", "••••••••")]),
        Buttons([Button("Đăng nhập ngay", primary=True)]),
        Link("Quên mật khẩu?", align="right"),
    ]),
]))

PROFILE_HEADER = PageHeader("Cá nhân · /profile", "Hồ sơ cá nhân",
                            "Xem và cập nhật thông tin cá nhân, liên hệ và mật khẩu của tài khoản.")
PROFILE_CARD = Panel("Phạm Thu Hà",
                     lines=["Vai trò: Cán bộ Giáo vụ   |   Trạng thái tài khoản: Đang hoạt động   |   "
                            "Ngày tham gia: 05/09/2026"],
                     buttons=[Button("Đổi mật khẩu tài khoản")])

# "Hồ sơ công tác cán bộ" is the staff-only card; a Parent sees "Hồ sơ phụ huynh & Giám hộ" with the children.
screen(2, Screen("Hồ sơ cá nhân", "/profile", menu=OFFICE, body=[
    PROFILE_HEADER,
    PROFILE_CARD,
    Columns([
        [Panel("Thông tin cá nhân & Liên hệ", blocks=[
            Fields([Field("HỌ VÀ TÊN", "Phạm Thu Hà", "readonly"), Field("SỐ ĐIỆN THOẠI", "0912345678", "readonly")]),
            Fields([Field("EMAIL ĐĂNG NHẬP", "giaovu@truong.edu.vn", "readonly")]),
        ])],
        [Panel("Hồ sơ công tác cán bộ (chỉ cán bộ)", lines=[
            "Mã số cán bộ: GV015", "Phòng ban / Tổ chuyên môn: Văn phòng", "Vị trí / Chức vụ: Giáo vụ",
            "Phân công chủ nhiệm: Không phụ trách GVCN"])],
    ]),
    Panel("Hồ sơ phụ huynh & Giám hộ (chỉ phụ huynh) — Danh sách học sinh phụ trách (1)", blocks=[
        Table(["Mã HS", "Họ và tên con", "Lớp học", "Ngày sinh", "Mối quan hệ", "Liên hệ chính"],
              [["HS001", "Trần Gia Bảo", "Lớp 1A", "15/03/2020", "Bố", "Có"]]),
    ]),
]))

screen(3, Screen("Cập nhật hồ sơ cá nhân", "/profile", menu=PARENT, body=[
    PROFILE_HEADER,
    Panel("Thông tin cá nhân & Liên hệ", blocks=[
        Fields([Field("HỌ VÀ TÊN", "Trần Văn Nam", required=True), Field("SỐ ĐIỆN THOẠI", "09xxxxxxxx")]),
        Fields([Field("EMAIL ĐĂNG NHẬP", "phuhuynh@gmail.com", "readonly"),
                Field("NGHỀ NGHIỆP", "Nghề nghiệp / Đơn vị công tác")]),
        Fields([Field("ĐỊA CHỈ LIÊN HỆ", "Số nhà, đường, quận/huyện...")]),
        Text("Email đăng nhập không thể tự sửa. Vui lòng liên hệ Phòng Giáo vụ nếu cần yêu cầu đổi email."),
        Buttons([Button("Lưu thay đổi", primary=True)]),
    ]),
]))

screen(4, Screen("Đổi mật khẩu", "/profile", menu=PARENT, body=[
    PROFILE_HEADER,
    Dialog("Đổi mật khẩu tài khoản", width=520, blocks=[
        Text("Cập nhật mật khẩu định kỳ để bảo vệ tài khoản và dữ liệu học sinh."),
        Fields([Field("Mật khẩu hiện tại", "Nhập mật khẩu bạn đang sử dụng", required=True)]),
        Fields([Field("Mật khẩu mới", PASSWORD_RULE, required=True)]),
        Fields([Field("Xác nhận mật khẩu mới", "Nhập lại chính xác mật khẩu mới", required=True)]),
        Buttons([Button("Hủy"), Button("Cập nhật mật khẩu", primary=True)]),
    ]),
]))

screen(5, Screen("Đăng xuất", "/dashboard", menu=PARENT, active="", body=[
    PageHeader("Tổng quan nền tảng · /dashboard", "Chào mừng, Trần Văn Nam!",
               "Chọn [ Đăng xuất ] ở cuối menu bên trái để kết thúc phiên làm việc và quay về trang Đăng nhập."),
]))

screen(66, Screen("Quên mật khẩu", "/forgot-password", body=[
    Columns([
        [Card(width=380, blocks=[
            Heading("Quên mật khẩu", size=16),
            Text("Nhập email đã đăng ký để nhận liên kết đặt lại mật khẩu.", lines=2),
            Fields([Field("EMAIL", "vd: ten@truong.edu.vn")]),
            Buttons([Button("Gửi liên kết", primary=True)]),
            Link("← Quay lại đăng nhập"),
        ])],
        [Card(width=380, blocks=[
            Heading("Đặt mật khẩu mới (/reset-password)", size=16),
            Text("Mở từ liên kết trong email. Nhập mật khẩu mới cho tài khoản của bạn.", lines=2),
            Fields([Field("Mật khẩu mới", PASSWORD_RULE)]),
            Fields([Field("Xác nhận mật khẩu mới", "Nhập lại mật khẩu mới")]),
            Buttons([Button("Đặt mật khẩu", primary=True)]),
        ])],
    ]),
]))


# === 2.2 Student & Guardian Records ================================================================================
STUDENTS_HEADER = PageHeader("Quản trị Giáo vụ · /students", "Hồ sơ học sinh",
                             "Quản lý hồ sơ định danh học sinh, nhập danh sách Excel hàng loạt và phân lớp.",
                             buttons=[Button("Mẫu Excel"), Button("Nhập Excel"),
                                      Button("Thêm học sinh mới", primary=True)])
STUDENT_DETAIL_HEADER = PageHeader("← Quay lại · /students/HS001", "Hồ sơ: Trần Gia Bảo")

# OVR-48: the student detail view that every role opens (StudentDetailModal): a page for Office Staff and the School
# Board (/students/HS001), a pop-up for the Teacher (/teacher/roster) and the Parent (/parent/children). Drawn as the
# read-only view all of them see; the Office Staff actions (edit, guardians) are in UC-06 A3, UC-08 and UC-10.
screen(6, Screen("Hồ sơ học sinh", "/students/HS001 · /teacher/roster · /parent/children", body=[
    Dialog("Hồ sơ học sinh", width=720, blocks=[
        Text("Trần Gia Bảo   (Đang học)", bold=True),
        Text("Mã định danh: HS001 • Giới tính: Nam"),
        Tabs(["Hồ sơ", "Lịch sử học sinh"], active=0),
        Fields([Field("Ngày sinh", "15/03/2020", "readonly"), Field("Lớp đang học", "Lớp 1A", "readonly"),
                Field("Giáo viên chủ nhiệm", "Cô Nguyễn Mai Hương", "readonly")]),
        Fields([Field("Người giám hộ chính", "Trần Văn Nam (Bố) · 0912345678", "readonly"),
                Field("Hỗ trợ đặc biệt", "Dị ứng hải sản", "readonly")]),
        Fields([Field("Địa chỉ thường trú", "12 Nguyễn Trãi, Thanh Xuân, Hà Nội", "readonly")]),
        Panel("Người giám hộ", blocks=[
            Table(["Thứ tự liên hệ", "Họ và tên", "Quan hệ", "Số điện thoại", "Email", "Quản lý trên ứng dụng"],
                  [["1", "Trần Văn Nam", "Bố", "0912345678", "nam.tran@gmail.com", "Có"],
                   ["2", "Nguyễn Thị Lan", "Mẹ", "0987654321", "-", "Không"]],
                  widths=[13, 14, 8, 12, 19, 19]),
        ]),
        Buttons([Button("Đóng")], align="right"),
    ]),
]))

# OVR-23: the date-of-birth note is a warning, not the 5–15 band with an exception.
screen(7, Screen("Thêm học sinh mới", "/students/new", menu=OFFICE, active="Hồ sơ học sinh", body=[
    PageHeader("← Quay lại · /students/new", "Thêm hồ sơ học sinh mới"),
    Panel("1. Thông tin học sinh", blocks=[
        Fields([Field("MÃ HỌC SINH", "", required=True), Field("HỌ VÀ TÊN", "", required=True),
                Field("NGÀY SINH", "dd-mm-yyyy", required=True), Field("GIỚI TÍNH", "Nam", "select")]),
        Fields([Field("ĐỊA CHỈ THƯỜNG TRÚ", "Số nhà, đường, phường/xã...")]),
        Text("Tuổi khác độ tuổi chuẩn của khối chỉ là cảnh báo. Học sinh được xếp lớp sau khi tạo hồ sơ."),
    ]),
    Panel("2. Thông tin phụ huynh / Người giám hộ", blocks=[
        Fields([Field("HỌ TÊN PHỤ HUYNH", "", required=True), Field("MỐI QUAN HỆ", "Bố", "select", required=True),
                Field("SỐ ĐIỆN THOẠI (SĐT HOẶC EMAIL *)", "0912345678"),
                Field("EMAIL PHỤ HUYNH (SĐT HOẶC EMAIL *)", "")]),
        Fields([Field("ĐỊA CHỈ PHỤ HUYNH", "", required=True, span=3),
                Field("Giống địa chỉ học sinh", kind="checkbox")]),
    ]),
    Buttons([Button("Hủy"), Button("Lưu hồ sơ học sinh", primary=True)]),
]))

# OVR-30: [Xóa học sinh] for a record created by mistake (no history yet).
screen(8, Screen("Cập nhật hồ sơ học sinh", "/students/HS001", menu=OFFICE, active="Hồ sơ học sinh", body=[
    STUDENT_DETAIL_HEADER,
    Panel("Trần Gia Bảo  (Đang học) — Mã định danh: HS001 • Giới tính: Nam", blocks=[
        Fields([Field("HỌ VÀ TÊN", "Trần Gia Bảo", required=True), Field("NGÀY SINH", "15-03-2020", required=True),
                Field("GIỚI TÍNH", "Nam", "select", required=True),
                Field("TRẠNG THÁI HỒ SƠ", "Đang học (Active)", "select")]),
        Fields([Field("ĐỊA CHỈ THƯỜNG TRÚ", "12 Phố Huế, Hà Nội")]),
        Fields([Field("Học sinh cần hỗ trợ đặc biệt", kind="checkbox")]),
        Fields([Field("GHI CHÚ HỖ TRỢ ĐẶC BIỆT", "Dị ứng hải sản…")]),
        Buttons([Button("Hủy"), Button("Lưu thay đổi", primary=True), Button("Xóa học sinh (hồ sơ tạo nhầm)")]),
    ]),
]))

# OVR-39: two import dialogs opened from Student Records, each with its own template (no mode choice); this one is
# Nhập học sinh mới (UC-09 N1); the other is Cập nhật học sinh (A6).
screen(9, Screen("Nhập học sinh mới từ Excel", "/students", menu=OFFICE, active="Hồ sơ học sinh", body=[
    PageHeader("← Quay lại · Hồ sơ học sinh", "Nhập học sinh mới từ Excel"),
    Notice("Nhập học sinh mới và Cập nhật học sinh là hai hộp thoại riêng, mỗi hộp thoại có tệp mẫu riêng."),
    Buttons([Button("Tải Mẫu Excel (học sinh mới)")]),
    Notice("Nhập theo nguyên tắc tất cả hoặc không: nếu còn dòng lỗi, không dòng nào được lưu – sửa tệp rồi nhập lại."),
    Fields([Field("Tự động chuẩn hóa viết hoa họ tên (học sinh và phụ huynh), trả lại tệp để kiểm tra",
                  kind="checkbox")]),
    Placeholder("Bấm vào đây để chọn tệp Excel (.xlsx)", height=56),
    Table(["Dòng", "Mã HS", "Họ và tên", "Ngày sinh", "Người giám hộ", "Kết quả"],
          [["2", "HS2027001", "Phạm Gia Huy", "10/03/2021", "Phạm Văn Dũng", "Hợp lệ"],
           ["3", "HS2027002", "Lê Ngọc Mai", "99/99/2021", "Lê Thị Em", "Lỗi: ngày sinh không hợp lệ"]]),
    Buttons([Button("Đóng"), Button("Xác nhận nhập 0 học sinh", primary=True)], align="right"),
]))

# OVR-12: several guardians in calling order; one of them manages the child in the app.
screen(10, Screen("Người giám hộ của học sinh", "/students/HS001", menu=OFFICE, active="Hồ sơ học sinh", body=[
    STUDENT_DETAIL_HEADER,
    Tabs(["Hồ sơ chi tiết", "Lịch sử học sinh"], active=0),
    Heading("Người giám hộ (2)", buttons=[Button("+ Thêm người giám hộ", primary=True)], size=14),
    Table(["Thứ tự gọi", "Họ tên", "Mối quan hệ", "SĐT", "Email", "Tài khoản", "Quản lý trên ứng dụng", "Thao tác"],
          [["1", "Trần Văn Nam", "Bố", "0912345678", "nam.tv@gmail.com", "Đang hoạt động", "Có",
            "Sửa liên hệ   Gỡ liên kết"],
           ["2", "Lê Thị Hoa", "Mẹ", "0987000111", "-", "Chưa có", "-", "Sửa liên hệ   Gỡ liên kết"]],
          widths=[7, 12, 8, 10, 14, 10, 11, 17]),
    Panel("Thêm người giám hộ", blocks=[
        Fields([Field("", "Họ và tên *"), Field("", "Mối quan hệ", "select"),
                Field("", "Số điện thoại (SĐT hoặc Email *)"), Field("", "Email")]),
        Fields([Field("", "Địa chỉ *", span=2), Field("", "Thứ tự gọi: 3", "select"),
                Field("Quản lý trên ứng dụng", kind="checkbox")], button=Button("Lưu liên kết", primary=True)),
    ]),
]))

screen(11, Screen("Cập nhật thông tin liên hệ", "/students/HS001", menu=OFFICE, active="Hồ sơ học sinh", body=[
    STUDENT_DETAIL_HEADER,
    Panel("Người giám hộ — Trần Văn Nam (Bố)  •  Liên hệ chính  •  Tài khoản: Đang hoạt động", blocks=[
        Fields([Field("", "Họ và tên *"), Field("", "Số điện thoại (10 số; SĐT hoặc Email *)")]),
        Fields([Field("", "Email"), Field("", "Nghề nghiệp")]),
        Fields([Field("", "Địa chỉ *")]),
        Text("Đổi email của tài khoản phụ huynh: có hiệu lực khi người dùng mở liên kết xác nhận gửi tới email mới."),
        Buttons([Button("Hủy"), Button("Lưu liên hệ", primary=True), Button("Gửi lại liên kết kích hoạt")]),
    ]),
]))

screen(12, Screen("Lịch sử học sinh", "/students/HS001", menu=OFFICE, active="Hồ sơ học sinh", body=[
    STUDENT_DETAIL_HEADER,
    Tabs(["Hồ sơ chi tiết", "Lịch sử học sinh"], active=1),
    Stats([("Có mặt", "58"), ("Nghỉ có phép", "2"), ("Nghỉ không phép", "0"), ("Suất ăn bán trú", "41 (Hủy: 3)")]),
    Panel("Quá trình xếp lớp", lines=["Lớp 1A (2026-2027) • GVCN: Cô Nguyễn Mai Hương   —   Đang học"]),
    Panel("Đơn từ & yêu cầu hành chính (2)", lines=["05/12/2026  Cấp giấy tờ — Đang trình BGH duyệt",
                                                    "12/11/2026  Đơn xin nghỉ học — Đã duyệt"]),
    Panel("Nhật ký thao tác hồ sơ (chỉ Giáo vụ và Ban Giám hiệu)",
          lines=["Cập nhật hồ sơ học sinh bởi Phạm Thu Hà (Giáo vụ) — 08/12/2026"]),
]))

# OVR-25: Office Staff create Parent accounts directly; no request title, reason, draft or Administrator review.
# OVR-21: no separate email-change request tab (the email is changed in UC-11).
screen(67, Screen("Tạo tài khoản phụ huynh", "/office/account-requests", menu=OFFICE, active="Tài khoản phụ huynh",
                  body=[
    PageHeader("Giáo vụ & Văn phòng · /office/account-requests", "Tài khoản phụ huynh",
               "Tài khoản phụ huynh được tạo từ hồ sơ người giám hộ có email và đang quản lý học sinh."),
    Tabs(["Phụ huynh chưa có tài khoản", "Tài khoản đã tạo"], active=0),
    Fields([Field("", "Tìm theo tên, email, mã hoặc tên học sinh", span=3)], button=Button("Tìm")),
    Table(["Chọn", "Người giám hộ", "Email", "Học sinh", "Kiểm tra"],
          [["[✓]", "Lê Quốc Châu", "chau.lq@gmail.com", "HS006 Phan Bảo Thảo (1A)", "Đủ điều kiện"],
           ["[ ]", "Lê Quốc Hương", "-", "HS010 Bùi Văn Thảo (1A)", "Hồ sơ người giám hộ chưa có email."]]),
    Text("Đối chiếu email của từng người giám hộ với phiếu nhập học trước khi tạo."),
    Buttons([Button("Tạo tài khoản (1)", primary=True)], align="right"),
]))


# === 2.3 School Year, Class & Schedule ============================================================================
CLASSES_HEADER = PageHeader("Quản trị Lớp học & Xếp lớp · /classes", "Lớp học & Xếp lớp đầu năm",
                            "Khởi tạo danh sách lớp, phân công giáo viên chủ nhiệm và nhập kết quả xếp lớp do nhà "
                            "trường quyết định vào năm học Bản nháp.",
                            buttons=[Button("+ Năm học mới"), Button("+ Thêm lớp học", primary=True)])
# OVR-31: no room on a class card. OVR-06: a Draft year's classes are reviewed one by one.
CLASS_CARDS = Columns([
    [Panel("Lớp 1A — Khối 1", lines=["Sĩ số: 34 / 35 em (Còn 1 chỗ)", "GV chủ nhiệm: Cô Nguyễn Mai Hương"],
           blocks=[Buttons([Button("Đổi"), Button("Bổ sung HS"), Button("Chi tiết lớp")])])],
    [Panel("Lớp 1B — Khối 1", lines=["Sĩ số: 25 / 35 em (Còn 10 chỗ)", "GV chủ nhiệm: Thầy Lê Hoàng Nam"],
           blocks=[Buttons([Button("Đổi"), Button("Bổ sung HS"), Button("Chi tiết lớp")])])],
    [Panel("Lớp 1C — Khối 1", lines=["Sĩ số: 25 / 35 em (Còn 10 chỗ)", "GV chủ nhiệm: Cô Vũ Thị Lan Anh"],
           blocks=[Buttons([Button("Đổi"), Button("Bổ sung HS"), Button("Chi tiết lớp")])])],
])

# The School Board views the classes read-only.
BOARD_CLASS_CARDS = Columns([
    [Panel("Lớp 1A — Khối 1", lines=["Sĩ số: 34 / 35 em (Còn 1 chỗ)", "GV chủ nhiệm: Cô Nguyễn Mai Hương"],
           buttons=[Button("Chi tiết lớp")])],
    [Panel("Lớp 1B — Khối 1", lines=["Sĩ số: 25 / 35 em (Còn 10 chỗ)", "GV chủ nhiệm: Thầy Lê Hoàng Nam"],
           buttons=[Button("Chi tiết lớp")])],
    [Panel("Lớp 1C — Khối 1", lines=["Sĩ số: 25 / 35 em (Còn 10 chỗ)", "GV chủ nhiệm: Cô Vũ Thị Lan Anh"],
           buttons=[Button("Chi tiết lớp")])],
])

screen(13, Screen("Quản lý năm học", "/classes", menu=OFFICE, active="Lớp học & Xếp lớp", body=[
    CLASSES_HEADER,
    Fields([Field("Năm học", "2027-2028 (Bản nháp)", "select")],
           button=Button("Kích hoạt năm học (khi mọi lớp đã duyệt)")),
    Dialog("Khởi tạo Năm học mới", width=560, blocks=[
        Fields([Field("TÊN NĂM HỌC", "Ví dụ: 2027-2028", required=True)]),
        Fields([Field("NGÀY BẮT ĐẦU NĂM HỌC", "dd-mm-yyyy", required=True),
                Field("NGÀY KẾT THÚC NĂM HỌC", "dd-mm-yyyy", required=True)]),
        Text("Năm học mới được tạo ở trạng thái Bản nháp."),
        Buttons([Button("Hủy"), Button("Khởi tạo năm học", primary=True)]),
    ]),
]))

screen(14, Screen("Quản lý lớp học", "/classes", menu=OFFICE, active="Lớp học & Xếp lớp", body=[
    CLASSES_HEADER,
    Stats([("Tổng số lớp học", "7"), ("Sĩ số / chỉ tiêu lớp học", "167 / 245 (68%)")]),
    Fields([Field("", "Năm học 2027-2028 (Bản nháp)", "select"), Field("", "Tất cả khối lớp", "select")],
           button=Button("Nhập xếp lớp từ tệp")),
    Columns([
        [Panel("Lớp 1A — Khối 1 — Chưa duyệt", lines=["Sĩ số: 34 / 35 em", "GV chủ nhiệm: Cô Nguyễn Mai Hương"],
               blocks=[Buttons([Button("Chi tiết lớp"), Button("Đánh dấu đã duyệt")])])],
        [Dialog("Thêm lớp học đơn lẻ", width=330, blocks=[
            Fields([Field("KHỐI LỚP", "Khối 1 (Tiểu học)", "select", required=True)]),
            Fields([Field("TÊN LỚP", "Ví dụ: 4D, 1E...", required=True), Field("SĨ SỐ TỐI ĐA", "35")]),
            Buttons([Button("Hủy"), Button("Tạo lớp học", primary=True)]),
        ])],
    ]),
]))

screen(15, Screen("Phân công giáo viên chủ nhiệm", "/classes", menu=OFFICE, active="Lớp học & Xếp lớp", body=[
    CLASSES_HEADER,
    CLASS_CARDS,
    Dialog("Phân công GVCN: Lớp 1A", width=560, blocks=[
        Fields([Field("CHỌN GIÁO VIÊN CHỦ NHIỆM", "Cô Nguyễn Mai Hương (GV001) - Đang CN lớp: 1A", "select")]),
        Buttons([Button("Gỡ GVCN"), Button("Hủy"), Button("Lưu phân công", primary=True)]),
    ]),
]))

# OVR-23: an age outside the grade's standard age is a warning.
screen(16, Screen("Xếp học sinh vào lớp", "/classes", menu=OFFICE, active="Lớp học & Xếp lớp", body=[
    CLASSES_HEADER,
    Dialog("Xếp học sinh vào Lớp 1A", width=760, blocks=[
        Fields([Field("", "Tìm theo mã học sinh hoặc họ tên...")], button=Button("Chọn trang này (25)")),
        Table(["Chọn", "Mã HS", "Họ và tên", "Ngày sinh", "Giới tính", "Phụ huynh", "Độ tuổi"],
              [["[✓]", "HS2027001", "Phạm Gia Huy", "10/03/2021", "Nam", "Phạm Văn Dũng", "Đúng độ tuổi"],
               ["[✓]", "HS2027005", "Vũ Thảo Vy", "20/11/2019", "Nữ", "Vũ Văn Tâm", "Cảnh báo: lớn hơn 1 tuổi"]]),
        Buttons([Button("Hủy"), Button("Xác nhận xếp 2 học sinh", primary=True)], align="right"),
    ]),
]))

screen(17, Screen("Danh sách lớp chủ nhiệm", "/teacher/roster", menu=TEACHER, active="Lớp chủ nhiệm", body=[
    PageHeader("Cổng Giáo viên · /teacher/roster", "Danh sách lớp chủ nhiệm",
               "Lớp 1A — Năm học 2026-2027 — 34 học sinh", buttons=[Button("In danh sách")]),
    Fields([Field("", "Tìm tên, mã học sinh, tên phụ huynh, SĐT...", span=3),
            Field("", "Tất cả giới tính", "select")]),
    Table(["STT", "Mã HS", "Họ và tên", "Ngày sinh", "Giới tính", "Phụ huynh liên hệ", "Hỗ trợ đặc biệt",
           "Bán trú", "Hành động"],
          [["1", "HS001", "Trần Gia Bảo", "15/03/2020", "Nam", "Trần Văn Nam 0912345678", "Dị ứng hải sản",
            "Đã ĐK", "Chi tiết"],
           ["2", "HS010", "Bùi Văn Thảo", "15/03/2020", "Nữ", "Lê Quốc Hương 0363263505", "-", "Chưa ĐK",
            "Chi tiết"]],
          widths=[4, 7, 12, 9, 7, 18, 12, 7, 8]),
    PAGER,
]))

# OVR-19: the school calendar is Office Staff's ("Lịch năm học & Học bù").
screen(20, Screen("Lịch năm học & Học bù", "/admin/config", menu=OFFICE, active="Lịch năm học & Học bù", body=[
    PageHeader("Giáo vụ & Văn phòng · /admin/config", "Lịch năm học & Học bù"),
    Panel("Cập nhật lịch ngày học / nghỉ", blocks=[
        Fields([Field("Năm học", "2026-2027 (Đang hoạt động)", "select"), Field("Từ ngày", "dd-mm-yyyy"),
                Field("Đến ngày", "dd-mm-yyyy"), Field("Ghi chú", "VD: Nghỉ lễ Quốc khánh...")]),
        Fields([Field("Là ngày học chính thức (bỏ tích = ngày nghỉ)", kind="checkbox")],
               button=Button("Lưu cấu hình", primary=True)),
    ]),
    Fields([Field("Tháng:", "12/2026", "select")]),
    Table(["Ngày", "Trạng thái", "Ghi chú"],
          [["05-12-2026", "Ngày học", "Ngày học bù"], ["24-12-2026", "Ngày nghỉ", "Nghỉ lễ"]]),
]))

# OVR-06: classes and class assignments are imported into a Draft school year.
# OVR-53: the template's sheets are "Lớp" and "Học sinh"; all or nothing (BR-77), so the preview drawn is a file with
# no refused row, whose warnings (BR-79 age, capacity) are acknowledged before confirming.
# OVR-56: no mode choice (the former Merge is gone).
screen(69, Screen("Nhập xếp lớp từ tệp", "/classes/import", menu=OFFICE, active="Lớp học & Xếp lớp", body=[
    PageHeader("← Quay lại · /classes/import", "Nhập xếp lớp từ tệp", "Năm học 2027-2028 (Bản nháp)",
               buttons=[Button("Tải mẫu Excel (trang Lớp, Học sinh)")]),
    Fields([Field("Tệp dữ liệu xếp lớp", "[ Chọn tệp .xlsx ]", span=3)], button=Button("Kiểm tra tệp")),
    # OVR-56: one mode; a re-import replaces the Draft's classes and assignments, and the differences are listed first.
    Panel("Năm học đã có dữ liệu xếp lớp – tệp sẽ thay thế toàn bộ lớp và xếp lớp của bản nháp", lines=[
        "Thêm 1 lớp, xóa 0 lớp · thêm 12 học sinh, chuyển lớp 3 học sinh, 2 học sinh không còn lớp · đổi GVCN 1 lớp"]),
    Text("Danh sách lớp sau khi nhập", bold=True),
    Table(["Lớp", "Khối", "Sĩ số / Tối đa", "GV chủ nhiệm", "Trạng thái"],
          [["1A", "1", "36 / 35", "Cô Nguyễn Mai Hương", "Có thay đổi – cần rà soát lại"],
           ["1D", "1", "28 / 35", "Chưa phân công", "Lớp mới"]]),
    Text("Cảnh báo cần kiểm tra", bold=True),
    Table(["Trang", "Dòng", "Dữ liệu", "Cảnh báo"],
          [["Lớp", "2", "1A", "Lớp vượt sĩ số tối đa (36 / 35)."],
           ["Học sinh", "57", "HS0412 → 1D", "Học sinh lớn hơn độ tuổi chuẩn của Khối 1 1 tuổi. Kiểm tra hồ sơ của trường (…)"]],
          widths=[8, 6, 14, 40]),
    Fields([Field("Tôi đã kiểm tra 2 cảnh báo của tệp này", kind="checkbox")]),
    Buttons([Button("Hủy"), Button("Xác nhận nhập 641 dòng", primary=True)], align="right"),
]))


# === 2.4 Attendance & Leave ========================================================================================
ATTENDANCE_HEADER = PageHeader("Cổng Giáo viên · /teacher/attendance", "Điểm danh hằng ngày")
ATTENDANCE_TABS = ["Điểm danh ngày", "Thống kê chuyên cần", "Chưa liên hệ phụ huynh"]

screen(21, Screen("Điểm danh hằng ngày", "/teacher/attendance", menu=TEACHER, active="Điểm danh & Chuyên cần", body=[
    ATTENDANCE_HEADER,
    Tabs(ATTENDANCE_TABS, active=0),
    Fields([Field("LỚP HỌC", "Lớp 1A (2026-2027) · 34 HS", "select"), Field("NGÀY ĐIỂM DANH", "09-12-2026"),
            Field("BUỔI HỌC", "Buổi sáng", "select")], button=Button("Điền nhanh: Có mặt")),
    Table(["#", "Học sinh", "Đơn nghỉ", "Ăn trưa", "Trạng thái buổi học", "Ghi chú", "Liên hệ GĐ"],
          [["1", "Trần Gia Bảo HS001", "—", "Có", "[Có mặt] Đi muộn  Vắng có phép  Vắng K.phép", "", "—"],
           ["2", "Bùi Văn Thảo HS010", "Đã duyệt", "Hủy", "Có mặt  Đi muộn  [Vắng có phép]  Vắng K.phép",
            "Ghi chú thêm…", "—"]],
          widths=[3, 15, 8, 7, 34, 13, 9]),
    Buttons([Button("Hoàn tác"), Button("Lưu điểm danh", primary=True)], align="right"),
]))

# UC-22 is Office Staff only (OVR-10); a past absence becomes excused only with a contact note (OVR-20).
screen(22, Screen("Điều chỉnh bản ghi điểm danh", "/teacher/attendance", menu=OFFICE, active="Theo dõi chuyên cần",
                  body=[
    ATTENDANCE_HEADER,
    Tabs(ATTENDANCE_TABS, active=0),
    Fields([Field("LỚP HỌC", "Lớp 1A (2026-2027)", "select"), Field("NGÀY ĐIỂM DANH", "04-12-2026"),
            Field("BUỔI HỌC", "Buổi sáng", "select")]),
    Dialog("Điều chỉnh điểm danh — Bùi Văn Thảo (04/12/2026, buổi sáng)", width=620, blocks=[
        Text("Hiện tại: Vắng không phép   |   Ghi chú liên hệ: Đã liên hệ được (Zalo, 04/12 10:05)"),
        Fields([Field("TRẠNG THÁI MỚI", "Vắng có phép", "select", required=True), Field("GHI CHÚ", "")]),
        Fields([Field("LÝ DO ĐIỀU CHỈNH (5–500 KÝ TỰ)", "Gia đình đã báo nghỉ qua Zalo", required=True)]),
        Buttons([Button("Hủy"), Button("Lưu điều chỉnh", primary=True)]),
    ]),
]))

screen(23, Screen("Theo dõi điểm danh lớp", "/teacher/attendance", menu=TEACHER, active="Điểm danh & Chuyên cần",
                  body=[
    ATTENDANCE_HEADER,
    Tabs(ATTENDANCE_TABS, active=2),
    Fields([Field("LỚP HỌC", "Tất cả lớp", "select"), Field("TỪ NGÀY", "01-12-2026"), Field("ĐẾN NGÀY", "09-12-2026")]),
    Table(["Ngày", "Buổi", "Học sinh", "Ghi chú điểm danh", "Liên hệ gia đình"],
          [["30-11-2026", "Buổi sáng", "Bùi Đức Thảo HS022", "—", "Ghi chú liên hệ"]]),
    Dialog("Ghi chú liên hệ gia đình", width=600, blocks=[
        Fields([Field("THỜI ĐIỂM LIÊN HỆ", "30-11-2026 10:05", required=True),
                Field("NGƯỜI ĐƯỢC LIÊN HỆ", "1. Lê Quốc Tâm (Bố)", "select", required=True)]),
        Fields([Field("HÌNH THỨC LIÊN HỆ", "-- Chọn --", "select", required=True),
                Field("KẾT QUẢ", "-- Chọn --", "select", required=True)]),
        Fields([Field("NỘI DUNG GHI CHÚ (TỐI ĐA 500 KÝ TỰ)", "", required=True)]),
        Buttons([Button("Đóng"), Button("Lưu ghi chú", primary=True)]),
    ]),
]))

screen(24, Screen("Chuyên cần của con", "/parent/attendance", menu=PARENT, active="Chuyên cần của con", body=[
    PageHeader("Cổng Phụ huynh · /parent/attendance", "Chuyên cần của con",
               "Học sinh: Trần Gia Bảo — Lớp: 1A — GVCN: Cô Nguyễn Mai Hương  0987654321"),
    Fields([Field("CHỌN THÁNG", "12/2026", "select")]),
    Stats([("Tổng số buổi", "16"), ("Có mặt", "15"), ("Đi muộn", "0"), ("Vắng có phép", "1"),
           ("Vắng không phép", "0"), ("Chưa điểm danh", "0")]),
    Table(["Ngày", "Buổi sáng", "Buổi chiều", "Đơn nghỉ", "Ghi chú"],
          [["09/12/2026", "Có mặt", "Chưa điểm danh", "-", "-"], ["08/12/2026", "Vắng có phép", "Vắng có phép",
                                                                    "Đã duyệt", "-"]]),
]))

screen(25, Screen("Gửi đơn xin nghỉ học", "/parent/leave-requests", menu=PARENT, active="Đơn xin nghỉ học", body=[
    PageHeader("Cổng Phụ huynh · /parent/leave-requests", "Đơn xin nghỉ học cho con",
               buttons=[Button("Gửi đơn xin nghỉ mới", primary=True)]),
    Dialog("Gửi đơn xin nghỉ học", width=640, blocks=[
        Fields([Field("HỌC SINH", "Trần Gia Bảo (HS001) — Lớp 1A", "select", required=True)]),
        Fields([Field("TỪ NGÀY", "dd-mm-yyyy", required=True), Field("ĐẾN NGÀY", "dd-mm-yyyy", required=True)]),
        Text("BUỔI NGHỈ *:   [Cả ngày]   Buổi sáng   Buổi chiều"),
        Fields([Field("LÝ DO XIN NGHỈ HỌC (5–500 KÝ TỰ)", "Ví dụ: Cháu bị sốt nhẹ, gia đình xin phép…", "textarea",
                      required=True)]),
        Fields([Field("TÀI LIỆU ĐÍNH KÈM (GIẤY KHÁM, ĐƠN THUỐC NẾU CÓ)", "[ Chọn tệp ]")]),
        Buttons([Button("Đóng"), Button("Gửi đơn xin nghỉ", primary=True)]),
    ]),
]))

LEAVE_CARD_LINES = ["Trần Gia Bảo — Mã: HS001 — Lớp 1A",
                    "Phụ huynh gửi: Trần Văn Nam (0912345678)   |   Thời gian: 12/03 → 13/03/2027 (1 ngày học)",
                    "Buổi: Cả ngày   |   Bán trú: Tự động hủy nếu duyệt trước 08h15",
                    "Lý do: Gia đình có việc riêng   |   Lịch sử: Phụ huynh gửi đơn — 23:02 8/12/26"]

screen(26, Screen("Duyệt đơn xin nghỉ học", "/teacher/leave-requests", menu=TEACHER, active="Duyệt đơn xin nghỉ",
                  body=[
    PageHeader("Cổng Giáo viên · /teacher/leave-requests", "Duyệt đơn xin nghỉ học",
               "Đơn từ 1 đến 3 ngày học do GVCN duyệt trực tiếp. Đơn trên 3 ngày học do GVCN xác nhận và chuyển "
               "Ban Giám hiệu phê duyệt."),
    Tabs(["Chờ GVCN xử lý", "Chờ PH bổ sung", "Đã chuyển BGH", "Đã phê duyệt", "Đã từ chối", "Tất cả"], active=0),
    Panel("LR-20261208-F86E8F — Chờ GVCN duyệt", lines=LEAVE_CARD_LINES,
          blocks=[Buttons([Button("Yêu cầu bổ sung"), Button("Từ chối"), Button("Phê duyệt đơn", primary=True)])]),
]))

screen(27, Screen("Duyệt đơn xin nghỉ dài ngày", "/teacher/leave-requests", menu=BOARD, active="Duyệt đơn xin nghỉ",
                  body=[
    PageHeader("Ban Giám hiệu · /teacher/leave-requests", "Duyệt đơn xin nghỉ học",
               "Phê duyệt các đơn xin nghỉ trên 3 ngày học do GVCN chuyển tiếp và các đơn của lớp chưa có GVCN."),
    Tabs(["Chờ BGH duyệt", "Chờ PH bổ sung", "Đã phê duyệt", "Đã từ chối", "Tất cả"], active=0),
    Panel("LR-20261208-C42FAE — Chờ BGH duyệt", lines=[
        "Trần Gia Bảo — Mã: HS001 — Lớp 1A",
        "Đơn nghỉ 5 ngày học đã được GVCN xác nhận và đang chờ Ban Giám hiệu phê duyệt.",
        "Thời gian: 05/01 → 09/01/2027   |   Lý do: Về quê thăm ông bà"],
          blocks=[Buttons([Button("Yêu cầu bổ sung"), Button("BGH Từ chối"),
                           Button("BGH Phê duyệt", primary=True)])]),
]))

screen(28, Screen("Thống kê chuyên cần", "/teacher/attendance", menu=TEACHER, active="Điểm danh & Chuyên cần", body=[
    ATTENDANCE_HEADER,
    Tabs(ATTENDANCE_TABS, active=1),
    Fields([Field("LỚP HỌC", "Lớp 1A · 34 HS", "select"), Field("TỪ NGÀY", "01-11-2026"),
            Field("ĐẾN NGÀY", "30-11-2026"), Field("", "Tìm tên hoặc mã HS...")], button=Button("Xem")),
    Tabs(["Bảng thống kê", "Ma trận theo ngày"], active=0),
    Table(["#", "Học sinh", "Có mặt", "Đi muộn", "Vắng có phép", "Vắng K.phép", "Chưa ĐD", "Tỉ lệ", "Chi tiết"],
          [["1", "Bùi Đức Thảo HS022", "27", "1", "1", "1", "0", "93.33%", "Xem"],
           ["2", "Bùi Văn Thảo HS010", "28", "1", "0", "1", "0", "96.67%", "Xem"]]),
]))


# === 2.5 School Lunch Service ======================================================================================
LUNCH_HEADER = PageHeader("Cổng Phụ huynh Bán trú · /parent/lunch", "Lịch & Đăng ký bán trú của con",
                          "Chọn một hoặc nhiều ngày mở phục vụ để đăng ký suất ăn, xem thực đơn hoặc hủy trước giờ "
                          "chốt.", buttons=[Button("Trần Gia Bảo (HS001)  ▾"), Button("Làm mới")])
# OVR-14: one standard lunch; no meal type or allergy field.
LUNCH_RULES = Notice("Hạn cuối thay đổi trong ngày: 08h15. Nhà trường phục vụ một suất ăn chung; nếu con dị ứng hoặc "
                     "có nhu cầu đặc biệt, vui lòng báo GVCN hoặc văn phòng.", lines=2)

screen(29, Screen("Đăng ký bán trú", "/parent/lunch", menu=PARENT, active="Đăng ký bán trú", body=[
    LUNCH_HEADER,
    LUNCH_RULES,
    Stats([("Ngày nhà trường phục vụ", "25 ngày"), ("Đã đăng ký còn hiệu lực", "3 suất ăn"),
           ("Đang mở đăng ký", "14 ngày")]),
    Text("Lịch phục vụ bán trú tháng 12/2026 (chọn ngày còn mở)", bold=True),
    Table(["T2", "T3", "T4", "T5", "T6"],
          [["7 Đã ĐK", "8 Đã ĐK", "9 Đã ĐK", "[10] chọn", "[11] chọn"],
           ["14 mở", "15 mở", "16 mở", "17 mở", "18 Nghỉ"]]),
    Buttons([Button("Chọn tất cả ngày còn mở (14)"), Button("Đăng ký 2 ngày đã chọn", primary=True)], align="right"),
]))

LUNCH_LIST = Table(["Ngày phục vụ", "Thực đơn / Ghi chú ngày", "Hạn chốt", "Trạng thái", "Thao tác"],
                   [["T4, 09/12/2026", "Cơm, thịt lợn rim tiêu, canh rau ngót", "08:15", "Còn hiệu lực",
                     "Đã qua hạn 08:15"],
                    ["T5, 10/12/2026", "Cơm, trứng đúc thịt, canh sườn", "08:15", "Còn hiệu lực", "Hủy đăng ký"],
                    ["T6, 11/12/2026", "Bún bò, chuối", "08:15", "Tự động hủy (nghỉ phép đã duyệt)", "-"]],
                   widths=[11, 24, 7, 21, 13])

screen(30, Screen("Hủy đăng ký suất ăn", "/parent/lunch", menu=PARENT, active="Đăng ký bán trú", body=[
    LUNCH_HEADER,
    Text("Danh sách các ngày đã đăng ký & biến động trong tháng (3 ngày)", bold=True),
    LUNCH_LIST,
    Dialog("Hủy đăng ký suất ăn bán trú", width=560, blocks=[
        Text("Ngày phục vụ: T5, 10/12/2026 — hạn hủy 08:15"),
        Fields([Field("LÝ DO HỦY SUẤT ĂN (TÙY CHỌN, TỐI ĐA 300 KÝ TỰ)", "VD: Gia đình đón bé về ăn trưa tại nhà...")]),
        Buttons([Button("Giữ lại suất ăn"), Button("Xác nhận hủy suất ăn", primary=True)]),
    ]),
]))

screen(31, Screen("Lịch bán trú của con", "/parent/lunch", menu=PARENT, active="Đăng ký bán trú", body=[
    LUNCH_HEADER,
    LUNCH_RULES,
    Text("Danh sách các ngày đã đăng ký & biến động trong tháng (3 ngày)", bold=True),
    LUNCH_LIST,
]))

KITCHEN_HEADER = PageHeader("Tổ Bán trú & Bếp ăn · /service/headcount", "Báo cáo suất ăn bán trú",
                            "Theo dõi biến động và chốt khẩu phần nhà bếp hằng ngày theo mốc cắt cơm 08h15.",
                            buttons=[Button("Cấu hình ngày"), Button("Chốt suất (08h15)", primary=True)])
KITCHEN_TABS = ["1. Tổng hợp & Chốt suất", "2. Danh sách học sinh", "3. Nhật ký biến động", "4. Báo cáo thống kê"]

# OVR-58: Service Staff set a day's cutoff for the selected day or every day of its week.
screen(32, Screen("Cấu hình ngày phục vụ", "/service/headcount", menu=SERVICE, active="Tổng hợp & Chốt suất", body=[
    KITCHEN_HEADER,
    Dialog("Cấu hình Ngày Phục Vụ Bán Trú — 10/12/2026", width=640, blocks=[
        Text("1. TRẠNG THÁI PHỤC VỤ TRONG NGÀY", bold=True),
        Columns([[Panel("(•) Phục vụ bán trú", lines=["Mở đăng ký & nhà bếp nấu suất ăn"])],
                 [Panel("( ) Nghỉ phục vụ", lines=["Nghỉ lễ, ngoại khóa hoặc nghỉ bếp"])]]),
        Fields([Field("2. HẠN ĐĂNG KÝ / HỦY SUẤT ĂN", "08:15 (Mặc định)", "select")]),
        Fields([Field("3. THỰC ĐƠN TRONG NGÀY", "Cơm, thịt kho trứng, canh rau ngót…")]),
        Fields([Field("Áp dụng cho toàn bộ tuần học đang chọn", kind="checkbox")]),
        Buttons([Button("Hủy"), Button("Lưu cấu hình phục vụ", primary=True)]),
    ]),
]))

screen(33, Screen("Tổng hợp & chốt suất", "/service/headcount", menu=SERVICE, active="Tổng hợp & Chốt suất", body=[
    KITCHEN_HEADER,
    Tabs(KITCHEN_TABS, active=0),
    Text("Giờ chốt suất ăn trong ngày: 08h15   |   Thực đơn trưa hôm nay: Cơm, thịt lợn rim tiêu, canh rau ngót"),
    Stats([("Tổng đăng ký đầu ngày", "420 suất"), ("Đã hủy trước 08h15", "12 suất"), ("Thực nấu", "408 suất")]),
    Table(["Lớp", "Khối", "Đăng ký", "Đã hủy", "Thực ăn", "Tỷ lệ nhận", "Thao tác"],
          [["Lớp 1A", "Khối 1", "34", "1", "33", "97%", "Chi tiết suất lớp"],
           ["Lớp 1B", "Khối 1", "25", "0", "25", "100%", "Chi tiết suất lớp"]]),
    Buttons([Button("Xuất CSV ngày")], align="right"),
]))

screen(34, Screen("Nhật ký biến động suất ăn", "/service/headcount", menu=SERVICE, active="Nhật ký biến động", body=[
    KITCHEN_HEADER,
    Tabs(KITCHEN_TABS, active=2),
    Fields([Field("", "Tìm tên, mã học sinh, lớp hoặc lý do...", span=3), Field("", "Tất cả biến động", "select")]),
    Table(["STT", "Thời gian", "Mã HS", "Học sinh & Lớp", "Loại biến động", "Lý do / Căn cứ", "Mốc chốt",
           "Thao tác"],
          [["1", "08:45", "HS002", "Nguyễn An Nhiên (1A)", "Hủy sau giờ chốt", "Đơn nghỉ đã duyệt", "Sau 08h15",
            "Khôi phục suất"]],
          widths=[4, 7, 7, 15, 13, 14, 8, 11]),
    Dialog("Khôi phục suất ăn — Nguyễn An Nhiên (1A), 09/12/2026", width=560, blocks=[
        Fields([Field("LÝ DO KHÔI PHỤC", "Học sinh vẫn đi học, phụ huynh báo bổ sung", required=True)]),
        Buttons([Button("Hủy"), Button("Khôi phục suất", primary=True)]),
    ]),
]))

LUNCH_REPORT = [
    Fields([Field("Từ", "01/12/2026"), Field("Đến", "31/12/2026")], button=Button("Tải báo cáo")),
    Stats([("Ngày phục vụ", "25 ngày"), ("Tổng suất thực nấu", "9,850 suất"), ("Tổng đã hủy hợp lệ", "230 suất")]),
    Table(["Lớp", "Khối", "Tổng đăng ký", "Đã hủy", "Thực nấu"],
          [["Lớp 1A", "Khối 1", "820", "34", "786"], ["Lớp 1B", "Khối 1", "610", "22", "588"]]),
    Buttons([Button("Xuất CSV")], align="right"),
]

screen(35, Screen("Báo cáo thống kê suất ăn", "/service/headcount", menu=SERVICE, active="Báo cáo thống kê", body=[
    KITCHEN_HEADER,
    Tabs(KITCHEN_TABS, active=3),
    Text("Báo cáo thống kê suất ăn bán trú theo kỳ", bold=True),
] + LUNCH_REPORT))


# === 2.6 Administrative Requests & School Documents ================================================================
PARENT_REQ_HEADER = PageHeader("Cổng Phụ huynh · /parent/requests", "Đơn hành chính & giấy tờ học sinh",
                               "Gửi yêu cầu xin chuyển lớp hoặc xin cấp giấy xác nhận, chứng nhận từ Nhà trường.")
# The app's "Loại đơn khác" tab is not in the SRS and is left out.
PARENT_REQ_TABS = ["Danh sách đơn đã gửi (7)", "Xin chuyển lớp", "Xin cấp giấy tờ / chứng nhận"]
OFFICE_REQ_HEADER = PageHeader("Giáo vụ & Văn phòng · /office/requests", "Xử lý đơn hành chính (Giáo vụ)",
                               buttons=[Button("Tải lại dữ liệu")])
OFFICE_REQ_TABLE = Table(["Mã đơn & ngày", "Học sinh & lớp", "Loại đơn & chi tiết", "Trạng thái", "Thao tác"],
                         [["REQ-TRF-0012 · 08/12/2026", "Trần Gia Bảo HS001 — 1A", "Chuyển lớp → 1B",
                           "Chờ Giáo vụ thẩm định", "Lịch sử   Thẩm định hồ sơ"],
                          ["REQ-DOC-0042 · 05/12/2026", "Trần Gia Bảo HS001 — 1A", "Giấy xác nhận đang học",
                           "Đang trình BGH duyệt", "Lịch sử   Xem đề xuất"]],
                         widths=[16, 16, 18, 16, 16])

screen(36, Screen("Gửi đơn xin chuyển lớp", "/parent/requests", menu=PARENT, active="Gửi đơn & Giấy tờ", body=[
    PARENT_REQ_HEADER,
    Tabs(PARENT_REQ_TABS, active=1),
    Panel("Lập đơn xin chuyển lớp học", blocks=[
        Fields([Field("Chọn lớp muốn chuyển tới", "-- Chọn lớp mục tiêu (cùng khối) --", "select", required=True),
                Field("Thời điểm mong muốn chuyển (nếu có)", "dd-mm-yyyy")]),
        Fields([Field("Lý do xin chuyển lớp", "", "textarea", required=True)]),
        Buttons([Button("Quay lại"), Button("Gửi đơn xin chuyển lớp", primary=True)]),
    ]),
]))

screen(37, Screen("Thẩm định đơn xin chuyển lớp", "/office/requests", menu=OFFICE, active="Xử lý đơn hành chính",
                  body=[
    OFFICE_REQ_HEADER,
    OFFICE_REQ_TABLE,
    Dialog("Thẩm định đơn xin chuyển lớp — Trần Gia Bảo (1A → 1B, 25/35)", width=680, blocks=[
        Fields([Field("Ngày đề xuất chuyển lớp", "14-12-2026", required=True)]),
        Fields([Field("Ghi chú & ý kiến thẩm định của Giáo vụ gửi BGH", "", "textarea", required=True)]),
        Buttons([Button("Yêu cầu phụ huynh bổ sung"), Button("Từ chối tiếp nhận"),
                 Button("Trình Ban Giám hiệu duyệt", primary=True)]),
    ]),
]))

BOARD_REQ_HEADER = PageHeader("Ban Giám hiệu · /board/requests", "Phê duyệt đơn hành chính (Ban Giám hiệu)",
                              "Xem xét các đề xuất chuyển lớp và cấp văn bản xác nhận từ bộ phận Giáo vụ.",
                              buttons=[Button("Tải lại dữ liệu")])

screen(38, Screen("Phê duyệt đơn hành chính", "/board/requests", menu=BOARD, active="Phê duyệt đơn cấp trường", body=[
    BOARD_REQ_HEADER,
    Stats([("Đơn chờ BGH duyệt", "4"), ("Đã phê duyệt", "12"), ("Đã từ chối", "1"), ("Tổng số hồ sơ", "17")]),
    Tabs(["Chờ BGH duyệt", "Đã trả Giáo vụ sửa", "Đã phê duyệt", "Đã từ chối", "Tất cả hồ sơ"], active=0),
    Dialog("Ban Giám hiệu phê duyệt — REQ-TRF-0012 (Trần Gia Bảo, 1A → 1B)", width=640, blocks=[
        Text("(•) PHÊ DUYỆT     ( ) YÊU CẦU GIÁO VỤ TRÌNH LẠI     ( ) TỪ CHỐI"),
        Fields([Field("Ý kiến chỉ đạo / Ghi chú phê duyệt (tùy chọn)", "Nhập ý kiến chỉ đạo hoặc lời nhắn kèm theo...",
                      "textarea")]),
        Buttons([Button("Hủy"), Button("Xác nhận phê duyệt", primary=True)]),
    ]),
]))

screen(39, Screen("Áp dụng chuyển lớp đã duyệt", "/office/requests", menu=OFFICE, active="Xử lý đơn hành chính", body=[
    OFFICE_REQ_HEADER,
    Table(["Mã đơn & ngày", "Học sinh & lớp", "Loại đơn & chi tiết", "Trạng thái", "Thao tác"],
          [["REQ-TRF-0012 · 08/12/2026", "Trần Gia Bảo HS001 — 1A", "Chuyển lớp → 1B (hiệu lực 14/12/2026)",
            "BGH đã duyệt", "Áp dụng chuyển lớp"]], widths=[16, 16, 22, 12, 16]),
    Dialog("Áp dụng chuyển lớp — Trần Gia Bảo (1A → 1B)", width=600, blocks=[
        Text("Đóng phân công lớp cũ, tạo phân công lớp mới từ 14/12/2026, giữ nguyên lịch sử và thông báo cho phụ "
             "huynh và GVCN.", lines=2),
        Buttons([Button("Hủy"), Button("Xác nhận áp dụng", primary=True)]),
    ]),
]))

screen(40, Screen("Gửi đơn xin cấp giấy tờ", "/parent/requests", menu=PARENT, active="Gửi đơn & Giấy tờ", body=[
    PARENT_REQ_HEADER,
    Tabs(PARENT_REQ_TABS, active=2),
    Panel("Xin cấp giấy xác nhận / chứng nhận học sinh", blocks=[
        Fields([Field("Loại giấy tờ / chứng nhận cần cấp", "Giấy xác nhận học sinh đang theo học", "select",
                      required=True)]),
        Fields([Field("Mục đích sử dụng văn bản", "", "textarea", required=True)]),
        Buttons([Button("Quay lại"), Button("Gửi đơn xin cấp giấy tờ", primary=True)]),
    ]),
]))

screen(41, Screen("Thẩm định đơn cấp giấy tờ", "/office/requests", menu=OFFICE, active="Xử lý đơn hành chính", body=[
    OFFICE_REQ_HEADER,
    OFFICE_REQ_TABLE,
    Dialog("Thẩm định đơn xin cấp giấy tờ / chứng nhận", width=680, blocks=[
        Tabs(["Tải tệp & Trình BGH", "Phát hành trực tiếp", "Yêu cầu phụ huynh bổ sung", "Từ chối tiếp nhận"],
             active=0),
        Fields([Field("Tệp dự thảo", "[ Tải lên bản dự thảo ]")]),
        Fields([Field("Ghi chú & ý kiến thẩm định của Giáo vụ gửi BGH",
                      "Nhập nhận xét về hồ sơ học sinh, nội dung cần BGH xem xét...", "textarea", required=True)]),
        Buttons([Button("Đóng"), Button("Trình Ban Giám hiệu duyệt", primary=True)]),
    ]),
]))

screen(42, Screen("Phát hành văn bản", "/office/requests", menu=OFFICE, active="Xử lý đơn hành chính", body=[
    OFFICE_REQ_HEADER,
    OFFICE_REQ_TABLE,
    Dialog("Thẩm định đơn xin cấp giấy tờ / chứng nhận", width=680, blocks=[
        Tabs(["Tải tệp & Trình BGH", "Phát hành trực tiếp", "Yêu cầu phụ huynh bổ sung", "Từ chối tiếp nhận"],
             active=1),
        Fields([Field("Tệp văn bản đã ký / đóng dấu", "[ Tải lên PDF ]", required=True)]),
        Fields([Field("Ghi chú phản hồi cho phụ huynh", "Có thể nhận bản giấy tại văn phòng Giáo vụ")]),
        Buttons([Button("Đóng"), Button("Phát hành văn bản & hoàn tất đơn", primary=True)]),
    ]),
]))

PARENT_REQ_LIST = Panel("Tiến trình giải quyết hồ sơ (7)", blocks=[
    Table(["Loại đơn", "Mã đơn", "Học sinh", "Nội dung", "Ngày nộp", "Trạng thái", "Thao tác"],
          [["Chuyển lớp", "REQ-TRF-0012", "Trần Gia Bảo", "1A → 1B", "08/12/2026", "Chờ Giáo vụ thẩm định",
            "Lịch sử   Hủy đơn"],
           ["Cấp giấy tờ", "REQ-DOC-0042", "Trần Gia Bảo", "Giấy xác nhận đang học", "05/12/2026",
            "Đang trình BGH xem xét", "Lịch sử"]],
          widths=[9, 11, 11, 15, 9, 16, 12]),
])

screen(43, Screen("Theo dõi đơn hành chính", "/parent/requests", menu=PARENT, active="Gửi đơn & Giấy tờ", body=[
    PARENT_REQ_HEADER,
    Tabs(PARENT_REQ_TABS, active=0),
    PARENT_REQ_LIST,
    Dialog("Lịch sử tiến trình xử lý — REQ-TRF-0012", width=640, blocks=[
        Table(["Thời gian", "Người thực hiện", "Trạng thái", "Ghi chú"],
              [["08/12 08:10", "Trần Văn Nam (Phụ huynh)", "Đã gửi", "Xin chuyển lớp phù hợp lịch đưa đón"],
               ["08/12 09:30", "Phạm Thu Hà (Giáo vụ)", "Trình BGH", "Lớp 1B còn 10 chỗ"]]),
        Buttons([Button("Đóng")], align="right"),
    ]),
]))

screen(44, Screen("Hủy đơn hành chính đang chờ", "/parent/requests", menu=PARENT, active="Gửi đơn & Giấy tờ", body=[
    PARENT_REQ_HEADER,
    Tabs(PARENT_REQ_TABS, active=0),
    PARENT_REQ_LIST,
    Dialog("Xác nhận hủy đơn REQ-TRF-0012", width=520, blocks=[
        Text("Đơn đã hủy không thể khôi phục."),
        Buttons([Button("Giữ lại đơn"), Button("Xác nhận hủy đơn", primary=True)]),
    ]),
]))


# === 2.7 Notifications & Announcements ============================================================================
def notification_panel(unread: int, rows: list[str]) -> Columns:
    """The bell's drop-down, drawn at the right side under the top bar."""
    return Columns([[], [Panel(f"Thông báo ({unread} chưa đọc)", lines=rows,
                               buttons=[Button("Đánh dấu tất cả đã đọc")])]], widths=[1, 2])


screen(45, Screen("Xem thông báo", "/dashboard", menu=PARENT, body=[
    notification_panel(2, ["[•] Đơn xin nghỉ học LR-20261208 đã được phê duyệt — 5 phút trước",
                           "[•] Lịch nghỉ lễ Dương lịch 01/01/2027 — 1 giờ trước",
                           "[ ] Thực đơn bán trú tuần mới đã được cập nhật — Hôm qua"]),
]))

screen(46, Screen("Đánh dấu đã đọc", "/dashboard", menu=PARENT, body=[
    notification_panel(0, ["[ ] Đơn xin nghỉ học LR-20261208 đã được phê duyệt — 5 phút trước",
                           "[ ] Lịch nghỉ lễ Dương lịch 01/01/2027 — 1 giờ trước",
                           "[ ] Thực đơn bán trú tuần mới đã được cập nhật — Hôm qua"]),
]))

# OVR-51: "the whole school" is the five school roles (not the System Administrator), never the sender.
screen(47, Screen("Phát thông báo trường", "/notifications/broadcast", menu=OFFICE, active="Phát thông báo trường",
                  body=[
    PageHeader("Thông báo nhà trường · /notifications/broadcast", "Phát thông báo chung"),
    Columns([
        [Panel("Soạn thông báo mới", blocks=[
            Fields([Field("Đối tượng nhận", "Toàn trường (5 vai trò của nhà trường)", "select")]),
            Fields([Field("Tiêu đề thông báo", "Ví dụ: Lịch nghỉ Lễ & Họp phụ huynh học kỳ I", required=True)]),
            Fields([Field("Nội dung thông báo (5–450 ký tự)", "Nhập nội dung ngắn gọn, rõ ràng...", "textarea",
                          required=True)]),
            Fields([Field("Đường dẫn điều hướng khi bấm vào thông báo", "/dashboard")]),
            Buttons([Button("Phát thông báo ngay", primary=True)]),
        ])],
        [Panel("Lịch sử phát thông báo gần đây", blocks=[
            Table(["Thời gian", "Tiêu đề", "Đã đọc"],
                  [["08/12 09:00", "Lịch nghỉ lễ", "310/420"], ["01/12 07:30", "Họp phụ huynh", "35/36"]]),
        ])],
    ], widths=[3, 2]),
]))


# === 2.8 Operational Dashboards & Reports ==========================================================================
screen(48, Screen("Tổng quan", "/dashboard", menu=OFFICE, active="", body=[
    PageHeader("Tổng quan nền tảng · /dashboard", "Chào mừng, Phạm Thu Hà!",
               "Hệ thống Quản lý Hành chính & Dịch vụ Bán trú SAWP. Chọn nhanh chức năng dưới đây để bắt đầu."),
    Columns([
        [Panel("Hồ sơ học sinh", lines=["Quản lý hồ sơ, nhập Excel", "và kích hoạt hồ sơ."],
               buttons=[Button("Quản lý hồ sơ →")])],
        [Panel("Lớp học & Phân công", lines=["Phân công GVCN và", "xếp lớp học sinh."],
               buttons=[Button("Quản lý lớp học →")])],
        [Panel("Nhật ký hệ thống", lines=["Tra cứu lịch sử thao tác", "và thay đổi dữ liệu."],
               buttons=[Button("Xem nhật ký →")])],
    ]),
    Panel("Hướng dẫn sử dụng nhanh",
          lines=["Sử dụng thanh menu bên trái để chuyển đổi giữa các chức năng theo vai trò được phân công."]),
]))

screen(49, Screen("Báo cáo học sinh & lớp học", "/classes", menu=BOARD, active="Lớp học & Xếp lớp", body=[
    PageHeader("Ban Giám hiệu · /classes", "Lớp học & Xếp lớp", "Xem sĩ số, chỉ tiêu và phân công chủ nhiệm."),
    Stats([("Tổng số học sinh", "263"), ("Chưa phân lớp", "17"), ("Tổng số lớp học", "7"),
           ("Sĩ số / chỉ tiêu", "167 / 245 (68%)")]),
    BOARD_CLASS_CARDS,
]))

screen(50, Screen("Báo cáo chuyên cần", "/teacher/attendance", menu=BOARD, active="Theo dõi chuyên cần", body=[
    PageHeader("Ban Giám hiệu · /teacher/attendance", "Theo dõi chuyên cần"),
    Tabs(["Thống kê chuyên cần", "Chưa liên hệ phụ huynh"], active=0),
    Fields([Field("LỚP HỌC", "Lớp 1A (2026-2027)", "select"), Field("TỪ NGÀY", "01-11-2026"),
            Field("ĐẾN NGÀY", "30-11-2026")], button=Button("Xuất CSV")),
    Tabs(["Bảng thống kê", "Ma trận theo ngày"], active=1),
    Table(["Học sinh", "02/11", "03/11", "04/11", "05/11", "06/11", "…"],
          [["Bùi Đức Thảo HS022", "CM", "CM", "VCP", "CM", "ĐM", "…"],
           ["Bùi Văn Thảo HS010", "CM", "VKP", "CM", "CM", "CM", "…"]]),
]))

screen(51, Screen("Báo cáo bán trú", "/service/headcount", menu=BOARD, active="Báo cáo bán trú", body=[
    PageHeader("Ban Giám hiệu · /service/headcount", "Báo cáo suất ăn bán trú", "Báo cáo thống kê theo kỳ."),
] + LUNCH_REPORT))

screen(52, Screen("Báo cáo đơn hành chính", "/board/requests", menu=BOARD, active="Phê duyệt đơn cấp trường", body=[
    BOARD_REQ_HEADER,
    Stats([("Đơn chờ BGH duyệt", "4"), ("Đã phê duyệt", "12"), ("Đã từ chối", "1"), ("Tổng số hồ sơ", "17")]),
    Tabs(["Chờ BGH duyệt", "Đã trả Giáo vụ sửa", "Đã phê duyệt", "Đã từ chối", "Tất cả hồ sơ"], active=4),
    Fields([Field("", "Tìm theo tên học sinh, mã đơn, phụ huynh...", span=3),
            Field("", "Tất cả loại đề xuất", "select")]),
    Table(["Mã đơn", "Loại đề xuất", "Học sinh", "Ngày trình", "Trạng thái", "Thao tác"],
          [["REQ-DOC-0042", "Cấp giấy tờ", "Trần Gia Bảo (HS001)", "05/12/2026", "Chờ BGH phê duyệt", "Lịch sử"],
           ["REQ-TRF-0009", "Chuyển lớp", "Lê Minh Thảo (HS074)", "20/11/2026", "Đã phê duyệt", "Lịch sử"]]),
]))


# === 2.9 System Administration & Audit =============================================================================
USERS_HEADER = PageHeader("Quản trị hệ thống · /admin/users", "Quản lý tài khoản & phân quyền",
                          buttons=[Button("Nhập nhân sự (.xlsx)"), Button("Tạo tài khoản", primary=True)])
USERS_TABLE = Table(["Tài khoản", "Liên hệ", "Vai trò", "Trạng thái", "Thao tác"],
                    [["Nguyễn Mai Hương", "teacher1@truong.edu.vn", "Giáo viên", "Đang hoạt động",
                      "Quyền  Hồ sơ  Đổi email  Khóa"],
                     ["Trần Văn Hùng", "hung.tv@truong.edu.vn", "Giáo vụ", "Chưa bật",
                      "Quyền  Hồ sơ  Gửi lại link  Mở"]],
                    widths=[14, 18, 9, 11, 22])

# OVR-07: a new account stays Disabled unless "enable now" is ticked; OVR-24: no System Administrator role;
# one role per account.
screen(53, Screen("Quản lý tài khoản", "/admin/users", menu=ADMIN, active="Quản lý tài khoản", body=[
    USERS_HEADER,
    Fields([Field("", "Tìm theo họ tên, email, SĐT...", span=2), Field("", "Tất cả vai trò", "select"),
            Field("", "Mọi trạng thái", "select")], button=Button("Lọc")),
    USERS_TABLE,
    Dialog("Tạo tài khoản mới", width=600, blocks=[
        Fields([Field("", "Họ và tên *"), Field("", "Email *"), Field("", "Số điện thoại")]),
        Fields([Field("Vai trò", "Giáo viên", "select", required=True)]),
        Fields([Field("Kích hoạt tài khoản ngay (gửi liên kết đặt mật khẩu tới email)", kind="checkbox")]),
        Buttons([Button("Hủy"), Button("Tạo tài khoản", primary=True)]),
    ]),
]))

# OVR-58: Service Staff own the lunch cutoff, so the page keeps only the role permission tab.
screen(54, Screen("Phân quyền", "/admin/config", menu=ADMIN, active="Cấu hình hệ thống", body=[
    PageHeader("Quản trị hệ thống · /admin/config", "Cấu hình hệ thống"),
    Tabs(["Phân quyền vai trò"], active=0),
    Panel("Cấu hình phân quyền theo vai trò", blocks=[
        Fields([Field("Vai trò", "Giáo viên (4 quyền)", "select")]),
        Table(["Cho phép", "Quyền", "Nhóm", "Mô tả"],
              [["[✓]", "Duyệt đơn xin nghỉ học (LEAVE_APPROVE)", "Đơn nghỉ", "GVCN duyệt ≤ 3 ngày; BGH > 3 ngày"],
               ["[✓]", "Xem hồ sơ học sinh (STUDENTS_VIEW)", "Học sinh", "Xem danh sách và thông tin học sinh"],
               ["[ ]", "Quản lý lớp học & năm học (CLASSES_MANAGE)", "Lớp học", "Tạo, sửa lớp, gán GVCN"]],
              widths=[6, 26, 9, 26]),
        Buttons([Button("Lưu phân quyền", primary=True)]),
    ]),
]))

screen(58, Screen("Nhật ký hoạt động", "/system/audit-logs", menu=ADMIN, active="Nhật ký hệ thống", body=[
    PageHeader("Quản trị hệ thống · /system/audit-logs", "Nhật ký hoạt động", buttons=[Button("Tải lại")]),
    Fields([Field("", "Tìm theo tên người thực hiện, nội dung...", span=2), Field("", "Tất cả mục quản lý", "select"),
            Field("", "Tất cả hành động", "select")], button=Button("Tìm kiếm")),
    Table(["Thời gian", "Người thực hiện", "Hoạt động", "Mục liên quan", "Chi tiết"],
          [["08:29 09/12/2026", "Phạm Thu Hà", "Đăng nhập hệ thống", "Tài khoản người dùng (Mã #3)",
            "Xem chi tiết"],
           ["08:40 08/12/2026", "Phạm Thu Hà", "Điều chỉnh điểm danh", "Điểm danh HS010", "Xem chi tiết"]]),
    Text("Đầu   ← Trước   Trang 1 / 12   Sau →   Cuối"),
]))


# === 2.10 Home-School Communication & Contact Book ================================================================
TEACHER_BOOK_HEADER = PageHeader("Quản lý Sổ liên lạc điện tử (GVCN) · /teacher/contact-book", "Lớp chủ nhiệm 1A",
                                 "Sĩ số: 34 học sinh · Năm học: 2026-2027",
                                 buttons=[Button("Đăng bài viết mới", primary=True)])
PARENT_BOOK_HEADER = PageHeader("Sổ liên lạc điện tử · /parent/contact-book", "Đồng hành cùng con Trần Gia Bảo",
                                "Lớp: 1A · Mã học sinh: HS001")

# OVR-28: the class timetable is shared as a pinned picture post.
screen(61, Screen("Đăng bài bảng tin lớp", "/teacher/contact-book", menu=TEACHER, active="Sổ liên lạc lớp", body=[
    TEACHER_BOOK_HEADER,
    Tabs(["Bảng tin lớp (14)", "Sổ nhận xét (T15)"], active=0),
    Dialog("Đăng bài viết mới cho lớp", width=680, blocks=[
        Fields([Field("Phân loại bài viết", "Thông tin chung", "select", required=True),
                Field("Tiêu đề bài viết", "Thời khóa biểu lớp 1A học kỳ 2", required=True)]),
        Fields([Field("Nội dung chi tiết", "Nhập nội dung dặn dò chi tiết cho phụ huynh...", "textarea",
                      required=True)]),
        Fields([Field("Tải lên tệp đính kèm (ảnh hoặc PDF / Word / Excel ≤ 5MB)", "[ Chọn tệp ]  tkb-hk2.png"),
                Field("Đính kèm liên kết ngoài", "https://...")]),
        Fields([Field("Ghim bài viết lên đầu trang", kind="checkbox"),
                Field("Cho phép phụ huynh bình luận", kind="checkbox")]),
        Buttons([Button("Hủy"), Button("Đăng bài ngay", primary=True)]),
    ]),
]))

screen(62, Screen("Tương tác bảng tin lớp", "/parent/contact-book", menu=PARENT, active="Sổ liên lạc điện tử", body=[
    PARENT_BOOK_HEADER,
    Tabs(["Bảng tin lớp (14)", "Sổ nhận xét (10)", "Tổng quan hôm nay"], active=0),
    Panel("Tin quan trọng đã ghim — Thời khóa biểu lớp 1A học kỳ 2",
          lines=["Cô Nguyễn Mai Hương (GVCN) · 05/12/2026 · Thông tin chung", "[ Ảnh: tkb-hk2.png ]"],
          blocks=[Buttons([Button("Thả tim"), Button("Thích"), Button("Vỗ tay"), Button("Vui")]),
                  Text("1 bình luận — Trần Văn Nam: Cảm ơn cô ạ."),
                  Fields([Field("", "Viết lời nhắn / bình luận cho lớp...")], button=Button("Gửi", primary=True))]),
]))

# OVR-43: the Teacher finalizes one evaluation [Chốt] or the whole week, and unlocks one that the Parent has not
# acknowledged yet.
screen(63, Screen("Sổ nhận xét tuần", "/teacher/contact-book", menu=TEACHER, active="Sổ liên lạc lớp", body=[
    TEACHER_BOOK_HEADER,
    Tabs(["Bảng tin lớp (14)", "Sổ nhận xét (T15)"], active=1),
    Fields([Field("Chọn tuần học", "Tuần 15 (07/12 – 13/12)", "select")], button=Button("Chốt nhận xét Tuần 15")),
    Table(["Học sinh", "Nề nếp", "Huy hiệu", "Phụ huynh", "Thao tác"],
          [["Trần Gia Bảo (HS001)", "Chưa nhận xét", "--", "--", "Viết nhận xét"],
           ["Lê Minh An (HS002)", "Tích cực", "2 huy hiệu", "Chờ phụ huynh xác nhận", "Chốt  Cập nhật"],
           ["Ngô Bảo Ngọc (HS003)", "Đạt yêu cầu", "1 huy hiệu", "Đã chốt nhận xét", "Mở khóa nhận xét"],
           ["Đỗ Minh Khang (HS004)", "Tích cực", "1 huy hiệu", "Đã xác nhận", "Xem chi tiết"]],
          widths=[16, 10, 9, 15, 14]),
    Dialog("Nhận xét nề nếp – Tuần 15 — Trần Gia Bảo (HS001)", width=680, blocks=[
        Text("Đánh giá nề nếp chung *:   (•) Tích cực   ( ) Đạt yêu cầu   ( ) Cần nhắc nhở"),
        Text("Huy hiệu tuyên dương:  [✓] Phát biểu sôi nổi  [✓] Giúp đỡ bạn bè  [ ] Đi học đúng giờ  [ ] Chăm đọc sách"),
        Fields([Field("Lời nhận xét của cô giáo", "Ghi nhận xét về nề nếp, sinh hoạt, sự tiến bộ của em...",
                      "textarea", required=True)]),
        Fields([Field("Dặn dò riêng cho phụ huynh (tùy chọn)", "Ví dụ: Nhắc phụ huynh bọc lại vở bài tập…")]),
        Buttons([Button("Hủy"), Button("Lưu & gửi phiếu nhận xét", primary=True)]),
    ]),
]))

screen(64, Screen("Xem nhận xét & gửi phản hồi", "/parent/contact-book", menu=PARENT, active="Sổ liên lạc điện tử",
                  body=[
    PARENT_BOOK_HEADER,
    Tabs(["Bảng tin lớp (14)", "Sổ nhận xét (10)", "Tổng quan hôm nay"], active=1),
    Panel("Phiếu nhận xét rèn luyện & nề nếp — Tuần 13 (05/12/2026)", lines=[
        "Giáo viên: Cô Nguyễn Mai Hương (GVCN) · Lớp 1A   |   Đã chốt nhận xét   |   Chờ phụ huynh xác nhận",
        "Đánh giá chung: Đạt yêu cầu   |   Huy hiệu: Giúp đỡ bạn bè",
        "Lời nhắn của GVCN: Em chăm chỉ, cần luyện viết thêm"], blocks=[
        Fields([Field("Xác nhận của phụ huynh", "Nhập lời nhắn gửi cô giáo (tối đa 500 ký tự)...")],
               button=Button("Xác nhận \"Đã đọc\" và gửi phản hồi", primary=True)),
    ]),
]))
