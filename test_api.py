import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_add_verification_code():
    print("\n测试添加验证码API...")
    
    # 测试数据1: 直接提供验证码
    data1 = {
        "code": "123456",
        "message": "您的验证码是123456，请勿泄露给他人",
        "phone_number": "13800138000",
        "source": "SMS"
    }
    
    response1 = requests.post(f"{BASE_URL}/api/verify-code", json=data1)
    print(f"测试1 - 直接提供验证码: {response1.status_code}")
    print(f"响应: {response1.json()}")
    
    # 测试数据2: 从message中提取验证码
    data2 = {
        "message": "【支付宝】您的验证码是8888，有效期5分钟",
        "phone_number": "13900139000",
        "source": "SMS"
    }
    
    response2 = requests.post(f"{BASE_URL}/api/verify-code", json=data2)
    print(f"测试2 - 从message中提取验证码: {response2.status_code}")
    print(f"响应: {response2.json()}")
    
    # 测试数据3: 没有验证码的情况
    data3 = {
        "message": "这是一条没有验证码的短信",
        "phone_number": "13900139000",
        "source": "SMS"
    }
    
    response3 = requests.post(f"{BASE_URL}/api/verify-code", json=data3)
    print(f"测试3 - 没有验证码: {response3.status_code}")
    print(f"响应: {response3.json()}")

def test_get_verification_codes():
    print("\n测试获取验证码列表API...")
    
    # 测试获取所有验证码
    response1 = requests.get(f"{BASE_URL}/api/verify-codes")
    print(f"测试1 - 获取所有验证码: {response1.status_code}")
    codes = response1.json()
    print(f"获取到 {len(codes)} 条验证码")
    if codes:
        print(f"第一条验证码: {json.dumps(codes[0], ensure_ascii=False, indent=2)}")
    
    # 测试只获取未查看的验证码
    response2 = requests.get(f"{BASE_URL}/api/verify-codes?only_unviewed=true")
    print(f"\n测试2 - 只获取未查看的验证码: {response2.status_code}")
    unviewed_codes = response2.json()
    print(f"获取到 {len(unviewed_codes)} 条未查看验证码")
    
    return codes

def test_get_single_code(code_id):
    print(f"\n测试获取单个验证码API (ID: {code_id})...")
    
    response = requests.get(f"{BASE_URL}/api/verify-codes/{code_id}")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        print(f"验证码详情: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")

def test_delete_code(code_id):
    print(f"\n测试删除验证码API (ID: {code_id})...")
    
    response = requests.delete(f"{BASE_URL}/api/verify-codes/{code_id}")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")

def test_batch_delete_codes(code_ids):
    print(f"\n测试批量删除验证码API...")
    print(f"要删除的验证码ID: {code_ids}")
    
    data = {"ids": code_ids}
    response = requests.delete(f"{BASE_URL}/api/verify-codes", json=data)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")

if __name__ == "__main__":
    print("验证码系统API测试脚本")
    print("=" * 50)
    
    try:
        # 测试添加验证码
        test_add_verification_code()
        
        # 等待一会儿
        time.sleep(1)
        
        # 测试获取验证码列表
        codes = test_get_verification_codes()
        
        if codes:
            # 测试获取单个验证码
            test_get_single_code(codes[0]['id'])
            
            # 等待一会儿
            time.sleep(1)
            
            # 测试删除单个验证码
            test_delete_code(codes[0]['id'])
            
            # 等待一会儿
            time.sleep(1)
            
            # 重新获取验证码列表，然后测试批量删除
            response = requests.get(f"{BASE_URL}/api/verify-codes")
            new_codes = response.json()
            
            if new_codes:
                code_ids_to_delete = [code['id'] for code in new_codes[:2]]
                test_batch_delete_codes(code_ids_to_delete)
    
    except Exception as e:
        print(f"测试过程中出错: {e}")
        print("请确保服务器正在运行在 http://localhost:5000")
    
    print("\n" + "=" * 50)
    print("测试完成")