# 탈중앙화 NFT 블록체인 (P2P)

완전한 P2P(Peer-to-Peer) 방식의 탈중앙화 NFT 블록체인 시스템입니다.
이 프로젝트는 [블로그 포스트](https://kadensungbincho.tistory.com/139)를 기반으로 하여, 진정한 탈중앙화 블록체인 네트워크로 확장되었습니다.

## 🌟 주요 특징

- **완전 탈중앙화**: 중앙 서버 없이 P2P 네트워크로 운영
- **NFT 지원**: NFT 생성, 전송, 거래 기능
- **합의 알고리즘**: 작업 증명(Proof of Work) 기반
- **자동 동기화**: 노드 간 블록체인 자동 동기화
- **웹 인터페이스**: 사용자 친화적인 웹 UI 제공

## 🚀 빠른 시작

### 1. 의존성 설치
```bash
pip install flask flask-cors requests
```

### 2. 네트워크 시작
```bash
./start_network.sh
```

### 3. 웹 인터페이스 접속
- `nft_marketplace.html` 파일을 브라우저에서 열기
- 또는 Python 웹서버: `python3 -m http.server 8080`

### 4. 네트워크 테스트
```bash
python3 test_p2p_network.py
```

## 📡 노드 구조

각 노드는 다음 포트에서 실행됩니다:
- **노드 1**: http://localhost:9001 (부트스트랩 노드)
- **노드 2**: http://localhost:9002
- **노드 3**: http://localhost:9003  
- **노드 4**: http://localhost:9004

## 🔧 수동 노드 실행

개별 노드를 수동으로 실행하려면:

```bash
# 첫 번째 노드 (부트스트랩)
python3 decentralized_nft_blockchain.py node1 9001

# 추가 노드들
python3 decentralized_nft_blockchain.py node2 9002 http://localhost:9001
python3 decentralized_nft_blockchain.py node3 9003 http://localhost:9001
python3 decentralized_nft_blockchain.py node4 9004 http://localhost:9001 http://localhost:9002
```

## � API 엔드포인트

### 블록체인 조회
- `GET /get_chain` - 전체 블록체인 조회
- `GET /node_info` - 노드 정보 확인
- `GET /get_peers` - 연결된 피어 목록

### NFT 관련
- `POST /mint_nft` - NFT 생성
- `POST /transfer_nft` - NFT 전송
- `GET /marketplace` - NFT 마켓플레이스
- `POST /marketplace_trade` - NFT 거래

### 블록 채굴
- `GET /mine_block` - 새 블록 채굴

### 사용자 관리
- `GET /user/{user_id}/balance` - 사용자 잔액 조회
- `GET /user/{user_id}/nfts` - 사용자 NFT 목록

## 🔍 사용 예시

### NFT 생성
```bash
curl -X POST http://localhost:9001/mint_nft \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "alice",
    "name": "My First NFT",
    "description": "This is my first NFT",
    "image_url": "https://example.com/image.png",
    "attributes": {"rarity": "rare"}
  }'
```

### 블록 채굴
```bash
curl http://localhost:9001/mine_block
```

### 블록체인 조회
```bash
curl http://localhost:9001/get_chain
```

## 🏗️ 시스템 아키텍처

```
노드 1 (9001) ←→ 노드 2 (9002)
    ↕              ↕
노드 4 (9004) ←→ 노드 3 (9003)
```

- 각 노드는 동일한 블록체인 사본을 유지
- P2P 네트워크를 통한 실시간 동기화
- 작업 증명을 통한 합의 달성

## �🚀 주요 기능

### 🔗 탈중앙화 블록체인
- **P2P 네트워크** - 중앙 서버 없는 완전 분산 시스템
- **작업 증명(Proof of Work)** - SHA-256 해시를 이용한 합의
- **자동 동기화** - 노드 간 블록체인 실시간 동기화

### 🎨 NFT (Non-Fungible Token) 시스템
- **NFT 생성** - 게임 아이템을 고유한 NFT로 생성
- **소유권 관리** - 블록체인 기반 안전한 소유권 추적
- **메타데이터 저장** - 아이템 속성, 희귀도, 능력치 등 상세 정보

### 💰 마켓플레이스
- **P2P 거래** - 사용자 간 직접 아이템 거래
- **안전한 결제** - 블록체인 기반 코인 결제 시스템
- **거래 내역** - 모든 거래가 블록체인에 투명하게 기록

### 🌐 웹 인터페이스
- **직관적인 UI** - 웹 브라우저에서 쉽게 사용
- **실시간 업데이트** - API를 통한 실시간 데이터 조회
- **반응형 디자인** - 모바일/데스크톱 호환

## 📁 파일 구조

```
블록체인/
├── blockchain.py              # 기본 블록체인 (원본)
├── nft_blockchain.py         # NFT 블록체인 메인 서버
├── test_blockchain.py        # 기본 블록체인 테스트
├── test_nft_blockchain.py    # NFT 블록체인 전체 테스트
├── test_api.py              # 기본 API 테스트
├── nft_marketplace.html     # 웹 인터페이스
├── requirements.txt         # 필요한 패키지
└── README.md               # 이 파일
```

## 🛠️ 설치 및 실행

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. NFT 블록체인 서버 실행

```bash
python3 nft_blockchain.py
```

서버는 `http://localhost:8000`에서 실행됩니다.

### 3. 웹 인터페이스 열기

브라우저에서 `nft_marketplace.html` 파일을 열거나, Simple Browser에서 접속하세요.

### 4. 자동 테스트 실행

```bash
python3 test_nft_blockchain.py
```

## 🎯 API 엔드포인트

### 기본 블록체인
- `GET /get_chain` - 전체 블록체인 조회
- `GET /mine_block` - 새 블록 채굴
- `GET /pending_transactions` - 대기 중인 거래 조회

### NFT 관리
- `POST /mint_nft` - 새 NFT 생성
- `POST /transfer_nft` - NFT 전송
- `GET /nft/{token_id}` - NFT 상세 정보

### 마켓플레이스
- `POST /marketplace_trade` - 마켓플레이스 거래
- `GET /marketplace` - 전체 NFT 목록
- `GET /user/{user_id}/nfts` - 사용자 NFT 목록
- `GET /user/{user_id}/balance` - 사용자 잔액

## 🎮 사용 예시

### NFT 생성
```json
POST /mint_nft
{
  "creator": "alice",
  "name": "황금 검",
  "description": "전설적인 황금으로 만들어진 검",
  "metadata": {
    "rarity": "legendary",
    "attack_power": 100,
    "attributes": {
      "type": "weapon",
      "material": "gold",
      "durability": 1000
    }
  }
}
```

### NFT 거래
```json
POST /marketplace_trade
{
  "seller": "alice",
  "buyer": "bob",
  "token_id": "7200dd6a-a154-47df-a664-6b97d400ba93",
  "price": 100
}
```

## 🎨 NFT 메타데이터 구조

각 NFT는 다음과 같은 구조를 가집니다:

```json
{
  "token_id": "고유 식별자",
  "name": "아이템 이름",
  "description": "아이템 설명",
  "creator": "생성자",
  "owner": "현재 소유자",
  "created_at": "생성 시간",
  "metadata": {
    "rarity": "희귀도 (common, uncommon, rare, epic, legendary)",
    "attack_power": "공격력 (무기)",
    "defense_power": "방어력 (방어구)",
    "healing_power": "치유력 (포션)",
    "attributes": {
      "type": "타입 (weapon, armor, accessory, consumable, material)",
      "material": "재료",
      "durability": "내구도",
      "magic_resistance": "마법 저항력"
    }
  }
}
```

## 🔄 거래 플로우

1. **NFT 생성**: 사용자가 게임 아이템을 NFT로 생성
2. **대기열 추가**: 거래가 대기열에 추가됨
3. **블록 채굴**: 마이너가 블록을 채굴하여 거래 확정
4. **소유권 이전**: NFT 소유권이 블록체인에 기록됨
5. **마켓플레이스**: 사용자 간 안전한 거래 진행

## 🔐 보안 특징

### 블록체인 보안
- **해시 체인**: 각 블록이 이전 블록의 해시를 포함
- **작업 증명**: 계산 복잡성을 통한 위변조 방지
- **분산 검증**: 체인 무결성 자동 검증

### NFT 보안
- **고유성 보장**: UUID를 통한 중복 방지
- **소유권 추적**: 블록체인에 모든 소유권 변경 기록
- **메타데이터 무결성**: 생성 후 메타데이터 변경 불가

## 🎲 테스트 시나리오

자동 테스트는 다음 시나리오를 포함합니다:

1. **초기 상태 확인**: 제네시스 블록 및 빈 거래 풀
2. **NFT 생성**: 3개의 서로 다른 게임 아이템 NFT 생성
3. **블록 채굴**: NFT 생성 거래 확정
4. **자산 조회**: 사용자별 NFT 및 잔액 확인
5. **NFT 전송**: 사용자 간 NFT 이전
6. **마켓플레이스 거래**: 코인을 이용한 NFT 구매
7. **최종 상태**: 모든 거래 후 상태 확인

## ⚠️ 주의사항

이 프로젝트는 **교육 및 데모 목적**으로 제작되었습니다:

- 실제 프로덕션 환경에서는 사용하지 마세요
- 간소화된 합의 알고리즘으로 실제 보안성은 제한적입니다
- 네트워크 분산, 고급 암호화 등의 기능이 구현되지 않았습니다
- 테스트넷에서만 사용하세요

## 🎯 활용 사례

- **게임 개발 학습**: 블록체인 기반 게임 아이템 시스템 이해
- **NFT 교육**: NFT의 기본 개념과 작동 원리 학습
- **블록체인 데모**: 블록체인 기술의 실제 적용 사례 시연
- **개발자 포트폴리오**: 블록체인 개발 역량 증명

## 📚 참고자료

- [원본 블로그 포스트](https://kadensungbincho.tistory.com/139)
- [Ethereum NFT Standards](https://ethereum.org/en/nft/)
- [Blockchain Fundamentals](https://en.wikipedia.org/wiki/Blockchain)

## 🚀 향후 개선 사항

- [ ] 스마트 컨트랙트 기능 추가
- [ ] 다중 노드 네트워크 지원
- [ ] 더 강력한 합의 알고리즘 (PoS 등)
- [ ] 이미지 파일 업로드 및 IPFS 연동
- [ ] 옥션 기능 추가
- [ ] 사용자 인증 시스템
- [ ] 거래 수수료 시스템

---

**라이선스**: MIT License - 교육 목적으로 자유롭게 사용하세요! 🎓
