# Python MCP 与 langchain_mcp_adapters 使用指南

## 一、MCP 简介

MCP（Model Context Protocol，模型上下文协议）是由 Anthropic 公司于 2024 年 11 月提出并开源的开放标准。它的设计目标是标准化大型语言模型（LLM）与外部工具和资源之间的通信方式，使 AI 模型能够以一致的方式与各种外部系统交互。

### 1.1 MCP 的核心特点

- **标准化通信接口**：定义了一套标准的通信格式和协议
- **客户端-服务器架构**：MCP 主机（AI 应用）与 MCP 服务器（数据/工具提供方）进行通信
- **可复用、模块化**：开发者可以构建可复用、模块化的连接器
- **社区驱动**：利用针对主流平台的预构建服务器，打造社区生态系统

### 1.2 MCP 的工作原理

MCP 可以类比为 AI 领域的"USB-C"接口：
- **MCP 客户端**：相当于服务员，负责接收 AI 模型的需求
- **MCP 服务器**：相当于厨师，负责执行具体任务并返回结果

## 二、Python mcp 包安装与使用

### 2.1 安装依赖

```bash
pip install mcp
```

### 2.2 使用 FastMCP 创建 MCP 服务器

FastMCP 是 MCP 官方提供的 Python 框架，可以快速创建 MCP 服务器。

#### 2.2.1 基础示例：数学运算服务器

```python
# math_server.py
from mcp.server.fastmcp import FastMCP
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# 创建 FastMCP 实例
mcp = FastMCP("Math")

@mcp.tool()
def add(a: int, b: int) -> int:
    """两个数相加"""
    logger.info(f"add 方法被调用: {a} + {b}")
    return a + b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """两个数相乘"""
    return a * b

@mcp.tool()
def subtract(a: int, b: int) -> int:
    """两个数相减"""
    return a - b

@mcp.tool()
def divide(a: float, b: float) -> float:
    """两个数相除"""
    if b == 0:
        raise ValueError("除数不能为零")
    return a / b

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

#### 2.2.2 启动服务器

```bash
python math_server.py
```

服务器默认使用 `stdio` 传输方式，适合本地进程间通信。

### 2.3 MCP 服务器的传输方式

MCP 支持多种传输方式：

| 传输方式 | 说明 | 适用场景 |
|---------|------|---------|
| `stdio` | 标准输入输出 | 本地进程通信 |
| `sse` | Server-Sent Events | Web 应用 |
| `http` | HTTP 传输 | 远程服务（实验性） |

### 2.4 高级特性：资源访问

MCP 不仅支持工具调用，还支持资源访问：

```python
from mcp.server.fastmcp import FastMCP
import json

mcp = FastMCP("DataServer")

# 定义资源
@mcp.resource("config://app-config")
def get_app_config():
    """返回应用配置"""
    return {
        "version": "1.0.0",
        "debug": True
    }

@mcp.resource("users://{user_id}")
def get_user(user_id: str):
    """根据用户ID获取用户信息"""
    # 模拟数据库查询
    return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### 2.5 高级特性：提示模板

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("PromptServer")

@mcp.prompt()
def analyze_data_prompt(data_type: str, include_charts: bool = False):
    """生成数据分析提示"""
    base = f"请分析以下{data_type}数据："
    charts_instruction = "\n请生成可视化图表。" if include_charts else ""
    return f"{base}{charts_instruction}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

## 三、langchain_mcp_adapters 使用指南

### 3.1 简介

`langchain_mcp_adapters` 是一个轻量级包装库，用于将 MCP 工具转换为 LangChain 工具，使其可以在 LangChain 和 LangGraph 中使用。

### 3.2 主要功能

- **工具转换**：将 MCP 工具转换为标准的 LangChain 工具
- **多服务器支持**：支持同时连接多个 MCP 服务器
- **LangGraph 集成**：可在 LangGraph 智能体中使用 MCP 工具

### 3.3 安装

