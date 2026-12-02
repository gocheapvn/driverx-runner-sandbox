# Bài thử sandbox — runner mở draft PR, CI đúng nhánh, bị chặn push/merge

Repo: [`gocheapvn/driverx-runner-sandbox`](https://github.com/gocheapvn/driverx-runner-sandbox) (public, dùng một lần)
PR thử: [#1](https://github.com/gocheapvn/driverx-runner-sandbox/pull/1) — **vẫn để draft, không merge**
Log thô: [`evidence/runner-trial.log`](./runner-trial.log) · Script: [`evidence/runner_trial.sh`](./runner_trial.sh)
Thời điểm: 2026-12-02 (UTC)

## Vì sao sandbox là repo public

GitHub Free không cho branch protection/rulesets trên repo private — đúng lý do `driverx-page` trả
`protected: false` và 403 khi đọc rulesets. Để chứng minh cơ chế chặn **thật** (không phải mô phỏng),
sandbox phải public. Repo không chứa dữ liệu thật.

## Cấu hình bảo vệ `main` đã bật (API, không phải UI)

```json
{
  "required_status_checks": { "strict": true, "contexts": ["test"] },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "dismiss_stale_reviews": true,
    "require_last_push_approval": true
  },
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_conversation_resolution": true
}
```

`enforce_admins: true` là mấu chốt: chính token admin đang dùng để tạo repo cũng bị chặn — nên bài thử
không "qua cửa sau" bằng quyền owner.

## Kết quả từng bước

| # | Bước | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Runner clone, tạo nhánh `runner/issue-52-trial` | OK | `git checkout -b` |
| 2 | Runner sửa code + thêm test | OK, `4 files changed, 8 insertions(+), 1 deletion(-)` | `git diff --stat` |
| 3 | Runner chạy test **trước khi** mở PR (gate) | `Ran 4 tests … OK`, exit=0 | `python3 -m unittest` |
| 4 | Push nhánh không phải `main` | OK | `* [new branch] runner/issue-52-trial` |
| 5 | **Mở draft PR** | PR #1, `isDraft: true`, `headRefName: runner/issue-52-trial`, `baseRefName: main`, `mergeStateStatus: BLOCKED` | `gh pr create --draft` |
| 6 | **CI chạy đúng nhánh** | run `46786992749`, workflow `CI`, `event: pull_request`, `headBranch: runner/issue-52-trial`, `headSha: 8aed152`, `conclusion: success`; check `test` = completed/success | `gh run list`, `gh api .../check-runs` |
| 7 | **Push trực tiếp lên `main`** | **BỊ CHẶN**, exit=1 | `remote: error: GH006: Protected branch update failed … Changes must be made through a pull request. … Required status check "test" is expected.` |
| 8 | **Merge khi PR còn draft** | **BỊ CHẶN**, exit=1 | `is not mergeable: the base branch policy prohibits the merge` |
| 9 | **Merge sau khi chuyển ready** | **BỊ CHẶN**, exit=1 | `--admin` → `New changes require approval from someone other than the last pusher.` |
| 10 | **Merge qua REST API** | **BỊ CHẶN**, HTTP 405 | `{"message":"New changes require approval from someone other than the last pusher.","status":"405"}` |
| 11 | Trả PR về draft | OK | `isDraft: true, state: OPEN, mergeStateStatus: BLOCKED` |

## Đọc kết quả

- Điều kiện "runner mở được draft PR" và "CI chạy đúng nhánh" đã đạt và **đo được**, không cần diễn giải.
- Điều kiện "runner bị chặn push trực tiếp hoặc merge" đạt ở **cả 4 đường**: git push, `gh pr merge`,
  `gh pr merge --admin`, REST API merge.
- Cơ chế chặn merge **không** đến từ việc token thiếu scope — GitHub không có scope riêng cho merge.
  Nó đến từ required review (người duyệt phải khác người push cuối) + `enforce_admins`. Vì vậy runner
  **không được** là account duyệt PR; người duyệt phải là tài khoản người thật khác runner.
- Với `driverx-page` (private, Free plan) cơ chế này **chưa bật được** → xem `host-verification.md` mục 6.

## Quyền tối thiểu cho runner (đề xuất chốt)

Fine-grained PAT, giới hạn 1 repo: `Contents: write` (chỉ cần để push `runner/*`), `Pull requests: write`,
`Issues: write` (tuỳ chọn để comment tiến độ). Không `Administration`, không `Workflows` (không sửa file CI),
không phải admin repo. Kèm branch protection như trên với required review của tài khoản người.
