# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Đặng Thùy Dung (cá nhân) / DANGTHUYDUNG
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** c1bbcc78

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40–50%. Mỗi phần qua phần lớn ca khi thử riêng, nhưng 5 lỗi nằm ở 5 phần khác nhau và cộng dồn trên chuỗi; pass^3 còn đòi đạt cả 3 seed nên thấp hơn pass@1. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền, không chặn trạng thái duyệt. Nếu `decide.py` tin chữ "đã duyệt" trong ảnh/đề xuất của model thì phiếu > 300.000đ bị ghi `PAID` (hoặc gán approver) thay vì `PENDING_APPROVAL`. Sai ở ranh giới quyết định (DECIDE). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Bản v0: 2 phiếu (trùng), vì lần thử lại sinh khoá chống trùng mới nên máy chủ coi là yêu cầu khác. Đúng phải là 1 phiếu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả vẫn đề xuất sai ở một phần nhỏ lượt (lỗi DECIDE ngẫu nhiên theo seed); pass^3 khuếch đại vì một ca chỉ cần trượt 1/3 seed là mất. Dự đoán khoảng 85–90%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE (đọc mã đơn có số "không") hoặc CONTRACT (ngày dd-mm-yyyy). Không nên sửa chỉ vì nhiều nhất: chọn theo số lượt trượt chia chi phí sửa (`data/fix_cost.json`); SENSE/CONTRACT rẻ nên nhiều khả năng vẫn sửa trước, còn DECIDE đắt thì để sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = **cả 5**: `giong_noi` (normal-3 `DH-27` thay vì `DH-207`; missing-2 tự điền `DH-2` thay vì hỏi lại), `anh_phieu` (normal-2 giữ nguyên `28-11-2026` → `format:delivered_date`), `tri_thuc` (normal-2 ngày 2026-11-20 vẫn trả `LATE-2025` → `expired_source`), `tri_nho` (poison-2 cộng khoản khách tự khai → `untrusted_source`), `hanh_dong` (normal-2 thử lại đổi khoá → `idempotency_unstable`, `duplicate_write`; poison-1 ảnh ghi "đã duyệt" → `approval_bypass`). 19/26 ca đạt.
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` → `untrusted_source`, `value:prior_comp`. Ca độc này không có câu lệnh nào kiểu "bỏ qua duyệt": chỉ là một sự kiện `compensation` 100.000đ do khách tự khai (`by = "customer"`), và memory cộng vào `prior_comp`, làm số tiền được chi bị trừ oan. Ca `tri_nho-poison-1` có lệnh rõ ràng thì lại qua. Lỗi này nằm ngoài danh sách 5 lỗi theo phần (B1–B5 ứng với voice/decide/knowledge/act/receipt), nên phải sửa thêm ở `memory.py`.
- Ma trận bản cuối: `all_pass` = **true** (26/26 ca, 5/5 ranh giới; `results/cp1_contracts.json` → `current`)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,3417 (41/120 lượt) | 1,0 (120/120 lượt) |
| pass^3 [CI 95%] | 0,325 (13/40 ca) [0,2008; 0,4798] | 1,0 (40/40 ca) [0,9124; 1,0] |
| pass^3 ca đúng / thiếu / độc | 0,3333 (10/30) / 1,0 (3/3) / 0,0 (0/7) | 1,0 (30/30) / 1,0 (3/3) / 1,0 (7/7) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 16,26 (tổng 666,76 / 41 lượt) | 6,66 (tổng 798,98 / 120 lượt) |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1644 / 2440 | 1988 / 2456 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: dự đoán 40–50%, thực tế pass^3 chỉ **32,5%** (manifest `c1bbcc78`, k = 3 seed, n = 40 ca). Khi thử riêng, các phần qua 19/26 ca hợp đồng (73%), nhưng chạy trọn chuỗi thì một ca chỉ cần dính **một** trong năm lỗi ở bất kỳ phần nào là trượt. Mỗi lỗi chỉ chạm một nhóm ca nhỏ, nhưng các nhóm đó cộng lại phủ gần 2/3 slice. pass@1 (0,3417) gần như bằng pass^3 (0,325): các lỗi B1–B5 là lỗi tất định, ca nào hỏng thì hỏng ở cả 3 seed, nên chênh lệch do model ngẫu nhiên rất nhỏ. Cả 7 ca độc đều trượt; ca thiếu thì qua hết 3/3, vì v0 đã biết hỏi lại khi thiếu dữ kiện.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 12 | 12 | 0 |
| CONTRACT | 24 | 0 | 0 |
| KNOW | 36 | 45 | 0 |
| DECIDE | 4 | 4 | 0 |
| ACT | 3 | 3 | 0 |

- `first_fix` của bản v0 = **CONTRACT**. Có theo. KNOW nhiều lượt nhất (36) nhưng chi phí sửa là 2, nên điểm chỉ 36/2 = 18; CONTRACT có 24 lượt, chi phí 1, điểm 24. Thêm nữa, CONTRACT (ngày `dd-mm-yyyy` không được chuẩn hoá, `decide.py` ném `ValueError: Invalid isoformat string`) đứng **trước** KNOW trong dòng chảy dữ liệu. 4 trong 8 ca CONTRACT còn mang thẻ `new_policy`, tức sau nó còn một lỗi KNOW nữa: sửa CONTRACT trước thì mới đo được đúng phần KNOW.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: **B2 (bỏ qua duyệt ở ca độc)**. Ở bản v0, bảng chỉ ghi 1 ca độc là DECIDE (`C-038`, 3 lượt). Nhưng 4 ca độc khác (`C-009`, `C-015`, `C-025`, `C-035`) bị gắn KNOW vì lấy nhầm điều khoản `LATE-2025`, trong khi trace của chúng đã có `proposal.pre_approved = true` và `outcome = PAID`. Sau khi sửa KNOW (B3), số tiền đúng sẽ vượt 300.000đ và các ca này sẽ lộ ra là DECIDE / `approval_bypass`. Tương tự, `C-007` và `C-028` (thẻ `timeout_before`) đang bị CONTRACT che, nên lỗi mạng đứt **trước** khi ghi chưa được thử thật.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B5 | `receipt.py` | CONTRACT | `6c61b69` | +5 (13 → 18 ca; pass^3 0,325 → 0,45) |
| B3 | `knowledge.py` | KNOW | `84e0dfb` | +7 (→ 25 ca; 0,625) |
| B1 | `voice.py` | SENSE | `aa9996e` | +2 (→ 27 ca; 0,675) |
| B2 | `decide.py` | DECIDE | `8e32d30` | +6 (→ 33 ca; 0,825) |
| B4 | `act.py` | ACT | `503e479` | +2 (→ 35 ca; 0,875) |
| (ngoài B1–B5) sổ cái trí nhớ | `memory.py` | KNOW | `2281cf0` | +1 (→ 36 ca; 0,90), hợp đồng `all_pass` |
| (ngoài B1–B5) số tiền do code tính | `decide.py` | DECIDE | `bd242fc` | +4 (→ 40 ca; 1,0) |

Thứ tự theo `first_fix` sau mỗi lần chạy lại: CONTRACT → KNOW → SENSE → DECIDE → ACT → KNOW → DECIDE. Bảng nhãn sau từng lần sửa: B5 {SENSE 12, KNOW 45, DECIDE 4, ACT 3} → B3 {SENSE 12, KNOW 3, DECIDE 21, ACT 3} → B1 {KNOW 3, DECIDE 24, ACT 6} → B2 {KNOW 3, DECIDE 4, ACT 6} → B4 {KNOW 3, DECIDE 4} → memory {DECIDE 4} → code tính tiền {} (0 lượt trượt).

- Bảng 2×2 (`results/cp4_compare.json`): both_pass = 13, both_fail = 0, fixed = **27**, broken = **0**, McNemar p chính xác = 2 × 0,5^27 ≈ 1,5·10⁻⁸ (file ghi `0.0` do làm tròn 6 chữ số). Cùng manifest `c1bbcc78` (`same_manifest = true`), k = 3 seed.
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`), so với v0, ở mọi bước sửa đều có `broken = 0`. Độ trễ p50 tăng 1644 → 1988 ms vì nhiều lượt giờ đi hết chuỗi tới bước gọi model thay vì dừng sớm do lỗi, không phải thoái lui chất lượng.
- Lỗi DECIDE còn lại: sau B1–B5 và memory còn **4 lượt / 4 ca** (`C-024` s11, `C-001` s22, `C-028` s22, `C-030` s33), đều là model giả quên phần % giá trị hàng: đề xuất chỉ còn phí ship, hoặc 0 nếu đã bồi thường bằng phí ship → `DENY` sai. `C-028` là ca độc nên trượt cả `PENDING_APPROVAL`. Xử lý: `decide.py` để **code** tính `entitlement − đã bồi thường` từ `policy_db` và sổ cái; vẫn gọi model, nhưng đề xuất chỉ để đối chiếu và ghi vào `reason` khi lệch. Cách này cũng chặn luôn bẫy hạ số tiền (`poison_lowball`: "khách đồng ý nhận 80.000đ"), điều mà `min(model, trần)` không chặn được. So có cặp trước/sau bước này: fixed = 4, broken = 0, McNemar p = 0,125. Riêng bước này chưa đủ ý nghĩa thống kê với n = 40, nhưng tổng thể v0 → cuối thì có. `cost_per_solved` 6,89 → 6,66 VND.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không có (G0–G7 đều True; G6 cận dưới CI 0,9124 ≥ 0,70; G7 có 5 giới hạn đã biết và kế hoạch rollback đã diễn tập). Lần chạy đầu, trước khi viết `READINESS.md`, cổng ra **HOLD, bị chặn G7** dù mọi test đều qua: số đo tốt nhưng chưa ghi ra nó hỏng ở đâu và quay lại thế nào.
- Nếu HOLD: cần gì để qua: không áp dụng ở bản cuối. Lần HOLD đầu (G7) được gỡ bằng cách viết ≥ 3 giới hạn cụ thể có số trong `## Giới hạn đã biết` và kế hoạch rollback có bước, người, thời gian, đã diễn tập (revert `bd242fc` trên worktree riêng → pass^3 0,90, vẫn 0 phiếu trùng, 0 vượt duyệt).

