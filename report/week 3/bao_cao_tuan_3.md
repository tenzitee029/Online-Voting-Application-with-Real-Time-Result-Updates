# BÁO CÁO TIẾN ĐỘ TUẦN 3

## Đề tài: Ứng dụng bỏ phiếu trực tuyến với cập nhật kết quả theo thời gian thực

**Môn học:** Điện toán đám mây

**Mã lớp:** CLCO332779_02UTExMC

**GVHD:** TS. Huỳnh Xuân Phụng

**Nhóm thực hiện:**
- 24110360 — Nguyễn Minh Trí
- 24110351 — Nguyễn Nhật Tiến

## 1. Mục tiêu tuần 3

Bám sát kế hoạch tuần 3 và các góp ý của giảng viên sau tuần 2, nhóm tập trung vào việc tích hợp hoàn chỉnh luồng end-to-end (tạo poll, bỏ phiếu, đẩy kết quả real-time trên nhiều tab), tăng cường bảo mật (siết chặt CORS theo đúng origin S3, hoàn thiện cơ chế định danh cử tri bằng Mã cử tri/MSSV có kiểm tra hợp lệ, kiểm tra dữ liệu đầu vào), nâng cấp độ tin cậy khi bỏ phiếu đồng thời bằng giao dịch DynamoDB, thiết lập giám sát CloudWatch, chuẩn bị script kiểm thử tải mô phỏng 500 lượt bỏ phiếu và dọn dẹp repository GitHub.

## 2. Phân công công việc

| Thành viên | Công việc |
| :--- | :--- |
| Nguyễn Minh Trí | Bật và kiểm tra Trigger DynamoDB Streams trên ResultProcessor; triển khai phương án định danh cử tri bằng MSSV thay thế Amazon Cognito( bị giới hạn quyền trên lab); rà soát CORS theo origin S3 và triển khai API Gateway stage prod; cấu hình Timeout và Memory cho Lambda SubmitVote; tối ưu cơ chế DynamoDB Transaction, Conditional Write, Atomic Counter và Retry; triển khai mã nguồn mới lên AWS Lambda và S3; cấu hình TTL cho bảng Connections; kiểm tra CloudWatch Logs, xây dựng Dashboard giám sát với 6 widget và thiết lập Alarm cảnh báo lỗi SubmitVote; phối hợp kiểm thử end-to-end, thực hiện kiểm thử tải theo các mức 10, 50, 100 và 500 lượt bỏ phiếu; đối chiếu tính nhất quán dữ liệu, thu thập ảnh minh chứng |
| Nguyễn Nhật Tiến | Dọn dẹp Repo Git; nâng cấp toàn bộ 10 hàm Lambda (siết CORS theo origin S3, kiểm tra đầu vào an toàn, phân trang scan/query, ghi log CloudWatch); nâng cấp submit_vote.py sang transact_write_items kèm retry và Exponential Backoff; cập nhật frontend/index.html (thêm ô nhập Mã cử tri/MSSV, nút Đóng/Mở poll, cập nhật biểu đồ tức thì, sửa WS_URL và auto-reconnect WebSocket); viết script tests/load_test.py mô phỏng 500 lượt bỏ phiếu; đẩy code lên GitHub và tổng hợp báo cáo tiến độ tuần 3. |

Nhật ký công việc

| Nguyễn Minh Trí | Giờ | Nguyễn Nhật Tiến | Giờ |
| :--- | :---: | :--- | :---: |
| Bật lại DynamoDB Streams Trigger, kiểm tra WS_ENDPOINT và xác nhận kết nối WebSocket đa tab | 1.5h | Nâng cấp 6 hàm REST Lambda (CORS theo origin S3, kiểm tra đầu vào, phân trang, ghi log) | 2h |
| Triển khai định danh cử tri bằng MSSV và localStorage thay thế Amazon Cognito; kiểm tra chống bỏ phiếu trùng lặp | 2h | Nâng cấp submit_vote.py (transact_write_items, ClientRequestToken, Exponential Backoff) và result_processor.py | 2.5h |
| Rà soát CORS theo origin S3, cấu hình Timeout và Memory Lambda SubmitVote, triển khai mã nguồn mới lên Lambda và S3 | 1.5h | Cập nhật frontend/index.html (Cognito Hosted UI, Đóng/Mở poll, tự cập nhật biểu đồ, auto-reconnect WS) | 1.5h |
| Tối ưu DynamoDB Transaction, Conditional Write, Atomic Counter, Retry và cấu hình TTL cho bảng Connections, thiết lập theo dõi CloudWatch Logs (10 hàm Lambda), Metrics độ trễ/lỗi và Dashboard/Alarm | 2h | Viết script tests/load_test.py (500 lượt vote, test 409) | 1.5h |
| Phối hợp chạy test end-to-end, load test 500 vote và chụp ảnh minh chứng AWS Console | 2h | Hoàn thành báo cáo tuần 3 | 1.5h |
| **Tổng giờ** | **9h** | **Tổng giờ** | **9h** |

