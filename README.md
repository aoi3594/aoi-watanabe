# 渡邉 葵 / Aoi Watanabe — 研究者サイト

Hugo で作った日英2言語のサイトです。`main` に push すると自動で公開されます。

## よくある更新

| やりたいこと | 直すファイル |
|---|---|
| 論文・発表を追加する | `publications.bib`（英語版・日本語版の両方に反映） |
| 更新情報を追加する | `data/news.yaml`（英語と日本語を並べて書く） |
| 受賞を追加する | `data/awards.yaml` |
| 自己紹介を直す | `content/_index.en.md` / `content/_index.ja.md` |
| 経歴を直す | `content/profile.en.md` / `content/profile.ja.md` |
| 写真を載せる | `static/images/profile.jpg` を置く |
| メニューやリンクを直す | `hugo.toml` |

### 論文の分類

`publications.bib` の各項目の `keywords` に、次のどれかを入れます。

- `preprint` … プレプリント／ワーキングペーパー
- `journal` … 論文（査読あり）
- `conference` … 学会発表（査読あり）
- `nonrefereed` … 学会発表（査読なし）
- `other` … その他

同じ年の中では、ファイルに書いた順に並びます。

## 手元で確認する場合

```sh
pip install -r scripts/requirements.txt
python scripts/bib2data.py
hugo server
```
