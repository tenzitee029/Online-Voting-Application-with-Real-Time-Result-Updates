# BÁO CÁO TIẾN ĐỘ TUẦN 2

## Đề tài: Ứng dụng bỏ phiếu trực tuyến với cập nhật kết quả theo thời gian thực

**Môn học:** Điện toán đám mây

**Mã lớp:** CLCO332779_02UTExMC

**GVHD:** TS. Huỳnh Xuân Phụng

**Nhóm thực hiện:**
- 24110360 — Nguyễn Minh Trí
- 24110351 — Nguyễn Nhật Tiến

## 1. Mục tiêu tuần 2

Theo kế hoạch đã đề ra ở tuần 1, tuần 2 tập trung vào việc triển khai các tính năng cốt lõi trên AWS Learner Lab và kiểm tra từng thành phần. Nhóm đã hoàn thành việc viết mã nguồn Backend (10 hàm AWS Lambda bằng Python), hoàn thiện giao diện Frontend (Chart.js + WebSocket), tạo 3 bảng DynamoDB (kèm DynamoDB Streams và GSI), cấu hình API Gateway (REST API + WebSocket API), mở quyền đọc công khai cho S3 Static Website Hosting và kiểm thử từng thành phần hoạt động thực tế trên AWS.

## 2. Phân công công việc

| Thành viên | Công việc |
| :--- | :--- |
| Nguyễn Minh Trí | Kiểm tra chi tiết quyền trong LabRole; thống nhất cấu trúc JSON payload và bảng mã lỗi (200, 400, 403, 404, 409); tạo 3 bảng DynamoDB (Polls bật Streams New image, Votes, Connections kèm GSI pollId-index) và gắn tag; tạo 10 hàm Lambda gắn LabRole và nạp code; cấu hình API Gateway (REST API bật CORS + WebSocket API) và deploy stage prod; mở Block Public Access và Bucket Policy cho S3, upload frontend/index.html; kiểm thử và thu thập ảnh minh chứng trên AWS Console. |
| Nguyễn Nhật Tiến | Viết mã nguồn Python cho 10 hàm Lambda trong thư mục backend; xây dựng giao diện frontend/index.html; kiểm thử luồng tạo poll, bỏ phiếu chống trùng và cập nhật real-time qua endpoint AWS; đẩy code lên GitHub và tổng hợp báo cáo tiến độ tuần 2. |

Nhật ký công việc

| Nguyễn Minh Trí | Giờ | Nguyễn Nhật Tiến | Giờ |
| :--- | :---: | :--- | :---: |
| Chốt cấu trúc JSON request/response và các trường hợp lỗi (400, 403, 404, 409) | 1.5h | Viết code Python cho cụm Poll Management (create_poll, get_poll, get_poll_detail, update_poll) | 2h |
| Tạo 3 bảng DynamoDB (Polls, Votes, Connections), tạo GSI pollId-index, bật DynamoDB Streams và gắn Tag | 1.5h | Viết code Python cho cụm Voting Management (submit_vote với Conditional Write + Atomic Counter, get_result) | 2h |
| Tạo 10 hàm Lambda trên AWS Console gắn LabRole, nạp code từ GitHub và cấu hình WS_ENDPOINT + Trigger | 2h | Viết code Python cho cụm Real-time Management (connect_handler, disconnect_handler, subscribe_handler, result_processor) | 2h |
| Cấu hình API Gateway REST API (6 route, Lambda Proxy, Enable CORS) và WebSocket API (3 route), deploy stage prod, Nối Trigger DynamoDB Streams và cấu hình biến môi trường WS_ENDPOINT cho ResultProcessor | 2.5h | Xây dựng giao diện frontend/index.html, push code lên Github | 2h |
| Mở Bucket Policy S3, upload index.html, test web, chụp ảnh minh chứng Console | 1.5h | Hoàn thiện báo cáo tuần 2 | 1.5h |
| **Tổng giờ** | **9h** | **Tổng giờ** | **9.5h** |

## 3. Cấu trúc mã nguồn đã triển khai

Thư mục backend:

- **Nhóm quản lý cuộc bình chọn:**
  - create_poll.py: Dùng để tạo một cuộc bình chọn mới. Khi người dùng nhập câu hỏi và các lựa chọn, file này kiểm tra xem có đủ ít nhất 2 lựa chọn hay không, tạo một mã poll ngẫu nhiên, đặt số phiếu ban đầu của từng lựa chọn bằng 0, đánh dấu trạng thái đang mở (OPEN) rồi lưu vào bảng Polls.
  - get_poll.py: Dùng để lấy danh sách tất cả các cuộc bình chọn hiện có. File này đọc toàn bộ dữ liệu trong bảng Polls và chuyển các con số từ định dạng của DynamoDB sang số nguyên bình thường để trả về cho trang web hiển thị.
  - get_poll_detail.py: Dùng để xem thông tin chi tiết của một cuộc bình chọn. Dựa vào mã poll được gửi lên, file này tìm đúng bản ghi trong bảng Polls; nếu không thấy thì báo lỗi 404, còn nếu có thì trả về đầy đủ tiêu đề, các lựa chọn, số phiếu hiện tại và trạng thái.
  - update_poll.py: Dùng để chỉnh sửa tiêu đề hoặc đóng/mở cuộc bình chọn. File này nhận tiêu đề mới hoặc trạng thái mới (OPEN hoặc CLOSED) và cập nhật lại đúng cuộc bình chọn đó trong bảng Polls.

