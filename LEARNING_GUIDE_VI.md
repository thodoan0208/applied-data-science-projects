# Lộ trình làm chủ 4 Data Science projects – Thơ Đoàn

Bạn đã có nền SQL, ETL và DWH; dùng thế mạnh đó để học DS từ pipeline đến decision. Đừng học thuộc chỉ số demo. Tự chạy, thay đổi giả định, giải thích điểm yếu và ghi lại kết quả của chính mình.

## 1. Đưa lên GitHub (Windows)
Chọn monorepo data-science-portfolio để có một link CV. Giải nén ZIP. Trên GitHub tạo repo mới trong tài khoản thodoan0208 (Public để recruiter xem); không tạo README khi đã có bộ này. Mở Git Bash tại thư mục chứa README.md:
    
    git init
    git add .
    git commit -m "Add four reproducible data science case studies"
    git branch -M main
    git remote add origin https://github.com/thodoan0208/data-science-portfolio.git
    git push -u origin main

Nếu xác thực bị chặn, dùng GitHub Desktop hoặc GitHub CLI đăng nhập tài khoản. Không đưa token/password vào code. Nếu repo đã tồn tại, không force-push; tạo repo mới hoặc branch. Kiểm tra tab Actions, README, ảnh, notebook render. Pin repo vào profile.

## 2. Google Colab
1. Mở Colab, File > Upload notebook, chọn learning.ipynb trong từng project (hoặc mở notebook từ GitHub sau khi push).
2. Run all. Notebook chứa source độc lập, không cần tải data cho demo.
3. Đi từng cell: dự đoán kết quả trước khi chạy, đọc shape, kiểm tra công thức, sửa một tham số, chạy lại.
4. Với M5/Olist thật: tải dữ liệu Kaggle theo README, upload CSV hoặc mount Drive, chạy script với --data và --out. Không commit dữ liệu Kaggle hoặc proprietary company data.
5. Nếu import thiếu package: %pip install numpy pandas scipy scikit-learn matplotlib joblib. API thêm fastapi uvicorn httpx. Colab thực tế chưa được kiểm tra trong phiên này.

## 3. Framework từ business tới production
| Bước | Câu hỏi | Output |
|---|---|---|
| Problem | Quyết định nào cần hỗ trợ? | target, horizon, stakeholder |
| Data | Grain, key, missing, duplicate? | data contract/EDA |
| Features | Thông tin nào biết tại prediction time? | no leakage |
| Baseline | Nếu không dùng model thì làm gì? | benchmark |
| Model | Vì sao model phù hợp? | model & assumptions |
| Validation | Split thế nào, metric nào? | held-out evidence |
| Decision | Chi phí lỗi, ngưỡng, hành động? | recommendation có điều kiện |
| Deployment | Input schema, drift, monitoring? | API/demo |

## 4. Bài thực hành theo từng project

### 01 — M5 Demand Forecasting
- Cơ bản: actual [10,12,8,10,7,9,14]; forecast [9,10,10,10,8,10,13]. MAE = 8/7, WAPE = 8/70 ×100 = 11.43%; MAPE tính từng ngày rồi trung bình. Kiểm tra bằng metrics().
- groupby series + shift(7) truy xuất doanh số cùng chu kỳ tuần. Rolling mean phải shift trước rolling. Khi dự báo 7 ngày, lag1 ngày thứ 7 cần 6 ngày chưa biết.
- Chạy notebook. Đổi baseline lag14, so metric bốn folds, SKU khó dự báo; xem residual theo ngày trong tuần.
- Khi có dữ liệu thật: thêm price/promotion biết tại origin, thử XGBoost/LightGBM, tách validation tuning khỏi final test. Stockout không phải nhu cầu 0.
- Interview: Why temporal split? Random split có thể đưa tương lai vào train. Why WAPE? Dễ tổng hợp theo units, nhưng high-volume SKU chi phối; tổng actual 0 thì undefined.
- Business case: forecast để replenishment; safety stock cần lead time, uncertainty và service target. Không suy ra savings từ WAPE.

