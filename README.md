# 청냠리 QR 주문 데모 (Render 배포용)

## 구성
- `app.py`: Flask 서버. `/api/create-order`로 주문 저장, `/api/order`로 조회.
  - 환경변수 `REDIS_URL`이 있으면 Redis에 저장/조회. 없으면 인메모리(재시작 시 유실).
- `index.html`: 주문 생성 + QR 생성. QR에는 `/order-check?user_id=...` 링크가 들어감.
- `order-check.html`: QR로 진입하는 확인 페이지. 서버에서 같은 `user_id`로 주문 조회.
- `requirements.txt`, `Procfile`: Render 용.

## 로컬 실행
```bash
pip install -r requirements.txt
python app.py
# http://localhost:10000 접속
```

## Render 배포 팁
- Build Command: `pip install -r requirements.txt`
- Start Command: **(비워두기)** Render가 Procfile의 `web`를 자동 인식
- (선택) 환경변수에 `REDIS_URL`을 넣으면 재시작 후에도 주문 유지
