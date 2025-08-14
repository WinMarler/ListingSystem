"""
表格生成器
负责生成产品信息表格数据
"""

import pandas as pd
import logging
from generators.base import BaseGenerator
from data import (
    get_filtered_data, check_listing_type, get_material, get_package_content,
    get_installation_method, get_safe_value, process_hours, Trie
)
from config.constants import DEFAULT_PCS, DEFAULT_HOURS

# 导入模板常量
try:
    from config.templates import MATERIAL_OPTIONS, PATTERN_OPTIONS, BUMPER_REMOVAL
except ImportError:
    from config.templates import MATERIAL_OPTIONS, PATTERN_OPTIONS, BUMPER_REMOVAL

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Trie树用于材质查询
material_trie = Trie()
for mat_key, mat_info in MATERIAL_OPTIONS.items():
    variant = mat_info["variant"].lower().replace("/paintable", "").strip()
    material_trie.insert(variant, (mat_info["variant"], mat_info["description"]))

class TableGenerator(BaseGenerator):
    """
    表格生成器
    负责生成产品信息表格数据
    """
    
    def __init__(self, seq_number=None):
        """
        初始化表格生成器
        
        Args:
            seq_number: 产品序号，如果提供则立即加载数据
        """
        super().__init__(seq_number)
        self.materials = []
        self.patterns = []
        self.finishes = []
        self.has_frp = False
        self.product_type = ""
        self.table_data = []
        
        if seq_number is not None:
            self.prepare_data()
    
    def prepare_data(self):
        """
        准备生成表格所需的所有数据
        """
        if self.df_filtered is None or self.df_filtered.empty:
            return False
        
        # 提取材质信息
        self.materials = self.df_filtered['材质 - 简写'].dropna().str.lower().unique()
        
        # 修改纹路获取逻辑，按首次出现顺序收集纹路值，并排除 FRP or Carbon /Paintable 对应的 Paintable 纹路
        self.patterns = []
        seen_patterns = set()  # 用于去重
        for idx, row in self.df_filtered.iterrows():
            material = row['材质 - 简写'].lower() if pd.notna(row['材质 - 简写']) else ''
            pattern = row['纹路'].strip() if pd.notna(row['纹路']) else ''
            # 如果材质是 FRP or Carbon，且纹路是 Paintable，则跳过
            if 'frp or carbon' in material and pattern.lower() == 'paintable':
                continue
            if pattern and pattern not in seen_patterns:
                self.patterns.append(pattern)
                seen_patterns.add(pattern)
        
        # 提取其他信息
        self.finishes = self.df_filtered.get('封层', pd.Series([])).dropna().str.strip().unique()
        self.has_frp = any("frp" in mat for mat in self.materials)
        
        row = self.get_row()
        if row is not None:
            self.product_type = get_safe_value(row, 'Product Type', "")
        
        return True
    
    def generate_table_data(self):
        """
        生成表格数据
        """
        if self.df_filtered is None or self.df_filtered.empty:
            return []
        
        row = self.get_row()
        if row is None:
            return []
        
        # 定义非碳纤维材质
        non_carbon_materials = {"abs", "pp", "304不锈钢", "钛合金", "铝"}
        
        # 检查是否所有材质都是非碳纤维材质
        is_non_carbon_only = all(mat in non_carbon_materials for mat in self.materials)
        
        # 生成表格数据
        table_data = []
        table_data.append(f"Vehicle Make : {get_safe_value(row, 'Make')}")
        
        if self.listing_type in ["Joint Listing (Same Design for Different Model or Year)", "Multiple Listing", "Bundle Product - Multiple Material Option"]:
            models = self.df_filtered['Model / Chassis / Year'].unique()
            model_lines = models[0].split('\n')
            table_data.append("Vehicle Model & Chassis & Year :")
            for line in model_lines:
                if line.strip():
                    table_data.append(line.strip())
        else:
            model_year = get_safe_value(row, 'Model / Chassis / Year')
            model_lines = model_year.split('\n')
            table_data.append("Vehicle Model & Chassis & Year :")
            for line in model_lines:
                if line.strip():
                    table_data.append(line.strip())
        
        table_data.append(f"Vehicle Body Type : {get_safe_value(row, '车身类型 （全）')}")
        table_data.append(f"Brand : {get_safe_value(row, 'Product Brand')}")
        table_data.append(f"Product Category : {get_safe_value(row, 'Product Type')}")
        
        # 安装方法
        method_zh = get_safe_value(row, 'Installation Method')
        notes = get_safe_value(row, 'Installation Method Notes', '').strip()
        need_remove = get_safe_value(row, '是否需拆杠')
        installation_method = get_installation_method(method_zh, notes, need_remove)
        main_method = installation_method
        bumper_info = ""
        notes_info = ""
        if need_remove and need_remove.strip():
            bumper_removal = BUMPER_REMOVAL.get(need_remove.strip(), "")
            if bumper_removal:
                bumper_info = f"({bumper_removal})"
        if notes:
            notes_info = f"({notes})"
        installation_method = main_method
        if bumper_info:
            installation_method += f" {bumper_info}"
        if notes_info:
            installation_method += f" {notes_info}"
        table_data.append(f"Installation Method : {installation_method}")
        logger.debug(f"Seq {self.seq_number} - Installation Method: {installation_method}, Notes: {notes}")
        
        table_data.append("Professional Installation Recommendation : Professional installation recommended.")
        table_data.append("Installation Guide : Call in for instruction")
        
        # 包装内容
        if self.listing_type in ["Bundle Product - Multiple Material Option", "Multiple Listing"]:
            try:
                products = self.df_filtered[['产品', '单位', '产品实际件数']].drop_duplicates()
                contents = []
                for _, product_row in products.iterrows():
                    product = get_safe_value(product_row, '产品')
                    unit = get_safe_value(product_row, '单位')
                    pcs = get_safe_value(product_row, '产品实际件数', DEFAULT_PCS)
                    content = get_package_content(product, unit, pcs)
                    contents.append(content)
                table_data.append(f"Package Content : {' & '.join(contents)}")
            except Exception as e:
                table_data.append(f"Package Content : Error processing products . {str(e)}")
        else:
            try:
                product = get_safe_value(row, '产品')
                unit = get_safe_value(row, '单位')
                pcs = get_safe_value(row, '产品实际件数', DEFAULT_PCS)
                content = get_package_content(product, unit, pcs)
                table_data.append(f"Package Content : {content}")
            except Exception as e:
                table_data.append(f"Package Content : Error processing content . {str(e)}")
        
        # 材质信息
        material_field = "Material" if len(self.materials) == 1 else "Material Options"
        table_data.append(f"{material_field} :")
        if len(self.materials) == 0:
            table_data.append("Not specified")
        else:
            for mat in self.materials:
                found = False
                if mat in MATERIAL_OPTIONS:
                    variant = MATERIAL_OPTIONS[mat]["variant"]
                    description = MATERIAL_OPTIONS[mat]["description"]
                    table_data.append(f"{variant}:")
                    for desc_line in description.split('\n'):
                        cleaned_line = desc_line.lstrip('-').strip()
                        if cleaned_line:
                            table_data.append(f"- {cleaned_line}")
                    found = True
                else:
                    mat_base = mat.lower().replace("/paintable", "").strip()
                    result = material_trie.search(mat_base)
                    if result:
                        variant, description = result
                        table_data.append(f"{variant}:")
                        for desc_line in description.split('\n'):
                            cleaned_line = desc_line.lstrip('-').strip()
                            if cleaned_line:
                                table_data.append(f"- {cleaned_line}")
                        found = True
                if not found:
                    logger.warning(f"Seq {self.seq_number} - Material not found in MATERIAL_OPTIONS: {mat}")
                    table_data.append(f"{mat}:")
                    table_data.append("- Unknown material")
        
        # 纹路选项
        if not is_non_carbon_only:
            table_data.append("Pattern Options :")
            if len(self.patterns) == 0:
                if any("碳纤" in mat for mat in self.materials):
                    variant = PATTERN_OPTIONS["斜纹3K"]["variant"]
                    description = PATTERN_OPTIONS["斜纹3K"]["description"]
                    table_data.append(f"{variant}:")
                    table_data.append(f"{description}")
                else:
                    table_data.append("Not specified")
            else:
                pattern_map = {
                    "woven 3k": "斜纹3K",
                    "forged": "锻造",
                    "honeycomb": "蜂窝纹",
                    "3k": "斜纹3K"
                }
                for pattern in self.patterns:
                    pattern_key = pattern.lower().strip()
                    pattern_key = pattern_map.get(pattern_key, pattern_key)
                    if pattern_key in PATTERN_OPTIONS:
                        variant = PATTERN_OPTIONS[pattern_key]["variant"]
                        description = PATTERN_OPTIONS[pattern_key]["description"]
                        table_data.append(f"{variant}:")
                        table_data.append(f"{description}")
                    else:
                        logger.warning(f"Seq {self.seq_number} - Pattern not found in PATTERN_OPTIONS: {pattern}")
                        table_data.append(f"{pattern}:")
                        table_data.append("Unknown pattern")
        
        # 表面处理选项
        if not is_non_carbon_only:
            if len(self.finishes) == 1 and "gloss" in self.finishes[0].lower():
                table_data.append("Finish Options : Gloss Finish (default option)")
            elif len(self.finishes) > 0:
                finish_options = []
                has_gloss = any("gloss" in f.lower() for f in self.finishes)
                has_matte = any("matte" in f.lower() for f in self.finishes)
                if has_gloss or len(self.finishes) == 0:
                    finish_options.append("Gloss Finish (default option)")
                if has_matte:
                    finish_options.append("Matte Finish (10% extra charge, made to order)")
                if self.has_frp:
                    finish_options.append("FRP or Carbon / Paintable")
                table_data.append(f"Finish Options : {' / '.join(finish_options)}")
            else:
                if self.has_frp:
                    table_data.append("Finish Options : Gloss Finish (default option) / Matte Finish (10% extra charge, made to order) / FRP or Carbon / Paintable")
                else:
                    table_data.append("Finish Options : Gloss Finish (default option) / Matte Finish (10% extra charge, made to order)")
        
        # 安装时间
        hours_series = self.df_filtered['Installation Hours']
        first_non_null_hour = DEFAULT_HOURS
        for hour in hours_series:
            if pd.notna(hour):
                first_non_null_hour = hour
                break
        table_data.append(f"Estimate Installation Hours : {process_hours(first_non_null_hour)}")
        
        # 附加信息（基于Product Type和备注）
        additional_info_parts = []
        product_type_lower = self.product_type.lower()
        product_type_mappings = {
            "引擎盖": "hood",
            "前杠": "bumper",
            "后杠": "bumper",
            "行李箱盖": "trunk lid"
        }
        normalized_product_type = product_type_lower
        for zh_term, en_term in product_type_mappings.items():
            if zh_term in product_type_lower:
                normalized_product_type = en_term
                break
        
        if "hood" in normalized_product_type or "trunk lid" in normalized_product_type:
            additional_info_parts.append("For Hoods, Trunk Lids Product, unless stated otherwise, may require re-use of some factory parts for a complete installation")
        if "bumper" in normalized_product_type:
            bumper_note = "Please note before purchasing - For bumpers made with FRP or Carbon material, please expect some modifications and adjustments for the best results, sanding, drilling and adding body filler is to be expected."
            additional_info_parts.append(bumper_note)
        
        # 添加备注
        remarks = get_safe_value(row, '备注', "").strip()
        if remarks:
            additional_info_parts.append(f"({remarks})")
        
        # 拼接附加信息
        additional_info = " ".join(additional_info_parts) if additional_info_parts else "-"
        table_data.append(f"Additional Information : {additional_info}")
        logger.debug(f"Seq {self.seq_number} - Additional Information: {additional_info}, Product Type: {self.product_type}, Remarks: {remarks}")
        
        self.table_data = table_data
        return table_data
    
    def generate(self):
        """
        生成表格数据
        
        Returns:
            list: 表格数据
        """
        return self.generate_table_data()


# 向后兼容的函数接口
def generate_html_table(seq_number):
    """
    根据序号生成表格数据
    
    Args:
        seq_number: 产品序号
        
    Returns:
        list: 表格数据行列表
    """
    generator = TableGenerator(seq_number)
    table_data = generator.generate()
    return table_data


if __name__ == "__main__":
    try:
        seq_number = int(input("请输入序号: "))
    except ValueError:
        print("输入错误: 请输入一个有效的整数序号")
        exit()
    
    generator = TableGenerator(seq_number)
    table_data = generator.generate()
    
    print(f"===== 表格数据 =====")
    for line in table_data:
        print(line)