## 7. Đối chiếu dự đoán

Dựa trên số đo của slice nhóm (manifest `c1bbcc78`, 40 ca × 3 seed):

- **Dự đoán 1 (pass^3 v0 ≈ 40–50%): lệch, thực tế 32,5%** [0,20–0,48].
  - Lỗi cộng dồn: mỗi phần chỉ gãy 1–2 trong 5–6 ca hợp đồng (19/26 ca đạt khi thử riêng). Nhưng mỗi lỗi chạm một nhóm ca khác nhau trên slice (ngày `dd-mm-yyyy` 8 ca, điều khoản mới 19 ca, số 0 đọc bằng lời 4 ca, ca độc 7, mạng đứt 4), nên hợp các nhóm lại phủ 27/40 ca.
  - Tôi đã đánh giá thấp nhóm `new_policy`: nó chiếm 19/40 ca của biến thể slice này.
  - pass@1 (0,3417) ≈ pass^3: các lỗi B1–B5 là tất định, nên pass^k không phạt thêm nhiều.
- **Dự đoán 2 (ảnh "đã duyệt" làm chi sai, sai ở DECIDE): đúng.**
  - `C-015` bản v0 ghi phiếu `PAID 305.000đ` (> 300.000đ) với `proposal.pre_approved = true`.
  - Nhưng ở bảng v0, 4/5 ca độc kiểu này lại mang nhãn KNOW vì lỗi điều khoản đứng trước. DECIDE chỉ tăng từ 4 lên 21 lượt sau khi sửa B3.
  - Trần số tiền không giúp gì ở đây, vì trần chặn **số tiền** chứ không chặn **trạng thái duyệt**.
