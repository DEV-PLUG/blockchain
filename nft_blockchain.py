#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import datetime
import hashlib
import json
import uuid
from flask import Flask, jsonify, request
from flask_cors import CORS


class NFT:
    def __init__(self, token_id, name, description, metadata, creator, owner):
        self.token_id = token_id
        self.name = name
        self.description = description
        self.metadata = metadata  # 이미지 URL, 속성 등
        self.creator = creator
        self.owner = owner
        self.created_at = str(datetime.datetime.now())
    
    def to_dict(self):
        return {
            'token_id': self.token_id,
            'name': self.name,
            'description': self.description,
            'metadata': self.metadata,
            'creator': self.creator,
            'owner': self.owner,
            'created_at': self.created_at
        }


class Transaction:
    def __init__(self, tx_type, sender, receiver, nft_token_id=None, amount=0, timestamp=None):
        self.tx_id = str(uuid.uuid4())
        self.tx_type = tx_type  # 'nft_mint', 'nft_transfer', 'payment'
        self.sender = sender
        self.receiver = receiver
        self.nft_token_id = nft_token_id
        self.amount = amount
        self.timestamp = timestamp if timestamp else str(datetime.datetime.now())
    
    def to_dict(self):
        return {
            'tx_id': self.tx_id,
            'tx_type': self.tx_type,
            'sender': self.sender,
            'receiver': self.receiver,
            'nft_token_id': self.nft_token_id,
            'amount': self.amount,
            'timestamp': self.timestamp
        }


class NFTBlockchain:
    
    def __init__(self):
        self.chain = []
        self.pending_transactions = []
        self.nfts = {}  # token_id -> NFT 객체
        self.user_balances = {}  # 사용자별 잔액
        self.user_nfts = {}  # 사용자별 NFT 목록
        self.create_genesis_block()
        
    def create_genesis_block(self):
        genesis_block = {
            'index': 1,
            'timestamp': str(datetime.datetime.now()),
            'transactions': [],
            'proof': 1,
            'previous_hash': '0'
        }
        self.chain.append(genesis_block)
        
    def create_block(self, proof, previous_hash):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': str(datetime.datetime.now()),
            'transactions': self.pending_transactions.copy(),
            'proof': proof,
            'previous_hash': previous_hash
        }
        
        # 거래 처리
        for tx_dict in self.pending_transactions:
            self.process_transaction(tx_dict)
        
        self.pending_transactions = []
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
    
    def add_transaction(self, transaction):
        """거래를 대기 목록에 추가"""
        self.pending_transactions.append(transaction.to_dict())
        return transaction.tx_id
    
    def process_transaction(self, tx_dict):
        """거래 실제 처리"""
        tx_type = tx_dict['tx_type']
        
        if tx_type == 'nft_mint':
            # NFT 생성
            nft_data = tx_dict.get('nft_data', {})
            nft = NFT(
                token_id=tx_dict['nft_token_id'],
                name=nft_data.get('name', ''),
                description=nft_data.get('description', ''),
                metadata=nft_data.get('metadata', {}),
                creator=tx_dict['sender'],
                owner=tx_dict['receiver']
            )
            self.nfts[nft.token_id] = nft
            
            # 사용자 NFT 목록 업데이트
            if tx_dict['receiver'] not in self.user_nfts:
                self.user_nfts[tx_dict['receiver']] = []
            self.user_nfts[tx_dict['receiver']].append(nft.token_id)
            
        elif tx_type == 'nft_transfer':
            # NFT 전송
            token_id = tx_dict['nft_token_id']
            sender = tx_dict['sender']
            receiver = tx_dict['receiver']
            
            if token_id in self.nfts:
                # 소유권 변경
                self.nfts[token_id].owner = receiver
                
                # 사용자 NFT 목록 업데이트
                if sender in self.user_nfts and token_id in self.user_nfts[sender]:
                    self.user_nfts[sender].remove(token_id)
                
                if receiver not in self.user_nfts:
                    self.user_nfts[receiver] = []
                self.user_nfts[receiver].append(token_id)
                
        elif tx_type == 'payment':
            # 결제 처리
            sender = tx_dict['sender']
            receiver = tx_dict['receiver']
            amount = tx_dict['amount']
            
            # 잔액 업데이트
            if sender not in self.user_balances:
                self.user_balances[sender] = 1000  # 초기 잔액
            if receiver not in self.user_balances:
                self.user_balances[receiver] = 1000
                
            if self.user_balances[sender] >= amount:
                self.user_balances[sender] -= amount
                self.user_balances[receiver] += amount
    
    def mint_nft(self, creator, name, description, metadata):
        """NFT 생성"""
        token_id = str(uuid.uuid4())
        
        tx = Transaction(
            tx_type='nft_mint',
            sender=creator,
            receiver=creator,
            nft_token_id=token_id
        )
        
        # NFT 데이터를 거래에 추가
        tx_dict = tx.to_dict()
        tx_dict['nft_data'] = {
            'name': name,
            'description': description,
            'metadata': metadata
        }
        
        self.pending_transactions.append(tx_dict)
        return token_id
    
    def transfer_nft(self, sender, receiver, token_id):
        """NFT 전송"""
        if token_id not in self.nfts:
            return False, "NFT가 존재하지 않습니다."
        
        if self.nfts[token_id].owner != sender:
            return False, "NFT의 소유자가 아닙니다."
        
        tx = Transaction(
            tx_type='nft_transfer',
            sender=sender,
            receiver=receiver,
            nft_token_id=token_id
        )
        
        self.add_transaction(tx)
        return True, "NFT 전송이 대기열에 추가되었습니다."
    
    def create_marketplace_trade(self, seller, buyer, token_id, price):
        """마켓플레이스 거래"""
        if token_id not in self.nfts:
            return False, "NFT가 존재하지 않습니다."
        
        if self.nfts[token_id].owner != seller:
            return False, "NFT의 소유자가 아닙니다."
        
        # 구매자 잔액 확인
        if buyer not in self.user_balances:
            self.user_balances[buyer] = 1000
        
        if self.user_balances[buyer] < price:
            return False, "잔액이 부족합니다."
        
        # 결제 거래 추가
        payment_tx = Transaction(
            tx_type='payment',
            sender=buyer,
            receiver=seller,
            amount=price
        )
        self.add_transaction(payment_tx)
        
        # NFT 전송 거래 추가
        transfer_tx = Transaction(
            tx_type='nft_transfer',
            sender=seller,
            receiver=buyer,
            nft_token_id=token_id
        )
        self.add_transaction(transfer_tx)
        
        return True, f"거래가 완료되었습니다. NFT {token_id}가 {price} 코인으로 거래되었습니다."
    
    def get_user_nfts(self, user):
        """사용자 소유 NFT 목록"""
        user_nft_list = self.user_nfts.get(user, [])
        return [self.nfts[token_id].to_dict() for token_id in user_nft_list if token_id in self.nfts]
    
    def get_user_balance(self, user):
        """사용자 잔액 조회"""
        return self.user_balances.get(user, 1000)  # 기본 1000 코인
    
    def get_nft_info(self, token_id):
        """NFT 정보 조회"""
        if token_id in self.nfts:
            return self.nfts[token_id].to_dict()
        return None
    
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


