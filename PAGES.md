# Wegbahn の配信設定

編集元は dist。既存の表示とローカル閲覧を維持し、配信時に共有画像のURLを差し替えます。画像などを追加するときは build_pages.py の配信一覧も更新します。

- Cloudflare Pages の Git 連携でこのリポジトリだけを選択。既存プロジェクトと自動配信先を先に確認。ルートはリポジトリ直下、フレームワークなし、ビルドは `python3 build_pages.py`、出力は `pages-out`、本番ブランチは main。
- まず確認用ブランチを配信。初回設定で main が README のみならビルドできないため、既存の本番連携がないことを確認してから初回用ブランチを設定し、公開承認後に main に戻します。初回の pages.dev も公開範囲を確認。検索除外は閲覧制限になりません。
- 通常は検索除外。独自ドメインの接続・会社情報・問い合わせ導線を確認してから、本番環境だけ WEGBAHN_LIVE=1 を設定し main を再配信。正規URLとサイトマップが有効になります。相談ページは引き続き検索除外。送信機能はありません。
- 手元では空の出力先でビルドし、`python3 -m http.server 8274 --bind 127.0.0.1 --directory pages-out` を実行。http://127.0.0.1:8274/ を開きます。配信モードを戻すときは前回出力を別名で退避します。

## Worksの更新

dist/works.json の items に事例を追加します。slug は公開後も変えず、半角英小文字・数字・ハイフンを使います。group は system、automation、creative、research のいずれかです。AI研究は research にまとめます。featured に紹介したい1件の slug を指定します。匿名化した公開用原稿だけを入れてください。

python3 build_pages.py でトップ、一覧、各事業、AI研究、個別ページを生成し、python3 test_pages.py で検証します。トップの紹介はビルド時に挿入されます。古いページを削除する場合は pages-out を退避して再生成します。
