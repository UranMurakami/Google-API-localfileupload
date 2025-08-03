# Google Drive API ファイルアップロードツール

このツールは、Google Drive APIを使用してローカルファイルをGoogleドライブにアップロードするPythonスクリプトです。サービスアカウント認証を使用します。

## セットアップ手順

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. Google Cloud Console での設定

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成または既存のプロジェクトを選択
3. Google Drive API を有効化:
   - 「APIとサービス」→「ライブラリ」→「Google Drive API」を検索して有効化
4. サービスアカウントを作成:
   - 「APIとサービス」→「認証情報」→「認証情報を作成」→「サービスアカウント」
   - サービスアカウント名を入力（例: `drive-uploader`）
   - 「キーを作成」→「JSON」を選択してダウンロード
5. ダウンロードしたJSONファイルを `service_account.json` として保存

### 3. Google Workspace での設定

**重要**: サービスアカウントがGoogle Workspaceのドライブにアクセスするには、ドメイン全体の委任が必要です。

1. Google Workspace管理コンソールにアクセス
2. 「セキュリティ」→「API制御」→「ドメイン全体の委任」
3. サービスアカウントのクライアントIDを追加
4. 以下のスコープを追加:
   ```
   https://www.googleapis.com/auth/drive.file
   ```

### 4. 環境変数の設定

`.env` ファイルを作成して以下の内容を設定:

```env
# Google Drive API サービスアカウントファイルのパス
SERVICE_ACCOUNT_FILE=service_account.json

# アップロード先のGoogle DriveフォルダID
# このプロジェクトでは以下のフォルダを使用:
# https://drive.google.com/drive/folders/0AKWxTgi61c0QUk9PVA
DRIVE_FOLDER_ID=0AKWxTgi61c0QUk9PVA

# アップロードするローカルファイルのパス（例）
UPLOAD_FILE_PATH=example.txt
```

**注意**: このプロジェクトでは、フォルダID `0AKWxTgi61c0QUk9PVA` がコード内で直接指定されています。

## 使用方法

### 基本的な使用方法

```bash
# .envファイルで設定したファイルをアップロード
python drive_upload.py

# コマンドライン引数でファイルパスを指定
python drive_upload.py /path/to/your/file.txt
```

### フォルダIDの取得方法

1. Googleドライブでフォルダを開く
2. URLからフォルダIDを取得:
   ```
   https://drive.google.com/drive/folders/FOLDER_ID_HERE
   ```

## トラブルシューティング

### よくあるエラーと解決方法

#### 1. 認証エラー

**エラー**: `google.auth.exceptions.DefaultCredentialsError`

**解決方法**:
- `service_account.json` ファイルが正しい場所にあるか確認
- ファイルの内容が正しいJSON形式か確認
- Google Cloud Consoleでサービスアカウントが正しく作成されているか確認

#### 2. 権限エラー

**エラー**: `403 Forbidden` または `Insufficient Permission`

**解決方法**:
- Google Workspaceでドメイン全体の委任が設定されているか確認
- サービスアカウントに適切なスコープが設定されているか確認
- Google Drive APIが有効化されているか確認

#### 3. ファイルが見つからないエラー

**エラー**: `File not found`

**解決方法**:
- アップロードするファイルのパスが正しいか確認
- ファイルが実際に存在するか確認
- ファイルへの読み取り権限があるか確認

#### 4. フォルダIDエラー

**エラー**: `Folder not found`

**解決方法**:
- フォルダIDが正しいか確認
- サービスアカウントがそのフォルダにアクセス権限があるか確認
- フォルダIDが空文字列でないか確認

### デバッグ方法

1. 環境変数の確認:
   ```python
   import os
   from dotenv import load_dotenv
   
   load_dotenv()
   print(f"SERVICE_ACCOUNT_FILE: {os.getenv('SERVICE_ACCOUNT_FILE')}")
   print(f"DRIVE_FOLDER_ID: {os.getenv('DRIVE_FOLDER_ID')}")
   print(f"UPLOAD_FILE_PATH: {os.getenv('UPLOAD_FILE_PATH')}")
   ```

2. サービスアカウントファイルの確認:
   ```python
   import json
   
   with open('service_account.json', 'r') as f:
       data = json.load(f)
       print(f"Project ID: {data.get('project_id')}")
       print(f"Client Email: {data.get('client_email')}")
   ```

## セキュリティ注意事項

- `service_account.json` ファイルは絶対にGitにコミットしないでください
- `.env` ファイルも機密情報を含むため、Gitにコミットしないでください
- サービスアカウントキーは定期的にローテーションしてください
- 必要最小限の権限のみを付与してください

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。 