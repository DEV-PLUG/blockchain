#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import datetime
import hashlib
import json


class Blockchain:
    
    def __init__(self):
        self.chain = []
        self.create_block(proof = 1, previous_hash = '0')
        
    def create_block(self, proof, previous_hash):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': str(datetime.datetime.now()),
            'proof': proof,
            'previous_hash': previous_hash
        }
        self.chain.append(block)
        return block
    
    def get_previous_block(self):
        return self.chain[-1]
    
    def proof_of_work(self, previous_proof):
        new_proof = 1
        check_proof = False
        
        while check_proof is False:
            hash_operation = hashlib.sha256(str(new_proof**2 - previous_proof**2).encode()).hexdigest()
            if hash_operation.startswith('0000'):
                check_proof = True
            else:
                new_proof += 1
                
        return new_proof
    
    def hash(self, block):
        encoded_block = json.dumps(block, sort_keys = True).encode()
        return hashlib.sha256(encoded_block).hexdigest()
    
    def is_valid_chain(self, chain):
        previous_block = chain[0]
        block_index = 1
        
        while block_index < len(chain):
            block = chain[block_index]
            if block['previous_hash'] != self.hash(previous_block):
                return False
            
            previous_proof = previous_block['proof']
            proof = block['proof']
            hash_operation = hashlib.sha256(str(proof**2 - previous_proof**2).encode()).hexdigest()
            
            if not hash_operation.startswith('0000'):
                return False
            
            previous_block = block
            block_index += 1
            
        return True


if __name__ == "__main__":
    # 블록체인 테스트
    print("=== 블록체인 테스트 ===")
    
    # 블록체인 인스턴스 생성
    blockchain = Blockchain()
    
    print("1. 제네시스 블록 생성 완료")
    print(f"초기 체인 길이: {len(blockchain.chain)}")
    print(f"제네시스 블록: {blockchain.chain[0]}")
    print()
    
    # 두 번째 블록 채굴
    print("2. 두 번째 블록 채굴 중...")
    previous_block = blockchain.get_previous_block()
    previous_proof = previous_block['proof']
    proof = blockchain.proof_of_work(previous_proof)
    previous_hash = blockchain.hash(previous_block)
    block = blockchain.create_block(proof, previous_hash)
    
    print(f"새 블록 채굴 완료: {block}")
    print(f"체인 길이: {len(blockchain.chain)}")
    print()
    
    # 세 번째 블록 채굴
    print("3. 세 번째 블록 채굴 중...")
    previous_block = blockchain.get_previous_block()
    previous_proof = previous_block['proof']
    proof = blockchain.proof_of_work(previous_proof)
    previous_hash = blockchain.hash(previous_block)
    block = blockchain.create_block(proof, previous_hash)
    
    print(f"새 블록 채굴 완료: {block}")
    print(f"체인 길이: {len(blockchain.chain)}")
    print()
    
    # 블록체인 유효성 검증
    print("4. 블록체인 유효성 검증")
    is_valid = blockchain.is_valid_chain(blockchain.chain)
    print(f"블록체인이 유효한가? {is_valid}")
    print()
    
    # 전체 체인 출력
    print("5. 전체 블록체인:")
    for i, block in enumerate(blockchain.chain):
        print(f"블록 {i}: {block}")
    print()
    
    print("테스트 완료!")
