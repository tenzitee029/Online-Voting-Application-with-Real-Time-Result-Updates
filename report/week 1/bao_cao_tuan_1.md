# BÁO CÁO TIẾN ĐỘ TUẦN 1

## Đề tài: Ứng dụng bỏ phiếu trực tuyến với cập nhật kết quả theo thời gian thực

**Môn học:** Điện toán đám mây

**Mã lớp:** CLCO332779_02UTExMC

**GVHD:** TS. Huỳnh Xuân Phụng

**Nhóm thực hiện:**
- 24110360 — Nguyễn Minh Trí
- 24110351 — Nguyễn Nhật Tiến

## 1. Mục tiêu tuần 1

Theo kế hoạch của giảng viên, tuần 1 gồm: nghiên cứu các dịch vụ, thiết kế kiến trúc, vẽ sơ đồ, thiết lập nền tảng (VPC/IAM LabRole/S3...) và áp dụng thẻ. Nhóm đã hoàn thành các nội dung này; các thành phần cốt lõi gồm 3 bảng DynamoDB (Polls, Votes, Connections), DynamoDB Streams, các hàm AWS Lambda và API Gateway (REST + WebSocket) được thiết kế chi tiết ở tuần 1 và sẽ triển khai ở tuần 2.

Kết quả cuối tuần: có tài liệu thiết kế, sơ đồ kiến trúc, bảng đặc tả cơ sở dữ liệu/API, repository Git và nền tảng trên AWS Learner Lab (kiểm tra LabRole, tạo S3 Bucket bật Static Website Hosting và gắn thẻ Project/Owner đầy đủ).

## 2. Phân công công việc

| Thành viên | Công việc |
| :--- | :--- |
| Nguyễn Minh Trí | Phân tích yêu cầu; tìm hiểu S3, API Gateway (REST & WebSocket), LabRole và giới hạn Learner Lab; thiết lập AWS CLI, kiểm tra LabRole; tạo S3 Bucket bật Static Website Hosting, gắn tag Project/Owner; thu thập ảnh minh chứng. |
| Nguyễn Nhật Tiến | Tìm hiểu AWS Lambda, DynamoDB (Atomic Counter, Conditional Write), DynamoDB Streams; thiết kế kiến trúc tổng thể và luồng xử lý; vẽ sơ đồ kiến trúc trên Draw.io; thiết kế 3 bảng DynamoDB và bảng đặc tả API; tổng hợp báo cáo tiến độ tuần 1. |

Nhật ký công việc

| Nguyễn Minh Trí | Giờ | Nguyễn Nhật Tiến | Giờ |
| :--- | :---: | :--- | :---: |
| Đọc kỹ yêu cầu đề tài; xác định phạm vi hệ thống, ràng buộc AWS Learner Lab và quy định gắn thẻ | 2h | Tìm hiểu vai trò từng dịch vụ AWS: S3, API Gateway, Lambda, DynamoDB, DynamoDB Streams | 1.5h |
| Tìm hiểu cơ chế Static Website Hosting trên S3, CORS và giao thức WebSocket trên API Gateway | 2h | Tìm hiểu cơ chế Conditional Write và Atomic Counter trên DynamoDB để chống trùng lặp và đếm phiếu | 1.5h |
| Kiểm tra LabRole/LabInstanceProfile, vùng us-east-1 trên AWS Learner Lab | 1.5h | Thiết kế kiến trúc tổng thể và vẽ sơ đồ kiến trúc hệ thống | 2.5h |
| Tạo S3 Bucket nền tảng tại us-east-1, bật Static Website Hosting; Gắn thẻ Project và Owner cho S3 Bucket; kiểm tra quyền trong LabRole | 1.5h | Viết phần đặc tả sơ đồ kiến trúc | 2h |
| Tổng hợp minh chứng, nội dung dự kiến tuần 2 | 1.5h | Viết worklog, hoàn thiện báo cáo tiến độ tuần 1 | 1.5h |
| **Tổng giờ** | **8.5h** | **Tổng giờ** | **9h** |

## 3. Phân tích yêu cầu đề tài

### 3.1. Mục tiêu hệ thống
Xây dựng ứng dụng bỏ phiếu trực tuyến theo kiến trúc không máy chủ (Serverless) hoàn toàn trên AWS, đảm bảo ngăn chặn bỏ phiếu trùng lặp theo từng cử tri, kiểm phiếu nguyên tử chính xác khi có nhiều lượt truy cập đồng thời, và đẩy kết quả cập nhật theo thời gian thực tới biểu đồ trực tiếp qua WebSocket.

### 3.2. Đầu vào
- Yêu cầu HTTP (REST API) để tạo cuộc thăm dò, xem danh sách/chi tiết và gửi phiếu bầu (pollId, voterId, option).
- Kết nối WebSocket (connect, disconnect, subscribe) từ trình duyệt người dùng.
- Kịch bản kiểm thử tải mô phỏng 500 lượt bỏ phiếu (bao gồm cả trường hợp gửi trùng voterId để kiểm chứng cơ chế chặn).

