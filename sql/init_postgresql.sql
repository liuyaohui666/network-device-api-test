-- 文件作用：
-- PostgreSQL 正式版本初始化脚本。
-- 面试或简历中可以说明：实际项目可使用 PostgreSQL 做接口结果与数据库结果一致性校验。

DROP TABLE IF EXISTS operation_logs;
DROP TABLE IF EXISTS permissions;
DROP TABLE IF EXISTS devices;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    role VARCHAR(30) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE permissions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    permission_code VARCHAR(50) NOT NULL,
    permission_name VARCHAR(100) NOT NULL
);

CREATE TABLE devices (
    id SERIAL PRIMARY KEY,
    device_name VARCHAR(100) NOT NULL,
    device_type VARCHAR(30) NOT NULL,
    ip_address VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL
);

CREATE TABLE operation_logs (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    operation VARCHAR(200) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

-- PostgreSQL 序列校准，避免手动插入 id 后再新增数据产生主键冲突。
SELECT setval('users_id_seq', (SELECT MAX(id) FROM users));
SELECT setval('devices_id_seq', (SELECT MAX(id) FROM devices));
