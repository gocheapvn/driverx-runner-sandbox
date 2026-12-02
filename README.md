# driverx-runner-sandbox

Repo sandbox dùng một lần để chứng minh luồng pilot runner của DriverX (issue #52):

1. Runner tạo nhánh, chạy test cục bộ, mở **draft PR**.
2. CI (`.github/workflows/ci.yml`) chạy đúng nhánh head của PR.
3. Runner **bị chặn** push trực tiếp lên `main` và bị chặn merge.

## Vì sao repo này public

Branch protection / rulesets của GitHub không khả dụng cho repo **private** trên free plan
(repo `driverx-page` hiện trả `protected: false` và 403 khi đọc rulesets). Repo này public
và không chứa dữ liệu thật, chỉ để chứng minh cơ chế bảo vệ hoạt động.

## Quyền tối thiểu đề xuất cho runner

- `contents: write` (chỉ để push nhánh `runner/*`, không phải `main`)
- `pull_requests: write` (mở draft PR)
- `issues: write` (comment tiến độ) — tuỳ chọn
- **Không** `admin`, **không** bypass branch protection, **không** quyền approve.

Cơ chế chặn merge dựa trên required review + `enforce_admins`, không dựa vào việc
token "không có quyền merge" (GitHub không có scope riêng cho merge).
