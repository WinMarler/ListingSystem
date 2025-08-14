"""
数据模块
提供数据加载、缓存、处理和搜索功能
"""

# 从cache.py导出功能
from .cache import (
    DataCache, 
    get_excel_data, 
    get_filtered_data
)

# 从loader.py导出功能
from .loader import (
    load_excel_data,
    filter_by_sequence
)

# 从processor.py导出功能
from .processor import (
    check_listing_type,
    get_safe_value,
    normalize_model,
    join_models,
    format_year,
    get_material,
    get_package_content,
    process_hours,
    get_installation_method
)

# 从searcher.py导出功能
from .searcher import Trie

__all__ = [
    # 缓存相关
    'DataCache', 'get_excel_data', 'get_filtered_data',
    
    # 加载相关
    'load_excel_data', 'filter_by_sequence',
    
    # 处理相关
    'check_listing_type', 'get_safe_value', 'normalize_model',
    'join_models', 'format_year', 'get_material',
    'get_package_content', 'process_hours', 'get_installation_method',
    
    # 搜索相关
    'Trie'
] 