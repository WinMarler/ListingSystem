"""
验证工具模块
提供各种输入验证功能
"""

import re
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_email(email):
    """
    验证电子邮件地址是否有效
    
    Args:
        email: 要验证的电子邮件地址
        
    Returns:
        bool: 如果有效返回True，否则返回False
    """
    if not email:
        logger.warning("邮箱地址为空")
        return False
    
    # 基本的电子邮件正则表达式模式
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(pattern, email):
        return True
    else:
        logger.warning(f"无效的邮箱地址: {email}")
        return False

def validate_phone(phone, country_code='US'):
    """
    验证电话号码是否有效，支持不同国家/地区的格式
    
    Args:
        phone: 要验证的电话号码
        country_code: 国家/地区代码
        
    Returns:
        bool: 如果有效返回True，否则返回False
    """
    if not phone:
        logger.warning("电话号码为空")
        return False
    
    # 移除常见的非数字字符
    cleaned_phone = re.sub(r'[\s\-\(\)\.]', '', str(phone))
    
    # 根据国家/地区选择不同的验证规则
    if country_code == 'US':
        # 美国电话号码: 10位数字，有时带有国家代码1
        if cleaned_phone.startswith('1'):
            cleaned_phone = cleaned_phone[1:]
        return len(cleaned_phone) == 10 and cleaned_phone.isdigit()
    
    elif country_code == 'CN':
        # 中国手机号: 11位数字，通常以1开头
        return len(cleaned_phone) == 11 and cleaned_phone.startswith('1') and cleaned_phone.isdigit()
    
    else:
        # 默认验证: 至少5位数字
        pattern = r'^\+?[0-9]{5,15}$'
        if re.match(pattern, cleaned_phone):
            return True
        else:
            logger.warning(f"无效的电话号码: {phone}")
            return False

def validate_input(value, required=False, min_length=None, max_length=None, 
                 pattern=None, allowed_values=None, not_allowed_values=None):
    """
    通用输入验证函数
    
    Args:
        value: 要验证的值
        required: 是否为必填项
        min_length: 最小长度要求
        max_length: 最大长度限制
        pattern: 正则表达式模式
        allowed_values: 允许的值列表
        not_allowed_values: 不允许的值列表
        
    Returns:
        tuple: (is_valid, error_message)
    """
    # 检查是否为必填项
    if required and not value:
        return False, "此字段为必填项"
    
    # 如果值为空且非必填，则直接返回有效
    if not value and not required:
        return True, ""
    
    value_str = str(value)
    
    # 检查长度限制
    if min_length is not None and len(value_str) < min_length:
        return False, f"输入长度不能少于 {min_length} 个字符"
    
    if max_length is not None and len(value_str) > max_length:
        return False, f"输入长度不能超过 {max_length} 个字符"
    
    # 检查正则表达式模式
    if pattern and not re.match(pattern, value_str):
        return False, "输入格式不符合要求"
    
    # 检查是否在允许的值列表中
    if allowed_values is not None and value not in allowed_values:
        return False, f"输入值必须是以下之一: {', '.join(map(str, allowed_values))}"
    
    # 检查是否不在禁止的值列表中
    if not_allowed_values is not None and value in not_allowed_values:
        return False, f"输入值不能是以下之一: {', '.join(map(str, not_allowed_values))}"
    
    return True, ""

def validate_number_range(value, min_value=None, max_value=None, integer_only=False):
    """
    验证数字是否在指定范围内
    
    Args:
        value: 要验证的数字
        min_value: 最小值限制
        max_value: 最大值限制
        integer_only: 是否只允许整数
        
    Returns:
        tuple: (is_valid, error_message)
    """
    # 检查是否为空
    if value is None or value == '':
        return False, "此字段不能为空"
    
    try:
        # 尝试转换为适当的数字类型
        if integer_only:
            num = int(value)
            if float(value) != num:  # 检查是否有小数部分
                return False, "只接受整数"
        else:
            num = float(value)
        
        # 检查范围限制
        if min_value is not None and num < min_value:
            return False, f"值不能小于 {min_value}"
        
        if max_value is not None and num > max_value:
            return False, f"值不能大于 {max_value}"
        
        return True, ""
    except (ValueError, TypeError):
        return False, "请输入有效的数字" 