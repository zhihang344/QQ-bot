"""查询天气信息（使用和风天气免费 API，需要 API Host）"""
import httpx
from datetime import datetime, date
from config import WeatherConfig


async def check_weather(city: str, date_str: str = "") -> str:
    """查询指定城市的天气，支持实时天气和未来天气预报"""
    api_key = WeatherConfig.API_KEY
    api_host = WeatherConfig.API_HOST

    if not api_key or api_key == "your_weather_api_key_here":
        return (
            "天气查询需要配置和风天气 API。\n"
            "1. 访问 https://dev.qweather.com/ 注册\n"
            "2. 在控制台获取 API Key 和 API Host\n"
            "3. 将 WEATHER_API_KEY 和 WEATHER_API_HOST 填入 .env\n"
            "4. 重启 Bot"
        )

    is_forecast = _is_future_date(date_str)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # 查城市 ID（用 API Host 替代旧 geoapi.qweather.com）
            geo_url = f"https://{api_host}/geo/v2/city/lookup"
            geo_resp = await client.get(geo_url, params={
                "location": city, "key": api_key
            })
            if geo_resp.status_code != 200:
                return (
                    f"天气 API 请求失败 (HTTP {geo_resp.status_code})。\n"
                    f"可能原因：WEATHER_API_HOST 配置有误。\n"
                    f"当前 API Host: {api_host}\n"
                    f"请登录 dev.qweather.com 控制台获取你的个人 API Host，"
                    f"然后更新 .env 中的 WEATHER_API_HOST"
                )
            geo_data = geo_resp.json()
            if geo_data.get("code") != "200" or not geo_data.get("location"):
                return f"未找到城市「{city}」，请确认城市名称是否正确（code={geo_data.get('code')}）"

            city_id = geo_data["location"][0]["id"]
            city_name = geo_data["location"][0]["name"]

            if is_forecast:
                label = date_str or "明天"
                return await _forecast(client, api_host, city_id, city_name, label, api_key)
            else:
                return await _now(client, api_host, city_id, city_name, api_key)
    except Exception as e:
        return f"天气查询失败: {e}"


async def _now(client, api_host: str, city_id: str, city_name: str, api_key: str) -> str:
    url = f"https://{api_host}/v7/weather/now"
    resp = await client.get(url, params={"location": city_id, "key": api_key})
    data = resp.json()
    if data.get("code") != "200":
        return f"获取「{city_name}」天气失败 (code={data.get('code')})"

    now = data["now"]
    return (
        f"「{city_name}」当前天气：\n"
        f"  天气: {now.get('text', '未知')}\n"
        f"  温度: {now.get('temp', '?')}°C\n"
        f"  体感温度: {now.get('feelsLike', '?')}°C\n"
        f"  湿度: {now.get('humidity', '?')}%\n"
        f"  风向: {now.get('windDir', '?')} 风力: {now.get('windScale', '?')}级\n"
        f"  能见度: {now.get('vis', '?')}km"
    )


async def _forecast(client, api_host: str, city_id: str, city_name: str,
                    label: str, api_key: str) -> str:
    url = f"https://{api_host}/v7/weather/7d"
    resp = await client.get(url, params={"location": city_id, "key": api_key})
    data = resp.json()
    if data.get("code") != "200":
        return f"获取「{city_name}」预报失败 (code={data.get('code')})"

    target = _parse_target_date(label)
    today = date.today()

    for day in data.get("daily", []):
        fx_date = day.get("fxDate", "")
        try:
            d = datetime.strptime(fx_date, "%Y-%m-%d").date()
        except ValueError:
            continue
        if target and d == target:
            return _format_forecast(city_name, fx_date, day)
        if not target and d > today:
            return _format_forecast(city_name, fx_date, day)

    return f"未找到「{city_name}」{label}的天气预报数据"


def _format_forecast(city_name: str, fx_date: str, day: dict) -> str:
    return (
        f"「{city_name}」{fx_date} 天气预报：\n"
        f"  白天: {day.get('textDay', '?')}  夜间: {day.get('textNight', '?')}\n"
        f"  最高温: {day.get('tempMax', '?')}°C  最低温: {day.get('tempMin', '?')}°C\n"
        f"  湿度: {day.get('humidity', '?')}%\n"
        f"  风向: {day.get('windDirDay', '?')} 风力: {day.get('windScaleDay', '?')}级\n"
        f"  降水概率: {day.get('precip', '?')}%"
    )


def _is_future_date(s: str) -> bool:
    if not s:
        return False
    for kw in ("今天", "今日", "现在", "当前"):
        if kw in s:
            return False
    return True


def _parse_target_date(s: str) -> date | None:
    today = date.today()
    if not s:
        return None
    if "明天" in s:
        return today.replace(day=today.day + 1) if today.day < 28 else today
    if "后天" in s:
        return today.replace(day=today.day + 2) if today.day < 27 else today
    for fmt in ("%Y-%m-%d", "%m月%d日", "%m-%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None
