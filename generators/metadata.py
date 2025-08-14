"""
元数据生成器
负责生成页面元数据，包括页面标题和Meta描述
"""

import re
import logging
from generators.base import BaseGenerator
from data import (
    get_filtered_data, check_listing_type, get_material, 
    get_safe_value, normalize_model, join_models
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MetadataGenerator(BaseGenerator):
    """
    元数据生成器
    负责生成页面的元数据信息，如页面标题和Meta描述
    """
    
    def generate_page_title(self):
        """
        生成页面标题
        
        Returns:
            str: 生成的页面标题
        """
        if self.df_filtered is None or self.df_filtered.empty or not self.listing_type:
            return f"序号 {self.seq_number} 未找到对应的产品信息"
        
        material = get_material(self.df_filtered, detailed=True)
        row = self.get_row()
        
        make = get_safe_value(row, 'Make', "").strip()
        # 先调用normalize_model处理换行符，再调用join_models规范化空格
        model_year_raw = get_safe_value(row, 'Model / Chassis / Year')
        model_year = join_models(normalize_model(model_year_raw))
        vehicle_part = " ".join(filter(None, [make, model_year]))
        
        brand = get_safe_value(row, 'Product Brand', "").strip()
        product = get_safe_value(row, '产品', "").strip()
        product_parts = [part for part in [brand, product] if part]
        product_part = " ".join(product_parts)
        
        product_part += f" {material}"
        
        page_title = f"{vehicle_part} Aftermarket Parts - {product_part}".strip()
        return self.normalize_spaces(page_title)
    
    def generate_meta_description(self):
        """
        生成Meta描述
        
        Returns:
            str: 生成的Meta描述
        """
        if self.df_filtered is None or self.df_filtered.empty or not self.listing_type:
            return ""
        
        material = get_material(self.df_filtered, detailed=True)
        row = self.get_row()
        
        make = get_safe_value(row, 'Make', "").strip()
        # 先调用normalize_model处理换行符，再调用join_models规范化空格
        model_year_raw = get_safe_value(row, 'Model / Chassis / Year')
        model_year = join_models(normalize_model(model_year_raw))
        vehicle_part = " ".join(filter(None, [make, model_year]))
        
        brand = get_safe_value(row, 'Product Brand', "").strip()
        product = get_safe_value(row, '产品', "").strip()
        style = get_safe_value(row, '款式', "").strip()
        material_part = material.strip() if material else ""
        product_material = " ".join(filter(None, [product, style, material_part]))
        
        meta_description = f"Upgrade Your {vehicle_part} with {brand}'s Aftermarket Parts - {product_material}. A complete transformation of style and performance."
        return self.normalize_spaces(meta_description)
    
    def generate(self):
        """
        同时生成页面标题和Meta描述
        
        Returns:
            tuple: (页面标题, Meta描述)
        """
        return self.generate_page_title(), self.generate_meta_description()


# 向后兼容的函数接口
def generate_page_title(seq_number):
    """
    根据序号生成页面标题
    
    Args:
        seq_number: 产品序号
        
    Returns:
        str: 生成的页面标题
    """
    generator = MetadataGenerator(seq_number)
    return generator.generate_page_title()

def generate_meta_description(seq_number):
    """
    根据序号生成Meta描述
    
    Args:
        seq_number: 产品序号
        
    Returns:
        str: 生成的Meta描述
    """
    generator = MetadataGenerator(seq_number)
    return generator.generate_meta_description()


if __name__ == "__main__":
    try:
        seq_number = int(input("请输入序号: "))
    except ValueError:
        print("输入错误: 请输入一个有效的整数序号")
        exit()
    
    generator = MetadataGenerator(seq_number)
    page_title, meta_description = generator.generate()
    
    print(f"Page Title: {page_title}")
    print(f"Meta Description: {meta_description}") 