"""
HTML生成器模块
负责生成产品页面的HTML内容，使用Jinja2模板
"""
import pandas as pd
import os
import re
import logging
import html
from typing import List, Dict, Any, Tuple, Optional, Set, Union, Callable
from jinja2 import Environment, FileSystemLoader
from .base import BaseGenerator
from .header import HeaderGenerator
from .table import TableGenerator
# 修改为绝对导入，参考其他模块
from data import get_safe_value, get_installation_method, Trie
from config.constants import HTML_OUTPUT_FOLDER
from config.templates import (
    MATERIAL_OPTIONS, PATTERN_OPTIONS, BUMPER_REMOVAL, 
    BRAND_LINKS, BRAND_DESCRIPTIONS
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HtmlGenerator(BaseGenerator):
    """
    HTML生成器类
    负责生成产品的HTML页面内容
    """
    
    def __init__(self, seq_number=None):
        """
        初始化HTML生成器
        
        Args:
            seq_number: 产品序号，如果提供则立即加载数据
        """
        super().__init__(seq_number)
        self.material_trie = self._initialize_material_trie()
        self.header_generator = HeaderGenerator()
        self.table_generator = TableGenerator()
        self.html_output = ""
        # 计算 config 目录路径（相对于 html.py 所在目录）
        config_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'config'))
        logger.debug(f"Loading templates from: {config_dir}")
        self.jinja_env = Environment(loader=FileSystemLoader(config_dir))
        
        if seq_number is not None:
            self.generate()
    
    def _initialize_material_trie(self) -> Trie:
        """
        初始化材质Trie树
        
        Returns:
            Trie: 初始化后的材质Trie树
        """
        material_trie = Trie()
        for mat_key, mat_info in MATERIAL_OPTIONS.items():
            key_lower = mat_key.lower().replace("/paintable", "").strip()
            material_trie.insert(key_lower, (mat_info["variant"], mat_info["description"]))
            variant_lower = mat_info["variant"].lower().replace("/paintable", "").strip()
            material_trie.insert(variant_lower, (mat_info["variant"], mat_info["description"]))
        return material_trie
    
    def _process_option(self, 
                       options: List[str], 
                       mapping: Dict[str, Dict[str, str]], 
                       default_key: Optional[str] = None, 
                       trie: Optional[Trie] = None, 
                       format_html: Callable[[str, str], str] = None,
                       post_process: Optional[Callable[[List[str]], str]] = None,
                       normalize_key: Optional[Callable[[str], str]] = None) -> Tuple[Set[str], str]:
       
        normalized_options = set()
        html_entries = []
        
        if not options and default_key and default_key in mapping:
            variant = mapping[default_key]["variant"]
            description = mapping[default_key]["description"]
            normalized_options.add(variant.lower())
            if format_html:
                html_entries.append(format_html(variant, description))
            logger.debug(f"Seq {self.seq_number} - Using default option: {variant}")
            return normalized_options, "\n".join(html_entries) or "<p>Not specified</p>"
        
        if not options:
            return normalized_options, "<p>Not specified</p>"
        
        for opt in options:
            found = False
            opt_key = opt.lower().strip() if normalize_key is None else normalize_key(opt)
            
            # 直接查找映射表
            if opt_key in mapping:
                variant = mapping[opt_key]["variant"]
                description = mapping[opt_key]["description"]
                normalized_options.add(variant.lower())
                found = True
            else:
                # 尝试通过变体名称查找
                for key, info in mapping.items():
                    if opt_key == info["variant"].lower():
                        variant = info["variant"]
                        description = info["description"]
                        normalized_options.add(variant.lower())
                        found = True
                        break
            
            # 使用Trie查找
            if not found and trie:
                result = trie.search(opt_key.replace("/paintable", "").strip())
                if result:
                    variant, description = result
                    normalized_options.add(variant.lower())
                    found = True
            
            # 未找到，使用原始值
            if not found:
                variant = opt
                description = "Unknown option"
                normalized_options.add(opt.lower())
                logger.warning(f"Seq {self.seq_number} - Option not found: {opt}")
            
            if format_html:
                html_entries.append(format_html(variant, description))
        
        html_output = "\n".join(html_entries) if html_entries else "<p>Not specified</p>"
        if post_process:
            html_output = post_process(html_entries)
        
        logger.debug(f"Seq {self.seq_number} - Processed options: {normalized_options}, HTML: {html_output[:100]}...")
        return normalized_options, html_output
    
    def _process_materials(self, materials: List[str]) -> Tuple[Set[str], str]:
        """
        处理材质信息，返回规范化的材质集合和HTML内容

        Args:
            materials: 材质列表

        Returns:
            Tuple[Set[str], str]: 规范化的材质集合和HTML内容
        """
        # 转换为列表，确保兼容 numpy 数组
        materials = list(materials) if hasattr(materials, '__len__') and len(materials) > 0 else []

        normalized_materials = set()
        material_entries = []

        if not materials:
            return normalized_materials, "<p>Not specified</p>"

        for mat in materials:
            found = False
            mat_lower = mat.lower().strip()
            # 尝试直接查找材质
            if mat_lower in MATERIAL_OPTIONS:
                variant = MATERIAL_OPTIONS[mat_lower]["variant"]
                description = MATERIAL_OPTIONS[mat_lower]["description"]
                normalized_materials.add(variant.lower())
                found = True
            else:
                # 尝试通过变体名称查找
                for mat_key, mat_info in MATERIAL_OPTIONS.items():
                    if mat_lower == mat_info["variant"].lower():
                        variant = mat_info["variant"]
                        description = mat_info["description"]
                        normalized_materials.add(variant.lower())
                        found = True
                        break

            # 如果仍未找到，使用Trie搜索
            if not found:
                mat_base = mat_lower.replace("/paintable", "").strip()
                result = self.material_trie.search(mat_base)
                if result:
                    variant, description = result
                    normalized_materials.add(variant.lower())
                    found = True
                else:
                    variant = mat
                    description = "Unknown material"
                    normalized_materials.add(mat_lower)
                    logger.warning(f"Seq {self.seq_number} - Material not found in MATERIAL_OPTIONS: {mat}")

            # 生成材质HTML条目
            desc_lines = [f"- {line.lstrip('-').strip()}" for line in description.split('\n') if line.strip()]
            formatted_desc = '<br>'.join(desc_lines)
            if variant == "FRP or Carbon/Paintable":
                material_entries.append(f"<p><span style=\"text-decoration: underline;\">{variant}:<br></span></p>\n<p>{formatted_desc}</p>")
            else:
                material_entries.append(f"<p><span style=\"text-decoration: underline;\">{variant}:</span></p>\n<p>{formatted_desc}</p>")

        material_html = "<p style=\"margin: 1em 0;\"> </p>\n".join(material_entries)
        return normalized_materials, material_html
    
    def _process_patterns(self, patterns: List[str], is_non_carbon_only: bool, materials: List[str]) -> str:
        """
        处理纹路信息，返回HTML内容
        """
        lower_materials = [mat.lower() for mat in materials]
        has_pp_abs = any(m.startswith("pp") or m == "abs" for m in lower_materials)

        # 非碳纤维且 PP/ABS → 删除 Pattern
        if is_non_carbon_only and has_pp_abs:
            return ""

        if is_non_carbon_only:
            return ""
        
        def format_pattern_html(variant: str, description: str) -> str:
            return f"<p><span style=\"text-decoration: underline;\">{variant}:</span></p>\n<p>{description}</p>"
        
        def post_process(entries: List[str]) -> str:
            html = "<p style=\"margin: 1em 0;\"> </p>\n".join(entries)
            html += '<p><br><br>*To place order for other bespoke or creative options, please email or call in.</p>\n<p style="margin: 1em 0;"> </p>'
            return html
        
        def normalize_pattern_key(key: str) -> str:
            pattern_map = {
                "woven 3k": "斜纹3K",
                "3k": "斜纹3K",
                "forged": "锻造",
                "honeycomb": "蜂窝纹"
            }
            return pattern_map.get(key.lower().strip(), key.lower().strip())
        
        default_key = "斜纹3K" if any("碳纤" in mat.lower() for mat in materials) else None
        
        _, html_output = self._process_option(
            options=patterns,
            mapping=PATTERN_OPTIONS,
            default_key=default_key,
            format_html=format_pattern_html,
            post_process=post_process,
            normalize_key=normalize_pattern_key
        )
        return html_output
    
    def _process_finish_options(self, finishes: List[str], is_non_carbon_only: bool, has_frp: bool, materials: List[str]) -> str:
        """
        处理表面处理选项，返回HTML内容
        """
        lower_materials = [mat.lower() for mat in materials]
        has_abs = any(m == "abs" for m in lower_materials)
        has_pp = any(m.startswith("pp") for m in lower_materials)

        # ABS 材质固定返回指定文案
        if has_abs:
            return (
                "Gloss Black Finish (default option)<p>&nbsp;</p>"
                "<p>*To place order for other bespoke or creative options, please email or call in.</p>"
            )
        
        # PP 材质固定返回指定文案
        if has_pp:
            return (
                "Primer Finish (default option)<p>&nbsp;</p>"
                "<p>*To place order for other bespoke or creative options, please email or call in.</p>"
            )

        if is_non_carbon_only:
            return ""
        
        finish_options = []
        has_gloss = any("gloss" in f.lower() for f in finishes)
        has_matte = any("matte" in f.lower() for f in finishes)
        
        if len(finishes) == 0:
            finish_options.append("Gloss Finish (default option)")
            if has_frp:
                finish_options.append("FRP or Carbon / Paintable")
        else:
            if has_gloss:
                finish_options.append("Gloss Finish (default option)")
            if has_matte:
                finish_options.append("Matte Finish (10% extra charge, made to order)")
            if has_frp:
                finish_options.append("FRP or Carbon / Paintable")
        
        return " / ".join(finish_options)
    
    def _process_model_year(self, table_data: List[str]) -> Tuple[str, str, List[str]]:
        """
        处理模型和年份信息
        
        Args:
            table_data: 表格数据
            
        Returns:
            Tuple[str, str, List[str]]: 模型底盘信息，年份信息，模型年份字段列表
        """
        model_chassis = ""
        vehicle_year = ""
        model_year_fields = []
        
        start_index = -1
        for i, line in enumerate(table_data):
            if line.startswith("Vehicle Model & Chassis & Year :"):
                start_index = i + 1
                break
        
        if start_index == -1:
            return model_chassis, vehicle_year, model_year_fields
        
        model_year_lines = []
        for line in table_data[start_index:]:
            if line.startswith("Vehicle Body Type :"):
                break
            if line.strip():
                model_year_lines.append(line.strip())
        
        if not model_year_lines:
            return model_chassis, vehicle_year, model_year_fields
        
        year_pattern = r'\d{4}(?:-\d{4}|-ON)?'
        years = []
        for line in model_year_lines:
            matches = re.findall(year_pattern, line)
            years.extend(matches)
        
        unique_years = list(dict.fromkeys(years))
        if len(unique_years) == 1:
            vehicle_year = unique_years[0]
            model_chassis_lines = [re.sub(year_pattern, '', line).strip() for line in model_year_lines]
            model_chassis = "<br>\n".join([line for line in model_chassis_lines if line])
            model_year_fields = ["Vehicle Model & Chassis", "Vehicle Year"]
        else:
            model_chassis = "<br>\n".join(model_year_lines)
            model_year_fields = ["Vehicle Model & Chassis & Year"]
        
        return model_chassis, vehicle_year, model_year_fields
    
    def _format_description(self, description: str, brand: str) -> str:
        """
        格式化描述内容
        
        Args:
            description: 原始描述
            brand: 品牌名称
            
        Returns:
            str: 格式化后的HTML描述
        """
        brand_html = f'<span style="color:#2b69d1;">{brand}</span>'
        if brand in BRAND_LINKS:
            link_info = BRAND_LINKS[brand]
            if link_info["url"]:
                brand_html = f'<a style="color:#2b69d1;" href="{link_info["url"]}"><span style="color:#2b69d1">{brand}</span></a>'
        
        desc_parts = description.rsplit(" from ", 1)
        if len(desc_parts) == 2:
            main_desc = desc_parts[0]
            desc_subparts = main_desc.rsplit(" ", 1)
            if len(desc_subparts) == 2:
                product_desc = desc_subparts[0]
                material_desc = desc_subparts[1]
            else:
                product_desc = main_desc
                material_desc = ""
        else:
            product_desc = description
            material_desc = ""
        
        product_desc = html.escape(product_desc)
        material_desc = html.escape(material_desc)
        
        product_desc = self.normalize_spaces(product_desc)
        material_desc = self.normalize_spaces(material_desc)
        
        return (
            f'<span style="color: #000000;">{product_desc}</span> '
            f'<span style="color: #000000;">{material_desc}</span> '
            f'from '
            f'{brand_html}'
        )
    
    def _process_additional_info(self, row: pd.Series) -> str:
        """
        处理附加信息
        
        Args:
            row: 数据行
            
        Returns:
            str: 格式化的附加信息
        """
        additional_info_parts = []
        product_type = get_safe_value(row, 'Product Type', "").lower()
        
        # 产品类型映射
        product_type_mappings = {
            "引擎盖": "hood",
            "前杠": "bumper",
            "后杠": "bumper",
            "行李箱盖": "trunk lid"
        }
        normalized_product_type = product_type
        for zh_term, en_term in product_type_mappings.items():
            if zh_term in product_type:
                normalized_product_type = en_term
                break
        
        # 根据产品类型生成附加信息
        if "hood" in normalized_product_type or "trunk lid" in normalized_product_type:
            additional_info_parts.append("For Hoods, Trunk Lids Product, unless stated otherwise, may require re-use of some factory parts for a complete installation")
        if "bumper" in normalized_product_type:
            bumper_note = "Please note before purchasing - For bumpers made with FRP or Carbon material, please expect some modifications and adjustments for the best results, sanding, drilling and adding body filler is to be expected."
            additional_info_parts.append(bumper_note)
        
        # 添加备注
        remarks = get_safe_value(row, '备注', '').strip()
        if remarks:
            additional_info_parts.append(f"({remarks})")
        
        # 拼接附加信息
        additional_info = " ".join(additional_info_parts) if additional_info_parts else " "
        # 替换换行符为HTML换行（仅限bumper_note中的换行）
        additional_info = additional_info.replace('\n', '<br>')
        logger.debug(f"Seq {self.seq_number} - Additional Information: {additional_info}")
        return additional_info
    
    def generate(self) -> str:
        """
        生成HTML内容
        """
        if self.df_filtered is None or self.df_filtered.empty or not self.listing_type:
            logger.error(f"Seq {self.seq_number} - Product data not found")
            return ""
        
        self.table_generator.load_data(self.seq_number)
        table_data = self.table_generator.generate_table_data()
        if not table_data:
            logger.error(f"Seq {self.seq_number} - Failed to generate table data")
            return ""
        
        row = self.get_row()
        if row is None:
            logger.error(f"Seq {self.seq_number} - Row data is empty")
            return ""
        
        self.header_generator.load_data(self.seq_number)
        description = self.header_generator.generate_description().strip()
        brand = get_safe_value(row, 'Product Brand', '').strip()
        description_html = self._format_description(description, brand)
        
        materials = self.df_filtered['材质 - 简写'].dropna().str.strip().unique()
        normalized_materials, material_html = self._process_materials(materials)
        
        # 非碳纤维判断优化（不依赖集合）
        is_non_carbon_only = all(
            not ("carbon" in mat or "碳纤" in mat)
            for mat in normalized_materials
        )
        lower_materials = [mat.lower() for mat in materials]
        has_pp_abs = any(m.startswith("pp") or m == "abs" for m in lower_materials)

        model_chassis, vehicle_year, model_year_fields = self._process_model_year(table_data)
        
        patterns = []
        seen_patterns = set()
        for idx, row in self.df_filtered.iterrows():
            material = row['材质 - 简写'].lower() if pd.notna(row['材质 - 简写']) else ''
            pattern = row['纹路'].strip() if pd.notna(row['纹路']) else ''
            if 'frp or carbon' in material and pattern.lower() == 'paintable':
                continue
            if pattern and pattern not in seen_patterns:
                patterns.append(pattern)
                seen_patterns.add(pattern)
        
        pattern_html = self._process_patterns(patterns, is_non_carbon_only, materials)
        
        finishes = self.df_filtered.get('封层', pd.Series([])).dropna().str.strip().unique()
        has_frp = any("frp" in mat.lower() for mat in materials)
        finish_html = self._process_finish_options(finishes, is_non_carbon_only, has_frp, materials)
        
        # 字段顺序
        fields = ["Vehicle Make"]
        base_fields = [
            "Vehicle Body Type",
            "Brand",
            "Product Category",
            "Installation Method",
            "Professional Installation Recommendation",
            "Installation Guide",
            "Package Content",
        ]
        
        material_field = "Material" if len(materials) == 1 else "Material Options"
        base_fields.append(material_field)
        
        # 新逻辑：非碳纤维 + PP/ABS 也加入 Finish Options
        if not is_non_carbon_only or (is_non_carbon_only and has_pp_abs):
            base_fields.append("Carbon Pattern Options")
            # 如果是非碳纤维 + PP/ABS，字段名改成 "Color & Finish Options"
            if is_non_carbon_only and has_pp_abs:
                base_fields.append("Color & Finish Options")
            else:
                base_fields.append("Finish Options")

        
        base_fields.extend([
            "Estimate Installation Hours",
            "Additional Information"
        ])
        
        fields[1:1] = model_year_fields
        fields.extend([f for f in base_fields if f not in fields])
        
        fields_data = {}
        table_data_dict = {line.split(':', 1)[0].strip(): line.split(':', 1)[1].strip() for line in table_data if ':' in line}
        for field in fields:
            if field == "Vehicle Model & Chassis":
                fields_data[field] = model_chassis
            elif field == "Vehicle Year":
                fields_data[field] = vehicle_year
            elif field == "Vehicle Model & Chassis & Year":
                fields_data[field] = model_chassis
            elif field in ["Material", "Material Options"]:
                fields_data[field] = material_html
            elif field == "Carbon Pattern Options":
                fields_data[field] = pattern_html
            elif field in ["Finish Options", "Color & Finish Options"]:
                fields_data[field] = finish_html
            elif field == "Installation Method":
                method_zh = get_safe_value(row, 'Installation Method', '')
                notes = get_safe_value(row, 'Installation Method Notes', '').strip()
                need_remove = get_safe_value(row, '是否需拆杠', '')
                main_method = get_installation_method(method_zh, notes, need_remove)
                bumper_info = ""
                notes_info = ""
                if need_remove and need_remove.strip():
                    bumper_removal = BUMPER_REMOVAL.get(need_remove.strip(), "")
                    if bumper_removal:
                        bumper_info = f"({bumper_removal})"
                if notes:
                    notes_info = f"({notes})"
                value = main_method
                if bumper_info:
                    value += f" {bumper_info}"
                if notes_info:
                    value += f" {notes_info}"
                fields_data[field] = value
            elif field == "Brand":
                value = f'<span style="color:#2b69d1;">{brand}</span>'
                if brand in BRAND_LINKS:
                    link_info = BRAND_LINKS[brand]
                    if link_info["url"]:
                        value = f'<a style="color:#2b69d1;" href="{link_info["url"]}" title="{link_info["title"]}"><span style="color:#2b69d1">{brand}</span></a>'
                fields_data[field] = value
            elif field == "Installation Guide":
                fields_data[field] = "Call in for instructions"
            elif field == "Additional Information":
                fields_data[field] = self._process_additional_info(row)
            elif field == "Vehicle Body Type":
                fields_data[field] = table_data_dict.get(field, "").replace('\n', '<br>')
            else:
                fields_data[field] = table_data_dict.get(field, "")
        
        try:
            template = self.jinja_env.get_template('product.html')
        except Exception as e:
            logger.error(f"Seq {self.seq_number} - Failed to load template: {str(e)}")
            return ""
        
        template_data = {
            'description_html': description_html,
            'fields': [(field, fields_data[field]) for field in fields],
            'brand_description': BRAND_DESCRIPTIONS.get(brand, {}).get('content', '')
        }
        
        try:
            html_output = template.render(**template_data)
        except Exception as e:
            logger.error(f"Seq {self.seq_number} - Failed to render template: {str(e)}")
            return ""
        
        self.html_output = html_output
        return html_output

    def save_html(self, output_folder: str = HTML_OUTPUT_FOLDER) -> str:
        """
        保存HTML内容到文件
        
        Args:
            output_folder: 输出文件夹路径
            Returns:
            str: 保存的文件路径
        """
        if not self.html_output:
            self.generate()
        
        if not self.html_output:
            logger.error(f"Seq {self.seq_number} - Failed to generate HTML content")
            return ""
        
        os.makedirs(output_folder, exist_ok=True)
        file_path = os.path.join(output_folder, f"seq{self.seq_number}.html")
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(self.html_output)
        
        logger.info(f"Seq {self.seq_number} - HTML file saved to: {os.path.abspath(file_path)}")
        return os.path.abspath(file_path)


# 向后兼容的函数接口
def generate_product_html(seq_number: int) -> str:
    """
    根据序号生成产品HTML
    
    Args:
        seq_number: 产品序号
        
    Returns:
        str: 生成的HTML内容，如果生成失败则返回空字符串
    """
    generator = HtmlGenerator(seq_number)
    return generator.generate() or ""


if __name__ == "__main__":
    try:
        seq_number = int(input("请输入序号: "))
    except ValueError:
        logger.error("输入错误: 请输入一个有效的整数序号")
        exit(1)
    
    generator = HtmlGenerator(seq_number)
    html_file_path = generator.save_html()
    
    if html_file_path:
        print(f"HTML file saved successfully: {html_file_path}")
    else:
        print(f"Failed to generate HTML file for seq {seq_number}")