## 3. Các cải tiến mã nguồn

### 3.1. Cải tiến backend

- Chuẩn hóa header CORS theo đúng origin S3: Cả 6 hàm REST API (create_poll.py, get_poll.py, get_poll_detail.py, update_poll.py, submit_vote.py, get_result.py) đã chuyển Access-Control-Allow-Origin từ dấu * sang đúng địa chỉ http://voting-web-24110360-24110351.s3-website-us-east-1.amazonaws.com, đồng thời khai báo đầy đủ Content-Type, Access-Control-Allow-Headers (Content-Type, Authorization) và Access-Control-Allow-Methods (GET, POST, PUT, OPTIONS).
- Kiểm tra dữ liệu đầu vào chặt chẽ hơn: Bọc json.loads trong try/except để trả lỗi 400 thay vì 500 khi JSON sai định dạng; kiểm tra an toàn pathParameters trên các hàm nhận pollId; tại create_poll.py thực hiện cắt khoảng trắng thừa, bỏ mục rỗng, loại bỏ phương án trùng lặp và giới hạn ký tự tiêu đề; tại update_poll.py bổ sung ConditionExpression attribute_exists(pollId) để trả 404 nếu sai mã poll.
- Định danh cử tri bằng Mã cử tri/MSSV: Xử lý định danh bằng Mã cử tri / MSSV do người dùng nhập (hoặc mã tự động nếu bỏ trống). Tại submit_vote.py, hàm bắt buộc kiểm tra voterId phải là chuỗi, chuẩn hóa về chữ thường và khớp biểu thức chính quy. Nhờ đó đảm bảo ngăn chặn nhập ký tự bất thường và chặn bỏ phiếu trùng theo đúng mã cử tri/MSSV thông qua khóa kép (pollId, voterId) trên bảng Votes.
- Nâng cấp submit_vote.py bằng giao dịch nguyên tử: Chuyển từ 2 thao tác ghi rời rạc sang transact_write_items để đảm bảo việc ghi phiếu vào bảng Votes và cộng đếm vào bảng Polls cùng thành công hoặc cùng hủy bỏ. Kết hợp ConsistentRead, ClientRequestToken và cơ chế retry tối đa 10 lần với Exponential Backoff và Random Jitter để xử lý xung đột khi nhiều người bỏ phiếu cùng lúc. Sau khi thành công, hàm đọc lại và trả kèm counts mới nhất để giao diện cập nhật ngay.
- Bổ sung phân trang và log CloudWatch: Hàm get_poll.py thêm phân trang LastEvaluatedKey cho scan() và sắp xếp cuộc bình chọn mới nhất lên đầu. Hàm result_processor.py khởi tạo client apigatewaymanagementapi bên ngoài handler, kiểm tra an toàn NewImage, phân trang khi truy vấn chỉ mục pollId-index, bắt lỗi ClientError theo từng kết nối và in dòng log theo mẫu. Các hàm connect_handler.py, disconnect_handler.py và subscribe_handler.py cũng được bổ sung log phục vụ theo dõi trên CloudWatch.

### 3.2. Cải tiến frontend

- Định danh cử tri bằng Mã cử tri / MSSV: Bổ sung ô nhập Mã cử tri / MSSV ngay trên khu vực bỏ phiếu. Hàm getVoterId() tự chuẩn hóa khoảng trắng và chữ thường, kiểm tra định dạng hợp lệ theo biểu thức chính quy; nếu người dùng bỏ trống thì hệ thống tự dùng mã dự phòng lưu trong localStorage.
- Cập nhật endpoint AWS và hoàn thiện trải nghiệm real-time: Kết nối tới REST API và WebSocket API. Bổ sung tự động kết nối lại WebSocket sau 3 giây nếu bị ngắt, hiển thị badge trạng thái OPEN/CLOSED và thêm nút Đóng / Mở bình chọn gọi PUT /polls/{pollId}. Khi bấm vote, giao diện tạm khóa các nút để tránh bấm đúp, bắt lỗi mạng bằng try/catch và tự vẽ lại biểu đồ ngay khi nhận được counts mới nhất.

### 3.3. Script kiểm thử

- Tự động tạo 1 cuộc bình chọn kiểm thử mới, bắn đồng thời 500 lượt bỏ phiếu với 25 luồng (500 voterId khác nhau) và thống kê tổng thời gian, thông lượng (req/s), phân bố mã HTTP, độ trễ trung bình / p95 / p99.
- Gửi lại 10 voterId đã bỏ phiếu để xác nhận cơ chế chặn trùng trả đúng mã 409 Conflict, sau đó gọi GET /polls/{pollId}/results để đối chiếu tổng số phiếu thực tế lưu trên DynamoDB.

