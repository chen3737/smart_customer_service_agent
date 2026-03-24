from utils.config_handler import prompts_conf
from utils.logger_handler import logger
from utils.path_tool import get_abs_path


def load_system_prompts():
    try:
        system_prompts_path = get_abs_path(prompts_conf['main_prompts_path'])
    except KeyError as e:
        logger.error(f'[load_system_prompts]在yaml配置中没找到main_prompts_path配置')
        raise e
    try:
        return open(system_prompts_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f'[load_system_prompts]解析系统提示词出错', {str(e)})
        raise e

def load_rag_prompts():
    try:
        rag_prompts_path = get_abs_path(prompts_conf['rag_summarize_prompts_path'])
    except KeyError as e:
        logger.error(f'[load_rag_prompts]在yaml配置中没找到rag_summarize_prompts_path配置')
        raise e
    try:
        return open(rag_prompts_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f'[load_system_prompts]解析RAG总结提示词出错', {str(e)})
        raise e

def load_report_prompts():
    try:
        report_prompts_path = get_abs_path(prompts_conf['report_prompts_path'])
    except KeyError as e:
        logger.error(f'[load_report_prompts]在yaml配置中没找到report_prompts_path配置')
        raise e
    try:
        return open(report_prompts_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f'[load_report_prompts]解析报告提示词出错', {str(e)})
        raise e