```bash
pip install langchain-mcp-adapters langchain langchain-openai langgraph
```

### 3.4 基础用法

#### 3.4.1 客户端连接 MCP 服务器

首先启动 MCP 服务器（与上面创建的 math_server.py 相同），然后编写客户端代码：

```python
# client_example.py
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    # 连接 MCP 服务器
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": ["math_server.py"],
                "transport": "stdio"
            }
        }
    )
    
    # 获取工具列表
    tools = await client.get_tools()
    
    print("可用工具:")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description}")

if __name__ == "__main__":
    asyncio.run(main())
```

#### 3.4.2 在 LangChain 中使用

```python
import asyncio
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage

async def main():
    # 初始化 LLM
    llm = ChatOpenAI(
        model="gpt-4",
        openai_api_key="your-api-key"
    )
    
    # 连接 MCP 服务器
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": ["math_server.py"],
                "transport": "stdio"
            }
        }
    )
    
    # 获取工具
    tools = await client.get_tools()
    
    # 绑定工具到 LLM
    llm_with_tools = llm.bind_tools(tools)
    
    # 调用模型
    messages = [HumanMessage(content="计算 25 乘以 4 的结果")]
    response = llm_with_tools.invoke(messages)
    
    print(response.tool_calls)

if __name__ == "__main__":
    asyncio.run(main())
```

### 3.5 在 LangGraph 中使用

LangGraph 是 LangChain 的扩展，用于构建有状态的智能体工作流。

```python
# langgraph_example.py
import asyncio
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    # 初始化 LLM
    llm = ChatOpenAI(
        model="gpt-4",
        openai_api_key="your-api-key"
    )
    
    # 连接 MCP 服务器
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": ["math_server.py"],
                "transport": "stdio"
            }
        }
    )
    
    # 获取工具
    tools = await client.get_tools()
    
    # 创建智能体
    agent = create_react_agent(llm, tools)
    
    # 执行任务
    result = agent.invoke({
        "messages": [("user", "计算 100 加 200，然后乘以 2")]
    })
    
    print(result["messages"])

if __name__ == "__main__":
    asyncio.run(main())
```

### 3.6 连接多个 MCP 服务器

```python
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    # 同时连接多个 MCP 服务器
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": ["math_server.py"],
                "transport": "stdio"
            },
            "filesystem": {
                "command": "python",
                "args": ["filesystem_server.py"],
                "transport": "stdio"
            }
        }
    )
    
    # 获取所有工具
    tools = await client.get_tools()
    
    print(f"共获取 {len(tools)} 个工具")

if __name__ == "__main__":
    asyncio.run(main())
```

### 3.7 使用 SSE 传输方式

对于 Web 应用，可以使用 SSE 传输方式：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient(
    {
        "math": {
            "url": "http://localhost:8000/sse",
            "transport": "sse"
        }
    }
)
```

## 四、完整示例：构建 AI 数学助手

### 4.1 创建 MCP 服务器

```python
# math_mcp_server.py
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("MathAssistant")

@mcp.tool()
def calculate(expression: str) -> str:
    """计算数学表达式的结果"""
    try:
        # 注意：实际项目中应该使用安全的表达式计算方法
        allowed_chars = set('0123456789+-*/.() ')
        if all(c in allowed_chars for c in expression):
            result = eval(expression)
            return str(result)
        return "表达式包含不允许的字符"
    except Exception as e:
        return f"计算错误: {str(e)}"

@mcp.tool()
def get_math_tips(topic: str) -> str:
    """获取数学主题的小贴士"""
    tips = {
        "代数": "代数中，解方程时可以将等式两边同时进行相同的运算。",
        "几何": "几何中，记住常用的面积和体积公式很重要。",
        "概率": "概率论中，事件 A 的概率 P(A) = 有利结果数 / 总结果数。",
        "统计": "统计学中，平均值、中位数和众数是描述数据集中趋势的指标。"
    }
    return tips.get(topic, "未知主题")

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### 4.2 创建 LangGraph 智能体

