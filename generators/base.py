"""
生成器基类
为所有生成器提供通用功能
"""

import re
import pandas as pd
import logging
from abc import ABC, abstractmethod
from data import get_filtered_data, check_listing_type

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BaseGenerator(ABC):
    """
    生成器基类
    所有具体生成器的抽象基类
    """
    
    def __init__(self, seq_number=None):
        """
        初始化基类
        
        Args:
            seq_number: 产品序号，如果提供则立即加载数据
        """
        self.seq_number = None
        self.df_filtered = None
        self.listing_type = None
        
        if seq_number is not None:
            self.load_data(seq_number)
    
    def load_data(self, seq_number):
        """
        加载指定序号的数据
        
        Args:
            seq_number: 要加载的产品序号
            
        Returns:
            bool: 加载成功返回True，失败返回False
        """
        self.seq_number = seq_number
        self.df_filtered, self.listing_type = get_filtered_data(seq_number)
        
        if self.df_filtered is None or not self.listing_type:
            logger.warning(f"序号 {seq_number} 未找到对应的产品信息")
            return False
        
        if not check_listing_type(self.listing_type):
            logger.warning(f"不支持的 Listing Type: {self.listing_type}，仅支持标准类型")
            return False
        
        return True
    
    def get_row(self, index=0):
        """
        获取DataFrame中的指定行
        
        Args:
            index: 行索引，默认为0
            
        Returns:
            pandas.Series: 数据行，如果不存在则为None
        """
        if self.df_filtered is None or len(self.df_filtered) <= index:
            return None
        return self.df_filtered.iloc[index]
    
    @staticmethod
    def normalize_spaces(text):
        """
        规范化字符串中的空格，确保没有连续空格
        
        Args:
            text: 要处理的文本
            
        Returns:
            str: 处理后的文本
        """
        if not text:
            return text
        return re.sub(r'\s+', ' ', text.strip())
    
    @abstractmethod
    def generate(self):
        """
        生成内容的抽象方法，由子类实现
        
        Returns:
            生成的内容
        """
        pass 