- **Nhóm xử lý bỏ phiếu:**
  - submit_vote.py: Dùng để xử lý khi người dùng bấm bỏ phiếu. File này kiểm tra xem cuộc bình chọn có tồn tại và còn đang mở không, sau đó kiểm tra trong bảng Votes xem người dùng này đã từng bỏ phiếu cho cuộc bình chọn đó chưa. Nếu đã bỏ phiếu rồi thì từ chối (báo lỗi 409), còn nếu hợp lệ thì lưu phiếu vào bảng Votes và cộng thêm 1 phiếu vào bảng Polls.
  - get_result.py: Dùng để lấy kết quả thống kê số phiếu hiện tại của một cuộc bình chọn. File này tìm cuộc bình chọn theo mã poll trong bảng Polls và trả về tiêu đề, trạng thái cùng số phiếu của từng lựa chọn.

- **Nhóm cập nhật kết quả theo thời gian thực (WebSocket):**
  - connect_handler.py: Tự động chạy khi người dùng mở trang web và kết nối WebSocket. File này lưu mã kết nối của trình duyệt vào bảng Connections và đặt thời gian tự xóa sau 24 giờ để tránh lưu trữ rác.
  - disconnect_handler.py: Tự động chạy khi người dùng đóng tab trình duyệt hoặc mất kết nối. File này xóa mã kết nối đó khỏi bảng Connections.
  - subscribe_handler.py: Dùng để ghi nhận xem người dùng đang xem cuộc bình chọn nào. Khi người dùng bấm chọn một cuộc bình chọn trên web, file này cập nhật lại mã poll tương ứng cho kết nối của người dùng trong bảng Connections.
  - result_processor.py: Đây là file thực hiện việc cập nhật kết quả ngay lập tức. Mỗi khi số phiếu trong bảng Polls thay đổi, DynamoDB Streams sẽ tự động gọi file này; nó tìm tất cả các trình duyệt đang xem cuộc bình chọn đó trong bảng Connections rồi gửi ngay số phiếu mới nhất về cho các trình duyệt (đồng thời xóa các kết nối đã tắt nếu gặp lỗi).

Thư mục frontend:

- index.html: Là toàn bộ giao diện trang web được đưa lên S3 Static Website Hosting. Bên trong file này gồm 3 phần chính:
  - Phần giao diện và biểu đồ: Chia màn hình làm 2 cột (bên trái để tạo và chọn cuộc bình chọn, bên phải để bấm bỏ phiếu và xem kết quả), sử dụng thư viện Chart.js tải trực tiếp qua mạng (CDN) để vẽ biểu đồ cột.
  - Phần kết nối API: Gọi các đường dẫn REST API để lấy danh sách bình chọn, tạo mới và gửi phiếu bầu.
  - Phần định danh và real-time: Tự tạo và lưu một mã người dùng ngẫu nhiên trên trình duyệt (localStorage) để tránh bỏ phiếu nhiều lần, đồng thời mở kết nối WebSocket để biểu đồ tự động nhảy số ngay khi có người khác bỏ phiếu mà không cần tải lại trang.

## 4. Triển khai các thành phần cốt lõi trên AWS Learner Lab

### 4.1. Amazon DynamoDB (3 bảng & DynamoDB Streams)

| Tên bảng | Khóa chính | Cấu hình bổ sung | Chức năng |
| :--- | :--- | :--- | :--- |
| Polls | PK: pollId (String) | Bật DynamoDB Streams (New image), chế độ On-demand | Lưu thông tin cuộc bình chọn và bộ đếm nguyên tử counts |
| Votes | PK: pollId (String), SK: voterId (String) | Chế độ On-demand | Lưu vết bỏ phiếu, ngăn bỏ phiếu trùng bằng ConditionExpression |
| Connections | PK: connectionId (String) | GSI: pollId-index (PK: pollId String), chế độ On-demand | Quản lý danh sách client đang mở kết nối WebSocket |

### 4.2. AWS Lambda (10 hàm xử lý)

- Toàn bộ 10 hàm Lambda được tạo tại vùng us-east-1, sử dụng Runtime Python 3.12 và gắn vai trò có sẵn LabRole.
- Hàm ResultProcessor được gắn Trigger từ DynamoDB Stream của bảng Polls (Batch size: 1, Starting position: Latest) và cấu hình biến môi trường WS_ENDPOINT trỏ tới Connection URL của WebSocket API.

