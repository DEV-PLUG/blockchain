#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json
import time

def test_blockchain_api():
    base_url = "http://localhost:6000"
    
    print("=== 블록체인 API 테스트 ===")
    print()
    
    # 1. 초기 체인 상태 확인
    print("1. 초기 체인 상태 확인")
    try:
        response = requests.get(f"{base_url}/get_chain")
        if response.status_code == 200:
            data = response.json()
            print(f"체인 길이: {data['length']}")
            print(f"체인 내용: {json.dumps(data['chain'], indent=2, ensure_ascii=False)}")
        else:
            print(f"오류: {response.status_code}")
    except Exception as e:
        print(f"연결 오류: {e}")
    print()
    
    # 2. 블록 채굴 테스트
    print("2. 새 블록 채굴 테스트")
    try:
        response = requests.get(f"{base_url}/mine_block")
        if response.status_code == 200:
            data = response.json()
            print(f"채굴 결과: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"오류: {response.status_code}")
    except Exception as e:
        print(f"연결 오류: {e}")
    print()
    
    # 3. 다시 체인 상태 확인
    print("3. 채굴 후 체인 상태 확인")
    try:
        response = requests.get(f"{base_url}/get_chain")
        if response.status_code == 200:
            data = response.json()
            print(f"체인 길이: {data['length']}")
            print(f"체인 내용: {json.dumps(data['chain'], indent=2, ensure_ascii=False)}")
        else:
            print(f"오류: {response.status_code}")
    except Exception as e:
        print(f"연결 오류: {e}")
    print()
    
    # 4. 여러 블록 연속 채굴
    print("4. 여러 블록 연속 채굴 (3개)")
    for i in range(3):
        print(f"블록 {i+1} 채굴 중...")
        try:
            response = requests.get(f"{base_url}/mine_block")
            if response.status_code == 200:
                data = response.json()
                print(f"  채굴 완료 - 블록 인덱스: {data['index']}, proof: {data['proof']}")
            else:
                print(f"  오류: {response.status_code}")
        except Exception as e:
            print(f"  연결 오류: {e}")
        time.sleep(0.5)  # 잠시 대기
    print()
    
    # 5. 최종 체인 상태 확인
    print("5. 최종 체인 상태 확인")
    try:
        response = requests.get(f"{base_url}/get_chain")
        if response.status_code == 200:
            data = response.json()
            print(f"최종 체인 길이: {data['length']}")
            print("전체 블록체인:")
            for i, block in enumerate(data['chain']):
                print(f"  블록 {i}: 인덱스={block['index']}, proof={block['proof']}, 이전 해시={block['previous_hash'][:16]}...")
        else:
            print(f"오류: {response.status_code}")
    except Exception as e:
        print(f"연결 오류: {e}")
    
    print("\nAPI 테스트 완료!")

if __name__ == "__main__":
    test_blockchain_api()
