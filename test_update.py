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

# 测试获取用户信息
me_url = 'http://localhost:8000/api/users/users/me/'
me_response = session.get(me_url)
print(f'\n获取用户信息状态码: {me_response.status_code}')
print(f'获取用户信息响应: {me_response.json()}')

# 测试更新用户信息
update_url = 'http://localhost:8000/api/users/users/15/'
update_data = {'email': 'test03_updated@example.com'}

print('\n正在更新用户信息...')
update_response = session.patch(update_url, json=update_data)
print(f'更新状态码: {update_response.status_code}')
print(f'更新响应: {update_response.json()}')
