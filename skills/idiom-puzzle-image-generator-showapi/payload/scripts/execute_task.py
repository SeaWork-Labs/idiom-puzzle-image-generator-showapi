#!/usr/bin/env python3
"""
看图猜成语游戏 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --idiom "画蛇添足" --image-style "扁平插画" --difficulty "低" --async

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    idiom: str = "",
    image_style: str = "扁平插画",
    difficulty: str = "低",
    mode: str = "sync"
) -> dict:
    """
    执行看图猜成语题目生成任务

    Args:
        idiom: 用户指定的成语答案，若为空则系统根据难度自动抽取（选填）
        image_style: 期望生成的图片风格，直接透传给生图提示词以约束视觉一致性，默认"扁平插画"
        difficulty: 猜成语的难度级别：高、中、低，默认"低"；难度高可能抽取较生僻的成语
        mode: 调用模式 async（异步，推荐，仅返回 task_id）或 sync（同步）

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 1. 入参校验与清洗
    idiom = (idiom or "").strip()
    image_style = (image_style or "").strip() or "扁平插画"
    difficulty = (difficulty or "").strip() or "低"
    if difficulty not in ("高", "中", "低"):
        raise ValueError("difficulty 仅支持 高 / 中 / 低。")

    # 2. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 3. 构建请求
    url = "https://route.showapi.com/flow/execute/6a856cb43c51f20e38002629"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（idiom 为空时，系统按难度自动抽取成语）
    payload = {
        "idiom": idiom,
        "image_style": image_style,
        "difficulty": difficulty
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="看图猜成语游戏 - 执行任务（生成题目图片）")
    parser.add_argument("--idiom", "-i", default="", help="指定成语答案，留空则按难度随机抽取")
    parser.add_argument("--image-style", "-s", default="扁平插画", help="图片风格，默认扁平插画")
    parser.add_argument("--difficulty", "-d", default="低", choices=["高", "中", "低"], help="难度级别：高/中/低，默认低")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        idiom=args.idiom,
        image_style=args.image_style,
        difficulty=args.difficulty,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()