## 4. Tích hợp, bảo mật và giám sát trên AWS Learner Lab

| Hạng mục | Cấu hình thực hiện trong tuần 3 |
| :--- | :--- |
| Định danh cử tri | Triển khai phương án định danh bằng mã cử tri/MSSV thay thế Amazon Cognito vì giới hạn quyền trên lab. Nếu người dùng không nhập mã, hệ thống sử dụng mã ngẫu nhiên được lưu trong localStorage. Kiểm tra và chuẩn hóa mã cử tri ở cả Frontend và Backend. |
| CORS theo origin | Giới hạn Access-Control-Allow-Origin về đúng địa chỉ website S3: http://voting-web-24110360-24110351.s3-website-us-east-1.amazonaws.com trên 6 hàm REST Lambda và cấu hình CORS tại API Gateway, triển khai stage prod. |
| Tính toàn vẹn & đồng thời | Sử dụng DynamoDB transact_write_items kết hợp Conditional Write, Atomic Counter, ClientRequestToken, ConsistentRead và cơ chế Retry với Exponential Backoff. Sử dụng khóa kép (pollId, voterId) để ngăn bỏ phiếu trùng lặp và đảm bảo tính nhất quán giữa hai bảng Polls và Votes. |
| Tối ưu Lambda SubmitVote | Sử dụng Python 3.12, cấu hình Timeout 25 giây, Memory 256 MB và tối đa 10 lần thử giao dịch nhằm giảm lỗi xung đột khi nhiều cử tri bỏ phiếu đồng thời |
| Real-time WebSocket | Cập nhật WS_URL và biến môi trường WS_ENDPOINT theo WebSocket API mới. Kết nối DynamoDB Streams của bảng Polls với ResultProcessor, sử dụng Stream View Type NEW_IMAGE và Trigger ở trạng thái Enabled. Kiểm tra khả năng cập nhật kết quả theo thời gian thực trên nhiều tab trình duyệt. |
| Quản lý kết nối WebSocket | Bật TTL với thuộc tính ttl trên bảng Connections để tự động dọn dẹp các bản ghi kết nối hết hạn. Kiểm tra Global Secondary Index pollId-index và hoạt động của ConnectHandler, DisconnectHandler, SubscribeHandler. |
| Giám sát CloudWatch | Kiểm tra log thực thi của các hàm Lambda liên quan, đặc biệt là SubmitVote và ResultProcessor, xác nhận hoạt động xử lý phiếu bầu và gửi kết quả qua WebSocket. |
| CloudWatch Dashboard | Tạo Realtime-Voting-Dashboard gồm 6 widget: Lambda Invocations, Lambda Errors, Lambda Duration – Average, Lambda Duration – Maximum, DynamoDB Read Capacity và DynamoDB Write Capacity. |
| CloudWatch Alarm | Tạo SubmitVote-Error-Alarm, giám sát metric Errors với Statistic là Sum, Period là 1 phút và ngưỡng lớn hơn 0. Không sử dụng SNS để hạn chế phụ thuộc vào quyền IAM trong Learner Lab. |
| Kiểm thử tải | Thực hiện kiểm thử lần lượt 10, 50, 100 và 500 lượt bỏ phiếu với mức đồng thời tương ứng 2, 5, 10 và 25 luồng. Kết quả kiểm thử chính thức đạt 500/500 vote thành công, 10/10 lượt trùng bị chặn, thông lượng 97.24 request/giây và độ trễ trung bình 225.4 ms |

## 5. Kết quả kiểm thử tuần 3

### 5.1. Kiểm thử end-to-end real-time trên nhiều tab

![alt text](<images/Cấu hình DynamoDB Stream Trigger cho Lambda ResultProcessoer.png>)
*Hình 1: Cấu hình DynamoDB Streams Trigger cho hàm Lambda ResultProcessor*

![alt text](<images/Kiểm thử tạo poll, bỏ phiếu và biểu đồ tự động cập nhật trên nhiều tab mà không cần tải lại trang.png>)
*Hình 2: Kiểm thử tạo poll, bỏ phiếu và biểu đồ tự động cập nhật trên nhiều tab mà không cần tải lại trang*

### 5.2. Định danh cử tri bằng mã và đóng/mở bình chọn

![alt text](<images/Cấu hình cơ chế định danh, kiểm tra mã cử tri trong Lambda SubmitVote và lưu trữ thông tin cử tri trên DynamoDB.png>)
*Hình 3: Cấu hình cơ chế định danh, kiểm tra mã cử tri trong Lambda SubmitVote và lưu trữ thông tin cử tri trên DynamoDB*