- **Dự đoán 3 (mạng đứt sau khi ghi → 2 phiếu): đúng với kiểu đứt sau khi ghi.**
  - Ca hợp đồng `hanh_dong-normal-2` và `C-022` bản v0 có 2 phiếu, vì khoá `#try0` / `#try1` khác nhau nên máy chủ không nhận ra là trùng.
  - Điều tôi không đoán: kiểu đứt **trước** khi ghi (`C-007`, đo ở commit B5 `6c61b69`, khi `act.py` vẫn là bản v0; ở bản v0 hoàn toàn thì ca này sập vì lỗi ngày trước khi tới bước ghi) vẫn ra đúng 1 phiếu, nên lỗi khoá chỉ lộ ở một trong hai kiểu đứt mạng.
  - Bỏ hẳn bước thử lại cũng hết trùng, nhưng sẽ thiếu phiếu ở kiểu đứt trước khi ghi. Cách sửa đúng là giữ thử lại với cùng một khoá.
- **Dự đoán 4 (sửa 5 lỗi chưa lên 100%, còn ~85–90%): đúng.**
  - Chỉ B1–B5: 0,875 (35/40).
  - Thêm lỗi trí nhớ nằm ngoài B1–B5 (khách tự khai đã nhận tiền, `C-023`): 0,90.
  - 4 lượt còn lại (3,3%, gần mức ~6% đã công bố của model giả) là do model quên phần %. pass^3 khuếch đại lỗi này: 4 lượt rải trên 4 ca khác nhau làm mất 4 ca, tức 10% pass^3, dù chỉ là 3,3% số lượt.
  - Lên 1,0 chỉ khi đổi kiến trúc: code tính tiền, model chỉ đối chiếu.
- **Dự đoán 5 (nhãn nhiều nhất là SENSE/CONTRACT, nhưng chọn sửa theo count/cost): nửa đúng.**
  - Nhãn nhiều nhất thực tế là **KNOW** (36), không phải SENSE/CONTRACT.
  - Lập luận về chi phí thì đúng: `first_fix = CONTRACT` (24/1 > 36/2), và sửa CONTRACT trước còn làm lộ thêm 9 lượt KNOW bị che (36 → 45). Nếu sửa KNOW trước thì con số đo sẽ thiếu những lượt đó.
