#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ユーザー代理設定のセットアップスクリプト
"""

import os
import sys

def setup_user_email():
    """ユーザーメールアドレスの設定"""
    
    print("Google Drive API ユーザー代理設定")
    print("=" * 50)
    
    # 現在の設定を確認
    current_email = os.getenv('USER_EMAIL', '')
    if current_email:
        print(f"現在の設定: {current_email}")
    else:
        print("現在の設定: 未設定")
    
    print("\nユーザー代理設定を行うには、以下の手順が必要です:")
    print("1. Google Workspace管理コンソールでドメイン全体の委任を設定")
    print("2. 代理するユーザーのメールアドレスを指定")
    print("3. サービスアカウントに適切な権限を付与")
    
    # ユーザーメールアドレスの入力
    print("\n" + "-" * 30)
    user_email = input("代理するユーザーのメールアドレスを入力してください: ").strip()
    
    if not user_email:
        print("メールアドレスが入力されていません。")
        return False
    
    if '@' not in user_email:
        print("有効なメールアドレスを入力してください。")
        return False
    
    # .envファイルに設定を保存
    env_content = f"""# Google Drive API サービスアカウントファイルのパス
SERVICE_ACCOUNT_FILE=service_account.json

# アップロード先のGoogle DriveフォルダID
DRIVE_FOLDER_ID=1qP_rKruaJA-CRzp3apXPKa3ibMZ35r5L

# アップロードするローカルファイルのパス（例）
UPLOAD_FILE_PATH=example.txt

# ユーザー代理設定（代理するユーザーのメールアドレス）
USER_EMAIL={user_email}
"""
    
    try:
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print(f"\n✅ 設定が完了しました:")
        print(f"   ユーザーメールアドレス: {user_email}")
        print(f"   設定ファイル: .env")
        
        print(f"\n📝 次のステップ:")
        print(f"1. Google Workspace管理コンソールでドメイン全体の委任を設定")
        print(f"   - クライアントID: 110907830064521390442")
        print(f"   - スコープ: https://www.googleapis.com/auth/drive.file")
        print(f"2. python check_folder.py で設定を確認")
        print(f"3. python drive_upload.py でアップロードをテスト")
        
        return True
        
    except Exception as e:
        print(f"❌ 設定ファイルの作成に失敗しました: {e}")
        return False

def check_current_setup():
    """現在の設定を確認"""
    
    print("現在の設定確認")
    print("=" * 30)
    
    # サービスアカウントファイルの確認
    if os.path.exists('service_account.json'):
        print("✅ サービスアカウントファイル: 存在")
    else:
        print("❌ サービスアカウントファイル: 存在しません")
    
    # .envファイルの確認
    if os.path.exists('.env'):
        print("✅ .envファイル: 存在")
        
        # 環境変数を読み込み
        from dotenv import load_dotenv
        load_dotenv()
        
        user_email = os.getenv('USER_EMAIL', '')
        if user_email:
            print(f"✅ ユーザーメールアドレス: {user_email}")
        else:
            print("❌ ユーザーメールアドレス: 未設定")
    else:
        print("❌ .envファイル: 存在しません")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        check_current_setup()
    else:
        setup_user_email() 