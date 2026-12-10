# Đặc tả Sơ đồ Kiến trúc

## 1. Đặc tả các thành phần trong sơ đồ kiến trúc

| Phân hệ (Subgraph) | Thành phần / Khối | Dịch vụ AWS | Chức năng chính | Luồng kết nối (Vào → Ra) |
| :--- | :--- | :--- | :--- | :--- |
| Ngoài phân hệ | `Users` | Người dùng cuối | Truy cập trình duyệt để tạo, xem và bỏ phiếu trực tuyến | `Users` → `Voting Web Application` |
| FRONTEND | `Amazon S3` | Amazon S3 | Lưu trữ và phân phối tệp tĩnh HTML/CSS/JS (*Static Website Hosting*) | `Amazon S3` → `Voting Web Application` |
| FRONTEND | `Voting Web Application` | Trình duyệt (Client) | Hiển thị giao diện bình chọn và biểu đồ kết quả trực tiếp | Nhận từ `Users`, `Amazon S3` → gọi `REST API` & kết nối hai chiều `WebSocket API` |
| API GATEWAY | `REST API` | API Gateway (REST) | Tiếp nhận và định tuyến các yêu cầu HTTP đồng bộ (tạo, xem, sửa poll, bỏ phiếu) | `Voting Web Application` → Các hàm Lambda (`CreatePoll`, `GetPolls`, `GetPollDetail`, `UpdatePoll`, `SubmitVote`, `GetResults`) |
| API GATEWAY | `WebSocket API` | API Gateway (WebSocket) | Duy trì kết nối thời gian thực (*Real-time Connection*) và đẩy tin nhắn về client | Hai chiều với `Voting Web Application`; đẩy xuống `ConnectHandler`, `DisconnectHandler`, `SubscribeHandler`; nhận `PostToConnection` từ `ResultProcessor` |
| POLL MANAGEMENT | `CreatePoll` | AWS Lambda | Tạo cuộc bình chọn mới và khởi tạo bộ đếm | `REST API` → `Polls` |
| POLL MANAGEMENT | `GetPolls` | AWS Lambda | Lấy danh sách các cuộc bình chọn hiện có | `REST API` → `Polls` |
| POLL MANAGEMENT | `GetPollDetail` | AWS Lambda | Lấy thông tin chi tiết của một cuộc bình chọn | `REST API` → `Polls` |
| POLL MANAGEMENT | `UpdatePoll` | AWS Lambda | Cập nhật nội dung hoặc trạng thái đóng/mở cuộc bình chọn | `REST API` → `Polls` |
| VOTING MANAGEMENT | `SubmitVote` (`Validate Vote`) | AWS Lambda | Kiểm tra hợp lệ, chống bỏ phiếu trùng lặp và cộng đếm nguyên tử | `REST API` → ghi `Votes` & cập nhật `Polls` |
| VOTING MANAGEMENT | `GetResults` | AWS Lambda | Truy vấn kết quả số phiếu hiện tại | `REST API` → `Polls` |
| REAL-TIME MANAGEMENT | `ConnectHandler` | AWS Lambda | Xử lý sự kiện `connect`, lưu `connectionId` mới | `WebSocket API` → `Connections` |
| REAL-TIME MANAGEMENT | `DisconnectHandler` | AWS Lambda | Xử lý sự kiện `disconnect`, xóa `connectionId` khi đóng kết nối | `WebSocket API` → `Connections` |
| REAL-TIME MANAGEMENT | `SubscribeHandler` | AWS Lambda | Đăng ký `pollId` cần theo dõi cho kết nối WebSocket hiện tại | `WebSocket API` → `Connections` |
| REAL-TIME MANAGEMENT | `ResultProcessor` | AWS Lambda | Đọc dữ liệu thay đổi từ Streams, lấy danh sách client và đẩy kết quả mới | `DynamoDB Streams` → đọc `Connections` & gọi `PostToConnection` tới `WebSocket API` |
| AMAZON DYNAMODB | `Polls` | Amazon DynamoDB | Lưu thông tin cuộc bình chọn và tổng số phiếu | Nhận từ `POLL MANAGEMENT`, `VOTING MANAGEMENT` → phát `Data changes` sang `DynamoDB Streams` |
| AMAZON DYNAMODB | `Votes` | Amazon DynamoDB | Lưu vết từng lượt bỏ phiếu để chống trùng lặp | Nhận ghi từ `SubmitVote` |
| AMAZON DYNAMODB | `Connections` | Amazon DynamoDB | Lưu danh sách `connectionId` và `pollId` đang kết nối WebSocket | Nhận từ `ConnectHandler`, `DisconnectHandler`, `SubscribeHandler`; phục vụ truy vấn cho `ResultProcessor` |
| Ngoài phân hệ | `DynamoDB Streams` | DynamoDB Streams | Bắt sự kiện thay đổi dữ liệu (Data changes) trên bảng `Polls` theo thời gian thực | `Polls` → kích hoạt `ResultProcessor` |

## 2. Đặc tả các luồng xử lý trên sơ đồ

| Tên luồng | Trình tự đi qua các khối trên sơ đồ | Mục đích |
| :--- | :--- | :--- |
| **Luồng 1**: Truy cập & kết nối Real-time | `Users` → `Voting Web Application` (tải từ `Amazon S3`) ↔ `WebSocket API` → `ConnectHandler` / `SubscribeHandler` → `Connections` | Mở giao diện web và đăng ký kênh nhận cập nhật trực tiếp theo `pollId` |
| **Luồng 2**: Quản lý cuộc bình chọn | `Voting Web Application` → `REST API` → `CreatePoll` / `GetPolls` / `GetPollDetail` / `UpdatePoll` → `Polls` | Tạo, xem danh sách, xem chi tiết và cập nhật cuộc bình chọn |
| **Luồng 3**: Bỏ phiếu & chống trùng lặp | `Voting Web Application` → `REST API` → `SubmitVote` → `Votes` (kiểm tra trùng) & `Polls` (cộng đếm nguyên tử) | Đảm bảo mỗi cử tri chỉ bỏ phiếu 1 lần và tổng phiếu cộng dồn chính xác |
| **Luồng 4**: Đẩy kết quả thời gian thực | `Polls` → (Data changes) `DynamoDB Streams` → `ResultProcessor` → `Connections` & (PostToConnection) `WebSocket API` ↔ `Voting Web Application` | Tự động cập nhật biểu đồ trực tiếp cho mọi người dùng ngay khi có phiếu mới |