### 4.3. Amazon API Gateway (REST API & WebSocket API)

- REST API: Đã cấu hình 6 endpoint (/polls GET/POST, /polls/{pollId} GET/PUT, /polls/{pollId}/vote POST, /polls/{pollId}/results GET), bật Lambda Proxy integration, bật Enable CORS và deploy lên stage prod.
- Invoke URL: https://ibsemojqgf.execute-api.us-east-1.amazonaws.com/prod
- WebSocket API: Đã cấu hình 3 route ($connect, $disconnect, subscribe) với Route selection expression $request.body.action và deploy lên stage prod.
- WebSocket URL: wss://j53wzxhcsi.execute-api.us-east-1.amazonaws.com/prod/

### 4.4. Amazon S3 Static Website Hosting

Bucket voting-web-24110360-24110351 đã tắt Block all public access, cấu hình Bucket Policy cho phép quyền s3:GetObject công khai và upload tệp frontend/index.html hoàn chỉnh.

## 5. Kết quả kiểm thử tuần 2

### 5.1. Cấu hình DynamoDB

![alt text](<images/Cấu hình DynamoDB.jpg>)
*Hình 1: Cấu hình DynamoDB*

### 5.2. Triển khai 10 Lambda

![alt text](<images/10 hàm Lambda (1).jpg>)
*Hình 2: 10 hàm Lambda (1)*

![alt text](<images/10 hàm Lambda (2).jpg>)
*Hình 3: 10 hàm Lambda (2)*

### 5.3. REST API

![alt text](<images/Tạo poll qua REST API.jpg>)
*Hình 4: Tạo poll qua REST API*

![alt text](<images/Kiểm tra REST API.jpg>)
*Hình 5: Kiểm tra REST API*

![alt text](<images/Đọc và cập nhật dữ liệu qua REST API.jpg>)
*Hình 6: Đọc và cập nhật dữ liệu qua REST API*

### 5.4. WebSocket API

![alt text](<images/Cấu hình WebSocket API.jpg>)
*Hình 7: Cấu hình WebSocket API*

### 5.5. DynamoDB Streams

![alt text](<images/Nối DynamoDB Streams với ResultProcessor.jpg>)
*Hình 8: Nối DynamoDB Streams với ResultProcessor*

### 5.6. Website triển khai trên S3

![alt text](<images/Thêm giao diện index vào Buckets.jpg>)
*Hình 9: Thêm giao diện index vào Buckets*

![alt text](<images/Website triển khai trên S3.jpg>)
*Hình 10: Website triển khai trên S3*

![alt text](<images/Cập nhật số phiếu bầu trên biểu đồ.jpg>)
*Hình 11: Cập nhật số phiếu bầu trên biểu đồ*

![alt text](<images/Thông báo chặn trùng phiếu.jpg>)
*Hình 12: Thông báo chặn trùng phiếu*

## 6. Ghi chú sử dụng AI

Gemini 4 Hydrogen

| Prompt | Kết quả | Chỉnh sửa |
| :--- | :--- | :--- |
| Yêu cầu viết mã nguồn cho 10 hàm Lambda theo kiến trúc đã thiết kế và giao diện frontend | AI gợi ý code và giao diện HTML cơ bản. | Nhóm kiểm tra lại từng hàm, sửa lỗi cú pháp, bổ sung xử lý an toàn pathParameters, CORS headers, cập nhật biểu đồ ngay khi vote, viết lại frontend với giao diện đẹp hơn và tự cấu hình thủ công trên AWS Console. |
| Gửi lỗi Console trình duyệt (Failed to fetch) để chẩn đoán lỗi không vote được | AI phân tích nguyên nhân do thiếu CORS Preflight trên resource /vote và hướng dẫn kiểm tra. | Nhóm trực tiếp bật Enable CORS, Deploy lại stage prod trên API Gateway để kiểm thử thành công. |

## 7. Kế hoạch tuần 3

- Xem xét vấn đề tài khoản để quản lý lượt vote.
- Tích hợp hoàn chỉnh toàn bộ luồng giữa Frontend trên S3, REST API, WebSocket API và DynamoDB Streams, đảm bảo biểu đồ cập nhật đồng bộ tức thì trên nhiều tab/thiết bị khác nhau.
- Kiểm tra và tăng cường bảo mật (rà soát CORS, kiểm tra dữ liệu đầu vào, xử lý đóng/mở poll và dọn kết nối WebSocket cũ).
- Thiết lập và theo dõi giám sát hệ thống trên Amazon CloudWatch (Logs của 10 hàm Lambda, Metrics số lượt gọi, độ trễ và tỷ lệ lỗi).
- Chuẩn bị kịch bản và script Python kiểm thử tải mô phỏng 500 lượt bỏ phiếu đồng thời (và xem xét đóng gói tự động hóa/IaC nếu có thời gian).