import requests

# 创建一个session对象
session = requests.Session()

# 登录
login_url = 'http://localhost:8000/api/users/login/'
login_data = {'username': 'test03', 'password': 'hndx1234'}

print('正在登录...')
login_response = session.post(login_url, json=login_data)
print(f'登录状态码: {login_response.status_code}')
print(f'登录响应: {login_response.json()}')

# 测试获取假期类型
types_url = 'http://localhost:8000/api/leaves/types/'
types_response = session.get(types_url)
print(f'\n获取假期类型状态码: {types_response.status_code}')
print(f'获取假期类型响应: {types_response.json()}')

# 测试文件上传
upload_url = 'http://localhost:8000/api/leaves/requests/upload/'
test_file = {'file': ('test.txt', 'This is a test file content', 'text/plain')}
upload_response = session.post(upload_url, files=test_file)
print(f'\n文件上传状态码: {upload_response.status_code}')
print(f'文件上传响应: {upload_response.json()}')
