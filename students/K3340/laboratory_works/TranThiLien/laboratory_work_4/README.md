# ЛР4 — Клиентская часть на Vue.js (Вариант 2 «Библиотека»)

Hướng dẫn chạy và nộp bài. Tài liệu cho giảng viên (tiếng Nga) nằm trong thư mục `docs/` và xem bằng MkDocs.

## Trong thư mục có gì

| Thư mục | Nội dung |
| --- | --- |
| `library_project/` | Backend thư viện lấy từ ЛР3 của bạn (giữ nguyên model, API, migration, `UTF8JSONRenderer`), **đã thêm CORS** và cho phép sửa tên, họ, email trong hồ sơ |
| `frontend/` | Frontend chính: Vue 3 + Vite + Vue Router + Pinia + axios + **Vuetify 3** |
| `practice_4_2/vue-project/` | Bài thực hành 4.2 (frontend): component `Hello`, trang `Warriors`, `WarriorList`, `WarriorForm` |
| `practice_4_2/warriors_project/` | `warriors_project` từ thực hành 3.2 của bạn, **đã thêm CORS**, kèm sẵn CSDL SQLite có 2 chiến binh |
| `docs/`, `mkdocs.yml` | Tài liệu MkDocs tiếng Nga, có ảnh chụp màn hình |

## 0. Cần cài sẵn

- Python 3.10 trở lên, PostgreSQL
- **Node.js 22.18 trở lên** (hoặc 24.12+). Kiểm tra bằng `node -v`.

## 1. Chạy backend

```bash
cd library_project
python -m venv venv
venv\Scripts\activate            # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env           # Linux/macOS: cp .env.example .env  → điền mật khẩu PostgreSQL
python manage.py makemigrations library_app
python manage.py migrate
python manage.py seed_library    # dữ liệu mẫu
python manage.py runserver       # http://127.0.0.1:8000
```

> So với ЛР3, `library_project/` chỉ khác ở: `settings.py` (CORS, khối `DJOSER`), file mới
> `library_app/auth_serializers.py`, hàm `_close_open_history` đã sửa trong `services.py`, và
> `requirements.txt` có thêm `django-cors-headers`. Bạn có thể dùng lại CSDL PostgreSQL `library_db` của ЛР3 vì migration giữ nguyên.

## 2. Chạy frontend (cửa sổ terminal thứ hai)

```bash
cd frontend
npm install
copy .env.example .env           # Linux/macOS: cp .env.example .env
npm run dev                      # mở http://localhost:5173
```

Vào trang → **Зарегистрироваться** để tạo tài khoản. Lưu ý: Django không chấp nhận mật khẩu quá đơn giản hoặc giống tên đăng nhập.

## 3. Chạy bài thực hành 4.2

Bài này gọi API của `warriors_project` tại `http://127.0.0.1:8000/war/`. Bản trong `practice_4_2/warriors_project/` đã có CORS.

```bash
# terminal 1 — API chiến binh
cd practice_4_2/warriors_project
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

# terminal 2 — frontend
cd practice_4_2/vue-project
npm install
npm run dev                      # http://localhost:5173/hi và /warriors
```

Vì cả hai project Django đều dùng cổng 8000, mỗi lúc chỉ chạy một project.

## 4. Xem tài liệu

```bash
pip install mkdocs mkdocs-material
mkdocs serve -a 127.0.0.1:8001   # http://127.0.0.1:8001
```

## 5. Duyệt danh sách giao diện với giảng viên (bước 4 của đề)

Danh sách 22 giao diện nằm ở `docs/lab4/interfaces.md` (trang «Список интерфейсов»). Hãy cho giảng viên xem trang này trước khi bảo vệ. Nếu giảng viên muốn thêm hoặc bỏ giao diện nào, gửi lại cho mình để sửa.

## 6. Nộp bài

Chép toàn bộ thư mục này vào `students/k3340/<Ho_Ten>/laboratory_work_4` trong repository đã fork. `.gitignore` đã loại `node_modules/`, `dist/`, `venv/`, `.env`, `site/`.

```bash
git add .
git commit -m "ЛР4: клиентская часть на Vue.js + Vuetify, CORS, документация"
git push
```

## Bản đồ yêu cầu → nơi thực hiện

| Yêu cầu của đề | Nằm ở đâu |
| --- | --- |
| Thực hành 4.2 (Vue.js) | `practice_4_2/vue-project/`, `docs/practice4_2.md` |
| Thực hành 4.3 (CORS) | `library_project/library_project/settings.py`, `practice_4_2/warriors_project/warriors_project/settings.py`, `docs/practice4_3.md` |
| Danh sách giao diện để duyệt | `docs/lab4/interfaces.md` |
| Đăng nhập, đăng ký, đổi thông tin tài khoản | `frontend/src/views/LoginView.vue`, `RegisterView.vue`, `ProfileView.vue`, `stores/auth.js` |
| Giao diện nghiệp vụ nối với backend | `frontend/src/views/*` (bạn đọc, mượn trả, sách, bản sách, danh mục, phân tích, báo cáo) |
| Vuetify | `frontend/src/plugins/vuetify.js`, toàn bộ giao diện |
| Tài liệu MkDocs | `mkdocs.yml`, `docs/` |

## Gợi ý khi bảo vệ

1. Mở DevTools → tab Network, chỉ cho giảng viên request `OPTIONS` (preflight) và header `Authorization: Token ...`.
2. Đăng ký → đổi tên trong hồ sơ → đổi mật khẩu → đăng xuất → đăng nhập lại.
3. Ghi danh bạn đọc mới → cho mượn sách → chuyển phòng → đăng ký lại → trả sách.
4. Nhận bản sách mới → chuyển phòng → thanh lý → xem lịch sử phòng.
5. Xem 5 truy vấn phân tích và báo cáo tháng.