### 02 — Olist Repeat Purchase
- Cutoff 31/1, lịch sử 1/1 giá 20, 20/1 giá 30, tương lai 5/4 giá 90. Recency 11 ngày, frequency 2, monetary 50, AOV 25. Label = 1 vì 5/4 nằm trong 90 ngày tiếp theo. Không dùng 90 vào monetary.
- Logistic regression: logit(p)=β0+Σβj xj; p=1/(1+exp(-logit)). StandardScaler fit trên train. Linear SHAP giải thích log-odds so với trung bình train, không phải causal attribution.
- Chạy notebook, đọc PR curve. So top 10% với prevalence. ROC-AUC chưa đủ khi mất cân bằng; average precision và precision@k hữu ích với ngân sách marketing.
- Chạy FastAPI; thử negative recency và AOV sai. Đọc lỗi 422. Docker là packaging, không chứng minh đã deploy production.
- Interview: propensity khác uplift? Người mua lại xác suất cao có thể tự mua dù không gửi voucher. Uplift cần treatment/control.
- Real data: kiểm tra repeat event, data end/censoring, payment availability, tỷ lệ nhãn, calibration. Chưa có kết quả Olist thật tới khi đã chạy.

### 03 — A/B Testing & Uplift
- Nhóm T mean 21, C mean 20, difference +1 unit. CI mô tả bất định, p-value không phải xác suất H0 đúng. MDE là chênh tối thiểu cần detect.
- MDE 0.5, SD 6, α=.05, power=.8: n ≈ 2261 mỗi nhóm theo normal approximation.
- CUPED trừ thành phần dự báo bởi pre-period covariate; đọc theta, SE và CI trước/sau. Chỉ dùng biến trước treatment.
- T-learner học E[Y|T=1,X] và E[Y|T=0,X], lấy chênh. Không quan sát cả hai outcome cho cùng người.
- Đổi seed/sample size và so CI/Qini. Tách heldout trước fitting. Qini âm: không nên target theo ranking.
- Interview: SRM p nhỏ thì tìm root cause, không vội kết luận. Không peeking nhiều lần nếu chưa có sequential design.

### 04 — FMCG Commercial & Workforce
- Đây là analytics engineering/BI hỗ trợ DS end-to-end, không giả làm ML project.
- Sales grain transaction, HR grain employee-month. Join trực tiếp tạo fan-out. Aggregate từng bảng month+region rồi JOIN.
- Gross margin = sum(revenue-cost)/sum(revenue); không AVG margin từng giao dịch. Absence rate = sum(absent hours)/sum(hours). Revenue/headcount là descriptive ratio, không chứng minh năng suất cá nhân.
- Chạy SQL, đối chiếu row count, sum revenue, headcount. Mở dashboard.png, tự dựng Power BI theo POWER_BI.md.
- Interview: data trust, reconciliation, metric grain, governance. Đây là điểm mạnh từ công việc DWH của bạn.

## 5. Lịch thực hành (10 phiên, 90–120 phút mỗi phiên)
| Phiên | Mục tiêu | Điều kiện tự kiểm |
|---|---|---|
| 1 | Setup GitHub, Colab, run all | 4 metrics.json |
| 2 | M5: reshape, lag, baseline | tính WAPE bằng tay |
| 3 | M5: backtest, model | giải thích cutoff/leakage |
| 4 | Olist: RFM, label | giải thích snapshot |
| 5 | Olist: evaluation, explanation, API | gửi request API |
| 6 | A/B: power, SRM, hypothesis | hiểu CI và MDE |
| 7 | CUPED & T-learner | đọc holdout gain |
| 8 | FMCG SQL and dashboard | xác nhận parity |
| 9 | Download public M5/Olist; chạy thật | tách demo/public |
| 10 | Mock interview + README polish | kể 2 phút/project |

## 6. Interview STAR / 2 phút mỗi project
Use English: Situation (business problem); Task (target, unit, horizon); Action (pipeline, leakage, validation); Result (*on synthetic demo data*, metric and limitation); Next (real validation, monitor, business impact).

## 7. CV: chỉ sửa sau khi tự chạy
- Demand forecasting practice project: built seven-day retail forecasting with rolling-origin evaluation and seasonal naive baseline on simulated data; M5 ingestion available.
- Repeat-purchase practice: temporal customer snapshots, logistic propensity with additive log-odds explanations and locally tested FastAPI endpoint.
- A/B & uplift practice: power calculation, SRM, CUPED and held-out T-learner gain evaluation in simulated experiment.
- FMCG analytics practice: synthetic SQL KPI mart, reconciliations and dashboard exports at correct grain.

Chỉ ghi “on public M5/Olist data” sau khi bạn chạy thật, lưu kết quả. Không claim savings, Docker API đã deploy hoặc employer results. Đây là dự án tự học độc lập.