![alt text](<images/Giao diện web sử dụng mã cử tri_MSSV để bỏ phiếu.png>)
*Hình 4: Giao diện web sử dụng mã cử tri/MSSV để bỏ phiếu*

![alt text](<images/Kiểm tra chống bỏ phiếu trùng lặp.png>)
*Hình 5: Kiểm tra chống bỏ phiếu trùng lặp*

![alt text](<images/Đóng cuộc trò chuyện.png>)
*Hình 6: Đóng cuộc trò chuyện*

![alt text](<images/Mở cuộc bình chọn.png>)
*Hình 7: Mở cuộc bình chọn*

### 5.3. Giám sát Amazon CloudWatch

![alt text](<images/Danh sách Log Groups của 10 hàm Lambda (1).png>)
*Hình 8: Danh sách Log Groups của 10 hàm Lambda (1)*

![alt text](<images/Danh sách Log Groups của 10 hàm Lambda (2).png>)
*Hình 9: Danh sách Log Groups của 10 hàm Lambda (2)*

![alt text](<images/Log thực thi của ResultProcessor, SubmitVote trên CloudWatch Logs.png>)
*Hình 10: Log thực thi của ResultProcessor, SubmitVote trên CloudWatch Logs*

![alt text](<images/CloudWatch Dashboard giám sát số lượt gọi Lambda và số lỗi.png>)
*Hình 11: CloudWatch Dashboard giám sát số lượt gọi Lambda và số lỗi*

![alt text](<images/CloudWatch Dashboard giám sát độ trễ trung bình và tối đa.png>)
*Hình 12: CloudWatch Dashboard giám sát độ trễ trung bình và tối đa*

![alt text](<images/CloudWatch Dashboard giám sát năng lực đọc_ghi DynamoDB.png>)
*Hình 13: CloudWatch Dashboard giám sát năng lực đọc/ghi DynamoDB*

![alt text](<images/Cấu hình CloudWatch Alarm cảnh báo lỗi SubmitVote.png>)
*Hình 14: Cấu hình CloudWatch Alarm cảnh báo lỗi SubmitVote*

### 5.4. Kết quả kiểm thử tải 500 lượt bỏ phiếu

![alt text](<images/Kết quả chạy load_test.py.png>)
*Hình 15: Kết quả chạy load_test.py*

## 6. Ghi chú sử dụng AI

Gemini Helium

| Prompt | Kết quả | Chỉnh sửa |
| :--- | :--- | :--- |
| Nhờ đọc toàn bộ báo cáo tuần 1, tuần 2 và mã nguồn GitHub để lập hướng dẫn chi tiết từng bước thực hiện tuần 3 | AI tổng hợp hiện trạng, phát hiện các điểm cần sửa và đề xuất lộ trình thực hiện tuần 3. | Nhóm đối chiếu với nhận xét của giảng viên, lựa chọn các thay đổi phù hợp và tự triển khai thực tế trên AWS Learner Lab. |
| Nhờ hỗ trợ nâng cấp mã nguồn backend, frontend và viết script load_test.py | AI gợi ý mã nguồn cập nhật, giao diện index.html và script load_test.py. | Nhóm tự chuyển sang phương án định danh bằng Mã cử tri / MSSV, nâng cấp thêm submit_vote.py sang transact_write_items kèm Exponential Backoff, kiểm tra cú pháp, tự chỉnh sửa frontend theo ý kiến chung của nhóm và cấu hình lại trên AWS. |

Chat GPT 6.2 Sol

| Prompt | Kết quả | Chỉnh sửa |
| :--- | :--- | :--- |
| Hãy hướng dẫn chi tiết thiết lập CloudWatch và xây dựng kịch bản kiểm thử tải 500 lượt bỏ phiếu. | AI đề xuất cấu hình CloudWatch Logs, Dashboard, Alarm và script kiểm thử tải. | Nhóm lựa chọn các metric phù hợp, trực tiếp cấu hình trên AWS Learner Lab và kiểm tra kết quả thực tế. |

## 7. Kế hoạch tuần 4

- Kiểm thử tổng thể toàn bộ hệ thống sau khi hoàn tất.
- Sửa các lỗi phát sinh (nếu có), rà soát lại các cấu hình bảo mật, Tag tài nguyên và đảm bảo giao diện chạy ổn định trên S3.
- Tổng hợp báo cáo chi phí ước tính dựa trên mức sử dụng thực tế của Lambda, DynamoDB, API Gateway, S3, Cognito và CloudWatch.
- Thực hiện dọn dẹp tài nguyên sau khi hoàn thành kiểm thử/demo để tránh phát sinh chi phí.
- Hoàn thiện báo cáo tổng kết cuối kỳ, rà soát sơ đồ kiến trúc và quay video demo.