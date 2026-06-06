-- 文件作用：
-- SQLite 快速演示初始化脚本。
-- 运行 app.py 时会自动执行本脚本，不需要手动安装数据库。

DROP TABLE IF EXISTS operation_logs;
DROP TABLE IF EXISTS permissions;
DROP TABLE IF EXISTS devices;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    permission_code TEXT NOT NULL,
    permission_name TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_name TEXT NOT NULL,
    device_type TEXT NOT NULL,
    ip_address TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE operation_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    operation TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO users (id, username, password, role) VALUES
(1, 'admin', 'admin123', 'admin'),
(2, 'viewer', 'viewer123', 'viewer');

INSERT INTO permissions (user_id, permission_code, permission_name) VALUES
(1, 'user:add', '新增用户'),
(1, 'user:delete', '删除用户'),
(1, 'device:view', '查看设备'),
(1, 'log:view', '查看日志'),
(2, 'device:view', '查看设备');

INSERT INTO devices (id, device_name, device_type, ip_address, status) VALUES
(1, 'H3C-Switch-01', 'switch', '192.168.1.10', 'online'),
(2, 'H3C-Router-01', 'router', '192.168.1.1', 'offline'),
(3, 'H3C-Firewall-01', 'firewall', '192.168.1.254', 'online');

INSERT INTO operation_logs (username, operation) VALUES
('admin', '初始化系统数据'),
('admin', '查询设备列表');
