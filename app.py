"""
文件作用：
使用 Flask 模拟“网络设备管理平台”的后端接口，作为接口自动化测试的被测系统。

说明：
这里不连接真实网络设备，只用数据库中的模拟数据完成登录、用户管理、权限查询、设备查询和日志查询。
"""

from functools import wraps

from flask import Flask, jsonify, request

from common.db_util import DBUtil
from common.log_util import get_logger

app = Flask(__name__)
logger = get_logger(__name__)
db = DBUtil()

# 简单 token 存储。真实项目可能使用 JWT 或 Redis；本项目为学习演示，使用内存 set 即可。
VALID_TOKENS = set()


def success(data=None, message: str = "success"):
    """
    作用：统一成功响应格式。
    输入：
        data：接口返回数据。
        message：响应提示。
    输出：
        Flask JSON 响应。
    """
    return jsonify({"code": 0, "message": message, "data": data})


def fail(code: int, message: str, http_status: int = 200):
    """
    作用：统一失败响应格式。
    输入：
        code：业务错误码。
        message：错误信息。
        http_status：HTTP 状态码。
    输出：
        Flask JSON 响应和 HTTP 状态码。
    """
    return jsonify({"code": code, "message": message, "data": None}), http_status


def require_token(func):
    """
    作用：登录鉴权装饰器。
    输入：
        func：被保护的接口函数。
    输出：
        包装后的接口函数。
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        # 接口测试中常见写法：Authorization: Bearer xxxxxx
        auth_header = request.headers.get("Authorization", "")
        token = auth_header.replace("Bearer ", "", 1) if auth_header.startswith("Bearer ") else ""

        if not token or token not in VALID_TOKENS:
            logger.warning("Token 校验失败，请求头：%s", dict(request.headers))
            return fail(401, "token missing or invalid", 401)

        return func(*args, **kwargs)

    return wrapper


def add_operation_log(username: str, operation: str) -> None:
    """
    作用：写入操作日志。
    输入：
        username：操作人。
        operation：操作内容。
    输出：无。
    """
    db.execute(
        "INSERT INTO operation_logs (username, operation) VALUES (?, ?)",
        (username, operation),
    )


@app.route("/api/login", methods=["POST"])
def login():
    """
    作用：登录接口。
    输入：
        JSON：{"username": "admin", "password": "admin123"}。
    输出：
        登录成功返回 token；失败返回错误 code。
    """
    body = request.get_json(silent=True) or {}
    username = body.get("username")
    password = body.get("password")

    if not username or not password:
        return fail(1002, "username and password can not be empty")

    user = db.query_one(
        "SELECT id, username, role FROM users WHERE username = ? AND password = ?",
        (username, password),
    )

    if not user:
        return fail(1001, "username or password error")

    token = f"token-{username}"
    VALID_TOKENS.add(token)
    add_operation_log(username, "用户登录")

    return success(
        {
            "token": token,
            "user_id": user["id"],
            "username": user["username"],
            "role": user["role"],
        },
        "login success",
    )


@app.route("/api/users", methods=["GET"])
@require_token
def get_users():
    """
    作用：查询用户列表。
    输入：无。
    输出：用户列表。
    """
    users = db.query_all("SELECT id, username, role, created_at FROM users ORDER BY id")
    add_operation_log("admin", "查询用户列表")
    return success(users)


@app.route("/api/users", methods=["POST"])
@require_token
def create_user():
    """
    作用：新增用户。
    输入：
        JSON：{"username": "...", "password": "...", "role": "..."}。
    输出：
        新增成功后的用户信息。
    """
    body = request.get_json(silent=True) or {}
    username = body.get("username")
    password = body.get("password")
    role = body.get("role", "viewer")

    if not username or not password:
        return fail(2001, "username and password can not be empty")

    exists = db.query_one("SELECT id FROM users WHERE username = ?", (username,))
    if exists:
        return fail(2002, "username already exists")

    db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        (username, password, role),
    )
    user = db.query_one("SELECT id, username, role FROM users WHERE username = ?", (username,))
    add_operation_log("admin", f"新增用户 {username}")
    return success(user, "create user success")


@app.route("/api/users/<int:user_id>", methods=["PUT"])
@require_token
def update_user(user_id: int):
    """
    作用：修改用户。
    输入：
        user_id：路径参数。
        JSON：可包含 username、password、role。
    输出：
        修改后的用户信息。
    """
    body = request.get_json(silent=True) or {}
    user = db.query_one("SELECT id FROM users WHERE id = ?", (user_id,))
    if not user:
        return fail(2003, "user not found", 404)

    username = body.get("username")
    password = body.get("password")
    role = body.get("role")

    if not username or not password or not role:
        return fail(2004, "username password role can not be empty")

    db.execute(
        "UPDATE users SET username = ?, password = ?, role = ? WHERE id = ?",
        (username, password, role, user_id),
    )
    updated_user = db.query_one("SELECT id, username, role FROM users WHERE id = ?", (user_id,))
    add_operation_log("admin", f"修改用户 {user_id}")
    return success(updated_user, "update user success")


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
@require_token
def delete_user(user_id: int):
    """
    作用：删除用户。
    输入：
        user_id：路径参数。
    输出：
        删除结果。
    """
    user = db.query_one("SELECT id, username FROM users WHERE id = ?", (user_id,))
    if not user:
        return fail(2003, "user not found", 404)

    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    add_operation_log("admin", f"删除用户 {user['username']}")
    return success({"deleted_user_id": user_id}, "delete user success")


@app.route("/api/permissions/<int:user_id>", methods=["GET"])
@require_token
def get_permissions(user_id: int):
    """
    作用：查询指定用户权限。
    输入：
        user_id：用户 id。
    输出：
        权限列表。
    """
    permissions = db.query_all(
        """
        SELECT permission_code, permission_name
        FROM permissions
        WHERE user_id = ?
        ORDER BY id
        """,
        (user_id,),
    )
    add_operation_log("admin", f"查询用户 {user_id} 权限")
    return success({"user_id": user_id, "permissions": permissions})


@app.route("/api/devices", methods=["GET"])
@require_token
def get_devices():
    """
    作用：查询设备列表。
    输入：无。
    输出：设备列表。
    """
    devices = db.query_all("SELECT id, device_name, device_type, ip_address, status FROM devices ORDER BY id")
    add_operation_log("admin", "查询设备列表")
    return success(devices)


@app.route("/api/devices/<int:device_id>/status", methods=["GET"])
@require_token
def get_device_status(device_id: int):
    """
    作用：查询单台设备状态。
    输入：
        device_id：设备 id。
    输出：
        设备状态。
    """
    device = db.query_one(
        "SELECT id, device_name, status FROM devices WHERE id = ?",
        (device_id,),
    )
    if not device:
        return fail(3001, "device not found", 404)

    add_operation_log("admin", f"查询设备 {device_id} 状态")
    return success(device)


@app.route("/api/logs", methods=["GET"])
@require_token
def get_logs():
    """
    作用：查询操作日志。
    输入：无。
    输出：操作日志列表。
    """
    logs = db.query_all("SELECT id, username, operation, created_at FROM operation_logs ORDER BY id DESC")
    return success(logs)


if __name__ == "__main__":
    # 本地演示时自动初始化 SQLite，避免用户手动建表。
    if db.db_type == "sqlite":
        db.init_sqlite_db()

    app.run(host="127.0.0.1", port=5000, debug=False)
