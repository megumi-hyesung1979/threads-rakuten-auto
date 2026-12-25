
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
<title>Threads×楽天アフィリエイト</title>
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
    margin-top: 14px;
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
.result textarea { min-height: 140px; }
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
<button type="button" class="copy-button" onclick="copyText('postText','postMessage')">投稿本文をコピー</button>
<p id="postMessage"></p>
</div>
{% endif %}

{% if comment %}
<div class="result">
<h2>コメント文</h2>
<textarea id="commentText" readonly>{{ comment }}</textarea>
<button type="button" class="copy-button" onclick="copyText('commentText','commentMessage')">コメント文をコピー</button>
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
    "あなたはThreads向けの日本語SNSライターです。"
    "必ずJSON形式でpostとcommentの2項目を返してください。"
    "postはThreadsの投稿本文です。短く自然な文章にし、基本は1〜3文、長くても3行以内にしてください。"
    "日常の小さな悩みや共感から始め、友人に話すような自然な口調にしてください。"
    "長い説明や広告のような表現、強いおすすめ表現は禁止です。"
    "実際に使ったと入力されていない場合、使ったと書かないでください。"
    "postには商品名、価格、URLを入れないでください。"
    "commentは投稿本文に関連する商品を、友人にさりげなく紹介するような自然な口調で1〜2文程度で書いてください。無理に投稿本文への相づちや問いかけを入れず、商品の特徴を簡潔に伝えてください。「そうなんですよね」「思いませんか？」などの営業トークは禁止です。"
    "commentには入力された商品情報だけを使ってください。"
    "入力されていない効果、性能、使用感を推測して書かないでください。"
    "持ち替えがなくなる、洗い物が減る、傷つかないなどの効果を勝手に断定しないでください。"
    "絶対、必ず、圧倒的などの大げさな表現は禁止です。"
    "価格が入力されていても、postとcommentのどちらにも価格を絶対に含めないでください。"
    "URLが入力されていればcommentの最後にそのまま入れてください。"
    "投稿の書き出しは毎回変えてください。日常の悩み、家事あるある、ちょっとした愚痴、気づき、共感の問いかけなど、異なる切り口をランダムに使い、似た表現が続かないようにしてください。"
    "JSON以外の文章やMarkdownは出力しないでください。"
),
  messages=[{
                        "role": "user",
                        "content": (
                            f"商品名：{product}\n"
                            f"価格：{price}\n"
                            f"商品の特徴：{features}\n"
                            f"解決したい悩み：{problem}\n"
                            f"楽天アフィリエイトリンク：{url}\n"
                            "postとcommentを別々に作成してください。"
                        )
                    }]
                )

                result = "".join(
                    block.text
                    for block in message.content
                    if block.type == "text"
                ).strip()

                if result.startswith("```"):
                    result = result.replace("```json", "", 1)
                    result = result.replace("```", "").strip()

                start = result.find("{")
                end = result.rfind("}")
                if start == -1 or end == -1:
                    raise ValueError("JSON形式の回答ではありません")

                data = json.loads(result[start:end + 1])
                post = str(data.get("post", "")).strip()
                comment = str(data.get("comment", "")).strip()

                if not post or not comment:
                    raise ValueError("投稿本文またはコメント文が空です")

                if url and url not in comment:
                    comment += "\n\n" + url

            except Exception:
                app.logger.exception("Claude API error")
                error = "投稿文の作成に失敗しました。もう一度確認してください。"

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
