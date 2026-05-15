"""规划从 SUSTech 到目的地的交通路线（使用高德地图 API）"""
import httpx
from config import AmapConfig


ORIGIN = "南方科技大学"  # 默认起点


async def plan_route(origin: str = ORIGIN, destination: str = "故宫") -> str:
    """规划公共交通路线，默认从 SUSTech 出发"""
    api_key = AmapConfig.API_KEY
    if not api_key or api_key == "your_amap_api_key_here":
        return (
            "路线规划需要配置高德地图 API Key。\n"
            "1. 访问 https://lbs.amap.com/ 注册（免费）\n"
            "2. 创建应用 → 添加 Web服务 API Key\n"
            "3. 将 API Key 填入 .env 文件 AMAP_API_KEY\n"
            "4. 重启 Bot 后即可查询路线\n"
            f"\n你也可以在高德地图中直接搜索「{origin} → {destination}」"
        )

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # 地理编码：把地名转为经纬度
            geo_url = "https://restapi.amap.com/v3/geocode/geo"
            origin_resp = await client.get(geo_url, params={
                "key": api_key, "address": origin, "city": "深圳"
            })
            dest_resp = await client.get(geo_url, params={
                "key": api_key, "address": destination, "city": "北京"
            })

            o_data = origin_resp.json()
            d_data = dest_resp.json()

            if not o_data.get("geocodes") or not d_data.get("geocodes"):
                return "无法定位起点或终点，请检查地址是否正确"

            o_loc = o_data["geocodes"][0]["location"]
            d_loc = d_data["geocodes"][0]["location"]
            o_name = o_data["geocodes"][0]["formatted_address"]
            d_name = d_data["geocodes"][0]["formatted_address"]

            # 公交路线规划
            route_url = "https://restapi.amap.com/v3/direction/transit/integrated"
            route_resp = await client.get(route_url, params={
                "key": api_key,
                "origin": o_loc,
                "destination": d_loc,
                "city1": "深圳",
                "city2": "北京",
                "strategy": 0,
            })
            r_data = route_resp.json()

            if r_data.get("status") != "1" or not r_data.get("route", {}).get("transits"):
                return f"未找到从「{o_name}」到「{d_name}」的公交路线"

            transit = r_data["route"]["transits"][0]
            cost = transit.get("cost", "未知")
            duration = int(transit.get("duration", 0))
            distance = transit.get("distance", "未知")
            walking = transit.get("walking_distance", "未知")

            hours = duration // 3600
            mins = (duration % 3600) // 60

            lines = [f"从「{o_name}」到「{d_name}」的推荐路线：\n"]
            lines.append(f"总耗时: {hours}小时{mins}分钟  总费用: 约{cost}元  步行: {walking}米\n")

            for i, seg in enumerate(transit.get("segments", []), 1):
                bus = seg.get("bus", {})
                walking_seg = seg.get("walking", {})
                if bus and bus.get("buslines"):
                    bl = bus["buslines"][0]
                    lines.append(
                        f"{i}. {bl.get('type', '公交')} {bl.get('name', '')} "
                        f"({bl.get('departure_stop', {}).get('name', '?')} → "
                        f"{bl.get('arrival_stop', {}).get('name', '?')}) "
                        f"约{bl.get('duration', '?')}分钟 {bl.get('via_num', 0)}站"
                    )
                if walking_seg:
                    lines.append(f"   步行 {walking_seg.get('distance', '?')}米")

            return "\n".join(lines)[:2000]
    except Exception as e:
        return f"路线规划失败: {e}"