### 3.3. Đầu ra
- Hệ thống API tạo và quản lý cuộc bình chọn hoạt động thực tế trên AWS Learner Lab.
- Bộ đếm nguyên tử DynamoDB kết hợp ghi có điều kiện ngăn bỏ phiếu trùng lặp.
- API WebSocket tự động đẩy kết quả mới nhất khi có thay đổi trên DynamoDB Streams.
- Trang web tĩnh trên S3 hiển thị biểu đồ cột trực tiếp cập nhật theo thời gian thực.
- Ảnh chụp minh chứng CLI/Console, mã nguồn trên Git, báo cáo chi phí và video demo (<= 10 phút).

## 4. Các dịch vụ AWS sử dụng

| Service | Vai trò |
| :--- | :--- |
| Amazon S3 | Lưu trữ và phát hành giao diện web tĩnh (Voting Web Application) qua tính năng Static Website Hosting. |
| Amazon API Gateway | Cổng tiếp nhận yêu cầu HTTP đồng bộ (quản lý poll, bỏ phiếu, lấy kết quả) và duy trì kết nối hai chiều đẩy kết quả real-time qua PostToConnection. |
| AWS Lambda | Thực thi logic phi máy chủ cho các nhóm quản lý poll, xác thực/ghi phiếu và xử lý sự kiện WebSocket/Streams. |
| Amazon DynamoDB | Lưu trữ NoSQL độ trễ thấp cho 3 bảng Polls, Votes, Connections; hỗ trợ Conditional Write chống trùng lặp và Atomic Counter cộng phiếu chính xác. |
| DynamoDB Streams | Ghi nhận sự kiện thay đổi dữ liệu trên bảng Polls theo thời gian thực để kích hoạt ResultProcessor. |
| Amazon CloudWatch | Thu thập log thực thi Lambda, theo dõi số lượt gọi, độ trễ và lỗi khi kiểm thử tải 500 lượt bỏ phiếu. |
| IAM | Vai trò cấp sẵn của Learner Lab dùng cho toàn bộ hàm Lambda; không tạo IAM User/Role mới. |

## 5. Thiết kế sơ đồ kiến trúc

Hệ thống áp dụng kiến trúc hướng sự kiện (Event-driven Serverless), tách biệt giữa luồng xử lý yêu cầu đồng bộ (REST API) và luồng đẩy dữ liệu bất đồng bộ theo thời gian thực (DynamoDB Streams + WebSocket API).

![alt text](architecture-diagram.png)
*Hình 1: Sơ đồ kiến trúc*

### 5.1. Luồng phục vụ yêu cầu bỏ phiếu (REST)
Người dùng (Users) → Voting Web Application (tải từ Amazon S3) → REST API → POLL MANAGEMENT / VOTING MANAGEMENT (SubmitVote) → ghi có điều kiện vào Votes và cập nhật bộ đếm nguyên tử vào Polls.

### 5.2. Luồng cập nhật kết quả thời gian thực (Streams + WebSocket)
Dữ liệu bảng Polls thay đổi (Data changes) → DynamoDB Streams → ResultProcessor → đọc danh sách client từ Connections → gọi PostToConnection qua WebSocket API → đẩy kết quả mới về Voting Web Application qua kênh Real-time Connection.

## 6. API dự kiến (triển khai ở tuần 2)

| Giao thức | Route / Endpoint | Lambda Handler | Chức năng |
| :--- | :--- | :--- | :--- |
| REST | POST /polls | CreatePoll | Tạo cuộc bình chọn mới |
| REST | GET /polls | GetPolls | Lấy danh sách cuộc bình chọn |
| REST | GET /polls/{pollId} | GetPollDetail | Lấy chi tiết cuộc bình chọn |
| REST | PUT /polls/{pollId} | UpdatePoll | Cập nhật thông tin hoặc đóng/mở bình chọn |
| REST | POST /polls/{pollId}/vote | SubmitVote | Kiểm tra hợp lệ, chống trùng lặp và ghi phiếu |
| REST | GET /polls/{pollId}/results | GetResults | Lấy kết quả hiện tại của cuộc bình chọn |
| WebSocket | $connect | ConnectHandler | Lưu connectionId khi client mở kết nối |
| WebSocket | $disconnect | DisconnectHandler | Xóa connectionId khi client ngắt kết nối |
| WebSocket | subscribe | SubscribeHandler | Gán pollId cần theo dõi cho connectionId |

## 7. Quy ước triển khai AWS

