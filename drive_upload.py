#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Drive API を使用してローカルファイルをGoogleドライブにアップロードするスクリプト
サービスアカウント認証を使用
"""

import os
import sys
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.exceptions import RefreshError
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
from dotenv import load_dotenv


class GoogleDriveUploader:
    """Google Drive APIを使用してファイルをアップロードするクラス"""
    
    # Google Drive API のスコープ
    SCOPES = ['https://www.googleapis.com/auth/drive.file']
    
    def __init__(self, service_account_file: str):
        """
        初期化
        
        Args:
            service_account_file (str): サービスアカウントJSONファイルのパス
        """
        self.service_account_file = service_account_file
        self.service = None
        
    def authenticate(self, user_email: str = None) -> bool:
        """
        サービスアカウントを使用して認証を行う（ユーザー代理機能付き）
        
        Args:
            user_email (str, optional): 代理するユーザーのメールアドレス
            
        Returns:
            bool: 認証が成功したかどうか
        """
        try:
            from google.oauth2 import service_account
            
            # サービスアカウントファイルの存在確認
            if not os.path.exists(self.service_account_file):
                print(f"エラー: サービスアカウントファイルが見つかりません: {self.service_account_file}")
                return False
            
            # サービスアカウント認証情報を作成
            credentials = service_account.Credentials.from_service_account_file(
                self.service_account_file, 
                scopes=self.SCOPES
            )
            
            # ユーザー代理設定
            if user_email:
                credentials = credentials.with_subject(user_email)
                print(f"ユーザー代理設定: {user_email}")
            
            # Google Drive API サービスを構築
            self.service = build('drive', 'v3', credentials=credentials)
            
            print("認証が成功しました。")
            return True
            
        except Exception as e:
            print(f"認証エラー: {e}")
            return False
    
    def upload_file(self, file_path: str, folder_id: Optional[str] = None) -> Optional[str]:
        """
        ファイルをGoogle Driveにアップロード
        
        Args:
            file_path (str): アップロードするローカルファイルのパス
            folder_id (str, optional): アップロード先のフォルダID
            
        Returns:
            str: アップロードされたファイルのID、失敗時はNone
        """
        if not self.service:
            print("エラー: 認証が完了していません。")
            return None
        
        try:
            # ファイルの存在確認
            if not os.path.exists(file_path):
                print(f"エラー: ファイルが見つかりません: {file_path}")
                return None
            
            # ファイル名を取得
            file_name = os.path.basename(file_path)
            print(f"アップロード中: {file_name}")
            
            # ファイルのメタデータを準備
            file_metadata = {
                'name': file_name
            }
            
            # フォルダIDが指定されている場合、親フォルダを設定
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            # メディアファイルを準備
            media = MediaFileUpload(
                file_path,
                resumable=True,
                chunksize=1024*1024  # 1MB chunks
            )
            
            # ファイルをアップロード
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,webViewLink'
            ).execute()
            
            print(f"アップロード完了: {file.get('name')}")
            print(f"ファイルID: {file.get('id')}")
            print(f"Google Drive リンク: {file.get('webViewLink')}")
            
            return file.get('id')
            
        except HttpError as e:
            print(f"HTTP エラー: {e}")
            return None
        except Exception as e:
            print(f"アップロードエラー: {e}")
            return None
    
    def list_files(self, folder_id: Optional[str] = None, max_results: int = 10):
        """
        Google Driveのファイル一覧を取得
        
        Args:
            folder_id (str, optional): フォルダID（指定しない場合はルート）
            max_results (int): 取得するファイル数
        """
        if not self.service:
            print("エラー: 認証が完了していません。")
            return
        
        try:
            query = ""
            if folder_id:
                query = f"'{folder_id}' in parents"
            
            results = self.service.files().list(
                q=query,
                pageSize=max_results,
                fields="nextPageToken, files(id, name, mimeType, size, createdTime)"
            ).execute()
            
            files = results.get('files', [])
            
            if not files:
                print("ファイルが見つかりません。")
            else:
                print(f"\nGoogle Drive のファイル一覧 (最大{max_results}件):")
                for file in files:
                    print(f"- {file['name']} (ID: {file['id']})")
                    
        except HttpError as e:
            print(f"ファイル一覧取得エラー: {e}")


def main():
    """メイン関数"""
    # 環境変数を読み込み
    load_dotenv()
    
    # 環境変数から設定を取得
    service_account_file = os.getenv('SERVICE_ACCOUNT_FILE', 'service_account.json')
    # 指定されたGoogleドライブフォルダIDを使用
    folder_id = '1qP_rKruaJA-CRzp3apXPKa3ibMZ35r5L'
    upload_file_path = os.getenv('UPLOAD_FILE_PATH', '')
    
    # アップロードするファイルを指定
    upload_file_path = 'example.txt'
    
    # ユーザー代理設定（代理するユーザーのメールアドレスを指定）
    user_email = os.getenv('USER_EMAIL', 'urn.mrkm@herusapo.com')  # 環境変数から取得、デフォルト値を設定
    
    # コマンドライン引数でファイルパスを指定可能（オプション）
    if len(sys.argv) > 1:
        upload_file_path = sys.argv[1]
    
    print("Google Drive API ファイルアップロードツール")
    print("=" * 50)
    
    # サービスアカウントファイルの確認
    if not os.path.exists(service_account_file):
        print(f"エラー: サービスアカウントファイルが見つかりません: {service_account_file}")
        print("以下の手順でサービスアカウントファイルを取得してください:")
        print("1. Google Cloud Console (https://console.cloud.google.com/) にアクセス")
        print("2. プロジェクトを作成または選択")
        print("3. Google Drive API を有効化")
        print("4. サービスアカウントを作成")
        print("5. サービスアカウントキー（JSON）をダウンロード")
        print("6. ダウンロードしたJSONファイルを 'service_account.json' として保存")
        return
    
    # Google Drive Uploader を初期化
    uploader = GoogleDriveUploader(service_account_file)
    
    # 認証（ユーザー代理設定付き）
    if not uploader.authenticate(user_email):
        print("認証に失敗しました。")
        print("ユーザー代理設定を確認してください:")
        print(f"1. ユーザーメールアドレス: {user_email}")
        print("2. Google Workspace管理コンソールでドメイン全体の委任が設定されているか")
        print("3. サービスアカウントに適切な権限が付与されているか")
        return
    
    # ファイルアップロード
    if upload_file_path:
        if os.path.exists(upload_file_path):
            file_id = uploader.upload_file(upload_file_path, folder_id if folder_id else None)
            if file_id:
                print(f"\nアップロードが正常に完了しました。")
            else:
                print(f"\nアップロードに失敗しました。")
        else:
            print(f"エラー: 指定されたファイルが見つかりません: {upload_file_path}")
    else:
        print("アップロードするファイルが指定されていません。")
        print("使用方法:")
        print("1. .env ファイルで UPLOAD_FILE_PATH を設定")
        print("2. またはコマンドライン引数でファイルパスを指定: python drive_upload.py <ファイルパス>")
    
    # ファイル一覧を表示（デバッグ用）
    print("\n" + "=" * 50)
    uploader.list_files(folder_id if folder_id else None, max_results=5)


if __name__ == "__main__":
    main() 