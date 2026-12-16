# AI Analytics Assistant | Giải thích khi phỏng vấn

## Bài giới thiệu 90 giây

Tôi xây dựng một demo hỏi đáp KPI cho Product và Marketing sử dụng dữ liệu mobile-app acquisition giả lập. Trợ lý có mô hình phân loại ý định bằng TF-IDF và logistic regression kết hợp từ khóa, nhằm nhận diện một trong sáu metric đã được định nghĩa. Hệ thống không cho mô hình tự viết SQL, mà dùng catalog metric và query template tham số hóa, truy vấn cơ sở dữ liệu chỉ đọc. Tôi đối chiếu 90 tổ hợp KPI/ngày/kênh với Python độc lập, kiểm tra cohort maturity, trường hợp mẫu số bằng 0, yêu cầu ngoài phạm vi và thao tác ghi bị từ chối. Trợ lý hiển thị công thức, khoảng thời gian hiệu lực và SQL để người dùng kiểm chứng. Đây là demo NLP cục bộ, không phải chatbot LLM production.

## 12 câu hỏi

| Câu hỏi | Cách trả lời |
|---|---|
| 1. Business problem? | Product/Growth cần hỏi KPI nhanh và đồng nhất, tránh tính sai denominator hoặc dùng cohort chưa đủ thời gian quan sát. |
| 2. AI nằm ở đâu? | TF-IDF biểu diễn chuỗi, logistic regression phân loại intent, rules hỗ trợ keyword và từ chối phạm vi. Không tuyên bố sử dụng LLM/RAG. |
| 3. Semantic layer? | Metric catalog quy định tử số, mẫu số, đơn vị, thời gian/channels hợp lệ và maturity. |
| 4. Text-to-SQL? | Demo là intent-to-approved-SQL, không chạy SQL tự sinh. Chỉ query template có kiểm soát và bind tham số. |
| 5. D7 retention? | Người quay lại đúng ngày thứ 7 / user acquired thuộc cohort đã đủ 7 ngày theo cutoff. |
| 6. CPA và CAC? | Cost per acquired user ở đây tính trên new users, không phải paying-customer CAC. |
| 7. ROAS? | Revenue 7 ngày của paid acquisition cohorts / spend tương ứng; organic loại khỏi cả hai vế. Không phải incrementality. |
| 8. Tránh hallucination? | Không sinh metric ngoài catalog; từ chối câu hỏi mơ hồ, hiển thị SQL và kết quả truy vấn thực. |
| 9. Data security? | SQLite read-only, query_only, authorizer, param binding và audit digest. Không dùng dữ liệu thật; chưa có RBAC production. |
| 10. Kiểm chứng số liệu? | So sánh SQL với phép tính Python độc lập trên 90 tổ hợp; kiểm tra null/zero denominator, invalid filters và maturity. |
| 11. Đánh giá NLP? | Bộ 24 prompt tự soạn cho development; 23/24 đúng expected outcome, 12/12 abstention. Không gọi là accuracy thực tế. |
| 12. Nâng cấp LLM? | Tạo adapter trả về JSON typed intent, schema validation, allowlist, confidence/refusal, test prompt injection, đánh giá độc lập và RBAC. Mọi truy vấn vẫn đi qua catalog. |

## CV bullet (sau khi tự thực hành)

Built an offline product analytics assistant using bilingual TF-IDF intent classification and an approved SQL metric catalog; implemented read-only querying, cohort-maturity checks, auditable evidence and independent KPI reconciliation on synthetic mobile-app data.
