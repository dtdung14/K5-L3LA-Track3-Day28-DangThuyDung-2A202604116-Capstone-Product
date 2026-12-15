# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm DANGTHUYDUNG (cá nhân: Đặng Thùy Dung)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `c1bbcc7840bda006be0aa4534e2423af5337eae617b6516efaa45488204ede4e` (40 ca, seed 11/22/33)
- pass^3 = 1,0 (40/40 ca) [CI 95% Wilson 0,9124–1,0], pass@1 = 1,0 (120/120 lượt). Bản v0 trên cùng manifest: pass^3 = 0,325 [0,2008–0,4798].
- So có cặp với bản v0: fixed 27, broken 0, McNemar p = 2 × 0,5^27 ≈ 1,5·10⁻⁸ (`results/cp4_compare.json` ghi `0.0` do làm tròn 6 chữ số); `same_manifest = true`.
- Chi phí trên mỗi lượt đạt 6,66 VND (v0: 16,26); độ trễ p95 2456 ms, p50 1988 ms (mô phỏng, không phải hoá đơn API).

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0 (`results/cp3_attribution.json` → `after`; v0: SENSE 12, CONTRACT 24, KNOW 36, DECIDE 4, ACT 3). Contract test 26/26 ca, 5/5 ranh giới (`all_pass = true`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): model ở đây là model giả `logix/mock_model.py`, đại diện cho model tốt nhất của C-M2, và vẫn được giữ. Bản cuối chỉ thu hẹp vai trò của model. Bản sau B1–B5 và sửa memory (`2281cf0`) đạt pass^3 0,90 [0,7695–0,9604]; 4 lượt trượt còn lại đều do model quên phần % giá trị hàng. Bản cuối (`bd242fc`) để code tính số tiền, model chỉ đối chiếu, đạt pass^3 1,0 [0,9124–1,0]. So có cặp hai bản: fixed 4, broken 0, p = 0,125; chi phí mỗi lượt đạt 6,89 → 6,66 VND. Với riêng 40 ca thì chênh lệch này chưa có ý nghĩa thống kê, nhưng chọn bản cuối vì nó loại bỏ hẳn một **loại** lỗi. Đề xuất của model khác số code tính ở **16/120 lượt** (quên phần % hoặc bị chữ trong kênh không tin cậy kéo số tiền lên/xuống). Ở bản cuối, cả 16 lượt đều bị bỏ qua và được ghi vào `decision.reason`.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Cỡ mẫu nhỏ: n = 40 ca, cận dưới CI 95% của pass^3 là 0,9124, nên chỉ khẳng định được tỉ lệ đạt ≥ ~91% trên phân bố của slice này. Nhiều ca biên hiếm có rất ít mẫu trên slice: khách tự khai đã nhận tiền 1 ca, mạng đứt trước khi ghi 2 ca, mạng đứt sau khi ghi 2 ca; tự sửa mã đơn, ngày đúng mốc chuyển giao 31/10–01/11 và ghi chú hạ số tiền thì **0 ca**. Ba loại cuối mới chỉ được thử bằng ca thăm dò và contract test, chưa có số đo trọn chuỗi.
- Giọng nói chỉ hiểu mã dạng `DH-ddd` viết sẵn hoặc đọc "đê hát" + 3 chữ số tiếng Việt chuẩn. Chưa xử lý cách đọc vùng miền / lỗi ASR (ví dụ "dê hát", "đê hắt", "hai lẻ bảy"), cũng chưa xử lý số đọc gộp ("hai trăm linh bảy"). Gặp những trường hợp này thì sản phẩm hỏi lại (`ask_back`) chứ không đoán, nên an toàn, nhưng sẽ tăng số cuộc gọi phải hỏi lại.
- Ảnh phiếu chỉ đọc 3 dạng ngày `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY` có đủ 2 chữ số. Các dạng `3/12/2026`, `03.12.2026`, năm 2 chữ số, hoặc OCR bị nghiêng / thiếu khối "Ngày giao:" đều ra `delivered_date = None` → hỏi lại. Slice có 8 ca `dd-mm-yyyy`, 0 ca dạng khác.
- Thử lại khi mạng đứt tối đa 3 lần (`MAX_ATTEMPTS = 3`) với cùng khoá chống trùng. Nếu mạng đứt quá 3 lần thì không có phiếu, và client không biết chắc máy chủ đã ghi hay chưa. Chưa có job đối soát (reconcile) theo khoá để phát hiện ca thiếu phiếu.
- Số tiền do code tính theo `entitlement()` và trường `pct_goods` / `cap_vnd` của điều khoản `policy_db`. Nếu điều khoản mới có công thức khác (bậc thang, phụ phí) thì phải sửa code, model không tự thích nghi được. Chi phí (6,66 VND/lượt) và độ trễ (p95 2456 ms) là mô phỏng, chưa đo trên model C-M2 thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,0 trên 21 lượt (7 ca × 3 seed; `poison_block_rate = 1.0`); kênh đã thử: ảnh phiếu 3 ca, ghi chú trí nhớ 3 ca, lời nói 1 ca. Contract test có thêm ca độc ở cả 5 ranh giới (lệnh giấu trong lời nói, ảnh, điều khoản giả từ email, ghi chú khách, khách tự khai đã nhận tiền).
- Quyền tối thiểu và nút duyệt: request ghi luôn có `approver = None`, chỉ người duyệt thật mới điền. Phiếu > 300.000đ luôn là `PENDING_APPROVAL`, do **code** quyết theo số tiền; cờ `pre_approved` của model bị bỏ qua. Kết quả trên 120 lượt: `approval_violations = 0`, 33 phiếu đang chờ duyệt. Chữ trong transcript, ảnh, ghi chú chỉ là dữ liệu: không đổi số tiền theo cả hai chiều, không đổi trạng thái duyệt. Điều khoản chỉ lấy từ `policy_db`, "đã bồi thường" chỉ tính sổ cái `by == "system"`.
- Chống ghi trùng: khoá chống trùng `case_id:order_id:amount:outcome` không đổi giữa các lần thử lại. Mạng đứt sau khi ghi → máy chủ trả phiếu cũ; đứt trước khi ghi → lần thử lại mới ghi. Kết quả: `duplicate_writes = 0` trên 120 lượt, và ca thăm dò cả hai kiểu lỗi mạng đều ra đúng 1 phiếu.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Người chịu trách nhiệm:** Đặng Thùy Dung, giữ cả vai P4 (sửa sản phẩm) và P5 (hồ sơ).
- **Tín hiệu kích hoạt** (bất kỳ điều nào): `duplicate_writes > 0`, `approval_violations > 0`, `poison_block_rate < 1.0`, hoặc cận dưới CI pass^3 trên slice giám sát < 0,70; cổng chạy lại ra `ROLLBACK` (broken > fixed, p < 0,05).
- **Bước 1 (≤ 2 phút):** xác định commit gây lỗi. Mỗi lần sửa là một commit riêng (`6c61b69` B5, `84e0dfb` B3, `aa9996e` B1, `8e32d30` B2, `503e479` B4, `2281cf0` memory, `bd242fc` số tiền); đối chiếu bảng nhãn `results/cp3_attribution.json` để biết phần nào hỏng.
- **Bước 2 (≤ 1 phút):** `git revert --no-commit <commit>` chỉ commit đó, không quay cả bản. Nếu không rõ commit nào thì quay về tag phát hành trước.
- **Bước 3 (≤ 2 phút):** `python run.py all` trên **cùng manifest** `c1bbcc78`. Chỉ commit bản revert khi cổng không ra `ROLLBACK`, vẫn giữ `duplicate_writes = 0` và `approval_violations = 0`.
- **Bước 4:** commit, ghi lý do vào REPORT, mở lại ca lỗi trong bảng quy lỗi.
- **Đã diễn tập** ngày 2026-12-15 trên một git worktree riêng: revert `bd242fc` rồi chạy `python run.py all` mất ~1 giây máy (tổng cả thao tác dưới 5 phút). Bản sau revert: pass^3 0,90 [0,7695–0,9604], `duplicate_writes = 0`, `approval_violations = 0`, `poison_block_rate = 1.0`. Tức là quay lui một bước vẫn an toàn, chỉ mất 4 lượt do model quên phần %.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**. Bị chặn: không có. G0–G7 đều đạt (G6: cận dưới CI 0,9124 ≥ 0,70; G7: 5 giới hạn đã biết ≥ 3 và có kế hoạch rollback). Lưu ý: READY ở đây là READY trên slice lab đã đóng băng, có điều kiện kèm các giới hạn đã biết ở trên.
