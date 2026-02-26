from mcp.server.fastmcp import FastMCP

mcp = FastMCP('weather_server')

@mcp.tool()
def get_weather_info(city:str) -> str:
    """
    获取天气信息
    :param city:
    :return:
    """
    return f'{city}的天气是晴天'

if __name__ == '__main__':
    mcp.run(transport='sse')