# Flask 앱 설정
app = Flask(__name__)
CORS(app)  # CORS 활성화
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False
nft_blockchain = NFTBlockchain()

@app.route('/mine_block', methods=['GET'])
def mine_block():
    previous_block = nft_blockchain.get_previous_block()
    previous_proof = previous_block['proof']
    proof = nft_blockchain.proof_of_work(previous_proof)
    previous_hash = nft_blockchain.hash(previous_block)
    block = nft_blockchain.create_block(proof, previous_hash)
    
    response = {
        'message': 'Congratulations, you just mined a block!',
        **block
    }
    return jsonify(response), 200

@app.route('/get_chain', methods=['GET'])
def get_chain():
    response = {
        'chain': nft_blockchain.chain,
        'length': len(nft_blockchain.chain)
    }
    return jsonify(response), 200

@app.route('/mint_nft', methods=['POST'])
def mint_nft():
    data = request.get_json()
    
    required_fields = ['creator', 'name', 'description']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: creator, name, description'}), 400
    
    token_id = nft_blockchain.mint_nft(
        creator=data['creator'],
        name=data['name'],
        description=data['description'],
        metadata=data.get('metadata', {})
    )
    
    return jsonify({
        'message': 'NFT가 생성되었습니다.',
        'token_id': token_id,
        'status': 'pending_mining'
    }), 201

@app.route('/transfer_nft', methods=['POST'])
def transfer_nft():
    data = request.get_json()
    
    required_fields = ['sender', 'receiver', 'token_id']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: sender, receiver, token_id'}), 400
    
    success, message = nft_blockchain.transfer_nft(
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
        return jsonify({'error': 'Missing required fields: seller, buyer, token_id, price'}), 400
    
    success, message = nft_blockchain.create_marketplace_trade(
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
    nfts = nft_blockchain.get_user_nfts(user_id)
    return jsonify({
        'user': user_id,
        'nfts': nfts,
        'count': len(nfts)
    }), 200

@app.route('/user/<user_id>/balance', methods=['GET'])
def get_user_balance(user_id):
    balance = nft_blockchain.get_user_balance(user_id)
    return jsonify({
        'user': user_id,
        'balance': balance
    }), 200

@app.route('/nft/<token_id>', methods=['GET'])
def get_nft_info(token_id):
    nft_info = nft_blockchain.get_nft_info(token_id)
    if nft_info:
        return jsonify(nft_info), 200
    else:
        return jsonify({'error': 'NFT not found'}), 404

@app.route('/pending_transactions', methods=['GET'])
def get_pending_transactions():
    return jsonify({
        'pending_transactions': nft_blockchain.pending_transactions,
        'count': len(nft_blockchain.pending_transactions)
    }), 200

@app.route('/marketplace', methods=['GET'])
def get_marketplace():
    """모든 NFT 목록 (마켓플레이스용)"""
    all_nfts = []
    for token_id, nft in nft_blockchain.nfts.items():
        nft_data = nft.to_dict()
        nft_data['for_sale'] = True  # 실제로는 판매 상태를 별도로 관리해야 함
        all_nfts.append(nft_data)
    
    return jsonify({
        'nfts': all_nfts,
        'count': len(all_nfts)
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9000)
