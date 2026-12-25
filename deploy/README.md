# py12306 本地 Docker 部署

本仓库基于 [pjialin/py12306](https://github.com/pjialin/py12306) 的 `master` 分支，整理了 Windows / Docker 本地部署所需的兼容性修复、Compose 配置和扫码登录辅助页面。

> 仅用于个人学习与正常购票，请遵守 12306 使用规则，不要高频请求。程序只负责提交订单，不会自动支付。

## 快速开始

前置条件：已安装 Docker Desktop，并支持 `docker compose` v2。

在仓库的 `deploy` 目录下执行：

```powershell
# 1. 创建本地配置（只需第一次执行）
Copy-Item config\env.example.py config\env.py

# 2. 编辑 config\env.py，至少修改 Web 密码和需要查询的任务

# 3. 构建并启动
docker compose up -d --build

# 4. 查看状态和日志
docker compose ps
docker compose logs -f py12306
```

- Web 管理页面：<http://127.0.0.1:8008>，账号密码为 `config/env.py` 中的 `WEB_USER`。
- 默认只监听 `127.0.0.1`，仅本机可访问。需要局域网访问时，把 `docker-compose.yml` 的端口映射改为 `"8008:8008"`，并先修改默认密码。
- `config/env.py` 是本地配置文件，已被 `.gitignore` 忽略。**不要**把真实账号、Cookie、乘车人信息或行程提交到 Git。

## 目录结构

```text
.
├── Dockerfile.deploy          # 部署镜像：Python 3.8 + 兼容依赖
├── requirements.deploy.txt    # 固定版本的兼容依赖
├── py12306/                   # 上游应用代码（含本仓库补丁）
└── deploy/
    ├── README.md              # 本说明
    ├── docker-compose.yml     # Compose 编排
    ├── qr.html                # 自动刷新登录二维码的本地页面
    ├── config/
    │   └── env.example.py     # 脱敏后的配置模板
    └── data/                  # 本地运行数据（日志、Cookie、二维码），不入库
```

## 登录 12306

默认使用扫码登录。程序运行且尚未登录时会不断刷新登录二维码，密码登录不保证可用。

- 打开 `deploy/qr.html`（本地文件即可，不需要联网），页面每 2 秒刷新显示 `deploy/data/user/qrcode/latest.png`。
- 也可以直接查看固定文件 `deploy/data/user/qrcode/latest.png`，或在 `docker compose logs -f py12306` 中查看二维码字符画。
- 二维码约 20 秒过期，程序会自动重新生成并覆盖 `latest.png`，旧二维码会被自动删除。
- 登录成功或二维码失效后 `latest.png` 会被清理；页面提示“当前没有二维码”通常表示已经登录成功或程序未运行。
- 登录 Cookie 和乘车人缓存保存在 `deploy/data/user/`，**不会**提交到仓库。

## 配置查票任务

编辑 `deploy/config/env.py`：

1. 按模板填写 `QUERY_JOBS` 的 `left_dates`、`stations`、`members`、`seats` 等字段。
2. `left_dates` 必须是 12306 当前预售期内的日期（通常约 15 天）。日期尚未开售时查询会失败；各车站起售时间不同，以 12306 App 的“起售时间”为准。
3. `members` 必须与 12306 账号中的乘车人姓名一致。学生票需要账号先完成学生优惠资质核验；在姓名前加 `*` 表示学生购买成人票。
4. `seats` 使用有效坐席名：`特等座`、`商务座`、`一等座`、`二等座`、`软卧`、`硬卧`、`动卧`、`软座`、`硬座`、`无座`。
5. `ORDER_ATTEMPT_INTERVAL` 是下单冷却间隔（秒），默认建议 10 秒，用于避免下单失败后连续提交订单。
6. 保存文件后程序会自动热加载；如果日志或 Web 中的任务信息没有更新，执行 `docker compose restart`。

### 车票排序 `TICKET_SORT`

按列表顺序依次比较，空列表表示保持 12306 原始返回顺序：

```python
TICKET_SORT = ['price', 'left_time']   # 先按实际票价升序，同价再按出发时间
TICKET_SORT = ['left_time', 'price']   # 先按出发时间升序，同出发时间再按票价
TICKET_SORT = ['arrive_time', 'price'] # 先按到达时间升序，再按票价
TICKET_SORT = ['arrive_before:16:00', 'price', 'left_time']
# 先排 16:00 前到达的车次（组内按票价、出发时间），其余车次同样按票价、出发时间
TICKET_SORT = []                       # 保持 12306 原始顺序
```

- `price`：取 `seats` 中第一个有票坐席的实际执行票价，数据来自 12306 余票行的 `yp_info_new`，不额外请求票价接口。
- `left_time`：出发时间升序。
- `arrive_time`：到达时间升序。到达时间按“出发时间 + 历时”计算，跨天到达不会被误判为更早。
- `arrive_before:HH:MM`：早于该时刻到达的车次分到第一组，其余分到第二组，可与 `price`、`left_time` 组合。

### 设备 ID / 浏览器 Cookie

上游原使用的 `12306-rail-id-v2.pjialin.com` 已下线，本仓库改用 12306 官方设备 ID 接口，并在请求失败时跳过而不是无限重试。若 12306 风控要求浏览器设备 Cookie，可从浏览器开发者工具复制 `RAIL_EXPIRATION` 和 `RAIL_DEVICEID`：

```python
CACHE_RAIL_ID_ENABLED = 1
RAIL_EXPIRATION = '...'
RAIL_DEVICEID = '...'
```

请勿把填入真实值的 `env.py` 提交到 Git。

## 常用命令

在仓库的 `deploy` 目录下执行：

```powershell
docker compose ps                  # 查看状态
docker compose logs -f py12306     # 实时日志
docker compose restart             # 重启
docker compose down                # 停止并删除容器
docker compose up -d               # 启动
docker compose up -d --build       # 重新构建并启动（代码或依赖变更后）
```

- 日志文件：`deploy/data/12306.log`。
- 拿到最终订单号后需在 30 分钟内在 12306 App 完成支付。
- 构建默认使用 `docker.1ms.run` 的 Python 3.8 镜像。如需切换到其他镜像源，可传 `--build-arg BASE_IMAGE=...`，或直接修改 `Dockerfile.deploy`。
- 依赖清单 `requirements.deploy.txt` 使用清华 PyPI 镜像；如网络环境不同，可删除其中的 `-i` 行或替换为合适的镜像。

## 本仓库包含的兼容性修复与改进

1. **依赖冲突**：上游 `requirements.txt` 中较新的 Flask 等依赖与旧代码不兼容。部署镜像改用 Python 3.8 和 `requirements.deploy.txt` 中的兼容版本。
2. **设备 ID 服务下线**：改为 12306 官方接口，失败时跳过、不递归；支持在配置中直接提供浏览器 Cookie。
3. **扫码邮件**：仅在 `EMAIL_ENABLED = 1` 时发送二维码邮件，避免未配置邮箱时刷错误日志。
4. **二维码显示**：固定输出到 `data/user/qrcode/latest.png`，自动清理旧二维码；新增 `qr.html` 自动刷新页面，登录成功或过期时删除 `latest.png`。
5. **确认订单页解析**：`ticketInfoForPassengerForm` 不是严格 JSON，增加对象字面量截取、`demjson3` 容错解析、重试和 HTTP/标题/原因日志；失败时把未脱敏的调试快照保存到本地 `data/user/order_debug/`。
6. **排队接口兼容**：新版 12306 可能不返回 `ticket` 字段，改为以 `op_2` 判断是否继续排队。
7. **下单保护**：增加异常捕获、下单冷却和最终订单号校验，避免异常时容器重启循环、连续提交订单或把“请求已受理”误报为下单成功。
8. **乘客缓存路径**：修正 `USER_PASSENGERS_FILE` 未跟随 `USER_DATA_DIR` 导致写入 `/code/runtime` 失败的问题。
9. **车票排序优先级**：新增 `TICKET_SORT`，支持实际执行票价、出发时间、到达时间和 `arrive_before:HH:MM` 的复合排序。

## 安全与隐私

- 仓库只包含代码和脱敏模板，不包含真实 12306 账号、密码、Cookie、乘车人信息、日志或订单数据。
- `.gitignore` 已忽略 `deploy/config/env.py` 和 `deploy/data/`。提交前请用 `git status` 确认暂存区没有运行数据。
- 请把模板中的示例 Web 密码改成自己的强密码。日志、调试快照和 Cookie 中可能含有敏感信息，不要上传。
- 如果曾在终端、截图或日志中暴露密码、Cookie 或订单号，请及时修改密码 / 退出登录使旧 Cookie 失效。

## 同步上游

```powershell
git fetch upstream
git log --oneline HEAD..upstream/master    # 查看上游新增提交
git merge upstream/master                  # 合并后需重新验证本仓库补丁
```

合并或更新上游代码后，请检查 `Dockerfile.deploy`、`requirements.deploy.txt`、`py12306/helpers/api.py`、`py12306/user/job.py`、`py12306/query/job.py` 等文件中的补丁是否仍存在。

## 许可

上游项目使用 Apache License 2.0，本仓库保留其 [LICENSE](../LICENSE) 与提交历史。
