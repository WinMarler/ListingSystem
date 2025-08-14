"""
数据处理模块
提供数据处理、格式化和验证功能
"""

import pandas as pd
import logging
import re
from config.constants import SUPPORTED_LISTING_TYPES, DEFAULT_PCS, DEFAULT_HOURS

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_listing_type(listing_type):
    """
    检查Listing Type是否支持
    
    Args:
        listing_type: 要检查的Listing Type
        
    Returns:
        bool: 如果支持返回True，否则返回False
    """
    return listing_type in SUPPORTED_LISTING_TYPES

def get_safe_value(df_or_row, column, default=""):
    """
    安全获取DataFrame或Series中的值，特殊处理单位和产品实际件数
    
    Args:
        df_or_row: DataFrame或Series对象
        column: 列名
        default: 默认值，如果获取失败则返回此值
        
    Returns:
        str: 获取的值或默认值
    """
    try:
        value = df_or_row[column]
        if pd.isna(value):
            logger.debug(f"列 '{column}' 的值为空，返回默认值: {default}")
            return default
        
        value_str = str(value).strip()
        
        if column == '单位':
            logger.debug(f"原始 '单位' 值: {value_str}")
            match = re.search(r'\b(Pair|Set|Piece|Kit)\b', value_str, re.IGNORECASE)
            if match:
                unit = match.group(1).lower()
                logger.debug(f"提取的单位: {unit}")
                return unit
            else:
                logger.warning(f"无法从 '单位' 中提取有效单位: {value_str}")
                return ""
        
        if column == '产品实际件数':
            logger.debug(f"原始 '产品实际件数' 值: {value_str}")
            match = re.match(r'\s*\(?(\d+)\s*(Pcs|pcs|Pieces|piece)?\s*\)?', value_str, re.IGNORECASE)
            if match:
                qty = match.group(1)
                unit_pcs = match.group(2) if match.group(2) else "pcs"
                normalized_value = f"{qty} {unit_pcs.lower()}"
                logger.debug(f"规范化后的 '产品实际件数' 值 (标准匹配): {normalized_value}")
                return normalized_value
            
            match_fallback = re.search(r'\d+', value_str)
            if match_fallback:
                qty = match_fallback.group(0)
                normalized_value = f"{qty} pcs"
                logger.warning(f"标准匹配失败，容错处理 '产品实际件数' 为: {normalized_value} (原始值: {value_str})")
                return normalized_value
            
            logger.warning(f"无效的 '产品实际件数' 格式: {value_str}，使用默认值: {default}")
            return default
        
        return value_str
    except (KeyError, IndexError, TypeError) as e:
        logger.warning(f"获取列 '{column}' 的值时出错: {e}，返回默认值: {default}")
        return default

def normalize_model(model_str):
    """
    规范化车型信息，保留换行内容完整性
    
    Args:
        model_str: 原始车型字符串
        
    Returns:
        str: 规范化后的车型字符串
    """
    if not model_str:
        return model_str
    # 将换行符替换为 &，保留每行完整内容
    model_str = model_str.replace('\n', ' & ')
    # 规范化空格，但保留 & 分隔的结构
    parts = model_str.split(' & ')
    normalized_parts = [re.sub(r'\s+', ' ', part.strip()) for part in parts]
    return ' & '.join(normalized_parts)

def join_models(model_str):
    """
    将多行车型信息合并为单行，用 & 分隔，并规范化空格
    
    Args:
        model_str: 原始车型字符串
        
    Returns:
        str: 合并后的车型字符串
    """
    if not model_str:
        return model_str
    # 规范化空格
    return re.sub(r'\s+', ' ', model_str.strip())

def format_year(model_year_str, split_years=True):
    """
    格式化车型和年份字符串，根据split_years参数决定是否拆分年份范围
    
    Args:
        model_year_str: 原始车型年份字符串
        split_years: 是否拆分年份范围，True表示拆分，False表示保持原样
        
    Returns:
        str: 格式化后的字符串
    """
    if not model_year_str:
        return ""
    
    # 对于Title (split_years=False)，直接返回规范化后的字符串
    if not split_years:
        return re.sub(r'\s+', ' ', model_year_str.strip())
    
    # 对于Description (split_years=True)，拆分年份范围
    # 按 & 分隔多款车型
    lines = model_year_str.split(' & ')
    result_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 查找年份范围（如 2014-2018 或 2022-ON）
        year_pattern = r'(\d{4}(?:-\d{4}|-ON)?)'
        matches = re.finditer(year_pattern, line)
        parts = []
        last_end = 0
        
        for match in matches:
            start, end = match.span()
            # 添加年份前的文本
            parts.append(line[last_end:start])
            year_part = match.group(0)
            # 拆分年份范围
            if year_part.endswith('-ON'):
                formatted_years = year_part
            elif '-' in year_part:
                try:
                    start_year, end_year = map(int, year_part.split('-'))
                    years = [str(year) for year in range(start_year, end_year + 1)]
                    formatted_years = ' '.join(years)
                except (ValueError, IndexError) as e:
                    logger.warning(f"年份格式错误: {year_part}, 错误: {e}")
                    formatted_years = year_part
            else:
                formatted_years = year_part
            parts.append(formatted_years)
            last_end = end
        
        # 添加剩余文本
        parts.append(line[last_end:])
        result_line = ''.join(parts).strip()
        result_lines.append(result_line)
    
    return ' & '.join(result_lines)

