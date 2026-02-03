#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速诊断脚本 - 检查所有配置和依赖
"""

import sys
import subprocess
from pathlib import Path

def print_header(text):
    """打印标题"""
    print(f"\n{'='*50}")
    print(f"  {text}")
    print(f"{'='*50}\n")

def print_ok(text):
    """打印成功信息"""
    print(f"✅ {text}")

def print_error(text):
    """打印错误信息"""
    print(f"❌ {text}")

def print_info(text):
    """打印信息"""
    print(f"ℹ️  {text}")

def check_python():
    """检查 Python 版本"""
    print_header("1. 检查 Python 版本")
    version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print_ok(f"Python {version}")
    
    if sys.version_info < (3, 9):
        print_error(f"Python 版本过低，需要 3.9+")
        return False
    return True

def check_dependencies():
    """检查依赖"""
    print_header("2. 检查依赖")
    
    required = {
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'sqlalchemy': 'SQLAlchemy',
        'pymysql': 'PyMySQL',
    }
    
    all_ok = True
    for module, name in required.items():
        try:
            __import__(module)
            print_ok(f"{name} 已安装")
        except ImportError:
            print_error(f"{name} 未安装")
            all_ok = False
    
    return all_ok

def check_config():
    """检查配置"""
    print_header("3. 检查 CORS 配置")
    
    try:
        # 改变到后端目录
        import os
        os.chdir('backend/app')
        
        from core.config import settings
        
        print_info(f"CORS_ORIGINS 列表：")
        for origin in settings.CORS_ORIGINS:
            print(f"  - {origin}")
        
        # 检查关键端口
        if 'http://localhost:5174' in settings.CORS_ORIGINS or 'http://127.0.0.1:5174' in settings.CORS_ORIGINS:
            print_ok("localhost:5174 在 CORS_ORIGINS 中")
            return True
        else:
            print_error("localhost:5174 不在 CORS_ORIGINS 中")
            return False
            
    except Exception as e:
        print_error(f"无法读取配置: {e}")
        return False

def check_database():
    """检查数据库"""
    print_header("4. 检查数据库连接")
    
    try:
        from sqlalchemy import create_engine
        from core.config import settings
        
        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print_ok("MySQL 数据库连接正常")
            return True
    except Exception as e:
        print_error(f"数据库连接失败: {e}")
        return False

def check_ports():
    """检查端口占用"""
    print_header("5. 检查端口占用")
    
    import socket
    
    ports = [8000, 5174]
    for port in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        
        if result == 0:
            print_error(f"端口 {port} 已被占用")
        else:
            print_ok(f"端口 {port} 可用")

def main():
    """主函数"""
    print("\n" + "="*50)
    print("     LangGIS 系统诊断工具")
    print("="*50)
    
    results = {
        'Python': check_python(),
        'Dependencies': check_dependencies(),
        'CORS Config': check_config(),
        'Database': check_database(),
    }
    
    check_ports()
    
    print_header("诊断结果摘要")
    
    all_pass = True
    for name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
        if not result:
            all_pass = False
    
    print("\n" + "="*50)
    if all_pass:
        print("✅ 所有检查通过，可以启动服务")
        print("\n启动后端命令:")
        print("  python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000")
        print("\n启动前端命令（新终端）:")
        print("  cd frontend")
        print("  npm run dev")
    else:
        print("❌ 有检查失败，请先修复以上问题")
    
    print("="*50 + "\n")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n❌ 诊断出错: {e}")
        import traceback
        traceback.print_exc()
