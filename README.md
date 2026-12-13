
import os
import json
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv
import anthropic

load_dotenv()

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Threads×楽天アフィリエイト投稿作成</title>
    <style>
        body {
            font-family: sans-serif;
            max-width: 650px;
            margin: 30px auto;
            padding: 16px;
            background: #f7f7f7;
        }
        h1 { font-size: 24px; }
        label {
            display: block;
            margin-top: 16px;
            font-weight: bold;
        }
        input, textarea {
            width: 100%;
            box-sizing: border-box;
            padding: 12px;
            margin-top: 6px;
            border: 1px solid #ccc;
            border-radius: 8px;
            font-size: 16px;
        }
        textarea { min-height: 80px; }
        button {
            margin-top: 12px;
            padding: 13px 22px;
            border: 0;
            border-radius: 8px;
            background: #222;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }
        .result {
            background: white;
            padding: 16px;
            border-radius: 8px;
            margin-top: 24px;
        }
        .result textarea {
            min-height: 140px;
        }
        .copy-button { background: #1677cc; }
        .error { color: #c00; }
    </style>
</head>
<body>
    <h1>Threads×楽天アフィリエイト</h1>
    <p>商品情報を入力して、AIで投稿文を作ろう！</p>

    <form method="POST">
        <label>商品名</label>
        <input name="product" required placeholder="例：シリコン調理スプーン">

        <label>価格</label>
        <input name="price" placeholder="例：1,500円">

        <label>商品の特徴</label>
        <textarea name="features" placeholder="商品の便利なところなど"></textarea>

        <label>解決したい悩み</label>
        <textarea name="problem" placeholder="例：料理中に何本も調理器具を使うのが面倒"></textarea>

        <label>楽天アフィリエイトリンク</label>
        <input name="url" placeholder="商品リンクを貼り付け">

        <button type="submit">AIで投稿文を作る</button>
    </form>

    {% if post %}
    <div class="result">
        <h2>投稿本文</h2>
        <textarea id="postText" readonly>{{ post }}</textarea>
        <button type="button" class="copy-button" onclick="copyText('postText', 'postMessage')">投稿本文をコピー</button>
        <p id="postMessage"></p>
    </div>
    {% endif %}

    {% if comment %}
    <div class="result">
        <h2>コメント文</h2>
        <textarea id="commentText" readonly>{{ comment }}</textarea>
        <button type="button" class="copy-button" onclick="copyText('commentText', 'commentMessage')">コメント文をコピー</button>
        <p id="commentMessage"></p>
    </div>
    {% endif %}

    {% if error %}
    <p class="error">{{ error }}</p>
    {% endif %}

    <script>
    function copyText(textId, messageId) {
        const box = document.getElementById(textId);
        navigator.clipboard.writeText(box.value).then(() => {
            document.getElementById(messageId).textContent = "コピーしました！";
        }).catch(() => {
            box.select();
            document.execCommand("copy");
            document.getElementById(messageId).textContent = "コピーしました！";
        });
    }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    post = None
    comment = None
    error = None

    if request.method == "POST":
        product = request.form.get("product", "").strip()
        price = request.form.get("price", "").strip()
        features = request.form.get("features", "").strip()
        problem = request.form.get("problem", "").strip()
        url = request.form.get("url", "").strip()

        if not os.environ.get("ANTHROPIC_API_KEY"):
            error = "Claude APIキーが設定されていません。Renderの設定を確認してください。"
        else:
            try:
                client = anthropic.Anthropic(
                    api_key=os.environ["ANTHROPIC_API_KEY"]
                )

                message = client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=1200,
                    system=(
                        "あなたはThreadsと楽天アフィリエイトに詳しい日本語のSNSライターです。"
                        "30代から50代の主婦や子育て中の女性に向けて、自然で共感される文章を作ります。"
                        "必ずJSON形式で、postとcommentの2つの項目を返してください。"
                        "postはThreadsの投稿本文です。短く、3〜5行程度にしてください。"
                        "悩みや共感から始め、自然な日常の言葉でまとめます。"
                        "売り込み感を出さず、商品名、価格、リンクはpostに入れないでください。"
                        "commentは投稿への返信用です。商品の特徴や便利な点を自然に紹介してください。"
                        "価格が入力されていれば使ってください。"
                        "リンクが入力されていれば、commentの最後に一字も変えずに入れてください。"
                        "入力されていない情報を勝手に作らないでください。"
                        "毎回同じ決まり文句にならないよう、自然な表現にしてください。"
                        "JSON以外の説明やMarkdownは出力しないでください。"
                    ),
                    messages=[
                        {
                            "role": "user",
                            "content": (
                                f"商品名：{product}\n"
                                f"価格：{price}\n"
                                f"商品の特徴：{features}\n"
                                f"解決したい悩み：{problem}\n"
                                f"楽天アフィリエイトリンク：{url}\n\n"
                                "postとcommentを作成してください。"
                            )
                        }
                    ]
                )

                result = "".join(
                    block.text
                    for block in message.content
                    if block.type == "text"
                ).strip()

                if result.startswith("```"):
                    result = result.replace("```json", "", 1)
                    result = result.replace("```", "").strip()

                data = json.loads(result)
                post = str(data.get("post", "")).strip()
                comment = str(data.get("comment", "")).strip()

                if not post or not comment:
                    error = "投稿文を正しく取得できませんでした。もう一度お試しください。"

            except Exception:
                app.logger.exception("Claude API error")
                error = "投稿文の作成に失敗しました。APIキーや利用状況を確認してください。"

    return render_template_string(
        HTML, post=post, comment=comment, error=error
    )

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
