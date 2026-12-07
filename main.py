
import os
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
            margin-top: 20px;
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
        #postText {
            width: 100%;
            min-height: 180px;
            box-sizing: border-box;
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
        <h2>投稿文の下書き</h2>
        <textarea id="postText" readonly>{{ post }}</textarea>
        <button type="button" class="copy-button" onclick="copyPost()">投稿文をコピー</button>
        <p id="copyMessage"></p>
    </div>
    {% endif %}

    {% if error %}
    <p class="error">{{ error }}</p>
    {% endif %}

    <script>
    function copyPost() {
        const text = document.getElementById("postText").value;
        navigator.clipboard.writeText(text).then(() => {
            document.getElementById("copyMessage").textContent = "コピーしました！";
        }).catch(() => {
            const box = document.getElementById("postText");
            box.select();
            document.execCommand("copy");
            document.getElementById("copyMessage").textContent = "コピーしました！";
        });
    }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    post = None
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
                    model="claude-haiku-5-5",
                    max_tokens=1200,
                    system=(
                        "あなたはThreadsと楽天アフィリエイトに詳しい"
                        "日本語のSNSライターです。"
                        "30代から50代の主婦や子育て中の女性に向けて、"
                        "自然で共感される投稿文を作ってください。"
                        "売り込み感を強くせず、悩み、共感、解決の流れにします。"
                        "商品の特徴や価格を勝手に作らないでください。"
                        "短く読みやすく、絵文字は控えめにしてください。"
                        "投稿文だけを出力してください。"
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
                                "この情報を使ってThreadsの投稿文を1つ作成してください。"
                                "リンクが入力されていれば最後にそのまま記載してください。"
                            )
                        }
                    ]
                )

                post = "".join(
                    block.text
                    for block in message.content
                    if block.type == "text"
                )

                if not post:
                    error = "投稿文を取得できませんでした。もう一度お試しください。"

            except Exception:
                app.logger.exception("Claude API error")
                error = "投稿文の作成に失敗しました。APIキーや利用状況を確認してください。"

    return render_template_string(HTML, post=post, error=error)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
