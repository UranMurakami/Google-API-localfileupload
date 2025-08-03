#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Drive フォルダの存在確認スクリプト
"""

import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv

def check_folder_access():
    """フォルダの存在とアクセス権限を確認"""
    
    # 環境変数を読み込み
    load_dotenv()
    
    # 設定
    service_account_file = os.getenv('SERVICE_ACCOUNT_FILE', 'service_account.json')
    folder_id = '1qP_rKruaJA-CRzp3apXPKa3ibMZ35r5L'
    
    # ユーザー代理設定
    user_email = os.getenv('USER_EMAIL', 'urn.mrkm@herusapo.com')
    
    print("Google Drive フォルダアクセス確認")
    print("=" * 50)
    print(f"フォルダID: {folder_id}")
    print(f"サービスアカウントファイル: {service_account_file}")
    print(f"ユーザー代理設定: {user_email}")
    
    try:
        # サービスアカウント認証情報を作成
        credentials = service_account.Credentials.from_service_account_file(
            service_account_file, 
            scopes=['https://www.googleapis.com/auth/drive.file']
        )
        
        # ユーザー代理設定
        if user_email and user_email != 'urn.mrkm@herusapo.com':
            credentials = credentials.with_subject(user_email)
            print(f"✅ ユーザー代理設定: {user_email}")
        else:
            credentials = credentials.with_subject(user_email)
            print(f"✅ ユーザー代理設定: {user_email}")
        
        # Google Drive API サービスを構築
        service = build('drive', 'v3', credentials=credentials)
        
        print("✅ 認証成功")
        
        # フォルダの詳細を取得
        try:
            folder = service.files().get(
                fileId=folder_id,
                fields='id,name,mimeType,parents,owners,permissions'
            ).execute()
            
            print(f"✅ フォルダが見つかりました")
            print(f"   フォルダ名: {folder.get('name', 'N/A')}")
            print(f"   タイプ: {folder.get('mimeType', 'N/A')}")
            print(f"   所有者: {folder.get('owners', [{}])[0].get('emailAddress', 'N/A')}")
            
            # 権限を確認
            permissions = service.permissions().list(fileId=folder_id).execute()
            print(f"   権限数: {len(permissions.get('permissions', []))}")
            
            return True
            
        except HttpError as e:
            if e.resp.status == 404:
                print(f"❌ フォルダが見つかりません: {folder_id}")
                print("   フォルダIDが正しいか確認してください")
            elif e.resp.status == 403:
                print(f"❌ アクセス権限がありません: {folder_id}")
                print("   フォルダの共有設定を確認してください")
            else:
                print(f"❌ エラー: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 認証エラー: {e}")
        return False

def list_accessible_folders():
    """アクセス可能なフォルダ一覧を表示"""
    
    print("\n" + "=" * 50)
    print("アクセス可能なフォルダ一覧")
    print("=" * 50)
    
    try:
        # サービスアカウント認証情報を作成
        service_account_file = os.getenv('SERVICE_ACCOUNT_FILE', 'service_account.json')
        credentials = service_account.Credentials.from_service_account_file(
            service_account_file, 
            scopes=['https://www.googleapis.com/auth/drive.file']
        )
        
        # ユーザー代理設定
        user_email = os.getenv('USER_EMAIL', 'urn.mrkm@herusapo.com')
        if user_email:
            credentials = credentials.with_subject(user_email)
        
        # Google Drive API サービスを構築
        service = build('drive', 'v3', credentials=credentials)
        
        # フォルダ一覧を取得
        results = service.files().list(
            q="mimeType='application/vnd.google-apps.folder'",
            pageSize=10,
            fields="nextPageToken, files(id, name, mimeType)"
        ).execute()
        
        files = results.get('files', [])
        
        if not files:
            print("アクセス可能なフォルダが見つかりません")
        else:
            print(f"アクセス可能なフォルダ ({len(files)}件):")
            for file in files:
                print(f"- {file['name']} (ID: {file['id']})")
                
    except Exception as e:
        print(f"フォルダ一覧取得エラー: {e}")

if __name__ == "__main__":
    # フォルダアクセス確認
    success = check_folder_access()
    
    if not success:
        # アクセス可能なフォルダ一覧を表示
        list_accessible_folders() 