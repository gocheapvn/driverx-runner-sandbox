# Xác minh Hermes cấp máy chủ — driverx-platform (Oracle)

Thời điểm: 2026-12-02 (UTC) · Người thực hiện: Hermes Agent (session WSL) · Chỉ đọc, không thay đổi dịch vụ.

## 1. Đường truy cập quản trị cấp host — ĐÃ THIẾT LẬP

| Hạng mục | Kết quả |
|---|---|
| Đường vào | Tailscale `100.89.16.125` → `ubuntu@driverx-platform` bằng key `driverx_platform` |
| Đặc quyền | `sudo -n true` → passwordless sudo OK |
| Trước đó | Phiên 02/12 chạy **trong container** (`docker-init` PID 1), không có đường vào host |

## 2. Thông số host (khác với số liệu Discovery trước)

| Hạng mục | Giá trị host thật |
|---|---|
| PID 1 | `systemd` (không phải docker-init) |
| OS | Ubuntu 24.04.5 LTS, kernel `7.0.0-1017-oracle` x86_64 |
| CPU / RAM | 8 vCPU / 15 GiB (dùng 1.1 GiB, còn 14 GiB) |
| Đĩa | `/dev/sda1` 96 GB, dùng 13 GB, còn 84 GB — **không có `/data`** trên host |
| Uptime | 12h27m tại thời điểm kiểm tra |

**Đính chính:** số liệu "Debian 12, 8 CPU, ~16 GiB, `/data` 96 GiB" trong Discovery trước là đọc
**bên trong container MausBot** (Debian 12 bookworm, `/data` là mount của container), không phải host.
Không dùng các số đó làm thông số host.

## 3. Dịch vụ đang chạy ở cấp host

| Thành phần | Trạng thái | Bằng chứng |
|---|---|---|
| MausBot app | `ghcr.io/milind-soni/openmausbot:v0.1.178`, `healthy`, start 2026-12-01T12:47Z, `restart=unless-stopped` | `docker ps`, `docker inspect` |
| Caddy | container `openmausbot-caddy-1` (`caddy:2`), `restart=unless-stopped`, 80/443 | `docker ps` |
| Auto-update | `openmausbot-update.path` **enabled**; service `oneshot` theo request của app | `systemctl cat` |
| systemd có sẵn cho Hermes | **không có unit nào** | `find /etc/systemd/system /lib/systemd/system -iname '*hermes*'` → rỗng |
| Codex | 0.172.0, chạy **trong** container MausBot (`/data/.npm-global`, cgroup `docker-485e25eb…`) | `ps`, `package.json` |
| `gh` CLI trên host | có (2.45.0) nhưng **chưa đăng nhập** | `gh auth status` |
| Node / Python / Git | v24.23.0 / 3.12.3 / 2.43.0 | `--version` |

## 4. Hermes ở cấp máy chủ: CHƯA CÓ

Không tìm thấy dấu vết nào của Hermes trên host:

- `command -v hermes` (ubuntu) → rỗng; `/home/ubuntu/.local/bin/hermes` → không tồn tại
- `sudo ls -la /root/.local/bin/hermes`, `/root/.hermes` → không có
- tìm `/home/ubuntu /opt /srv -maxdepth 3 -iname '*hermes*'` → rỗng
- không có unit systemd, không có package npm/pip tên hermes
- trong container: `hermes` → không có (chỉ có Codex)

Hermes duy nhất đang chạy là instance trên máy WSL (`/home/adminwsl/.local/bin/hermes`, v0.20.0) —
instance đang thực hiện phiên kiểm tra này.

**Kết luận:** luồng "tự nhận việc → chạy test → mở PR" chưa thể chạy trên VPS vì (a) không có Hermes
ở cấp host, (b) `gh` chưa có credential runner. Cả hai là thay đổi hạ tầng cần chủ dự án duyệt — xem
mục 5.

## 5. Hai phương án bật runner (cần duyệt trước khi thực hiện)

**A. Cài Hermes trên host (khuyến nghị)** — thay đổi: user hệ thống riêng (`hermes-runner`, no-login),
`~/.hermes` (config + API key), unit systemd `Restart=always` + `RestartSec`, log qua journald,
credential GitHub riêng, ~200 MB đĩa. Không đụng tới `/opt/openmausbot` hay container MausBot.
Rủi ro: cao hơn — agent có quyền chạy lệnh trên host prod.

**B. Dùng container MausBot làm runner** — không cài gì mới trên host, nhưng: container hiện chạy
Codex 0.172.0 chứ không phải Hermes; mọi thay đổi nằm trong `/opt/openmausbot` do `update.sh` quản lý
nên có thể bị ghi đè khi update; cấp quyền GitHub cho container sẽ mở rộng bề mặt tấn công của MausBot.
Rủi ro: trung bình, nhưng khó tách quyền runner khỏi quyền bot.

Phần không thể thiếu ở cả hai: một **fine-grained PAT** riêng cho runner (1 repo, `contents: write`,
`pull_requests: write`, không `admin`, không bypass protection), do chủ dự án tạo và cài trên máy,
không gửi qua chat.

## 6. Chặn thật sự bằng GitHub: repo private trên Free plan KHÔNG được

`gocheapvn/driverx-page`: private, `permissions.admin = true`, `protected: false`, `/rulesets` → 403
("Upgrade to GitHub Pro or make this repository public"). Đây là giới hạn gói, không phải lỗi cấu hình.

Nghĩa là với `driverx-page` hiện tại **không thể** thoả tiêu chí "runner bị chặn push trực tiếp hoặc
merge" bằng branch protection. Lựa chọn: (i) nâng account/org lên GitHub Team (rulesets cho repo
private), (ii) chuyển repo sang org có Team plan, (iii) để repo public, (iv) chỉ dựa vào scoping token
(không đủ: token `contents: write` vẫn push được nếu không có protection). Khuyến nghị (i) hoặc (ii).
