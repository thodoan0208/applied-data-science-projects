# Hướng dẫn thực hành & phỏng vấn

1. Clone repository, mở thư mục dự án, tạo virtual environment, cài requirements.
2. Đọc generator: dữ liệu giả lập, nhãn 90 ngày, biến có sẵn tại thời điểm application.
3. Đọc SQL features; không dùng nhãn/trường tương lai làm features.
4. Chạy model.py; đọc validation_models.csv và giải thích chọn theo validation AUC, không chọn theo test.
5. Giải thích 90-day embargo; đọc metrics.json và chạy dashboard.py.
6. Phân biệt AUC, Gini, KS, Brier, Average Precision; PD trung bình thấp hơn tỷ lệ event quan sát trên test, chưa thể nói calibration tốt.
7. Đọc drift.csv và threshold_scenarios.csv. Chỉ là phân tích mô phỏng, không phải chính sách tín dụng.
8. Chạy unittest: 9 test gồm maturity, feature leakage, duplicate ID, invalid income, temporal split, metrics và end-to-end.
9. CV: “Developed a synthetic credit-risk research lab with SQL feature engineering, temporal validation, model comparison, calibration and PSI monitoring; nine local tests passed.” Không ghi mô hình tín dụng production.

Interview: Why time split and embargo? How can AUC be high but calibration poor? What is PSI? What evidence is needed for policy changes? How do you validate fairness and governance?
