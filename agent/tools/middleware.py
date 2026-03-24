from typing import Callable

from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain_core.messages import ToolMessage
from langgraph.prebuilt.tool_node import ToolCallRequest
from langgraph.runtime import Runtime
from langgraph.types import Command
from utils.logger_handler import logger
from utils.prompt_loader import load_report_prompts, load_system_prompts

@wrap_tool_call
def monitor_tool(request: ToolCallRequest, handler: Callable[[ToolCallRequest], ToolMessage | Command]) -> ToolMessage | Command:
    logger.info(f'[tool monitor]执行工具：{request.tool_call['name']}')
    logger.info(f'[tool monitor]传入参数：{request.tool_call['args']}')
    try:
        result = handler(request)
        logger.info(f'[tool monitor]工具：{request.tool_call['name']}调用成功')
        if request.tool_call['name'] == 'fill_context_for_report':
            request.runtime.context['report'] = True
        return result
    except Exception as e:
        logger.error(f'[tool monitor]工具：{request.tool_call['name']}调用失败，原因：{str(e)}')
        raise e

@before_model
def log_before_model(state: AgentState, runtime: Runtime):
    logger.info(f'[log_before_model]即将调用模型，带有{len(state['messages'])}条信息')
    logger.info(f'[log_before_model] {type(state['messages'][-1]).__name__} | {state["messages"][-1].content.strip()}')
    return None

# 动态提示词切换
@dynamic_prompt # 每次生成提示词之前，调用此函数
def report_prompt_switch(request: ModelRequest):
    is_report = request.runtime.context.get('report', False)
    if is_report:
        logger.info(f'report更改为True')
        return load_report_prompts()

    return load_system_prompts()