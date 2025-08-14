"""
数据缓存模块
提供数据的缓存机制，避免重复加载数据
"""

import pandas as pd
from functools import lru_cache
from data.loader import load_excel_data, filter_by_sequence
from config.constants import DEFAULT_EXCEL_FILE

class DataCache:
    """
    数据缓存类
    提供Excel数据的缓存和过滤功能
    """
    _excel_cache = None  # 全局Excel数据缓存
    
    @classmethod
    def get_excel_data(cls, file_path=DEFAULT_EXCEL_FILE):
        """
        获取Excel数据，使用全局缓存
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            pandas.DataFrame: 加载的数据帧
        """
        if cls._excel_cache is None:
            cls._excel_cache = load_excel_data(file_path)
        return cls._excel_cache
    
    @classmethod
    def clear_cache(cls):
        """
        清除缓存的Excel数据
        """
        cls._excel_cache = None
        # 清除LRU缓存
        cls.get_filtered_data.cache_clear()
    
    @classmethod
    @lru_cache(maxsize=128)
    def get_filtered_data(cls, seq_number, file_path=DEFAULT_EXCEL_FILE):
        """
        获取过滤后的数据，使用LRU缓存
        
        Args:
            seq_number: 要过滤的序号
            file_path: Excel文件路径
            
        Returns:
            tuple: (过滤后的DataFrame, listing_type)
        """
        df = cls.get_excel_data(file_path)
        return filter_by_sequence(df, seq_number)

# 向后兼容的函数接口
def get_excel_data(file_path=DEFAULT_EXCEL_FILE):
    """
    向后兼容函数：获取Excel数据
    """
    return DataCache.get_excel_data(file_path)

def get_filtered_data(seq_number, file_path=DEFAULT_EXCEL_FILE):
    """
    向后兼容函数：获取过滤后的数据
    """
    return DataCache.get_filtered_data(seq_number, file_path) 