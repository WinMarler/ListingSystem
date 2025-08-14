"""
格式化工具模块
提供各种数据格式化功能
"""

import re
import math
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def format_text(text, max_length=None, capitalize=False, title_case=False, 
                lowercase=False, uppercase=False, strip=True):
    """
    文本格式化函数，支持多种格式化选项
    
    Args:
        text: 要格式化的文本
        max_length: 最大长度限制，超过则截断
        capitalize: 是否将首字母大写
        title_case: 是否将每个单词首字母大写
        lowercase: 是否全部小写
        uppercase: 是否全部大写
        strip: 是否去除首尾空格
        
    Returns:
        str: 格式化后的文本
    """
    if text is None:
        return ""
    
    result = str(text)
    
    # 应用格式化选项
    if strip:
        result = result.strip()
    if lowercase:
        result = result.lower()
    if uppercase:
        result = result.upper()
    if capitalize:
        result = result.capitalize()
    if title_case:
        result = result.title()
    if max_length is not None and len(result) > max_length:
        result = result[:max_length]
    
    return result

def format_number(number, decimal_places=0, thousands_separator=True, 
                  round_method='round', min_value=None, max_value=None):
    """
    数字格式化函数
    
    Args:
        number: 要格式化的数字
        decimal_places: 小数位数
        thousands_separator: 是否添加千位分隔符
        round_method: 四舍五入方法 ('round', 'floor', 'ceil')
        min_value: 最小值限制
        max_value: 最大值限制
        
    Returns:
        str: 格式化后的数字字符串
    """
    try:
        num = float(number)
        
        # 应用最小/最大值限制
        if min_value is not None:
            num = max(num, float(min_value))
        if max_value is not None:
            num = min(num, float(max_value))
        
        # 应用舍入方法
        if round_method == 'floor':
            multiplier = 10 ** decimal_places
            num = math.floor(num * multiplier) / multiplier
        elif round_method == 'ceil':
            multiplier = 10 ** decimal_places
            num = math.ceil(num * multiplier) / multiplier
        else:  # 默认使用round
            num = round(num, decimal_places)
        
        # 格式化为字符串
        format_str = f"{{:,.{decimal_places}f}}" if thousands_separator else f"{{:.{decimal_places}f}}"
        result = format_str.format(num)
        
        return result
    except (ValueError, TypeError) as e:
        logger.warning(f"数字格式化错误: {e}")
        return str(number)

def format_price(price, currency='$', decimal_places=2, position='before', 
                 thousands_separator=True, round_method='round'):
    """
    价格格式化函数
    
    Args:
        price: 要格式化的价格
        currency: 货币符号
        decimal_places: 小数位数
        position: 货币符号位置 ('before', 'after')
        thousands_separator: 是否添加千位分隔符
        round_method: 四舍五入方法 ('round', 'floor', 'ceil')
        
    Returns:
        str: 格式化后的价格字符串
    """
    number_str = format_number(price, decimal_places, thousands_separator, round_method)
    
    if position == 'before':
        return f"{currency}{number_str}"
    else:
        return f"{number_str}{currency}"

def format_decimal(value, decimal_places=2, remove_trailing_zeros=False):
    """
    小数格式化函数，可选移除末尾的零
    
    Args:
        value: 要格式化的小数
        decimal_places: 小数位数
        remove_trailing_zeros: 是否移除末尾的零
        
    Returns:
        str: 格式化后的小数字符串
    """
    try:
        formatted = f"{float(value):.{decimal_places}f}"
        
        if remove_trailing_zeros and '.' in formatted:
            formatted = formatted.rstrip('0').rstrip('.')
            
        return formatted
    except (ValueError, TypeError) as e:
        logger.warning(f"小数格式化错误: {e}")
        return str(value)

def format_percentage(value, decimal_places=1, with_symbol=True):
    """
    百分比格式化函数
    
    Args:
        value: 要格式化的值 (0.01 = 1%)
        decimal_places: 小数位数
        with_symbol: 是否添加百分号
        
    Returns:
        str: 格式化后的百分比字符串
    """
    try:
        # 将值转换为百分比 (0.01 -> 1)
        percentage = float(value) * 100
        formatted = f"{percentage:.{decimal_places}f}"
        
        # 移除末尾的零和小数点
        if decimal_places > 0:
            formatted = formatted.rstrip('0').rstrip('.')
            
        # 添加百分号
        if with_symbol:
            formatted += '%'
            
        return formatted
    except (ValueError, TypeError) as e:
        logger.warning(f"百分比格式化错误: {e}")
        return str(value) 