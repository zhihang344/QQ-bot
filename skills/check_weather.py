"""查询天气信息（使用和风天气免费 API）"""
import httpx
from config import WeatherConfig


async def check_weather(city: str) -> str:
    """查询指定城市的实时天气"""
    api_key = WeatherConfig.API_KEY
    if not api_key or api_key == "your_weather_api_key_here":
        # 降级：返回提示
        return (
            f"天气查询需要配置和风天气 API Key。\n"
            f"1. 访问 https://dev.qweather.com/ 注册（免费）\n"
            f"2. 获取 API Key 填入 .env 文件的 WEATHER_API_KEY\n"
            f"3. 重启 Bot 即可查询「{city}」的天气\n"
            f"\n你也可以在 https://www.qweather.com/ 直接搜索「{city}」天气"
        )

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # 先查城市 ID
            geo_url = "https://geoapi.qweather.com/v2/city/lookup"
            geo_resp = await client.get(geo_url, params={
                "location": city, "key": api_key
            })
            geo_data = geo_resp.json()
            if geo_data.get("code") != "200" or not geo_data.get("location"):
                return f"未找到城市「{city}」，请确认城市名称是否正确"

            city_id = geo_data["location"][0]["id"]
            city_name = geo_data["location"][0]["name"]

            # 查实时天气
            weather_url = "https://devapi.qweather.com/v7/weather/now"
            w_resp = await client.get(weather_url, params={
                "location": city_id, "key": api_key
            })
            w_data = w_resp.json()
            if w_data.get("code") != "200":
                return f"获取「{city_name}」天气失败: {w_data.get('code')}"

            now = w_data["now"]
            return (
                f"「{city_name}」当前天气：\n"
                f"  天气: {now.get('text', '未知')}\n"
                f"  温度: {now.get('temp', '?')}°C\n"
                f"  体感温度: {now.get('feelsLike', '?')}°C\n"
                f"  湿度: {now.get('humidity', '?')}%\n"
                f"  风向: {now.get('windDir', '?')} 风力: {now.get('windScale', '?')}级\n"
                f"  能见度: {now.get('vis', '?')}km"
            )
    except Exception as e:
        return f"天气查询失败: {e}"
