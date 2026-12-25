# -*- coding: utf-8 -*-
#
# py12306 Docker 部署配置模板
# 复制为同目录下的 env.py 后按实际情况修改；保存后程序会自动热加载。
# env.py 和 data/ 已被 .gitignore 忽略，请勿提交真实账号、Cookie 或个人行程。

# 12306 账号：默认扫码登录；填写其他 type 可按上游说明使用账号密码登录。
USER_ACCOUNTS = [
    {
        'key': 0,
        'user_name': 'qr_login',
        'password': '',
        'type': 'qr'
    },
    # {
    #     'key': 'password_login',
    #     'user_name': '你的12306账号',
    #     'password': '你的12306密码',
    #     'type': ''
    # }
]

# 查询间隔（秒）：每个任务中每个日期的查询间隔，实际为间隔的一半到间隔之间的随机值。
QUERY_INTERVAL = 1

# 网络请求重试次数。
REQUEST_MAX_RETRY = 5

# 用户心跳检测间隔（秒）。
USER_HEARTBEAT_INTERVAL = 120

# 多线程查询（0 关闭，1 开启）。
QUERY_JOB_THREAD_ENABLED = 0

# 下单冷却间隔（秒）：一次下单尝试后至少等待这么久才再次提交，避免重复订单。
ORDER_ATTEMPT_INTERVAL = 10

# 车票排序优先级，按列表顺序依次比较；空列表表示保持 12306 原始顺序。
# 可用键：
#   price                当前配置坐席中第一个有票坐席的实际票价（升序）
#   left_time            出发时间（升序）
#   arrive_time          到达时间（升序，跨天到达会正确计算）
#   arrive_before:HH:MM  早于该时刻到达的车次分在第一组，其余分在第二组
# 示例：先排 16:00 前到达的车次，再按票价，最后按出发时间。
# TICKET_SORT = ['arrive_before:16:00', 'price', 'left_time']
TICKET_SORT = []

# 打码平台：免费打码 free；若快 ruokuai 需填写账号；本地打码 user 需填写 API 地址。
AUTO_CODE_PLATFORM = 'free'
API_USER_CODE_QCR_API = ''
AUTO_CODE_ACCOUNT = {
    'user': 'your user name',
    'pwd': 'your password'
}

# 语音验证码（默认关闭，按需开启并填写阿里云市场 APPCODE）。
NOTIFICATION_BY_VOICE_CODE = 0
NOTIFICATION_VOICE_CODE_TYPE = 'dingxin'
NOTIFICATION_API_APP_CODE = 'your app code'
NOTIFICATION_VOICE_CODE_PHONE = 'your phone'

# 钉钉通知。
DINGTALK_ENABLED = 0
DINGTALK_WEBHOOK = 'https://oapi.dingtalk.com/robot/send?access_token=your token'

# Telegram 通知。
TELEGRAM_ENABLED = 0
TELEGRAM_BOT_API_URL = 'https://tgbot.lbyczf.com/sendMessage/:your_token'

# ServerChan / PushBear 微信推送。
SERVERCHAN_ENABLED = 0
SERVERCHAN_KEY = ''
PUSHBEAR_ENABLED = 0
PUSHBEAR_KEY = ''

# Bark 推送到 iOS。
BARK_ENABLED = 0
BARK_PUSH_URL = 'https://api.day.app/:your_token'

# 运行数据目录：Docker 中写入 /data，对应宿主机 deploy/data/。
OUT_PUT_LOG_TO_FILE_ENABLED = 1
OUT_PUT_LOG_TO_FILE_PATH = '/data/12306.log'
RUNTIME_DIR = '/data/'
QUERY_DATA_DIR = '/data/query/'
USER_DATA_DIR = '/data/user/'
USER_PASSENGERS_FILE = '/data/user/%s_passengers.json'

# 分布式集群（单机部署保持关闭）。
CLUSTER_ENABLED = 0
NODE_IS_MASTER = 1
NODE_SLAVE_CAN_BE_MASTER = 1
NODE_NAME = 'master'
REDIS_HOST = 'localhost'
REDIS_PORT = '6379'
REDIS_PASSWORD = ''

# 邮箱配置。只有 EMAIL_ENABLED = 1 时才会发送登录二维码等邮件。
EMAIL_ENABLED = 0
EMAIL_SENDER = 'sender@example.com'
EMAIL_RECEIVER = 'receiver@example.com'
EMAIL_SERVER_HOST = 'localhost'
EMAIL_SERVER_USER = ''
EMAIL_SERVER_PASSWORD = ''

# Web 管理页面。部署后请立即把示例密码改成自己的强密码。
WEB_ENABLE = 1
WEB_USER = {
    'username': 'admin',
    'password': 'change-me'
}
WEB_PORT = 8008

# CDN 查询。
CDN_ENABLED = 0
CDN_CHECK_TIME_OUT = 1

# 可选：直接使用浏览器中的 RAIL_EXPIRATION / RAIL_DEVICEID。
# 启用后不再请求官方设备 ID 接口；从浏览器开发者工具复制 Cookie 值填入。
CACHE_RAIL_ID_ENABLED = 0
RAIL_EXPIRATION = ''
RAIL_DEVICEID = ''

# 查询任务。填写真实出发日期（须在 12306 当前预售期内）、车站、乘车人姓名后启用。
# members 中的姓名必须与 12306 账号中的乘车人一致；姓名前加 * 表示学生购买成人票。
# 下面的示例均为占位内容，默认不启用任何查票/下单任务。
QUERY_JOBS = [
    # {
    #     'job_name': '示例：北京 -> 上海',
    #     'account_key': 0,
    #     'left_dates': ['2099-01-01'],
    #     'stations': {
    #         'left': '北京',
    #         'arrive': '上海',
    #     },
    #     'members': ['乘车人姓名'],
    #     'allow_less_member': 0,
    #     'seats': ['二等座'],
    #     'train_numbers': [],
    #     'except_train_numbers': [],
    #     'period': {
    #         'from': '00:00',
    #         'to': '24:00'
    #     }
    # }
]
