# 增强版登录API功能说明

本文档介绍了免费观影-king项目中增强版登录API的功能和使用方法。

## 功能概述

增强版登录API实现了以下功能：

1. 直接从`usersname`表中验证用户凭据
2. 支持明文密码和bcrypt哈希密码验证
3. 登录时检查用户权限（`jurisdiction`）是否为admin
4. 与前端loginPage.tsx完美集成
5. 提供完整的错误处理和反馈机制

## 文件结构

主要文件：
- `enhanced_login_api.py` - 增强版登录API的后端实现
- `src/pages/AuthPage/loginPage.tsx` - 前端登录页面组件
- `requirements.txt` - 项目依赖项

## 安装依赖

在运行增强版登录API之前，需要安装所有依赖项：

```bash
pip install -r requirements.txt
```

## 运行增强版登录API

1. 确保Navicat数据库正在运行，并且包含`usersname`表
2. 运行以下命令启动API服务器：

```bash
python enhanced_login_api.py
```

3. API服务器将在`http://127.0.0.1:8000`启动

## 前端登录功能说明

修改后的loginPage.tsx实现了以下功能：

1. 用户输入用户名和密码后，点击登录按钮
2. 系统调用`CFApi.login`向后端API发送请求
3. 后端API查询`usersname`表，验证用户名和密码
4. 如果验证成功，后端会返回用户信息，包括`jurisdiction`字段
5. 前端检查`jurisdiction`是否为admin，并显示相应的提示信息
6. 用户信息被保存到localStorage中，并更新全局配置

## 数据库要求

`usersname`表需包含以下字段：
- `usersname` - 用户名（主键）
- `password` - 密码（支持明文或bcrypt哈希）
- `email` - 电子邮箱
- `jurisdiction` - 用户权限（设置为'admin'表示管理员权限）

## 错误处理

系统提供了全面的错误处理机制，包括：

- 用户名或密码为空时的提示
- 数据库连接失败时的错误处理
- 用户名不存在时的提示
- 密码错误时的提示
- 登录过程中发生异常时的处理

## 注意事项

1. 确保数据库配置正确，包括主机、端口、用户名、密码和数据库名
2. 为了安全起见，建议在生产环境中使用bcrypt哈希存储密码
3. 当后端API运行时，前端应用可以正常调用登录功能
4. API服务器在debug模式下运行，便于开发和调试

## 已知问题

- 如果用户表中的`jurisdiction`字段为空，系统将无法识别用户权限
- 在某些情况下，可能需要清除浏览器缓存后才能看到最新的登录状态

## 更新日志

- 修复了loginPage.tsx中的语法错误和未使用的变量
- 实现了登录时检查用户权限的功能
- 添加了完善的错误处理机制
- 优化了用户登录体验

## 常见问题

**Q: 登录成功但没有显示权限信息？**
A: 确保`usersname`表中包含`jurisdiction`字段，并且该字段有值。

**Q: 如何创建具有管理员权限的用户？**
A: 在`usersname`表中，将用户的`jurisdiction`字段设置为'admin'。