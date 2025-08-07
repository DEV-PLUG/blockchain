#!/usr/bin/env python3
"""
P2P NFT 블록체인 네트워크 테스트 스크립트
"""

import requests
import json
import time
import sys

def test_node_connection(node_url):
    """노드 연결 테스트"""
    try:
        response = requests.get(f"{node_url}/node_info", timeout=5)
        if response.status_code == 200:
            info = response.json()
            print(f"✅ {node_url}: {info['node_id']} (피어: {len(info['peers'])}개)")
            return True
        else:
            print(f"❌ {node_url}: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {node_url}: 연결 실패 - {str(e)}")
        return False

def test_blockchain_sync(nodes):
    """블록체인 동기화 테스트"""
    print("\n🔍 블록체인 동기화 상태 확인:")
    chains = {}
    
    for node_url in nodes:
        try:
            response = requests.get(f"{node_url}/get_chain", timeout=5)
            if response.status_code == 200:
                chain = response.json()
                chain_length = len(chain['chain'])
                chain_hash = chain['chain'][-1]['hash'] if chain_length > 0 else 'empty'
                chains[node_url] = {'length': chain_length, 'last_hash': chain_hash}
                print(f"   {node_url}: {chain_length}블록 (마지막 해시: {chain_hash[:10]}...)")
        except:
            print(f"   {node_url}: 체인 정보 가져오기 실패")
    
    # 모든 노드가 같은 체인을 가지고 있는지 확인
    if chains:
        lengths = [info['length'] for info in chains.values()]
        hashes = [info['last_hash'] for info in chains.values()]
        
        if len(set(lengths)) == 1 and len(set(hashes)) == 1:
            print("✅ 모든 노드가 동일한 블록체인을 유지하고 있습니다!")
        else:
            print("⚠️ 노드들 간에 블록체인 동기화 문제가 있습니다.")

def test_nft_creation(node_url):
    """NFT 생성 테스트"""
    print(f"\n🎨 {node_url}에서 NFT 생성 테스트:")
    
    nft_data = {
        "owner": "test_user",
        "name": "테스트 NFT",
        "description": "P2P 네트워크 테스트용 NFT",
        "image_url": "https://example.com/test.png",
        "attributes": {"rarity": "common", "type": "test"}
    }
    
    try:
        response = requests.post(f"{node_url}/mint_nft", 
                               json=nft_data, 
                               headers={'Content-Type': 'application/json'},
                               timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ NFT 생성 성공: {result['nft_id']}")
            return result['nft_id']
        else:
            print(f"❌ NFT 생성 실패: {response.text}")
            return None
    except Exception as e:
        print(f"❌ NFT 생성 중 오류: {str(e)}")
        return None

def test_mining(node_url):
    """블록 채굴 테스트"""
    print(f"\n⛏️ {node_url}에서 블록 채굴 테스트:")
    
    try:
        response = requests.get(f"{node_url}/mine_block", timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 블록 채굴 성공: 블록 #{result['index']}")
            print(f"   해시: {result['hash']}")
            print(f"   Nonce: {result['nonce']}")
            return True
        else:
            print(f"❌ 블록 채굴 실패: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 블록 채굴 중 오류: {str(e)}")
        return False

def main():
    print("🚀 P2P NFT 블록체인 네트워크 테스트 시작")
    print("=" * 50)
    
    # 테스트할 노드들
    nodes = [
        "http://localhost:9001",
        "http://localhost:9002", 
        "http://localhost:9003",
        "http://localhost:9004"
    ]
    
    # 1. 노드 연결 테스트
    print("🔗 노드 연결 상태 확인:")
    active_nodes = []
    for node_url in nodes:
        if test_node_connection(node_url):
            active_nodes.append(node_url)
    
    if not active_nodes:
        print("\n❌ 활성화된 노드가 없습니다. 네트워크를 먼저 시작해주세요:")
        print("   ./start_network.sh")
        sys.exit(1)
    
    print(f"\n✅ {len(active_nodes)}개 노드가 활성화되어 있습니다.")
    
    # 2. 네트워크 안정화 대기
    print("\n⏳ 네트워크 안정화 대기 중 (5초)...")
    time.sleep(5)
    
    # 3. 블록체인 동기화 확인
    test_blockchain_sync(active_nodes)
    
    # 4. NFT 생성 테스트
    if active_nodes:
        nft_id = test_nft_creation(active_nodes[0])
        
        if nft_id:
            # 5. 블록 채굴 테스트
            test_mining(active_nodes[0])
            
            # 6. 채굴 후 동기화 확인
            print("\n⏳ 블록 전파 대기 중 (3초)...")
            time.sleep(3)
            test_blockchain_sync(active_nodes)
    
    print("\n🎉 테스트 완료!")
    print("\n📋 추가 테스트 명령어:")
    print("   curl http://localhost:9001/get_peers     # 피어 목록")
    print("   curl http://localhost:9001/marketplace   # NFT 마켓플레이스")
    print("   curl http://localhost:9001/get_chain     # 전체 블록체인")

if __name__ == "__main__":
    main()
