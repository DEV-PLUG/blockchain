#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json
import time

class NFTBlockchainTester:
    def __init__(self, base_url="http://localhost:9000"):
        self.base_url = base_url
    
    def print_section(self, title):
        print(f"\n{'='*50}")
        print(f"🔥 {title}")
        print('='*50)
    
    def print_response(self, response, action="응답"):
        if response.status_code == 200 or response.status_code == 201:
            print(f"✅ {action} 성공:")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print(f"❌ {action} 실패 ({response.status_code}):")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        print()
    
    def test_initial_state(self):
        self.print_section("초기 상태 확인")
        
        # 체인 상태 확인
        response = requests.get(f"{self.base_url}/get_chain")
        self.print_response(response, "블록체인 조회")
        
        # 대기 중인 거래 확인
        response = requests.get(f"{self.base_url}/pending_transactions")
        self.print_response(response, "대기 거래 조회")
    
    def test_nft_minting(self):
        self.print_section("NFT 생성 테스트")
        
        # NFT 1 생성
        nft1_data = {
            "creator": "alice",
            "name": "황금 검",
            "description": "전설적인 황금으로 만들어진 검",
            "metadata": {
                "rarity": "legendary",
                "attack_power": 100,
                "image_url": "https://example.com/golden_sword.png",
                "attributes": {
                    "type": "weapon",
                    "material": "gold",
                    "durability": 1000
                }
            }
        }
        
        response = requests.post(f"{self.base_url}/mint_nft", json=nft1_data)
        self.print_response(response, "NFT 1 생성")
        nft1_token = response.json().get('token_id') if response.status_code == 201 else None
        
        # NFT 2 생성
        nft2_data = {
            "creator": "bob",
            "name": "마법 방패",
            "description": "강력한 마법으로 보호받는 방패",
            "metadata": {
                "rarity": "epic",
                "defense_power": 80,
                "image_url": "https://example.com/magic_shield.png",
                "attributes": {
                    "type": "armor",
                    "material": "mythril",
                    "magic_resistance": 90
                }
            }
        }
        
        response = requests.post(f"{self.base_url}/mint_nft", json=nft2_data)
        self.print_response(response, "NFT 2 생성")
        nft2_token = response.json().get('token_id') if response.status_code == 201 else None
        
        # NFT 3 생성
        nft3_data = {
            "creator": "charlie",
            "name": "치유 포션",
            "description": "즉시 체력을 회복시키는 마법 포션",
            "metadata": {
                "rarity": "common",
                "healing_power": 50,
                "image_url": "https://example.com/healing_potion.png",
                "attributes": {
                    "type": "consumable",
                    "uses": 1,
                    "effect": "heal"
                }
            }
        }
        
        response = requests.post(f"{self.base_url}/mint_nft", json=nft3_data)
        self.print_response(response, "NFT 3 생성")
        nft3_token = response.json().get('token_id') if response.status_code == 201 else None
        
        return nft1_token, nft2_token, nft3_token
    
    def test_mining(self):
        self.print_section("블록 채굴")
        
        # 대기 중인 거래 확인
        response = requests.get(f"{self.base_url}/pending_transactions")
        self.print_response(response, "채굴 전 대기 거래")
        
        # 블록 채굴
        response = requests.get(f"{self.base_url}/mine_block")
        self.print_response(response, "블록 채굴")
        
        # 채굴 후 대기 거래 확인
        response = requests.get(f"{self.base_url}/pending_transactions")
        self.print_response(response, "채굴 후 대기 거래")
    
    def test_user_assets(self):
        self.print_section("사용자 자산 조회")
        
        users = ["alice", "bob", "charlie"]
        
        for user in users:
            print(f"👤 {user}의 자산:")
            
            # NFT 조회
            response = requests.get(f"{self.base_url}/user/{user}/nfts")
            self.print_response(response, f"{user} NFT 목록")
            
            # 잔액 조회
            response = requests.get(f"{self.base_url}/user/{user}/balance")
            self.print_response(response, f"{user} 잔액")
    
    def test_nft_transfer(self, token_id):
        self.print_section("NFT 전송 테스트")
        
        if not token_id:
            print("❌ 전송할 NFT 토큰이 없습니다.")
            return
        
        # alice가 bob에게 NFT 전송
        transfer_data = {
            "sender": "alice",
            "receiver": "bob",
            "token_id": token_id
        }
        
        response = requests.post(f"{self.base_url}/transfer_nft", json=transfer_data)
        self.print_response(response, "NFT 전송")
    
    def test_marketplace_trade(self, token_id):
        self.print_section("마켓플레이스 거래 테스트")
        
        if not token_id:
            print("❌ 거래할 NFT 토큰이 없습니다.")
            return
        
        # bob이 charlie에게 NFT를 100 코인에 판매
        trade_data = {
            "seller": "bob",
            "buyer": "charlie",
            "token_id": token_id,
            "price": 100
        }
        
        response = requests.post(f"{self.base_url}/marketplace_trade", json=trade_data)
        self.print_response(response, "마켓플레이스 거래")
    
    def test_marketplace_view(self):
        self.print_section("마켓플레이스 조회")
        
        response = requests.get(f"{self.base_url}/marketplace")
        self.print_response(response, "마켓플레이스 NFT 목록")
    
    def test_nft_details(self, token_ids):
        self.print_section("NFT 상세 정보 조회")
        
        for i, token_id in enumerate(token_ids):
            if token_id:
                print(f"🎨 NFT {i+1} 상세 정보:")
                response = requests.get(f"{self.base_url}/nft/{token_id}")
                self.print_response(response, f"NFT {token_id} 조회")
    
    def run_full_test(self):
        print("🚀 NFT 블록체인 테스트 시작!")
        
        try:
            # 1. 초기 상태 확인
            self.test_initial_state()
            
            # 2. NFT 생성
            nft1, nft2, nft3 = self.test_nft_minting()
            
            # 3. 블록 채굴 (NFT 생성 확정)
            self.test_mining()
            
            # 4. 사용자 자산 조회
            self.test_user_assets()
            
            # 5. NFT 상세 정보 조회
            self.test_nft_details([nft1, nft2, nft3])
            
            # 6. NFT 전송
            self.test_nft_transfer(nft1)
            
            # 7. 블록 채굴 (전송 확정)
            self.test_mining()
            
            # 8. 마켓플레이스 거래
            self.test_marketplace_trade(nft1)
            
            # 9. 블록 채굴 (거래 확정)
            self.test_mining()
            
            # 10. 최종 자산 상태 확인
            self.test_user_assets()
            
            # 11. 마켓플레이스 조회
            self.test_marketplace_view()
            
            # 12. 최종 블록체인 상태
            self.print_section("최종 블록체인 상태")
            response = requests.get(f"{self.base_url}/get_chain")
            self.print_response(response, "최종 블록체인")
            
            print("\n🎉 모든 테스트가 완료되었습니다!")
            
        except requests.exceptions.ConnectionError:
            print("❌ 서버에 연결할 수 없습니다. NFT 블록체인 서버가 실행 중인지 확인해주세요.")
            print("서버 실행: python3 nft_blockchain.py")
        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")

if __name__ == "__main__":
    tester = NFTBlockchainTester()
    tester.run_full_test()
