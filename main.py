import os
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv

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
        body { font-family: sans-serif; max-width: 650px; margin: 30px auto; padding: 16px; background: #f7f7f7; }
        h1 { font-size: 24px; }
        label { display: block; margin-top: 16px; font-weight: bold; }
        input, textarea { width: 100%; box-sizing: border-box; padding: 12px; margin-top: 6px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; }
        textarea { min-height: 80px; }
        button { margin-top: 20px; padding: 13px 22px; border: 0; border-radius: 8px; background: #222; color: white; font-size: 16px; cursor: pointer; }
        .result { background: white; padding: 16px; border-radius: 8px; margin-top: 24px; }
        #postText { width: 100%; min-height: 180px; box-sizing: border-box; white-space: pre-wrap; }
        .copy-button { background: #1677cc; }
    </style>
</head>
<body>
    <h1>Threads×楽天アフィリエイト</h1>
    <p>商品情報を入力して、投稿文の下書きを作ろう！</p>

    <form method="POST">
        <label>商品名</label>
        <input name="product" required placeholder="例：便利なキッチン用品">

        <label>価格</label>
        <input name="price" placeholder="例：2,980円">

        <label>商品の特徴</label>
        <textarea name="features" placeholder="商品の便利なところなど"></textarea>

        <label>解決したい悩み</label>
        <textarea name="problem" placeholder="例：料理の後片付けが大変"></textarea>

        <label>楽天アフィリエイトリンク</label>
        <input name="url" placeholder="商品リンクを貼り付け">

        <button type="submit">投稿文を作る</button>
    </form>

    {% if post %}
    <div class="result">
        <h2>投稿文の下書き</h2>
        <textarea id="postText" readonly>{{ post }}</textarea>
        <button type="button" class="copy-button" onclick="copyPost()">投稿文をコピー</button>
        <p id="copyMessage"></p>
    </div>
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

    if request.method == "POST":
        product = request.form.get("product", "").strip()
        price = request.form.get("price", "").strip()
        features = request.form.get("features", "").strip()
        problem = request.form.get("problem", "").strip()
        url = request.form.get("url", "").strip()

        post = (
            f"毎日のちょっとした悩み、ありませんか？\n"
            f"「{problem}」\n\n"
            f"今回の商品は {product}。\n"
            f"{features}\n"
            f"価格：{price}\n\n"
            f"気になる方はこちらからチェックできます。\n{url}\n\n"
            f"※投稿前に内容とリンクを確認してください。"
        )

    return render_template_string(HTML, post=post)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
