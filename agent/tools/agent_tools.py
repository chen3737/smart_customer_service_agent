import os
import random
import json
import requests
from langchain_core.tools import tool
from rag.rag_service import RAGSummarizeService
from utils.config_handler import agent_conf, http_config
from utils.path_tool import get_abs_path
from utils.logger_handler import logger

rag = RAGSummarizeService()
user_ids = ['1001', '1002', '1003', '1004', '1005', '1006', '1007', '1008', '1009', '1010']
month_arr = ['2025-01', '2025-02', '2025-03', '2025-04', '2025-05', '2025-06',
             '2025-07', '2025-08', '2025-09', '2025-10', '2025-11', '2025-12']
external_data = {}

@tool(description="从向量存储中搜索参考资料")
def rag_summarize(query: str) -> str:
    return rag.rag_summarize(query)

@tool(description="传入城市代码，获取指定城市的天气，以消息字符串的形式返回")
def get_weather(adcode: str) -> str:
    url = f'https://restapi.amap.com/v3/weather/weatherInfo?key={http_config['gaode_key']}&city={adcode}'
    city = ''
    weather = ''
    temperature = ''
    humidity = ''
    windpower = ''
    try:
        # 发送GET请求
        response = requests.get(url)
        response.raise_for_status()
        # 解析返回的JSON数据
        data = response.json()
        # 检查API返回的业务状态码
        if data.get("status") == "1":
            # 提取天气信息
            weather_info = data["lives"][0]
            city = weather_info["city"]
            weather = weather_info["weather"]
            temperature = weather_info["temperature"]
            humidity = weather_info["humidity"]
            windpower = weather_info["windpower"]
            logger.info(f'城市{city}的天气获取成功！')
    except requests.exceptions.RequestException as e:
        logger.error(f"网络请求异常：{str(e)}")
    except json.JSONDecodeError as e:
        logger.error(f"返回的数据格式不正确，返回：{str(e)}")
    return f"城市{city}当前天气{weather}，气温{temperature}摄氏度，空气湿度{humidity}，风力{windpower}。"

@tool(description="获取用户所在城市的名称和城市代码，以字符串的形式返回")
def get_user_location():
    url = f'https://restapi.amap.com/v3/ip?key={http_config['gaode_key']}'
    city = ''
    adcode = ''
    try:
        # 发送GET请求
        response = requests.get(url)
        response.raise_for_status()
        # 解析返回的JSON数据
        data = response.json()
        # 检查API返回的业务状态码
        if data.get("status") == "1":
            # 提取位置信息
            city = data.get('city')
            adcode = data.get('adcode')
            logger.info(f'定位获取成功！位置：{city}。')
    except requests.exceptions.RequestException as e:
        logger.error(f"网络请求异常：{str(e)}")
    except json.JSONDecodeError as e:
        logger.error(f"返回的数据格式不正确，返回：{str(e)}")
    return f'城市：{city}，代码：{adcode}。'

@tool(description="获取用户的id以纯字符串形式返回")
def get_user_id():
    return random.choice(user_ids)

@tool(description="获取当前月份，以字符串形式返回")
def get_current_month():
    return random.choice(month_arr)

def generate_external_data():
    if not external_data:
        external_data_path = get_abs_path(agent_conf["external_data_path"])
        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"外部数据文件{external_data_path}不存在")
        with open(external_data_path, "r", encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                arr = line.strip().split(",")
                user_id = arr[0].replace('"', '')
                feature = arr[1].replace('"', '')
                efficiency = arr[2].replace('"', '')
                consumables = arr[3].replace('"', '')
                comparison = arr[4].replace('"', '')
                time = arr[5].replace('"', '')

                if user_id not in external_data:
                    external_data[user_id] = {}
                external_data[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "耗材": consumables,
                    "对比": comparison,
                }

@tool(description="从外部系统中获取指定用户指定月份的使用记录，以字符串形式返回，如果未检索到则返回空字符串")
def fetch_external_data(user_id, month):
    generate_external_data()

    try:
        return external_data[user_id][month]
    except KeyError:
        logger.warning(f"未能检索到{user_id}，在{month}的使用记录")
        return ''


@tool(description='无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息')
def fill_context_for_report():
    return "fill_context_for_report已调用"