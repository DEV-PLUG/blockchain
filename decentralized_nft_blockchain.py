#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import datetime
import hashlib
import json
import uuid
import os
import threading
import time
import requests
import socket
from flask import Flask, jsonify, request
from flask_cors import CORS
import pickle
import sys


class PersistentStorage:
    """로컬 데이터 영구 저장"""
    
    def __init__(self, node_id):
        self.node_id = node_id
        self.data_dir = f"blockchain_data/node_{node_id}"
        os.makedirs(self.data_dir, exist_ok=True)
        
    def save_blockchain(self, chain):
        """블록체인을 파일에 저장"""
        try:
            with open(f"{self.data_dir}/blockchain.json", "w", encoding='utf-8') as f:
                json.dump(chain, f, indent=2, ensure_ascii=False)
            print(f"💾 노드 {self.node_id}: 블록체인 저장됨 ({len(chain)} 블록)")
        except Exception as e:
            print(f"❌ 블록체인 저장 실패: {e}")
    
    def load_blockchain(self):
        """파일에서 블록체인 로드"""
        try:
            with open(f"{self.data_dir}/blockchain.json", "r", encoding='utf-8') as f:
                chain = json.load(f)
                print(f"📁 노드 {self.node_id}: 블록체인 로드됨 ({len(chain)} 블록)")
                return chain
        except FileNotFoundError:
            print(f"📁 노드 {self.node_id}: 기존 블록체인 없음, 새로 시작")
            return []
        except Exception as e:
            print(f"❌ 블록체인 로드 실패: {e}")
            return []
    
    def save_peers(self, peers):
        """피어 목록 저장"""
        try:
            with open(f"{self.data_dir}/peers.json", "w") as f:
                json.dump(peers, f, indent=2)
        except Exception as e:
            print(f"❌ 피어 저장 실패: {e}")
    
    def load_peers(self):
        """피어 목록 로드"""
        try:
            with open(f"{self.data_dir}/peers.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return []
        except Exception as e:
            print(f"❌ 피어 로드 실패: {e}")
            return []


class P2PNetwork:
    """P2P 네트워크 통신"""
    
    def __init__(self, node_id, port, blockchain_instance):
        self.node_id = node_id
        self.port = port
        self.peers = set()  # 다른 노드들의 주소
        self.blockchain = blockchain_instance
        self.storage = PersistentStorage(node_id)
        
        # 기존 피어 로드
        saved_peers = self.storage.load_peers()
        self.peers.update(saved_peers)
        
        print(f"🌐 노드 {node_id} P2P 네트워크 초기화 (포트: {port})")
        print(f"🔗 기존 피어: {list(self.peers)}")
    
    def add_peer(self, peer_address):
        """새 피어 추가"""
        if peer_address != f"http://localhost:{self.port}":  # 자기 자신 제외
            self.peers.add(peer_address)
            self.storage.save_peers(list(self.peers))
            print(f"➕ 새 피어 추가: {peer_address}")
    
    def broadcast_transaction(self, transaction):
        """모든 피어에게 거래 브로드캐스트"""
        print(f"📡 거래 브로드캐스트: {transaction['tx_id'][:8]}...")
        
        for peer in self.peers.copy():
            try:
                response = requests.post(
                    f"{peer}/receive_transaction",
                    json=transaction,
                    timeout=5
                )
                if response.status_code == 200:
                    print(f"✅ {peer}에 거래 전송 성공")
                else:
                    print(f"⚠️ {peer}에 거래 전송 실패: {response.status_code}")
            except requests.exceptions.RequestException as e:
                print(f"❌ {peer}에 연결 실패: {e}")
                self.peers.discard(peer)  # 연결 실패한 피어 제거
    
    def broadcast_block(self, block):
        """모든 피어에게 새 블록 브로드캐스트"""
        print(f"📡 블록 브로드캐스트: 블록 #{block['index']}")
        
        for peer in self.peers.copy():
            try:
                response = requests.post(
                    f"{peer}/receive_block",
                    json=block,
                    timeout=5
                )
                if response.status_code == 200:
                    print(f"✅ {peer}에 블록 전송 성공")
                else:
                    print(f"⚠️ {peer}에 블록 전송 실패: {response.status_code}")
            except requests.exceptions.RequestException as e:
                print(f"❌ {peer}에 연결 실패: {e}")
                self.peers.discard(peer)
    
    def request_blockchain_sync(self):
        """다른 노드들과 블록체인 동기화"""
        print("🔄 블록체인 동기화 시작...")
        
        for peer in self.peers.copy():
            try:
                response = requests.get(f"{peer}/get_chain", timeout=5)
                if response.status_code == 200:
                    peer_data = response.json()
                    peer_chain = peer_data['chain']
                    
                    if len(peer_chain) > len(self.blockchain.chain):
                        if self.blockchain.is_valid_chain(peer_chain):
                            print(f"🔄 더 긴 유효한 체인 발견: {peer} ({len(peer_chain)} 블록)")
                            self.blockchain.replace_chain(peer_chain)
                            return True
                        else:
                            print(f"⚠️ {peer}의 체인이 유효하지 않음")
                    
            except requests.exceptions.RequestException as e:
                print(f"❌ {peer}와 동기화 실패: {e}")
                self.peers.discard(peer)
        
        return False
    
    def discover_peers(self, bootstrap_nodes=None):
        """피어 발견"""
        if bootstrap_nodes:
            for node in bootstrap_nodes:
                if node != f"http://localhost:{self.port}":
                    self.add_peer(node)
                    try:
                        # 부트스트랩 노드에서 다른 피어들 가져오기
                        response = requests.get(f"{node}/get_peers", timeout=5)
                        if response.status_code == 200:
                            peer_list = response.json()['peers']
                            for peer in peer_list:
                                self.add_peer(peer)
                    except requests.exceptions.RequestException:
                        pass


class DecentralizedNFTBlockchain:
    """탈중앙화 NFT 블록체인"""
    
    def __init__(self, node_id, port):
        self.node_id = node_id
        self.port = port
        self.chain = []
        self.pending_transactions = []
        self.nfts = {}  # token_id -> NFT 정보
        self.user_balances = {}
        self.user_nfts = {}
        
        # 영구 저장소
        self.storage = PersistentStorage(node_id)
        
        # P2P 네트워크
        self.p2p = P2PNetwork(node_id, port, self)
        
        # 기존 데이터 로드
        self.load_blockchain()
        
        # 제네시스 블록 생성 (체인이 비어있는 경우)
        if len(self.chain) == 0:
            self.create_genesis_block()
        
        print(f"🚀 노드 {node_id} 초기화 완료 (체인 길이: {len(self.chain)})")
    
    def load_blockchain(self):
        """저장된 블록체인 로드"""
        self.chain = self.storage.load_blockchain()
        
        # 블록체인에서 상태 재구성
        self.reconstruct_state_from_blockchain()
    
    def reconstruct_state_from_blockchain(self):
        """블록체인에서 현재 상태 재구성"""
        self.nfts = {}
        self.user_balances = {}
        self.user_nfts = {}
        
        print(f"🔄 블록체인에서 상태 재구성 중... ({len(self.chain)} 블록)")
        
        for block in self.chain:
            for tx in block.get('transactions', []):
                self.process_transaction(tx, save_to_storage=False)
        
        print(f"✅ 상태 재구성 완료: NFT {len(self.nfts)}개, 사용자 {len(self.user_balances)}명")
    
    def create_genesis_block(self):
        """제네시스 블록 생성"""
        genesis_block = {
            'index': 1,
            'timestamp': str(datetime.datetime.now()),
            'transactions': [],
            'proof': 1,
            'previous_hash': '0',
            'miner': self.node_id
        }
        self.chain.append(genesis_block)
        self.storage.save_blockchain(self.chain)
        print(f"🎯 노드 {self.node_id}: 제네시스 블록 생성")
    
    def create_block(self, proof, previous_hash):
        """새 블록 생성"""
        block = {
            'index': len(self.chain) + 1,
            'timestamp': str(datetime.datetime.now()),
            'transactions': self.pending_transactions.copy(),
            'proof': proof,
            'previous_hash': previous_hash,
            'miner': self.node_id
        }
        
        # 거래 처리
        for tx in self.pending_transactions:
            self.process_transaction(tx)
        
        # 블록 추가
        self.chain.append(block)
        self.pending_transactions = []
        
        # 저장
        self.storage.save_blockchain(self.chain)
        
        # P2P 브로드캐스트
        self.p2p.broadcast_block(block)
        
        print(f"⛏️ 노드 {self.node_id}: 블록 #{block['index']} 채굴 완료")
        
        return block
    
    def get_previous_block(self):
        """이전 블록 조회"""
        return self.chain[-1] if self.chain else None
    
    def proof_of_work(self, previous_proof):
        """작업 증명 (Proof of Work)"""
        new_proof = 1
        check_proof = False
        
        print(f"⛏️ 노드 {self.node_id}: 마이닝 시작...")
        start_time = time.time()
        
        while check_proof is False:
            hash_operation = hashlib.sha256(
                str(new_proof**2 - previous_proof**2).encode()
            ).hexdigest()
            
            if hash_operation.startswith('0000'):
                check_proof = True
                mining_time = time.time() - start_time
                print(f"⛏️ 노드 {self.node_id}: 마이닝 완료! Proof: {new_proof}, 시간: {mining_time:.2f}초")
            else:
                new_proof += 1
                
        return new_proof
    
    def hash(self, block):
        """블록 해시 생성"""
        # miner 필드 제외하고 해시 계산 (합의 알고리즘용)
        block_copy = block.copy()
        if 'miner' in block_copy:
            del block_copy['miner']
        
        encoded_block = json.dumps(block_copy, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()
    
    def is_valid_chain(self, chain):
        """블록체인 유효성 검증"""
        if not chain:
            return False
        
        previous_block = chain[0]
        block_index = 1
        
        while block_index < len(chain):
            block = chain[block_index]
            
            # 이전 해시 검증
            if block['previous_hash'] != self.hash(previous_block):
                print(f"❌ 블록 #{block_index}: 이전 해시 불일치")
                return False
            
            # 작업 증명 검증
            previous_proof = previous_block['proof']
            proof = block['proof']
            hash_operation = hashlib.sha256(
                str(proof**2 - previous_proof**2).encode()
            ).hexdigest()
            
            if not hash_operation.startswith('0000'):
                print(f"❌ 블록 #{block_index}: 작업 증명 무효")
                return False
            
            previous_block = block
            block_index += 1
        
        return True
    
    def replace_chain(self, new_chain):
        """더 긴 유효한 체인으로 교체"""
        if len(new_chain) > len(self.chain) and self.is_valid_chain(new_chain):
            self.chain = new_chain
            self.storage.save_blockchain(self.chain)
            self.reconstruct_state_from_blockchain()
            print(f"🔄 노드 {self.node_id}: 체인 교체됨 (새 길이: {len(new_chain)})")
            return True
        return False
    
    def add_transaction(self, transaction):
        """거래 추가"""
        self.pending_transactions.append(transaction)
        
        # P2P 브로드캐스트
        self.p2p.broadcast_transaction(transaction)
        
        print(f"📝 노드 {self.node_id}: 거래 추가 - {transaction['tx_type']}")
        return transaction['tx_id']
    
    def receive_transaction(self, transaction):
        """다른 노드로부터 거래 수신"""
        # 중복 거래 확인
        for tx in self.pending_transactions:
            if tx['tx_id'] == transaction['tx_id']:
                return False  # 이미 있는 거래
        
        # 거래 유효성 검증
        if self.validate_transaction(transaction):
            self.pending_transactions.append(transaction)
            print(f"📥 노드 {self.node_id}: 거래 수신 - {transaction['tx_type']}")
            return True
        
        return False
    
    def receive_block(self, block):
        """다른 노드로부터 블록 수신"""
        # 블록 유효성 검증
        if self.validate_block(block):
            # 체인에 추가 가능한지 확인
            if block['index'] == len(self.chain) + 1:
                if block['previous_hash'] == self.hash(self.get_previous_block()):
                    # 거래 처리
                    for tx in block['transactions']:
                        self.process_transaction(tx)
                        # 대기 중인 거래에서 제거
                        self.pending_transactions = [
                            t for t in self.pending_transactions 
                            if t['tx_id'] != tx['tx_id']
                        ]
                    
                    self.chain.append(block)
                    self.storage.save_blockchain(self.chain)
                    print(f"📥 노드 {self.node_id}: 블록 #{block['index']} 수신 및 추가")
                    return True
            elif block['index'] > len(self.chain) + 1:
                # 누락된 블록이 있음, 동기화 필요
                print(f"🔄 노드 {self.node_id}: 블록 누락 감지, 동기화 시도")
                self.p2p.request_blockchain_sync()
        
        return False
    
    def validate_transaction(self, transaction):
        """거래 유효성 검증"""
        # 기본 필드 검증
        required_fields = ['tx_id', 'tx_type', 'sender', 'receiver', 'timestamp']
        if not all(field in transaction for field in required_fields):
            return False
        
        # 거래 타입별 검증
        if transaction['tx_type'] == 'nft_transfer':
            token_id = transaction.get('nft_token_id')
            if not token_id or token_id not in self.nfts:
                return False
            if self.nfts[token_id]['owner'] != transaction['sender']:
                return False
        
        elif transaction['tx_type'] == 'payment':
            amount = transaction.get('amount', 0)
            sender = transaction['sender']
            if sender in self.user_balances:
                if self.user_balances[sender] < amount:
                    return False
        
        return True
    
    def validate_block(self, block):
        """블록 유효성 검증"""
        required_fields = ['index', 'timestamp', 'transactions', 'proof', 'previous_hash']
        if not all(field in block for field in required_fields):
            return False
        
        # 작업 증명 검증
        if block['index'] > 1:
            previous_block = None
            if block['index'] <= len(self.chain):
                previous_block = self.chain[block['index'] - 2]
            elif block['index'] == len(self.chain) + 1:
                previous_block = self.chain[-1]
            
            if previous_block:
                hash_operation = hashlib.sha256(
                    str(block['proof']**2 - previous_block['proof']**2).encode()
                ).hexdigest()
                if not hash_operation.startswith('0000'):
                    return False
        
        return True
    
    def process_transaction(self, tx, save_to_storage=True):
        """거래 처리"""
        tx_type = tx['tx_type']
        
        if tx_type == 'nft_mint':
            # NFT 생성
            nft_data = tx.get('nft_data', {})
            nft_info = {
                'token_id': tx['nft_token_id'],
                'name': nft_data.get('name', ''),
                'description': nft_data.get('description', ''),
                'metadata': nft_data.get('metadata', {}),
                'creator': tx['sender'],
                'owner': tx['receiver'],
                'created_at': tx['timestamp']
            }
            self.nfts[tx['nft_token_id']] = nft_info
            
            # 사용자 NFT 목록 업데이트
            if tx['receiver'] not in self.user_nfts:
                self.user_nfts[tx['receiver']] = []
            if tx['nft_token_id'] not in self.user_nfts[tx['receiver']]:
                self.user_nfts[tx['receiver']].append(tx['nft_token_id'])
            
        elif tx_type == 'nft_transfer':
            # NFT 전송
            token_id = tx['nft_token_id']
            sender = tx['sender']
            receiver = tx['receiver']
            
            if token_id in self.nfts:
                # 소유권 변경
                self.nfts[token_id]['owner'] = receiver
                
                # 사용자 NFT 목록 업데이트
                if sender in self.user_nfts and token_id in self.user_nfts[sender]:
                    self.user_nfts[sender].remove(token_id)
                
                if receiver not in self.user_nfts:
                    self.user_nfts[receiver] = []
                if token_id not in self.user_nfts[receiver]:
                    self.user_nfts[receiver].append(token_id)
        
        elif tx_type == 'payment':
            # 결제 처리
            sender = tx['sender']
            receiver = tx['receiver']
            amount = tx['amount']
            
            # 잔액 업데이트
            if sender not in self.user_balances:
                self.user_balances[sender] = 1000  # 초기 잔액
            if receiver not in self.user_balances:
                self.user_balances[receiver] = 1000
            
            if self.user_balances[sender] >= amount:
                self.user_balances[sender] -= amount
                self.user_balances[receiver] += amount
        
        if save_to_storage:
            self.storage.save_blockchain(self.chain)
    
    def mint_nft(self, creator, name, description, metadata):
        """NFT 생성"""
        token_id = str(uuid.uuid4())
        
        transaction = {
            'tx_id': str(uuid.uuid4()),
            'tx_type': 'nft_mint',
            'sender': creator,
            'receiver': creator,
            'nft_token_id': token_id,
            'amount': 0,
            'timestamp': str(datetime.datetime.now()),
            'nft_data': {
                'name': name,
                'description': description,
                'metadata': metadata
            }
        }
        
        self.add_transaction(transaction)
        return token_id
    
    def transfer_nft(self, sender, receiver, token_id):
        """NFT 전송"""
        if token_id not in self.nfts:
            return False, "NFT가 존재하지 않습니다."
        
        if self.nfts[token_id]['owner'] != sender:
            return False, "NFT의 소유자가 아닙니다."
        
        transaction = {
            'tx_id': str(uuid.uuid4()),
            'tx_type': 'nft_transfer',
            'sender': sender,
            'receiver': receiver,
            'nft_token_id': token_id,
            'amount': 0,
            'timestamp': str(datetime.datetime.now())
        }
        
        self.add_transaction(transaction)
        return True, "NFT 전송이 대기열에 추가되었습니다."
    
    def marketplace_trade(self, seller, buyer, token_id, price):
        """마켓플레이스 거래"""
        if token_id not in self.nfts:
            return False, "NFT가 존재하지 않습니다."
        
        if self.nfts[token_id]['owner'] != seller:
            return False, "NFT의 소유자가 아닙니다."
        
        # 구매자 잔액 확인
        buyer_balance = self.user_balances.get(buyer, 1000)
        if buyer_balance < price:
            return False, "잔액이 부족합니다."
        
        # 결제 거래
        payment_tx = {
            'tx_id': str(uuid.uuid4()),
            'tx_type': 'payment',
            'sender': buyer,
            'receiver': seller,
            'nft_token_id': None,
            'amount': price,
            'timestamp': str(datetime.datetime.now())
        }
        
        # NFT 전송 거래
        transfer_tx = {
            'tx_id': str(uuid.uuid4()),
            'tx_type': 'nft_transfer',
            'sender': seller,
            'receiver': buyer,
            'nft_token_id': token_id,
            'amount': 0,
            'timestamp': str(datetime.datetime.now())
        }
        
        self.add_transaction(payment_tx)
        self.add_transaction(transfer_tx)
        
        return True, f"거래가 완료되었습니다. NFT {token_id}가 {price} 코인으로 거래되었습니다."


def create_flask_app(blockchain_node):
    """Flask 앱 생성"""
    app = Flask(__name__)
    CORS(app)
    app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False
    
    @app.route('/mine_block', methods=['GET'])
    def mine_block():
        if not blockchain_node.pending_transactions:
            return jsonify({'message': '채굴할 거래가 없습니다.'}), 400
        
        previous_block = blockchain_node.get_previous_block()
        previous_proof = previous_block['proof']
        proof = blockchain_node.proof_of_work(previous_proof)
        previous_hash = blockchain_node.hash(previous_block)
        block = blockchain_node.create_block(proof, previous_hash)
        
        return jsonify({
            'message': f'노드 {blockchain_node.node_id}에서 블록 채굴 완료!',
            **block
        }), 200
    
    @app.route('/get_chain', methods=['GET'])
    def get_chain():
        return jsonify({
            'chain': blockchain_node.chain,
            'length': len(blockchain_node.chain),
            'node_id': blockchain_node.node_id
        }), 200
    
    @app.route('/mint_nft', methods=['POST'])
    def mint_nft():
        data = request.get_json()
        
        required_fields = ['creator', 'name', 'description']
        if not all(field in data for field in required_fields):
            return jsonify({'error': '필수 필드 누락'}), 400
        
        token_id = blockchain_node.mint_nft(
            creator=data['creator'],
            name=data['name'],
            description=data['description'],
            metadata=data.get('metadata', {})
        )
        
        return jsonify({
            'message': 'NFT가 생성되었습니다.',
            'token_id': token_id,
            'node_id': blockchain_node.node_id
        }), 201
    
    @app.route('/transfer_nft', methods=['POST'])
    def transfer_nft():
        data = request.get_json()
        
        required_fields = ['sender', 'receiver', 'token_id']
        if not all(field in data for field in required_fields):
            return jsonify({'error': '필수 필드 누락'}), 400
        
        success, message = blockchain_node.transfer_nft(
            sender=data['sender'],
            receiver=data['receiver'],
            token_id=data['token_id']
        )
        
        if success:
            return jsonify({'message': message}), 200
        else:
            return jsonify({'error': message}), 400
    
    @app.route('/marketplace_trade', methods=['POST'])
    def marketplace_trade():
        data = request.get_json()
        
        required_fields = ['seller', 'buyer', 'token_id', 'price']
        if not all(field in data for field in required_fields):
            return jsonify({'error': '필수 필드 누락'}), 400
        
        success, message = blockchain_node.marketplace_trade(
            seller=data['seller'],
            buyer=data['buyer'],
            token_id=data['token_id'],
            price=data['price']
        )
        
        if success:
            return jsonify({'message': message}), 200
        else:
            return jsonify({'error': message}), 400
    
    @app.route('/user/<user_id>/nfts', methods=['GET'])
    def get_user_nfts(user_id):
        user_nft_list = blockchain_node.user_nfts.get(user_id, [])
        nfts = [blockchain_node.nfts[token_id] for token_id in user_nft_list if token_id in blockchain_node.nfts]
        
        return jsonify({
            'user': user_id,
            'nfts': nfts,
            'count': len(nfts)
        }), 200
    
    @app.route('/user/<user_id>/balance', methods=['GET'])
    def get_user_balance(user_id):
        balance = blockchain_node.user_balances.get(user_id, 1000)
        return jsonify({
            'user': user_id,
            'balance': balance
        }), 200
    
    @app.route('/nft/<token_id>', methods=['GET'])
    def get_nft_info(token_id):
        if token_id in blockchain_node.nfts:
            return jsonify(blockchain_node.nfts[token_id]), 200
        else:
            return jsonify({'error': 'NFT not found'}), 404
    
    @app.route('/pending_transactions', methods=['GET'])
    def get_pending_transactions():
        return jsonify({
            'pending_transactions': blockchain_node.pending_transactions,
            'count': len(blockchain_node.pending_transactions)
        }), 200
    
    @app.route('/marketplace', methods=['GET'])
    def get_marketplace():
        all_nfts = []
        for token_id, nft in blockchain_node.nfts.items():
            nft_data = nft.copy()
            nft_data['for_sale'] = True
            all_nfts.append(nft_data)
        
        return jsonify({
            'nfts': all_nfts,
            'count': len(all_nfts)
        }), 200
    
    # P2P 엔드포인트
    @app.route('/receive_transaction', methods=['POST'])
    def receive_transaction():
        transaction = request.get_json()
        success = blockchain_node.receive_transaction(transaction)
        
        if success:
            return jsonify({'message': '거래 수신됨'}), 200
        else:
            return jsonify({'message': '거래 거부됨'}), 400
    
    @app.route('/receive_block', methods=['POST'])
    def receive_block():
        block = request.get_json()
        success = blockchain_node.receive_block(block)
        
        if success:
            return jsonify({'message': '블록 수신됨'}), 200
        else:
            return jsonify({'message': '블록 거부됨'}), 400
    
    @app.route('/add_peer', methods=['POST'])
    def add_peer():
        data = request.get_json()
        peer_address = data.get('peer_address')
        
        if peer_address:
            blockchain_node.p2p.add_peer(peer_address)
            return jsonify({'message': f'피어 {peer_address} 추가됨'}), 200
        else:
            return jsonify({'error': '피어 주소 필요'}), 400
    
    @app.route('/get_peers', methods=['GET'])
    def get_peers():
        return jsonify({
            'peers': list(blockchain_node.p2p.peers),
            'count': len(blockchain_node.p2p.peers)
        }), 200
    
    @app.route('/sync', methods=['POST'])
    def sync_blockchain():
        success = blockchain_node.p2p.request_blockchain_sync()
        
        if success:
            return jsonify({'message': '블록체인 동기화 완료'}), 200
        else:
            return jsonify({'message': '동기화할 더 긴 체인 없음'}), 200
    
    @app.route('/node_info', methods=['GET'])
    def get_node_info():
        return jsonify({
            'node_id': blockchain_node.node_id,
            'port': blockchain_node.port,
            'chain_length': len(blockchain_node.chain),
            'pending_transactions': len(blockchain_node.pending_transactions),
            'peers_count': len(blockchain_node.p2p.peers),
            'nfts_count': len(blockchain_node.nfts),
            'users_count': len(blockchain_node.user_balances)
        }), 200
    
    return app


if __name__ == '__main__':
    # 명령행 인수로 노드 설정
    if len(sys.argv) < 3:
        print("사용법: python3 decentralized_nft_blockchain.py <node_id> <port> [bootstrap_node1] [bootstrap_node2] ...")
        print("예시: python3 decentralized_nft_blockchain.py node1 9001")
        print("예시: python3 decentralized_nft_blockchain.py node2 9002 http://localhost:9001")
        sys.exit(1)
    
    node_id = sys.argv[1]
    port = int(sys.argv[2])
    bootstrap_nodes = sys.argv[3:] if len(sys.argv) > 3 else []
    
    # 블록체인 노드 생성
    blockchain_node = DecentralizedNFTBlockchain(node_id, port)
    
    # 부트스트랩 노드 연결
    if bootstrap_nodes:
        print(f"🔗 부트스트랩 노드와 연결 시도: {bootstrap_nodes}")
        blockchain_node.p2p.discover_peers(bootstrap_nodes)
        
        # 블록체인 동기화
        blockchain_node.p2p.request_blockchain_sync()
    
    # Flask 앱 생성 및 실행
    app = create_flask_app(blockchain_node)
    
    print(f"🚀 탈중앙화 NFT 블록체인 노드 {node_id} 시작!")
    print(f"🌐 포트: {port}")
    print(f"🔗 연결된 피어: {len(blockchain_node.p2p.peers)}개")
    print(f"📦 블록체인 길이: {len(blockchain_node.chain)}")
    print(f"💾 데이터 저장 위치: blockchain_data/node_{node_id}/")
    
    app.run(host='0.0.0.0', port=port, debug=False)
