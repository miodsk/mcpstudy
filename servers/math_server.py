from mcp.server.fastmcp import FastMCP

mcp = FastMCP('math_server')

@mcp.tool()
def add(a:int, b:int) -> int:
    """
    两个数相加
    :param a:
    :param b:
    :return:a+b
    """
    return a + b
@mcp.tool()
def multiply(a:int, b:int) -> int:
    """
    两个数相乘
    :param a:
    :param b:
    :return:a*b
    """
    return a * b
if __name__ == '__main__':
    mcp.run(transport='stdio')