def get_material(df, detailed=False, listing_type=None):
    """
    获取材质信息，将Full FRP等同于FRP处理，针对不同Listing Type调整逻辑
    
    Args:
        df: 包含材质信息的DataFrame
        detailed: 是否返回详细材质信息
        listing_type: Listing Type，用于判断是否为单材质
        
    Returns:
        str: 材质信息字符串
    """
    materials = df['材质 - 简写'].dropna().str.strip().unique()
    if not materials.size:
        return "Not specified"
    
    material_set = set(materials)
    
    if detailed:
        # 定义碳纤维材质变体
        pre_preg_variants = ["Pre-preg Carbon", "Partial Pre-preg Carbon", "Single-sided Pre-preg Carbon", "Double-sided Pre-preg Carbon"]
        vacuumed_variants = ["Vacuumed Carbon", "Partial Vacuumed Carbon", "Single-sided Vacuumed Carbon", "Double-sided Vacuumed Carbon"]
        frp_variants= ["FRP or Carbon","Full FRP","FRP OR CARBON/PAINTABLE" , "FRP or Carbon/Paintable"]
        # 检查是否存在 pre-preg 和 vacuumed
        has_pre_preg = any(mat in pre_preg_variants for mat in material_set)
        has_vacuumed = any(mat in vacuumed_variants for mat in material_set)
        has_frp=any(mat in frp_variants for mat in material_set)
        # has_frp = "FRP" in material_set or "FRP or Carbon" in material_set or "Full FRP" or "FRP OR CARBON/PAINTABLE" or "FRP or Carbon/Paintable" in material_set
        
        # 规则 1：如果 vacuumed carbon 和 pre-preg carbon 同时存在，用 "Carbon Fiber"
        if has_pre_preg and has_vacuumed:
            return "Carbon Fiber / FRP" if has_frp else "Carbon Fiber"
        # 规则 2：如果只有 pre-preg carbon，用 "Pre-preg Carbon Fiber"
        elif has_pre_preg:
            return "Dry Pre-preg Carbon Fiber / FRP" if has_frp else "Dry Pre-preg Carbon Fiber"
        # 规则 3：如果只有 vacuumed carbon，用 "Carbon Fiber"
        elif has_vacuumed:
            return "Carbon Fiber / FRP" if has_frp else "Carbon Fiber"
        # 如果没有碳纤维材质，检查 FRP
        elif has_frp:
            return "FRP"
        else:
            return " & ".join(material_set)
    else:
        return "Carbon Fiber / FRP" if ("FRP" in material_set or "FRP or Carbon" in material_set or "Full FRP" in material_set) else "Carbon Fiber"
    
    #删除了下面多余的材质处理
    

def get_package_content(product, unit, pcs):
    """
    生成Package Content
    
    Args:
        product: 产品名称
        unit: 单位
        pcs: 件数
        
    Returns:
        str: 格式化的Package Content
    """
    if not isinstance(pcs, str):
        pcs = str(pcs).strip()
        logger.debug(f"将pcs转换为字符串: {pcs} (类型: {type(pcs)})")
    
    if not pcs or pd.isna(pcs):
        normalized_pcs = "1 pcs"
    else:
        match = re.match(r'(\d+)\s*(Pcs|pcs|Pieces|piece)?', pcs, re.IGNORECASE)
        normalized_pcs = match.group(1) + " pcs" if match else "1 pcs"
        logger.debug(f"规范化后的pcs值: {normalized_pcs}")
    
    if unit and unit.strip():
        return f"{product} x1 {unit.capitalize()} ({normalized_pcs})"
    return f"{product} x1 ({normalized_pcs})"

def process_hours(hours):
    """
    处理Installation Hours，整数去掉小数点，带0.5的保留小数，正确处理单复数
    
    Args:
        hours: 小时数
        
    Returns:
        str: 格式化的小时数字符串
    """
    try:
        hours_float = float(hours)
        if hours_float * 2 == int(hours_float * 2):
            if hours_float == int(hours_float):
                hours_display = f"{int(hours_float)}"
            else:
                hours_display = f"{hours_float}"
        else:
            hours_display = f"{int(hours_float)}"
        return f"{hours_display} Hour" if hours_float <= 1 else f"{hours_display} Hours"
    except (ValueError, TypeError):
        return "0 Hour"

def get_installation_method(method_zh, notes=None, need_remove=None):
    """
    获取安装方法的英文描述

    Args:
        method_zh: 中文安装方法名称
        notes: 安装备注（可选）
        need_remove: 是否需拆杠（可选）

    Returns:
        str: 英文描述，如果未定义则返回空字符串
    """
    try:
        from config.templates import INSTALLATION_METHODS
        return INSTALLATION_METHODS.get(method_zh, "")
    except ImportError:
        logging.warning(f"无法导入 INSTALLATION_METHODS，无法获取安装方法: {method_zh}")
        return ""

# 检查所有读取Excel的代码是否使用openpyxl引擎
def get_filtered_data(seq_number, excel_file):
    df = pd.read_excel(excel_file, engine='openpyxl')  # 添加引擎参数