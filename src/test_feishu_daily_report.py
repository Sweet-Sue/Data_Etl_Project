import base64
import hashlib
import hmac
import time
import os
from pathlib import Path

from dotenv import load_dotenv
from datetime import datetime
import requests


# ============================================================
# 1. 飞书机器人配置
# ============================================================

# 获取项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 加载项目根目录中的 .env 文件
load_dotenv(PROJECT_ROOT / ".env")


# 从环境变量读取飞书配置
WEBHOOK_URL = os.getenv("FEISHU_WEBHOOK_URL")
SIGN_SECRET = os.getenv("FEISHU_SIGN_SECRET")


# 检查配置是否成功读取
if not WEBHOOK_URL:
    raise RuntimeError(
        "未读取到 FEISHU_WEBHOOK_URL，"
        "请检查项目根目录中的 .env 文件。"
    )

if not SIGN_SECRET:
    raise RuntimeError(
        "未读取到 FEISHU_SIGN_SECRET，"
        "请检查项目根目录中的 .env 文件。"
    )


# ============================================================
# 2. 生成飞书签名
# ============================================================

def generate_sign(timestamp: int, secret: str) -> str:
    """
    根据飞书签名校验规则生成签名。

    参数：
        timestamp: 当前秒级时间戳
        secret: 飞书机器人签名密钥

    返回：
        Base64 编码后的签名字符串
    """

    string_to_sign = f"{timestamp}\n{secret}"

    hmac_code = hmac.new(
        string_to_sign.encode("utf-8"),
        msg=b"",
        digestmod=hashlib.sha256,
    ).digest()

    sign = base64.b64encode(hmac_code).decode("utf-8")

    return sign


# ============================================================
# 3. 构造经营日报卡片
# ============================================================

def build_daily_report_card() -> dict:
    """
    构造一张测试用的经营日报卡片。

    后续可以把这里的测试数据替换为：
    1. MySQL 查询结果
    2. Pandas 计算结果
    3. Excel 日报中的指标
    """

    report_date = datetime.now().strftime("%Y-%m-%d")

    # 当前先使用模拟数据测试
    sales_amount = 3286.00
    valid_order_count = 42
    average_order_value = 78.24
    refund_amount = 126.00

    meituan_sales = 2104.00
    eleme_sales = 1182.00

    sales_change = 12.60
    order_change = 8.30

    report_content = (
        f"**报告日期：** {report_date}\n\n"
        f"---\n"
        f"**核心经营指标**\n\n"
        f"💰 销售额：**¥{sales_amount:,.2f}**\n\n"
        f"📦 有效订单：**{valid_order_count:,} 单**\n\n"
        f"🧾 客单价：**¥{average_order_value:,.2f}**\n\n"
        f"↩️ 退款金额：**¥{refund_amount:,.2f}**\n\n"
        f"---\n"
        f"**平台表现**\n\n"
        f"美团销售额：¥{meituan_sales:,.2f}\n\n"
        f"饿了么销售额：¥{eleme_sales:,.2f}\n\n"
        f"---\n"
        f"**环比表现**\n\n"
        f"销售额较昨日：**{sales_change:+.1f}%**\n\n"
        f"订单量较昨日：**{order_change:+.1f}%**\n\n"
        f"---\n"
        f"✅ 本消息由本地 Python 程序自动发送。"
    )

    card = {
        "config": {
            "wide_screen_mode": True,
            "enable_forward": True,
        },
        "header": {
            "template": "blue",
            "title": {
                "tag": "plain_text",
                "content": f"门店经营日报测试｜{report_date}",
            },
        },
        "elements": [
            {
                "tag": "markdown",
                "content": report_content,
            }
        ],
    }

    return card


# ============================================================
# 4. 发送飞书消息
# ============================================================

def send_daily_report() -> None:
    """
    生成签名并发送经营日报卡片。
    """

    if "请替换" in WEBHOOK_URL:
        raise ValueError("请先把 WEBHOOK_URL 替换成真实的机器人地址。")

    if not SIGN_SECRET or "请替换" in SIGN_SECRET:
        raise ValueError("请先把 SIGN_SECRET 替换成真实的签名密钥。")

    # 飞书要求使用秒级时间戳
    timestamp = int(time.time())

    # 生成签名
    sign = generate_sign(
        timestamp=timestamp,
        secret=SIGN_SECRET,
    )

    # 构造完整请求体
    payload = {
        "timestamp": str(timestamp),
        "sign": sign,
        "msg_type": "interactive",
        "card": build_daily_report_card(),
    }

    headers = {
        "Content-Type": "application/json; charset=utf-8",
    }

    try:
        response = requests.post(
            url=WEBHOOK_URL,
            headers=headers,
            json=payload,
            timeout=15,
        )

        print(f"HTTP 状态码：{response.status_code}")
        print(f"飞书原始响应：{response.text}")

        # HTTP 请求本身失败
        response.raise_for_status()

        try:
            result = response.json()
        except ValueError as exc:
            raise RuntimeError(
                f"飞书返回的内容不是合法 JSON：{response.text}"
            ) from exc

        # 不同版本可能使用 code 或 StatusCode
        result_code = result.get(
            "code",
            result.get("StatusCode"),
        )

        if result_code not in (0, None):
            error_message = result.get(
                "msg",
                result.get("StatusMessage", "未知错误"),
            )

            raise RuntimeError(
                f"飞书消息发送失败，"
                f"错误码={result_code}，"
                f"错误信息={error_message}"
            )

        print("经营日报已经成功发送到飞书群。")

    except requests.Timeout as exc:
        raise RuntimeError("请求飞书接口超时，请检查网络。") from exc

    except requests.ConnectionError as exc:
        raise RuntimeError(
            "无法连接飞书接口，请检查网络或 Webhook 地址。"
        ) from exc

    except requests.RequestException as exc:
        raise RuntimeError(
            f"请求飞书接口时发生错误：{exc}"
        ) from exc


# ============================================================
# 5. 程序入口
# ============================================================

if __name__ == "__main__":
    send_daily_report()