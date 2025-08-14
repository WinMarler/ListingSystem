"""
生成器模块
提供各种内容生成功能，包括标题、描述、元数据、表格、HTML和价格计算
"""

# 从生成器模块导出功能
from generators.header import HeaderGenerator, generate_title, generate_description
from generators.metadata import MetadataGenerator, generate_page_title, generate_meta_description
from generators.table import TableGenerator, generate_html_table
from generators.html import HtmlGenerator, generate_product_html
from generators.price import PriceCalculator, process_price_data

__all__ = [
    # 生成器类
    'HeaderGenerator', 'MetadataGenerator', 'TableGenerator', 'HtmlGenerator', 'PriceCalculator',
    
    # 向后兼容的函数
    'generate_title', 'generate_description',
    'generate_page_title', 'generate_meta_description',
    'generate_html_table',
    'generate_product_html',
    'process_price_data'
] 