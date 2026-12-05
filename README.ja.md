# CeroRastro

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [中文](README.zh.md) · **日本語**

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**痕跡を残さずアンインストール。**

![CeroRastro](assets/screenshot-ja.png)

CeroRastro は Windows 向けの深層アンインストーラーです。プログラムの公式
アンインストーラーは、フォルダー、レジストリキー、サービス、スケジュールされた
タスク、ファイアウォール規則、ショートカットなどを残したまま終わることがよく
あります。CeroRastro はそのアンインストーラーを実行し、残されたものを探して、
削除する前に完全なリストを表示します。確認したものは完全に削除されます。

隔離なし。バックアップなし。復元なし。バックグラウンドプロセスなし。

## 考え方

本当に削除する。ただし、決して盲目的にはしない。

削除のたびに、何が消えるかを正確に確認でき、残したいものはチェックを外せます。
最終確認はシンプルな「はい」か「いいえ」だけ。頼んでいない「最適化された項目」
も、静かなクリーンアップもありません。

## できること

### プログラム

- Windows に登録されているすべてのデスクトッププログラムを一覧表示します：
  64 ビット、32 ビット、現在のユーザー。
- リストは数秒ごとに自動更新され、アプリを再起動する必要はありません。
- 名前または発行元で検索できます。
- 完全にアンインストールします：
  1. 公式アンインストーラーを実行します。
  2. 残ったフォルダー、レジストリキー、サービス、タスク、ファイアウォール規則、
     ショートカットを探します。
  3. チェックボックス付きのプレビューを表示します。
  4. 簡単な確認を求めます。
  5. 選択したものを完全に削除します。
- **プログラムの残存データ…** があり、すでにアンインストールしたプログラムが
  残したものを掃除できます（そのため一覧に表示されません）。
- ユーザーとシステムの PATH から無効なエントリを削除します：存在しない
  フォルダーを指すエントリの場合、そのセグメントだけを削除し、残りはそのままに
  します。

### クリーンアップ

14 のカテゴリ。すべて任意で、削除前に占有容量を表示します：

- ユーザーと Windows の一時ファイル。
- ブラウザーのキャッシュ（パスワード、履歴、ブックマークは含みません）。
- Discord、Slack、Teams、Spotify のキャッシュ（メッセージやアカウントは含み
  ません）。
- DirectX、NVIDIA、AMD のシェーダーキャッシュ。
- エクスプローラーのサムネイルとアイコン。
- インターネットキャッシュ。
- クラッシュダンプとエラーレポート。
- 配信の最適化と Windows Update のキャッシュ。
- Windows ログ（CBS と DISM）。
- ごみ箱。
- DNS キャッシュ。

ドキュメント、ダウンロード、ユーザープロファイルには決して触れません。

### 安全性

- 重要なパスとレジストリキーの拒否リストを、削除のたびに確認します。
- 削除は許可されたルート内でのみ行われます。複数バージョンがあるベンダーの
  フォルダーでは、一致するバージョンだけをスキャンして削除し、残りは保持します。
- `Documents` 内の唯一の例外は `Sports Interactive\Football Manager *` で、
  常にプレビューに表示されます。
- PATH からは、存在しないフォルダーを指す正確なセグメントだけを削除します。
- ロックされたファイルは次回の再起動時に削除するようスケジュールします。
- 操作は `%LOCALAPPDATA%\CeroRastro\logs\app.log` に記録され、削除したものの
  コピーは残しません。

### プライバシー

- テレメトリー、アカウント、クラウドはありません。すべてお使いの PC 上で
  行われます。
- アプリを閉じても、サービス、タスク、プロセスは残りません。
- 削除したもののコピーは一切保存しません。

## できないこと

- レジストリを無闇に掃除しません：特定した残存キーだけを削除します。
- Microsoft Store アプリはアンインストールしません（v1）。
- バックグラウンドで何も動かしません。
- 隔離、バックアップ、復元はありません。削除するときは完全に削除します。

## 言語

スペイン語、英語、ポルトガル語（ブラジル）、フランス語、ドイツ語、イタリア語、
ロシア語、簡体字中国語、日本語。インストーラーが言語を尋ね、アプリでは後から
サイドバーで変更できます。

## 要件

- Windows 10 または 11。
- `Program Files` と `HKLM` からアンインストールするには管理者権限が必要です。

## インストール

- **インストーラー：** Releases ページから `CeroRastro-Setup-x.y.z.exe` を
  ダウンロードします。
- **ポータブル：** `CeroRastro.exe`、インストール不要。
- インストーラーはまだ署名されていないため、SmartScreen が警告を表示すること
  があります。ダウンロードを検証したい場合は、各リリースで公開されている
  SHA-256 を確認してください。

## ビルド

### PyInstaller でポータブル版をビルド

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

出力：`dist\CeroRastro.exe`。UAC 付きの単一ファイルで、コンソールはありません。

### Nuitka でネイティブ版をビルド

Nuitka はコードを C にコンパイルし、ネイティブバイナリにリンクします。初回
ビルドでは MinGW64 をダウンロードするため、時間がかかります。

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

出力：`dist_nuitka\main.dist\CeroRastro.exe`。

> Nuitka 4.x は Python 3.13 以降で `--mingw64` をサポートしていません。そのため
> このビルドでは 64 ビットの Python 3.11 を使用します。

### インストーラー

Inno Setup 6 をインストールして実行します：

```powershell
ISCC.exe installer\CeroRastro.iss
```

出力：`dist_installer\CeroRastro-Setup-1.0.0.exe`。

インストーラーには、アプリ、アンインストーラー、オプションのデスクトップ
ショートカット、スタートメニュー項目、選択した言語が含まれます。
`dist_nuitka\main.dist` がある場合はネイティブ版を、なければ PyInstaller の
`.exe` をパッケージします。アンインストール時にはアプリの設定とログも削除
します。

## テスト

```powershell
py -3.13 -m pytest
```

100 以上の自動テストが、プログラム検出、残存データ、削除、クリーンアップ、
安全性、ダイアログ、9 言語をカバーしています。

## 削除がうまくいかない場合

1. 新しい `.exe` を開く前に、以前の CeroRastro をすべて閉じます。
2. プレビューを確認し、残したいもののチェックを外します。
3. **完全に削除** で確認します。
4. プログラムが一覧にない場合は、**プログラムの残存データ…** を使って名前を
   入力します。
5. **クリーンアップ** タブでカテゴリを選び、**選択項目をクリーンアップ** を
   クリックして、**はい、クリーンアップ** で確認します。
6. `%LOCALAPPDATA%\CeroRastro\logs\app.log` を確認し、操作が実行されたかを
   見ます。

## 構成

```text
core/       ロジック：レジストリ、残存データ、削除、クリーンアップ、安全性、言語
ui/         PySide6 インターフェース
tests/      pytest テスト
tools/      アイコン生成
installer/  Inno Setup スクリプトと翻訳
```

## 貢献

CeroRastro がプログラムの残存データを検出しない場合は、プログラム名と残った
パスまたはキーを添えて issue を開いてください。可能ならテストも追加して
ください。スペイン語または英語での提案や pull request を歓迎します。

## スターをお願いします

CeroRastro が残存データの手動整理を省いてくれたなら、GitHub でスターを付けてもらえると、より多くの人に見つけてもらえます。よろしくお願いします。

## ライセンス

GPL-3.0。変更版が自由であり、そのソースコードが利用可能である限り、
CeroRastro を使用、研究、変更、再配布できます。全文は [LICENSE](LICENSE) に
あります。

## 作者

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
