"""
标题和描述生成器
负责生成商品的标题和描述文本
"""

import pandas as pd
import logging
import re
from generators.base import BaseGenerator
from data import (
    get_filtered_data, check_listing_type, get_material, 
    get_safe_value, format_year, normalize_model, join_models
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HeaderGenerator(BaseGenerator):
    """
    标题和描述生成器
    负责生成商品的标题和描述文本
    """
    
    def generate_title(self):
        """
        生成商品标题
        
        Returns:
            str: 生成的标题
        """
        if self.df_filtered is None or self.df_filtered.empty or not self.listing_type:
            return f"序号 {self.seq_number} 未找到对应的产品信息"
        
        # 传递 listing_type 以确保材质处理正确
        material = get_material(self.df_filtered, detailed=True, listing_type=self.listing_type)
        row = self.get_row()
        
        if self.listing_type == "Single Product - Multiple Material Option":
            brand = get_safe_value(row, 'Product Brand', "")
            style = get_safe_value(row, '款式', "")
            product = get_safe_value(row, '产品', "")
            brand_product = " ".join(filter(None, [brand, style, product]))
            model_year = normalize_model(get_safe_value(row, 'Model / Chassis / Year'))
            formatted_model = format_year(model_year, split_years=False)
            title = (
                f"{brand_product} "
                "for "
                f"{get_safe_value(row, 'Make')} "
                f"{formatted_model} "
                f"{material}"
            )
            return self.normalize_spaces(title)
        elif self.listing_type == "Bundle Product - Multiple Material Option":
            products = self.df_filtered[['产品', '款式']].drop_duplicates().apply(
                lambda x: " ".join(filter(None, [get_safe_value(x, '款式', ""), get_safe_value(x, '产品')])), axis=1)
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_year = join_models(models[0])
            formatted_model = format_year(model_year, split_years=False)
            title = (
                f"{get_safe_value(self.df_filtered, 'Product Brand', '').iloc[0]} "
                f"{' & '.join(products)} "
                "for "
                f"{get_safe_value(self.df_filtered, 'Make', '').iloc[0]} "
                f"{formatted_model} "
                f"{material}"
            )
            return self.normalize_spaces(title)
        elif self.listing_type == "Joint Listing (Same Design for Different Model or Year)":
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_year = join_models(models[0])
            formatted_model = format_year(model_year, split_years=False)
            brand = get_safe_value(self.df_filtered, 'Product Brand', "").iloc[0]
            style = get_safe_value(row, '款式', "")
            product = get_safe_value(row, '产品', "")
            brand_product = " ".join(filter(None, [brand, style, product]))
            title = (
                f"{brand_product} "
                "for "
                f"{get_safe_value(self.df_filtered, 'Make', '').iloc[0]} "
                f"{formatted_model} "
                f"{material}"
            )
            return self.normalize_spaces(title)
        elif self.listing_type == "Multiple Listing":
            products = self.df_filtered[['产品', '款式']].drop_duplicates().apply(
                lambda x: " ".join(filter(None, [get_safe_value(x, '款式', ""), get_safe_value(x, '产品')])), axis=1)
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_year = join_models(models[0])
            formatted_model = format_year(model_year, split_years=False)
            title = (
                f"{get_safe_value(self.df_filtered, 'Product Brand', '').iloc[0]} "
                f"{' & '.join(products)} "
                "for "
                f"{get_safe_value(self.df_filtered, 'Make', '').iloc[0]} "
                f"{formatted_model} "
                f"{material}"
            )
            return self.normalize_spaces(title)
        elif self.listing_type == "Single Product - Single Material Option":
            brand = get_safe_value(row, 'Product Brand', "")
            style = get_safe_value(row, '款式', "")
            product = get_safe_value(row, '产品', "")
            brand_product = " ".join(filter(None, [brand, style, product]))
            model_year = normalize_model(get_safe_value(row, 'Model / Chassis / Year'))
            formatted_model = format_year(model_year, split_years=False)
            title = (
                f"{brand_product} "
                "for "
                f"{get_safe_value(row, 'Make')} "
                f"{formatted_model} "
                f"{material}"
            )
            return self.normalize_spaces(title)
        return f"未知的 Listing Type: {self.listing_type}"
    
    def generate_description(self):
        """
        生成商品描述
        
        Returns:
            str: 生成的描述
        """
        if self.df_filtered is None or self.df_filtered.empty or not self.listing_type:
            return ""
        
        # 传递 listing_type 以确保材质处理正确
        material = get_material(self.df_filtered, detailed=True, listing_type=self.listing_type)
        row = self.get_row()
        
        if self.listing_type == "Single Product - Multiple Material Option":
            style = get_safe_value(row, '款式', "")
            model_year = normalize_model(get_safe_value(row, 'Model / Chassis / Year'))
            formatted_model = format_year(model_year, split_years=True)
            product_part = f"{style} {get_safe_value(row, '产品')}".strip()
            logger.debug(f"Model Year input: {model_year}, Formatted output: {formatted_model}")
            description = (
                f"Upgrade Your "
                f"{get_safe_value(row, 'Make')} "
                f"{formatted_model} "
                "with Aftermarket Parts - "
                f"{product_part} "
                f"{material} "
                "from "
                f"{get_safe_value(row, 'Product Brand')}"
            )
            return self.normalize_spaces(description)
        elif self.listing_type == "Bundle Product - Multiple Material Option":
            products = self.df_filtered[['产品', '款式']].drop_duplicates().apply(
                lambda x: f"{get_safe_value(x, '款式', '')} {get_safe_value(x, '产品')}".strip(), axis=1)
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_year = join_models(models[0])
            formatted_model = format_year(model_year, split_years=True)
            logger.debug(f"Model Year input: {model_year}, Formatted output: {formatted_model}")
            description = (
                f"Upgrade Your "
                f"{get_safe_value(self.df_filtered, 'Make', '').iloc[0]} "
                f"{formatted_model} "
                "with Aftermarket Parts - "
                f"{' & '.join(products)} "
                f"{material} "
                "from "
                f"{get_safe_value(self.df_filtered, 'Product Brand', '').iloc[0]}"
            )
            return self.normalize_spaces(description)
        elif self.listing_type == "Joint Listing (Same Design for Different Model or Year)":
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_year = join_models(models[0])
            formatted_model = format_year(model_year, split_years=True)
            logger.debug(f"Model Year input: {model_year}, Formatted output: {formatted_model}")
            style = get_safe_value(row, '款式', "")
            product_part = f"{style} {get_safe_value(row, '产品')}".strip()
            description = (
                f"Upgrade Your "
                f"{get_safe_value(self.df_filtered, 'Make', '').iloc[0]} "
                f"{formatted_model} "
                "with Aftermarket Parts - "
                f"{product_part} "
                f"{material} "
                "from "
                f"{get_safe_value(self.df_filtered, 'Product Brand', '').iloc[0]}"
            )
            return self.normalize_spaces(description)
        elif self.listing_type == "Multiple Listing":
            products = self.df_filtered[['产品', '款式']].drop_duplicates().apply(
                lambda x: f"{get_safe_value(x, '款式', '')} {get_safe_value(x, '产品')}".strip(), axis=1)
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_year = join_models(models[0])
            formatted_model = format_year(model_year, split_years=True)
            logger.debug(f"Model Year input: {model_year}, Formatted output: {formatted_model}")
            description = (
                f"Upgrade Your "
                f"{get_safe_value(self.df_filtered, 'Make', '').iloc[0]} "
                f"{formatted_model} "
                "with Aftermarket Parts - "
                f"{' & '.join(products)} "
                f"{material} "
                "from "
                f"{get_safe_value(self.df_filtered, 'Product Brand', '').iloc[0]}"
            )
            return self.normalize_spaces(description)
        elif self.listing_type == "Single Product - Single Material Option":
            style = get_safe_value(row, '款式', "")
            model_year = normalize_model(get_safe_value(row, 'Model / Chassis / Year'))
            formatted_model = format_year(model_year, split_years=True)
            product_part = f"{style} {get_safe_value(row, '产品')}".strip()
            logger.debug(f"Model Year input: {model_year}, Formatted output: {formatted_model}")
            description = (
                f"Upgrade Your "
                f"{get_safe_value(row, 'Make')} "
                f"{formatted_model} "
                "with Aftermarket Parts - "
                f"{product_part} "
                f"{material} "
                "from "
                f"{get_safe_value(row, 'Product Brand')}"
            )
            return self.normalize_spaces(description)
        return ""
    
    def generate(self):
        """
        同时生成标题和描述
        
        Returns:
            tuple: (标题, 描述)
        """
        return self.generate_title(), self.generate_description()
    
    def normalize_spaces(self, text):
        """
        规范化文本中的空格
        
        Args:
            text: 输入文本
            
        Returns:
            str: 规范化后的文本
        """
        return re.sub(r'\s+', ' ', text.strip())


# 向后兼容的函数接口
def generate_title(seq_number):
    """
    根据序号生成Title
    
    Args:
        seq_number: 产品序号
        
    Returns:
        str: 生成的标题
    """
    generator = HeaderGenerator(seq_number)
    return generator.generate_title()

def generate_description(seq_number):
    """
    根据序号生成Description
    
    Args:
        seq_number: 产品序号
        
    Returns:
        str: 生成的描述
    """
    generator = HeaderGenerator(seq_number)
    return generator.generate_description()


if __name__ == "__main__":
    try:
        seq_number = int(input("请输入序号: "))
    except ValueError:
        print("输入错误: 请输入一个有效的整数序号")
        exit()
    
    generator = HeaderGenerator(seq_number)
    title, description = generator.generate()
    
    print(f"===== Title =====")
    print(f"Title: {title}")
    print(f"===== Description =====")
    print(f"Description: {description}")