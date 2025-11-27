from flask import request, jsonify, render_template, abort
from app import app, db
from models import VerificationCode
from datetime import datetime
import re

@app.route('/')
def index():
    return render_template('index.html')

# 接收验证码的API端点
@app.route('/api/verify-code', methods=['POST'])
def add_verification_code():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    
    # 从请求中提取验证码信息
    code = data.get('code', '')
    message = data.get('message', '')
    phone_number = data.get('phone_number', 'Unknown')
    source = data.get('source', 'SMS')
    
    # 如果没有直接提供code，尝试从message中提取数字验证码
    if not code and message:
        # 尝试提取4-8位数字验证码
        match = re.search(r'\b\d{4,8}\b', message)
        if match:
            code = match.group(0)
    
    if not code:
        return jsonify({'error': 'No verification code found'}), 400
    
    # 创建新的验证码记录
    new_code = VerificationCode(
        code=code,
        message=message,
        phone_number=phone_number,
        source=source
    )
    
    try:
        db.session.add(new_code)
        db.session.commit()
        return jsonify({'success': True, 'id': new_code.id, 'code': new_code.code}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# 获取验证码列表的API端点
@app.route('/api/verify-codes', methods=['GET'])
def get_verification_codes():
    # 获取查询参数
    limit = request.args.get('limit', 50, type=int)
    only_unviewed = request.args.get('only_unviewed', 'false').lower() == 'true'
    
    query = VerificationCode.query.order_by(VerificationCode.received_at.desc())
    
    if only_unviewed:
        query = query.filter_by(viewed=False)
    
    codes = query.limit(limit).all()
    
    # 标记为已查看
    if only_unviewed:
        for code in codes:
            code.viewed = True
            code.viewed_at = datetime.utcnow()
        db.session.commit()
    
    return jsonify([code.to_dict() for code in codes])

# 获取单个验证码详情的API端点
@app.route('/api/verify-codes/<int:code_id>', methods=['GET'])
def get_verification_code(code_id):
    code = VerificationCode.query.get_or_404(code_id)
    
    # 标记为已查看
    if not code.viewed:
        code.viewed = True
        code.viewed_at = datetime.utcnow()
        db.session.commit()
    
    return jsonify(code.to_dict())

# 删除验证码的API端点
@app.route('/api/verify-codes/<int:code_id>', methods=['DELETE'])
def delete_verification_code(code_id):
    code = VerificationCode.query.get_or_404(code_id)
    
    try:
        db.session.delete(code)
        db.session.commit()
        return jsonify({'success': True}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# 批量删除验证码的API端点
@app.route('/api/verify-codes', methods=['DELETE'])
def delete_verification_codes():
    data = request.get_json()
    if not data or 'ids' not in data:
        return jsonify({'error': 'No codes to delete'}), 400
    
    try:
        codes = VerificationCode.query.filter(VerificationCode.id.in_(data['ids'])).all()
        for code in codes:
            db.session.delete(code)
        db.session.commit()
        return jsonify({'success': True, 'count': len(codes)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500