#!/bin/bash

# 탈중앙화 NFT 블록체인 네트워크 시작 스크립트

echo "🚀 탈중앙화 NFT 블록체인 네트워크 시작!"
echo "=========================================="

# 데이터 디렉토리 정리 (선택사항)
read -p "기존 데이터를 삭제하고 새로 시작하시겠습니까? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🗑️ 기존 데이터 삭제 중..."
    rm -rf blockchain_data/
    echo "✅ 기존 데이터 삭제 완료"
fi

echo ""
echo "📡 노드들을 순차적으로 시작합니다..."
echo "각 노드는 별도의 터미널 창에서 실행됩니다."
echo ""

# 노드 1 (부트스트랩 노드)
echo "🔗 노드 1 시작 (부트스트랩 노드, 포트: 9001)"
osascript -e 'tell app "Terminal" to do script "cd \"'$(pwd)'\" && python3 decentralized_nft_blockchain.py node1 9001"'
sleep 3

# 노드 2
echo "🔗 노드 2 시작 (포트: 9002)"
osascript -e 'tell app "Terminal" to do script "cd \"'$(pwd)'\" && python3 decentralized_nft_blockchain.py node2 9002 http://localhost:9001"'
sleep 2

# 노드 3
echo "🔗 노드 3 시작 (포트: 9003)"
osascript -e 'tell app "Terminal" to do script "cd \"'$(pwd)'\" && python3 decentralized_nft_blockchain.py node3 9003 http://localhost:9001"'
sleep 2

# 노드 4
echo "🔗 노드 4 시작 (포트: 9004)"
osascript -e 'tell app "Terminal" to do script "cd \"'$(pwd)'\" && python3 decentralized_nft_blockchain.py node4 9004 http://localhost:9001 http://localhost:9002"'

echo ""
echo "🎉 모든 노드가 시작되었습니다!"
echo ""
echo "📊 노드 접속 주소:"
echo "   - 노드 1: http://localhost:9001"
echo "   - 노드 2: http://localhost:9002" 
echo "   - 노드 3: http://localhost:9003"
echo "   - 노드 4: http://localhost:9004"
echo ""
echo "🌐 웹 인터페이스 업데이트:"
echo "   nft_marketplace.html 파일에서 API_BASE를 원하는 노드로 변경하세요"
echo "   예: const API_BASE = 'http://localhost:9001';"
echo ""
echo "🔧 유용한 명령어:"
echo "   curl http://localhost:9001/node_info     # 노드 정보 확인"
echo "   curl http://localhost:9001/get_peers     # 연결된 피어 확인"
echo "   curl http://localhost:9001/get_chain     # 블록체인 상태 확인"
echo ""
echo "⚠️  노드를 중지하려면 각 터미널에서 Ctrl+C를 누르세요"
