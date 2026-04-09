# 请假管理系统

一个基于 Vue 3 + Django 的企业级请假管理系统，提供完整的请假申请、审批流程和用户管理功能。

## 技术栈

### 前端
- Vue 3 + Vite
- Element Plus UI 组件库
- Vue Router 路由管理
- Pinia 状态管理
- Axios HTTP 客户端

### 后端
- Django 4.2
- Django REST Framework
- MySQL 数据库
- JWT 认证

## 项目结构

```
leave/
├── backend/                    # 后端项目
│   ├── apps/                   # 应用模块
│   │   ├── users/              # 用户管理
│   │   ├── leaves/             # 请假管理
│   │   └── approvals/          # 审批管理
│   ├── leave_management/       # 项目配置
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/                   # 前端项目
    ├── src/
    │   ├── api/                # API 接口
    │   ├── layouts/            # 布局组件
    │   ├── router/             # 路由配置
    │   ├── stores/             # 状态管理
    │   ├── styles/             # 样式文件
    │   └── views/              # 页面组件
    │       ├── leave/          # 请假相关页面
    │       ├── approval/       # 审批相关页面
    │       └── user/           # 用户相关页面
    ├── index.html
    ├── package.json
    └── vite.config.js
```

## 功能特性

### 用户管理
- 用户注册、登录、登出
- 角色权限管理（普通员工、部门经理、管理员）
- 部门管理
- 个人信息查看与修改

### 请假管理
- 请假申请提交
- 请假类型管理（年假、病假、事假等）
- 请假记录查询
- 请假状态跟踪

### 审批流程
- 待审批列表
- 审批操作（通过、拒绝、退回）
- 审批历史记录
- 审批通知

## 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- MySQL 8.0+

### 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库连接信息

# 创建数据库
mysql -u root -p
CREATE DATABASE leave_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 执行数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级管理员
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver
```

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 访问应用
- 前端地址：http://localhost:5173
- 后端 API：http://localhost:8000/api
- API 文档：http://localhost:8000/api/docs
- 管理后台：http://localhost:8000/admin

## API 接口

### 用户相关
- `POST /api/users/users/login/` - 用户登录
- `POST /api/users/users/logout/` - 用户登出
- `GET /api/users/users/me/` - 获取当前用户信息
- `GET /api/users/users/` - 获取用户列表（管理员）

### 请假相关
- `GET /api/leaves/types/` - 获取假期类型列表
- `GET /api/leaves/requests/` - 获取请假申请列表
- `POST /api/leaves/requests/` - 创建请假申请
- `POST /api/leaves/requests/{id}/submit/` - 提交请假申请
- `POST /api/leaves/requests/{id}/cancel/` - 取消请假申请
- `GET /api/leaves/requests/my_requests/` - 获取我的请假申请
- `GET /api/leaves/requests/pending_approval/` - 获取待审批列表

### 审批相关
- `POST /api/approvals/records/` - 提交审批
- `GET /api/approvals/records/` - 获取审批历史
- `GET /api/approvals/notifications/` - 获取通知列表
- `GET /api/approvals/notifications/unread_count/` - 获取未读消息数

## 默认账号

系统初始化后，可以通过 Django 管理命令创建用户，或使用创建的超级管理员账号登录。

## 开发说明

### 添加新的假期类型
在 Django Admin 后台或通过 API 添加新的假期类型记录。

### 修改审批流程
审批流程逻辑位于 `backend/apps/approvals/views.py`，可根据实际需求进行调整。

### 自定义前端主题
前端样式变量位于 `frontend/src/styles/main.scss`，可自定义主题颜色。

## 许可证

MIT License