| Hạng mục | Quy ước |
| :--- | :--- |
| Region | us-east-1 |
| Tiền tố tên tài nguyên | voting-... (S3 Bucket voting-web-24110360-24110351, và các hàm Lambda/API ở tuần 2) |
| Tag | Project = Realtime-Voting-Serverless; Owner = [TenSV1-TenSV2] (gắn cho mọi tài nguyên) |
| IAM | Sử dụng LabRole / LabInstanceProfile do Learner Lab cung cấp sẵn, không tạo IAM user/role mới |
| Giới hạn Lab | Tuân thủ ngân sách tín dụng Learner Lab; dùng DynamoDB chế độ On-Demand, không chạy EC2/NAT Gateway |
| Quản lý chi phí | Kiểm tra không có tài nguyên tính phí chạy ngầm và nhấn End Lab sau mỗi buổi làm; tuần 1 chỉ tạo S3 Bucket (chi phí ~0$) |

## 8. Kết quả triển khai thực tế tuần 1

### 8.1. Amazon S3 & Static Website Hosting

![alt text](<images/tổng quan S3 Bucket.jpg>)
*Hình 2: S3 Bucket voting-web-24110360-24110351*

![alt text](<images/Kết quả kích hoạt chức năng Static website hosting.jpg>)
*Hình 3: Static Website Hosting đã bật*

### 8.2. Thêm Tag tài nguyên

![alt text](images/Tags.jpg)
*Hình 4: Tag Project = Realtime-Voting-Serverless và Owner = NguyenMinhTri-NguyenNhatTien trên S3 Bucket*

### 8.3. Kiểm tra LabRole / LabInstanceProfile

![alt text](<images/Kiểm tra IAM.jpg>)
*Hình 5: Kiểm tra LabRole có sẵn*

### 8.4. Kiểm tra Lambda

![alt text](<images/Kiểm tra Lambda.jpg>)
*Hình 6: Kiểm tra Lambda*

### 8.5. Kiểm tra DynamoDB

![alt text](<images/Kiểm tra DynamoDB.jpg>)
*Hình 7: Kiểm tra DynamoDB*

### 8.6. Kiểm tra API Gateway

![alt text](<images/Kiểm tra API Gateway.jpg>)
*Hình 8: Kiểm tra API Gateway*

### 8.7. Kiểm tra CloudWatch

![alt text](<images/Kiểm tra CloudWatch.jpg>)
*Hình 9: Kiểm tra CloudWatch*

### 8.8. Link Github: 
https://github.com/tenzitee029/Online-Voting-Application-with-Real-Time-Result-Updates.git

## 9. Ghi chú sử dụng AI

AI Gemini 4 Hydrogen

| Prompt | Kết quả | Chỉnh sửa |
| :--- | :--- | :--- |
| Hình ảnh yêu cầu đồ án + "Đây là đề tài đồ án cuối kỳ môn Điện toán đám mây. Hướng dẫn tôi chi tiết thực hiện các nội dung được yêu cầu ở tuần 1" | Gợi ý lộ trình các bước Tuần 1, thiết kế sơ bộ 3 bảng DynamoDB (Polls, Votes, Connections), 5 endpoint cơ bản và những thứ cần kiểm tra cũng như các AWS Service nên dùng cho đề tài. Phác thảo sơ đồ tổng quan đơn giản gồm 5 khối chính (Trình duyệt S3 → API Gateway → AWS Lambda → DynamoDB → Stream Lambda). | Nhóm đối chiếu lại với yêu cầu, giữ phần thiết kế 3 bảng nhưng mở rộng đặc tả chi tiết hơn thành 9 API và tự thực hiện thao tác kiểm tra trên AWS Learner Lab. Nhóm không dùng sơ đồ đơn giản đó mà tự thiết kế lại chi tiết hơn trên Draw.io, tách rõ 4 phân hệ (FRONTEND, API GATEWAY, POLL/VOTING/REAL-TIME MANAGEMENT, AMAZON DYNAMODB) và liệt kê các hàm xử lý. |

## 10. Kế hoạch tuần 2
- Kiểm tra chi tiết quyền trong LabRole (quyền thao tác DynamoDB, DynamoDB Streams và execute-api:ManageConnections) và thống nhất cấu trúc JSON payload/mã lỗi (200, 400, 403, 404, 409).
- Tạo 3 bảng DynamoDB (Polls, Votes, Connections kèm GSI pollId-index) và bật DynamoDB Streams trên bảng Polls.
- Viết mã nguồn Python 3.12 và triển khai các hàm AWS Lambda (CreatePoll, GetPolls, GetPollDetail, UpdatePoll, SubmitVote, GetResults, ConnectHandler, DisconnectHandler, SubscribeHandler, ResultProcessor) gắn LabRole.
- Cấu hình API Gateway (REST API bật CORS + WebSocket API) và deploy lên stage prod.
- Xây dựng giao diện frontend/index.html (tích hợp Chart.js và kết nối WebSocket), cấu hình Bucket Policy đọc công khai và upload lên S3 Bucket đã tạo ở tuần 1.
- Kiểm thử từng thành phần: tạo cuộc bình chọn, gửi phiếu bầu, kiểm tra cơ chế chặn bỏ phiếu trùng lặp (409 Conflict) và kiểm tra đẩy kết quả thời gian thực qua WebSocket.
