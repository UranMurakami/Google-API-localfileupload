#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Drive API 設定のデバッグスクリプト
"""

import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

def check_environment():
    """環境変数の確認"""
    print("=== 環境変数の確認 ===")
    load_dotenv()
    
    service_account_file = os.getenv('SERVICE_ACCOUNT_FILE', 'service_account.json')
    # 指定されたGoogleドライブフォルダIDを使用
    folder_id = '0AKWxTgi61c0QUk9PVA'
    upload_file_path = os.getenv('UPLOAD_FILE_PATH', '')
    
    print(f"SERVICE_ACCOUNT_FILE: {service_account_file}")
    print(f"DRIVE_FOLDER_ID: {folder_id}")
    print(f"UPLOAD_FILE_PATH: {upload_file_path if upload_file_path else '(未設定)'}")
    
    return service_account_file

def check_service_account_file(file_path):
    """サービスアカウントファイルの確認"""
    print(f"\n=== サービスアカウントファイルの確認 ===")
    
    if not os.path.exists(file_path):
        print(f"❌ エラー: ファイルが見つかりません: {file_path}")
        return False
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        required_fields = ['type', 'project_id', 'private_key_id', 'private_key', 'client_email', 'client_id']
        missing_fields = []
        
        for field in required_fields:
            if field not in data:
                missing_fields.append(field)
        
        if missing_fields:
            print(f"❌ エラー: 必要なフィールドが不足しています: {missing_fields}")
            return False
        
        print(f"✅ ファイル形式: OK")
        print(f"   プロジェクトID: {data.get('project_id')}")
        print(f"   クライアントメール: {data.get('client_email')}")
        print(f"   タイプ: {data.get('type')}")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ エラー: JSON形式が正しくありません: {e}")
        return False
    except Exception as e:
        print(f"❌ エラー: ファイル読み込みエラー: {e}")
        return False

def check_upload_file(file_path):
    """アップロードファイルの確認"""
    print(f"\n=== アップロードファイルの確認 ===")
    
    if not file_path:
        print("⚠️  警告: アップロードファイルが指定されていません")
        return False
    
    if not os.path.exists(file_path):
        print(f"❌ エラー: ファイルが見つかりません: {file_path}")
        return False
    
    file_size = os.path.getsize(file_path)
    print(f"✅ ファイル存在: OK")
    print(f"   ファイルサイズ: {file_size:,} bytes")
    print(f"   ファイルパス: {os.path.abspath(file_path)}")
    
    return True

def check_dependencies():
    """依存関係の確認"""
    print("=== 依存関係の確認 ===")
    
    required_packages = [
        'google.auth',
        'google.auth.transport.requests',
        'google.oauth2',
        'googleapiclient',
        'googleapiclient.discovery',
        'googleapiclient.errors',
        'googleapiclient.http',
        'dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}: OK")
        except ImportError:
            print(f"❌ {package}: 不足")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  警告: 以下のパッケージが不足しています:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n以下のコマンドでインストールしてください:")
        print("pip install -r requirements.txt")
        return False
    
    return True

def main():
    """メイン関数"""
    print("Google Drive API 設定デバッグツール")
    print("=" * 50)
    
    # 依存関係の確認
    deps_ok = check_dependencies()
    
    # 環境変数の確認
    service_account_file = check_environment()
    
    # サービスアカウントファイルの確認
    sa_ok = check_service_account_file(service_account_file)
    
    # アップロードファイルの確認
    upload_file_path = os.getenv('UPLOAD_FILE_PATH', '')
    upload_ok = check_upload_file(upload_file_path)
    
    # 総合結果
    print(f"\n=== 総合結果 ===")
    if deps_ok and sa_ok:
        print("✅ 基本設定: OK")
        print("📝 次のステップ:")
        print("1. Google Workspaceでドメイン全体の委任を設定")
        print("2. python drive_upload.py を実行してテスト")
    else:
        print("❌ 設定に問題があります")
        if not deps_ok:
            print("   - 依存関係をインストールしてください")
        if not sa_ok:
            print("   - サービスアカウントファイルを確認してください")
        if not upload_ok:
            print("   - アップロードファイルを確認してください")

if __name__ == "__main__":
    main() 