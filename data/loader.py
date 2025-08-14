"""
数据加载模块
负责从文件中加载和过滤数据
"""

import pandas as pd
import logging
from config.constants import DEFAULT_EXCEL_FILE

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_excel_data(file_path=DEFAULT_EXCEL_FILE):
    """
    加载Excel文件，所有列强制为字符串
    
    Args:
        file_path: Excel文件路径
        
    Returns:
        pandas.DataFrame或None: 加载的数据帧，如果加载失败则返回None
    """
    try:
        df = pd.read_excel(file_path, dtype=str)
        logger.info(f"成功加载Excel文件: {file_path}")
        return df
    except Exception as e:
        logger.error(f"加载Excel文件失败: {e}")
        return None

def filter_by_sequence(df, seq_number):
    """
    根据序号过滤数据，并确定Listing Type
    
    Args:
        df: 包含数据的DataFrame
        seq_number: 要过滤的序号
        
    Returns:
        tuple: (过滤后的DataFrame, listing_type)，如果未找到则为(None, None)
    """
    if df is None:
        logger.warning("输入的DataFrame为None，无法过滤")
        return None, None
    
    # 将序号转为字符串并过滤
    df_filtered = df[df['序号'].astype(str).str.strip() == str(seq_number)]
    
    if df_filtered.empty:
        logger.warning(f"未找到序号 {seq_number} 的数据")
        return None, None
    
    # 获取Listing Type
    listing_type = ""
    if 'Listing Type' in df_filtered.columns:
        listing_type = df_filtered['Listing Type'].iloc[0].strip()
        logger.debug(f"找到序号 {seq_number} 的Listing Type: {listing_type}")
    
    return df_filtered, listing_type 