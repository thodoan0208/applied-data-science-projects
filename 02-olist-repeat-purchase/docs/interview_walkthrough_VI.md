# Olist-style Repeat Purchase | Hướng dẫn thực hành và phỏng vấn

## Câu chuyện 90 giây

Tôi xây dựng dự án portfolio để hỗ trợ đội Product/Growth phân loại khách hàng theo xác suất tạo đơn hàng mới trong 90 ngày. Tôi dùng khóa customer_unique_id thay vì customer_id gắn với đơn, định nghĩa cutoff và tách feature lịch sử khỏi label tương lai. Tôi đối soát cùng một customer snapshot bằng SQL và pandas, chia ba cutoff training, một validation và một test với các cửa sổ label không chồng nhau. Tôi so sánh baseline, Logistic Regression và Gradient Boosting, chọn model theo average precision trên validation, sau đó đo ROC-AUC, AP, Brier và top-20% precision trên test. Dữ liệu chạy hiện tại là giả lập; score không phải incremental treatment effect. Với dữ liệu Kaggle thật, cần kiểm tra coverage và triển khai thử nghiệm trước khi khuyến nghị ngân sách retention.

## 12 câu hỏi

| Câu hỏi | Câu trả lời |
|---|---|
| 1. Business question? | Khách đã từng đặt đơn có tạo thêm đơn trong 90 ngày tiếp theo không? Hỗ trợ phân khúc và điều tra retention, không tự động gửi ưu đãi. |
| 2. Grain? | Một dòng mỗi khách hàng tại từng cutoff. Nhiều đơn trong lịch sử được tổng hợp trước khi join label. |
| 3. customer_id và customer_unique_id? | customer_id là khóa gắn với đơn/customer record; customer_unique_id nhận diện cùng khách qua nhiều đơn. |
| 4. Label? | 1 nếu có order creation trong [cutoff, cutoff+90 ngày); 0 nếu không quan sát thấy trong cửa sổ đầy đủ. Không phải tỷ lệ giao thành công. |
| 5. Leakage? | Feature chỉ từ timestamp trước cutoff; không dùng kết quả giao hàng, review, thanh toán không timestamp trong tương lai, label, ID hoặc postcode. |
| 6. Tại sao temporal split? | Mô phỏng quyết định dựa trên lịch sử; bảo đảm label train kết thúc trước validation, label validation kết thúc trước test. |
| 7. Recency/Frequency? | Recency là số ngày kể từ đơn gần nhất; Frequency là số đơn lịch sử. Tenure là thời gian từ đơn đầu. Không có monetary vì thời điểm payment chưa rõ. |
| 8. Vì sao AP? | Positive có thể hiếm, AP tóm tắt precision–recall theo thứ hạng. ROC-AUC bổ sung, Brier đo sai số xác suất. Dự báo tốt trên demo chưa chắc tốt thực tế. |
| 9. Top 20% precision? | Số khách mua lại trong nhóm 20% điểm cao nhất chia số khách được chọn. So với prevalence test để tính ranking lift; không phải tác động do chiến dịch. |
| 10. Vì sao logistic là baseline? | Dễ giải thích và hiệu quả, đánh giá xem model cây có thêm giá trị. Model chọn theo AP validation, không tune theo kết quả test. |
| 11. Làm sao dùng score? | Điều tra nhóm có xác suất thấp/cao, kiểm tra trải nghiệm và phân khúc; muốn can thiệp cần phân bổ ngẫu nhiên hoặc mô hình uplift thực sự. |
| 12. Làm gì trước production? | Kiểm tra coverage và data quality, calibration/drift, chi phí, consent, robustness theo cohort, monitoring và A/B test. |

## Thực hành từng bước

1. Từ folder dự án, chạy `python -m src.pipeline` để sinh lịch sử giả lập, snapshot và model.
2. Mở `reports/synthetic/cohort_summary.csv` để đọc cutoff, số khách, prevalence; xác định label window không chồng lấn.
3. Đọc `sql/snapshot.sql` và đối chiếu `snapshot()` Python.
4. Chạy 11 test tự động. Tự thay đổi dữ liệu tương lai để hiểu vì sao feature không đổi.
5. Đọc precision–recall, Brier, top-k và so sánh với prevalence. Giải thích tại sao ranking lift không phải A/B lift.
6. Tải 2 CSV thật từ Kaggle theo điều khoản, xác minh coverage, chạy public mode và giữ output riêng.
7. Chỉ sửa CV từ synthetic sang public dataset khi thực sự chạy và kiểm chứng.

## CV bullet đề xuất sau khi tự tái lập

- Built a reproducible Olist-style repeat-order propensity portfolio using point-in-time customer snapshots, independently reconciled SQL and pandas features, temporal validation, and logistic/gradient boosting models on synthetic purchase histories.
- Evaluated average precision, ROC-AUC, Brier score and top-capacity ranking diagnostics; documented data leakage, observation coverage and the distinction between propensity and incremental uplift.