```python
# math_agent.py
import asyncio
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage

async def main():
    # 初始化 OpenAI
    llm = ChatOpenAI(model="gpt-4", openai_api_key="your-api-key")
    
    # 连接 MCP 服务器
    client = MultiServerMCPClient({
        "math": {
            "command": "python",
            "args": ["math_mcp_server.py"],
            "transport": "stdio"
        }
    })
    
    tools = await client.get_tools()
    
    # 创建 ReAct 智能体
    agent = create_react_agent(llm, tools)
    
    # 对话循环
    while True:
        user_input = input("\n你: ")
        if user_input.lower() in ["exit", "quit", "退出"]:
            break
            
        result = agent.invoke({
            "messages": [("user", user_input)]
        })
        
        # 打印最终回复
        for message in result["messages"]:
            if hasattr(message, "content") and message.type == "ai":
                print(f"AI: {message.content}")

if __name__ == "__main__":
    asyncio.run(main())
```

### 4.3 运行示例

```bash
# 终端 1：启动 MCP 服务器
python math_mcp_server.py

# 终端 2：运行智能体
python math_agent.py
```

对话示例：
```
你: 计算 (10 + 5) * 3
AI: (10 + 5) * 3 = 45

你: 代数有什么小贴士吗？
AI: 代数中，解方程时可以将等式两边同时进行相同的运算。
```

## 五、实战：使用现有的 MCP 服务器

### 5.1 使用 mcpstore

`mcpstore` 是一个便捷的库，可以直接使用社区提供的 MCP 服务：

```bash
pip install mcpstore
```

```python
from mcpstore import MCPStore

# 初始化存储
store = MCPStore.setup_store()

# 添加远程 MCP 服务
store.for_store().add_service({
    "name": "mcpstore-wiki",
    "url": "https://mcpstore.wiki/mcp"
})

# 获取 LangChain 兼容的工具列表
tools = store.for_store().for_langchain().list_tools()

print(f"获取到 {len(tools)} 个工具")
```

### 5.2 常用 MCP 服务器推荐

| 服务器名称 | 功能 | 语言 |
|-----------|------|------|
| Airbnb MCP | 住宿搜索 | TypeScript |
| Supabase MCP | 数据库操作 | Python |
| AWS S3 MCP | 云存储 | Python |
| Linear MCP | 项目管理 | TypeScript |

## 六、注意事项与最佳实践

### 6.1 安全性

- **不要**在 MCP 工具中使用 `eval()` 处理用户输入
- 对文件系统和网络操作实施权限控制
- 使用环境变量管理敏感凭据

### 6.2 性能优化

- 对于长时间运行的 MCP 服务器，考虑使用进程管理工具（如 `supervisor`）
- 使用连接池管理多个 MCP 服务器连接
- 对常用资源实施缓存

### 6.3 调试技巧

```python
import logging

# 启用详细日志
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

### 6.4 常见问题

**Q: MCP 服务器启动失败**
- 检查 Python 环境是否正确激活
- 确认所有依赖已正确安装

**Q: 工具调用超时**
- 增加客户端的超时配置
- 检查网络连接（如果是远程服务器）

**Q: 工具参数解析错误**
- 确保 MCP 服务器和客户端使用兼容的参数类型

## 七、总结

MCP（模型上下文协议）为 AI 应用提供了一种标准化的方式来连接外部工具和数据源。通过 `mcp` 包，开发者可以快速创建 MCP 服务器；通过 `langchain_mcp_adapters` 包，可以将这些工具无缝集成到 LangChain/LangGraph 智能体中。

这种架构使得 AI 系统能够：
1. 调用外部 API 和服务
2. 访问数据库和文件系统
3. 执行复杂的计算任务
4. 与现有系统进行互操作

随着 MCP 生态系统的不断发展，将会有更多实用的 MCP 服务器和工具涌现，为 AI 应用开发带来更多可能性。
