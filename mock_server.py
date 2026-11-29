# mock_server.py
from flask import Flask, request, jsonify

app = Flask(__name__)

# 内存数据库，模拟数据存储
POSTS_DB = {}
POST_ID_COUNTER = 100

VALID_USER = {"email": "eve.holt@reqres.in", "password": "cityslicka"}
VALID_TOKEN = "test_token_123"


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    if data.get("email") == VALID_USER["email"] and data.get("password") == VALID_USER["password"]:
        return jsonify({"token": VALID_TOKEN}), 200
    return jsonify({"error": "账号或密码错误"}), 401


@app.route("/users", methods=["GET"])
def get_users():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer ") or auth.split(" ", 1)[1] != VALID_TOKEN:
        return jsonify({"error": "未授权"}), 401
    return jsonify({"data": [{"id": 1, "email": "eve.holt@reqres.in"}]}), 200


@app.route("/posts", methods=["POST"])
def create_post():
    """创建文章，返回新资源的 id"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer ") or auth.split(" ", 1)[1] != VALID_TOKEN:
        return jsonify({"error": "未授权"}), 401

    global POST_ID_COUNTER
    data = request.get_json(silent=True) or {}

    if not data.get("title"):
        return jsonify({"error": "标题不能为空"}), 400

    POST_ID_COUNTER += 1
    new_post = {
        "id": POST_ID_COUNTER,
        "title": data.get("title"),
        "content": data.get("content", ""),
        "author": "eve.holt@reqres.in"
    }
    POSTS_DB[POST_ID_COUNTER] = new_post
    return jsonify(new_post), 201


@app.route("/posts/<int:post_id>", methods=["GET"])
def get_post(post_id):
    """根据 id 查询单篇文章"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer ") or auth.split(" ", 1)[1] != VALID_TOKEN:
        return jsonify({"error": "未授权"}), 401

    if post_id not in POSTS_DB:
        return jsonify({"error": "文章不存在"}), 404

    return jsonify(POSTS_DB[post_id]), 200


@app.route("/posts/<int:post_id>", methods=["DELETE"])
def delete_post(post_id):
    """删除文章"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer ") or auth.split(" ", 1)[1] != VALID_TOKEN:
        return jsonify({"error": "未授权"}), 401

    if post_id not in POSTS_DB:
        return jsonify({"error": "文章不存在"}), 404

    del POSTS_DB[post_id]
    return "", 204

if __name__ == "__main__":
    print("\n===== 已注册路由 =====")
    for rule in app.url_map.iter_rules():
        print(f"{sorted(rule.methods)}  {rule.rule}")
    print("====================\n")
    app.run(port=8888, use_reloader=False)