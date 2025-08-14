"""
价格计算器模块
负责生成产品的价格和比较价格信息
"""
from decimal import Decimal, ROUND_UP 
import pandas as pd
import math
import logging
from typing import List, Dict, Tuple, Optional, Any, Union
from generators.base import BaseGenerator
from data import get_safe_value
# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PriceCalculator(BaseGenerator):
    """
    价格计算器类
    负责计算各种材质的价格、比较价格和附加选项价格
    """
    
    # 材质分类映射
    MATERIAL_MAPPING = {
        'FRP': 'FRP or Carbon',
        'Pre-preg Carbon': 'Full Carbon',
        'Partial Pre-preg Carbon': 'Partial Carbon',
        'Single-sided Pre-preg Carbon': 'Single-sided Carbon',
        'Double-sided Pre-preg Carbon': 'Double-sided Carbon',
        'Vacuumed Carbon': 'Full Carbon',
        'Partial Vacuumed Carbon': 'Partial Carbon',
        'Single-sided Vacuumed Carbon': 'Single-sided Carbon',
        'Double-sided Vacuumed Carbon': 'Double-sided Carbon',
        'FRP or Carbon': 'FRP or Carbon',
        'Full FRP': 'FRP or Carbon',
    }

    # 附加选项加成因子
    ADD_ON_FACTORS = {
        'Matte': 1.1,
        'Forged': 1.2,
        'Honeycomb': 1.2,
        'Forged and Woven Carbon Fiber Mix': 1.2
    }
    
    def __init__(self, seq_number=None, excel_file="product.xls"):
        """
        初始化价格计算器
        
        Args:
            seq_number: 产品序号，如果提供则立即加载数据
            excel_file: Excel文件路径
        """
        super().__init__(seq_number)
        self.excel_file = excel_file
        self.price_results = []
        self.weight_info = "Weight: N/A"
        
        if seq_number is not None:
            self.generate()
    
    def classify_material(self, material_short: str) -> str:
        """
        根据材质简写分类材质类型
        
        Args:
            material_short: 材质简写
            
        Returns:
            str: 材质类型
        """
        return self.MATERIAL_MAPPING.get(material_short.strip() if material_short else 'Unknown', 'Other')
    
    def infer_prices(self, prices_by_material: Dict[str, Optional[float]], 
                     brand: str = "Unknown", product_type: str = "Unknown") -> Tuple[Dict[str, float], Dict[str, str]]:
        """
        根据已知价格推算其他材质价格，返回价格和计算注释，考虑厂商和产品类型的特殊规则
        
        Args:
            prices_by_material: 各材质的已知价格
            brand: 品牌名称
            product_type: 产品类型
            
        Returns:
            Tuple[Dict[str, float], Dict[str, str]]: 推算的价格和价格来源说明
        """
        known_prices = {mat: price for mat, price in prices_by_material.items() if price is not None}
        inferred_prices = {mat: prices_by_material.get(mat, None) for mat in self.MATERIAL_MAPPING.values()}
        price_source = {mat: f"{int(price)} (direct)" for mat, price in known_prices.items() if price is not None}

        if not known_prices:
            for mat in inferred_prices:
                inferred_prices[mat] = 0
                price_source[mat] = "0 (default)"
            return inferred_prices, price_source

        # 判断是否为 SPECTER PLUS 厂商
        is_specter_plus = brand.strip().upper() == "SPECTER PLUS"
        is_hood = product_type.strip().lower() == "hood"

        # 定义碳纤维材质列表
        carbon_materials = ['Full Carbon', 'Partial Carbon', 'Single-sided Carbon', 'Double-sided Carbon']

        # 1. 确定实际存在的碳纤维材质（源数据中明确存在的）
        existing_carbon_materials = [mat for mat in carbon_materials if mat in prices_by_material]

        # 2. 优先使用实际存在的碳纤维材质推算其他碳纤维材质价格
        carbon_known = {mat: price for mat, price in known_prices.items() if mat in existing_carbon_materials}

        if carbon_known:
            # SPECTER PLUS 规则：半碳 = 全碳 * 0.8，双面 = 单面 * 1.4
            if is_specter_plus:
                # 已知 Full Carbon
                if 'Full Carbon' in carbon_known:
                    base_full = carbon_known['Full Carbon']
                    if 'Partial Carbon' in existing_carbon_materials and 'Partial Carbon' not in carbon_known:
                        inferred_prices['Partial Carbon'] = math.ceil(base_full * 0.8)
                        price_source['Partial Carbon'] = f"{int(base_full)} * 0.8 = {inferred_prices['Partial Carbon']} (SPECTER PLUS rule)"
                    if 'Single-sided Carbon' in existing_carbon_materials and 'Single-sided Carbon' not in carbon_known:
                        inferred_prices['Single-sided Carbon'] = math.ceil(inferred_prices.get('Partial Carbon', base_full))
                        if inferred_prices['Single-sided Carbon'] is not None:
                            single_price = int(inferred_prices['Single-sided Carbon'])
                            source_mat = 'Partial Carbon' if 'Partial Carbon' in inferred_prices else 'Full Carbon'
                            price_source['Single-sided Carbon'] = f"{single_price} (assumed equal to {source_mat})"
                    if 'Double-sided Carbon' in existing_carbon_materials and 'Double-sided Carbon' not in carbon_known and 'Single-sided Carbon' in inferred_prices:
                        inferred_prices['Double-sided Carbon'] = math.ceil(inferred_prices['Single-sided Carbon'] * 1.4)
                        price_source['Double-sided Carbon'] = f"{int(inferred_prices['Single-sided Carbon'])} * 1.4 = {inferred_prices['Double-sided Carbon']}"

                # 已知 Partial Carbon
                elif 'Partial Carbon' in carbon_known:
                    base_partial = carbon_known['Partial Carbon']
                    if 'Full Carbon' in existing_carbon_materials and 'Full Carbon' not in carbon_known:
                        inferred_prices['Full Carbon'] = math.ceil(base_partial / 0.8)
                        partial_price = int(base_partial)
                        full_price = inferred_prices['Full Carbon']
                        price_source['Full Carbon'] = f"{partial_price} / 0.8 = {full_price} (ceiled to {full_price} via SPECTER PLUS rule)"
                    if 'Single-sided Carbon' in existing_carbon_materials and 'Single-sided Carbon' not in carbon_known:
                        inferred_prices['Single-sided Carbon'] = math.ceil(base_partial)
                        if inferred_prices['Single-sided Carbon'] is not None:
                            single_price = int(inferred_prices['Single-sided Carbon'])
                            price_source['Single-sided Carbon'] = f"{single_price} (assumed equal to Partial Carbon)"
                    if 'Double-sided Carbon' in existing_carbon_materials and 'Double-sided Carbon' not in carbon_known and 'Single-sided Carbon' in inferred_prices:
                        inferred_prices['Double-sided Carbon'] = math.ceil(inferred_prices['Single-sided Carbon'] * 1.4)
                        price_source['Double-sided Carbon'] = f"{int(inferred_prices['Single-sided Carbon'])} * 1.4 = {inferred_prices['Double-sided Carbon']}"

                # 已知 Single-sided Carbon
                elif 'Single-sided Carbon' in carbon_known:
                    base_single = carbon_known['Single-sided Carbon']
                    if 'Double-sided Carbon' in existing_carbon_materials and 'Double-sided Carbon' not in carbon_known:
                        inferred_prices['Double-sided Carbon'] = math.ceil(base_single * 1.4)
                        price_source['Double-sided Carbon'] = f"{int(base_single)} * 1.4 = {inferred_prices['Double-sided Carbon']}"
                    if 'Partial Carbon' in existing_carbon_materials and 'Partial Carbon' not in carbon_known:
                        inferred_prices['Partial Carbon'] = math.ceil(base_single)
                        price_source['Partial Carbon'] = f"{int(base_single)} (assumed equal to Single-sided Carbon)"
                    if 'Full Carbon' in existing_carbon_materials and 'Full Carbon' not in carbon_known and inferred_prices.get('Partial Carbon') is not None:
                        inferred_prices['Full Carbon'] = math.ceil(inferred_prices['Partial Carbon'] / 0.8)
                        partial_price = int(inferred_prices['Partial Carbon'])
                        full_price = inferred_prices['Full Carbon']
                        price_source['Full Carbon'] = f"{partial_price} / 0.8 = {full_price} (ceiled to {full_price} via SPECTER PLUS rule)"

                # 已知 Double-sided Carbon
                elif 'Double-sided Carbon' in carbon_known:
                    base_double = carbon_known['Double-sided Carbon']
                    if 'Single-sided Carbon' in existing_carbon_materials and 'Single-sided Carbon' not in carbon_known:
                        inferred_prices['Single-sided Carbon'] = math.ceil(base_double / 1.4)
                        price_source['Single-sided Carbon'] = f"{int(base_double)} / 1.4 = {inferred_prices['Single-sided Carbon']}"
                    if 'Partial Carbon' in existing_carbon_materials and 'Partial Carbon' not in carbon_known:
                        inferred_prices['Partial Carbon'] = math.ceil(base_double / 1.4)
                        price_source['Partial Carbon'] = f"{int(base_double)} / 1.4 = {inferred_prices['Partial Carbon']} (from Double-sided Carbon)"
                    if 'Full Carbon' in existing_carbon_materials and 'Full Carbon' not in carbon_known and inferred_prices.get('Partial Carbon') is not None:
                        inferred_prices['Full Carbon'] = math.ceil(inferred_prices['Partial Carbon'] / 0.8)
                        partial_price = int(inferred_prices['Partial Carbon'])
                        full_price = inferred_prices['Full Carbon']
                        price_source['Full Carbon'] = f"{partial_price} / 0.8 = {full_price} (ceiled to {full_price} via SPECTER PLUS rule)"

            # 非 SPECTER PLUS 规则：半碳升全碳 * 1.7，半碳升双面 * 1.4
            else:
                # 已知 Partial Carbon
                if 'Partial Carbon' in carbon_known:
                    base_partial = carbon_known['Partial Carbon']
                    if 'Full Carbon' in existing_carbon_materials and 'Full Carbon' not in carbon_known:
                        inferred_prices['Full Carbon'] = math.ceil(base_partial * 1.7)
                        partial_price = int(base_partial)
                        full_price = inferred_prices['Full Carbon']
                        price_source['Full Carbon'] = f"{partial_price} * 1.7 = {full_price} (ceiled to {full_price})"
                    if 'Single-sided Carbon' in existing_carbon_materials and 'Single-sided Carbon' not in carbon_known:
                        inferred_prices['Single-sided Carbon'] = math.ceil(base_partial)
                        if inferred_prices['Single-sided Carbon'] is not None:
                            single_price = int(inferred_prices['Single-sided Carbon'])
                            price_source['Single-sided Carbon'] = f"{single_price} (assumed equal to Partial Carbon)"
                    if 'Double-sided Carbon' in existing_carbon_materials and 'Double-sided Carbon' not in carbon_known:
                        inferred_prices['Double-sided Carbon'] = math.ceil(base_partial * 1.4)
                        price_source['Double-sided Carbon'] = f"{int(base_partial)} * 1.4 = {inferred_prices['Double-sided Carbon']}"

                # 已知 Single-sided Carbon
                elif 'Single-sided Carbon' in carbon_known:
                    base_single = carbon_known['Single-sided Carbon']
                    if 'Double-sided Carbon' in existing_carbon_materials and 'Double-sided Carbon' not in carbon_known:
                        inferred_prices['Double-sided Carbon'] = math.ceil(base_single * 1.4)
                        price_source['Double-sided Carbon'] = f"{int(base_single)} * 1.4 = {inferred_prices['Double-sided Carbon']}"
                    if 'Partial Carbon' in existing_carbon_materials and 'Partial Carbon' not in carbon_known:
                        inferred_prices['Partial Carbon'] = math.ceil(base_single)
                        price_source['Partial Carbon'] = f"{int(base_single)} (assumed equal to Single-sided Carbon)"
                    if 'Full Carbon' in existing_carbon_materials and 'Full Carbon' not in carbon_known and inferred_prices.get('Partial Carbon') is not None:
                        inferred_prices['Full Carbon'] = math.ceil(inferred_prices['Partial Carbon'] * 1.7)
                        partial_price = int(inferred_prices['Partial Carbon'])
                        full_price = inferred_prices['Full Carbon']
                        price_source['Full Carbon'] = f"{partial_price} * 1.7 = {full_price} (ceiled to {full_price})"

                # 已知 Double-sided Carbon
                elif 'Double-sided Carbon' in carbon_known:
                    base_double = carbon_known['Double-sided Carbon']
                    if 'Single-sided Carbon' in existing_carbon_materials and 'Single-sided Carbon' not in carbon_known:
                        inferred_prices['Single-sided Carbon'] = math.ceil(base_double / 1.4)
                        price_source['Single-sided Carbon'] = f"{int(base_double)} / 1.4 = {inferred_prices['Single-sided Carbon']}"
                    if 'Partial Carbon' in existing_carbon_materials and 'Partial Carbon' not in carbon_known:
                        inferred_prices['Partial Carbon'] = math.ceil(base_double / 1.4)
                        price_source['Partial Carbon'] = f"{int(base_double)} / 1.4 = {inferred_prices['Partial Carbon']} (from Double-sided Carbon)"
                    if 'Full Carbon' in existing_carbon_materials and 'Full Carbon' not in carbon_known and inferred_prices.get('Partial Carbon') is not None:
                        inferred_prices['Full Carbon'] = math.ceil(inferred_prices['Partial Carbon'] * 1.7)
                        partial_price = int(inferred_prices['Partial Carbon'])
                        full_price = inferred_prices['Full Carbon']
                        price_source['Full Carbon'] = f"{partial_price} * 1.7 = {full_price} (ceiled to {full_price})"

                # 已知 Full Carbon
                elif 'Full Carbon' in carbon_known:
                    base_full = carbon_known['Full Carbon']
                    if 'Partial Carbon' in existing_carbon_materials and 'Partial Carbon' not in carbon_known:
                        inferred_prices['Partial Carbon'] = math.ceil(base_full / 1.7)
                        price_source['Partial Carbon'] = f"{int(base_full)} / 1.7 = {inferred_prices['Partial Carbon']}"
                    if 'Single-sided Carbon' in existing_carbon_materials and 'Single-sided Carbon' not in carbon_known:
                        inferred_prices['Single-sided Carbon'] = math.ceil(inferred_prices.get('Partial Carbon', base_full))
                        if inferred_prices['Single-sided Carbon'] is not None:
                            single_price = int(inferred_prices['Single-sided Carbon'])
                            source_mat = 'Partial Carbon' if 'Partial Carbon' in inferred_prices else 'Full Carbon'
                            price_source['Single-sided Carbon'] = f"{single_price} (assumed equal to {source_mat})"
                    if 'Double-sided Carbon' in existing_carbon_materials and 'Double-sided Carbon' not in carbon_known and inferred_prices.get('Partial Carbon') is not None:
                        inferred_prices['Double-sided Carbon'] = math.ceil(inferred_prices['Partial Carbon'] * 1.4)
                        price_source['Double-sided Carbon'] = f"{int(inferred_prices['Partial Carbon'])} * 1.4 = {inferred_prices['Double-sided Carbon']}"

        # 3. 计算 FRP 价格，使用实际存在的碳纤维材质价格（包括推算价格）
        if 'FRP or Carbon' in known_prices:
            inferred_prices['FRP or Carbon'] = known_prices['FRP or Carbon']
            price_source['FRP or Carbon'] = f"{int(known_prices['FRP or Carbon'])} (direct)"
        else:
            # 使用实际存在的碳纤维材质的已知和推算价格
            carbon_prices = []
            for mat in existing_carbon_materials:
                if inferred_prices.get(mat) is not None and inferred_prices[mat] > 0:
                    carbon_prices.append((mat, inferred_prices[mat]))

            if carbon_prices:
                if is_hood and 'Single-sided Carbon' in existing_carbon_materials and inferred_prices['Single-sided Carbon'] is not None and inferred_prices['Single-sided Carbon'] > 0:
                    # 机盖特殊规则：FRP = 单面碳 * 0.75
                    base_price = inferred_prices['Single-sided Carbon']
                    inferred_prices['FRP or Carbon'] = math.ceil(base_price * 0.75)
                    price_source['FRP or Carbon'] = f"{int(base_price)} * 0.75 = {inferred_prices['FRP or Carbon']} (Hood rule from Single-sided Carbon)"
                else:
                    # 找到实际存在的碳纤维材质中的最低价格（包括推算价格）
                    lowest_carbon_material, lowest_carbon_price = min(carbon_prices, key=lambda x: x[1])
                    frp_factor = 0.6 if is_specter_plus else 0.75
                    inferred_prices['FRP or Carbon'] = math.ceil(lowest_carbon_price * frp_factor)
                    price_source['FRP or Carbon'] = f"{int(lowest_carbon_price)} * {frp_factor} = {inferred_prices['FRP or Carbon']} (from {lowest_carbon_material})"
            else:
                inferred_prices['FRP or Carbon'] = 0
                price_source['FRP or Carbon'] = "0 (default)"

        # 4. 验证价格层级：仅对实际存在的材质进行验证
        existing_materials = [mat for mat in inferred_prices if mat in prices_by_material and inferred_prices[mat] > 0]

        if 'FRP or Carbon' in existing_materials and 'Partial Carbon' in existing_materials:
            if inferred_prices['FRP or Carbon'] > inferred_prices['Partial Carbon']:
                inferred_prices['FRP or Carbon'] = math.ceil(inferred_prices['Partial Carbon'] * 0.75)
                price_source['FRP or Carbon'] = f"{int(inferred_prices['Partial Carbon'])} * 0.75 = {inferred_prices['FRP or Carbon']} (adjusted to be less than Partial Carbon)"

        if 'Partial Carbon' in existing_materials and 'Single-sided Carbon' in existing_materials:
            if inferred_prices['Partial Carbon'] > inferred_prices['Single-sided Carbon']:
                inferred_prices['Partial Carbon'] = inferred_prices['Single-sided Carbon']
                price_source['Partial Carbon'] = f"{int(inferred_prices['Single-sided Carbon'])} (adjusted to be equal to Single-sided Carbon)"

        if 'Single-sided Carbon' in existing_materials and 'Double-sided Carbon' in existing_materials:
            if inferred_prices['Single-sided Carbon'] > inferred_prices['Double-sided Carbon']:
                inferred_prices['Single-sided Carbon'] = math.ceil(inferred_prices['Double-sided Carbon'] / 1.4)
                price_source['Single-sided Carbon'] = f"{int(inferred_prices['Double-sided Carbon'])} / 1.4 = {inferred_prices['Single-sided Carbon']} (adjusted to be less than Double-sided Carbon)"

        if 'Double-sided Carbon' in existing_materials and 'Full Carbon' in existing_materials:
            if inferred_prices['Double-sided Carbon'] > inferred_prices['Full Carbon']:
                inferred_prices['Double-sided Carbon'] = math.ceil(inferred_prices['Full Carbon'] / 1.7 * 1.4)
                price_source['Double-sided Carbon'] = f"{int(inferred_prices['Full Carbon'])} / 1.7 * 1.4 = {inferred_prices['Double-sided Carbon']} (adjusted to be less than Full Carbon)"

        # 未推算的材质设为 0
        for mat in inferred_prices:
            if inferred_prices[mat] is None:
                inferred_prices[mat] = 0
                price_source[mat] = "0 (default)"

        return inferred_prices, price_source
    
    def calculate_compare_at_price(self, price: float) -> int:
        """
        计算 Compare-at Price
        
        Args:
            price: 基准价格
            
        Returns:
            int: Compare-at Price
        """
        if price == 0:
            return 0
        if price < 500:
            return price + 60
        elif 500 <= price < 1600:
            return price + 100
        elif 1600 <= price < 2800:
            return price + 200
        elif price >= 2800:
            return price + 350
        return price
    
    def calculate_add_on_price(self, base_price: float, add_on_type: str) -> int:
        factor = self.ADD_ON_FACTORS.get(add_on_type, 1.0)
        # 使用 Decimal 避免浮点误差，有小数直接进 1 元
        result = Decimal(str(base_price)) * Decimal(str(factor))
        return int(result.to_integral_value(rounding=ROUND_UP))
    
    def generate(self) -> List[Tuple[str, str]]:
        """
        生成价格信息
        
        Returns:
            List[Tuple[str, str]]: 价格结果列表
        """
        if self.df_filtered is None:
            try:
                df = pd.read_excel(self.excel_file, dtype=str)
                df_filtered = df[df['序号'].astype(str).str.strip() == str(self.seq_number)]
                if df_filtered.empty:
                    logger.error(f"未找到序号 {self.seq_number} 的数据")
                    return []
            except FileNotFoundError:
                logger.error(f"Excel 文件 '{self.excel_file}' 未找到")
                return []
        else:
            df_filtered = self.df_filtered
        
        results = []
        weights = {}

        # 提取品牌和产品类型（假设每个 seq_number 的品牌和产品类型一致）
        brand = df_filtered['Product Brand'].iloc[0] if 'Product Brand' in df_filtered else "Unknown"
        product_type = df_filtered['Product Type'].iloc[0] if 'Product Type' in df_filtered else "Unknown"

        # 按材质收集基准价格
        prices_by_material = {}
        for _, row in df_filtered.iterrows():
            material_short = row.get('材质 - 简写', 'Unknown')
            material = self.classify_material(material_short)
            price = row.get('Retail Price', None)
            try:
                price = float(price) if price and not pd.isna(price) else None
            except (ValueError, TypeError):
                price = None
            if material not in prices_by_material or (price is not None and prices_by_material[material] is None):
                prices_by_material[material] = price

        # 推算价格，传递品牌和产品类型
        inferred_prices, price_source = self.infer_prices(prices_by_material, brand=brand, product_type=product_type)

        # 处理每个 SKU
        for _, row in df_filtered.iterrows():
            sku = row.get('PSS SKU', "Unknown SKU")
            material_short = row.get('材质 - 简写', 'Unknown')
            material = self.classify_material(material_short)
            texture = str(row.get('纹路', '')).strip()
            finish = str(row.get('封层', '')).strip()
            retail_price = row.get('Retail Price', None)
            weight = row.get('Shipping Weight', None)

            try:
                base_price = float(retail_price) if retail_price and not pd.isna(retail_price) else None
            except (ValueError, TypeError):
                base_price = None

            # 使用已知价格或推算价格
            if base_price is not None:
                price = base_price
                comment = f"{int(price)} (direct)"
            else:
                price = inferred_prices.get(material, 0)
                comment = price_source.get(material, "0 (default)")

            # 应用附加选项
            add_on_type = None
            if texture in self.ADD_ON_FACTORS:
                add_on_type = texture
            elif finish in self.ADD_ON_FACTORS:
                add_on_type = finish
            
            if add_on_type:
                base_for_add_on = price
                price = self.calculate_add_on_price(price, add_on_type)
                comment = f"{int(base_for_add_on)} * {self.ADD_ON_FACTORS[add_on_type]} = {int(price)}"

            # 计算 Compare-at Price
            compare_at_price = self.calculate_compare_at_price(price)
            price = int(price + 0.99)
            compare_at_price = int(compare_at_price + 0.99)

            results.append((f"{sku} : {price} : {compare_at_price}", f" # {comment}"))
            weights[sku] = weight if weight and not pd.isna(weight) else "none"

        # 修改重量信息生成部分，去除重复值并过滤无效值
        valid_weights = set(w for w in weights.values() if w != "none" and w != "-" and w.strip())  # 过滤无效值
        if valid_weights:
            weight_info = f"Weight: {', '.join(sorted(valid_weights))}"  # 排序后连接，确保输出一致
        else:
            weight_info = "Weight: N/A"
        
        self.price_results = results
        self.weight_info = weight_info
        
        return results
    
    def get_weight_info(self) -> str:
        """
        获取重量信息
        
        Returns:
            str: 重量信息
        """
        return self.weight_info
    
    def format_output(self) -> str:
        """
        格式化输出价格和重量信息
        
        Returns:
            str: 格式化的输出内容
        """
        output = "===== Price Information =====\n"
        output += "SKU : PRICE : COM\n"
        for result, comment in self.price_results:
            output += f"{result}{comment}\n"
        output += f"{self.weight_info}\n"
        return output
    
    def process_price_data(self, seq_number: int, excel_file: str = "product.xls", df: Optional[pd.DataFrame] = None) -> Tuple[List[Tuple[str, str]], str]:
        """
        处理指定序号的产品价格数据
        
        Args:
            seq_number: 产品序号
            excel_file: Excel文件路径
            df: 数据DataFrame，如果提供则直接使用而不从文件加载
            
        Returns:
            Tuple[List[Tuple[str, str]], str]: 价格结果列表和重量信息
        """
        self.seq_number = seq_number
        self.excel_file = excel_file
        
        if df is not None:
            self.df_filtered = df[df['序号'].astype(str).str.strip() == str(seq_number)]
            if self.df_filtered.empty:
                logger.error(f"未找到序号 {seq_number} 的数据")
                return [], "Weight: N/A"
        
        self.generate()
        
        return self.price_results, self.weight_info


# 向后兼容的函数接口
def process_price_data(seq_number: int, excel_file: str = "product.xls", df: Optional[pd.DataFrame] = None) -> Tuple[List[Tuple[str, str]], str]:
    """
    处理指定序号的产品价格数据
    
    Args:
        seq_number: 产品序号
        excel_file: Excel文件路径
        df: 数据DataFrame，如果提供则直接使用而不从文件加载
        
    Returns:
        Tuple[List[Tuple[str, str]], str]: 价格结果列表和重量信息
    """
    calculator = PriceCalculator()
    return calculator.process_price_data(seq_number, excel_file, df)


if __name__ == "__main__":
    try:
        seq_number = int(input("请输入序号: "))
    except ValueError:
        logger.error("输入错误: 请输入一个有效的整数序号")
        exit()
    
    calculator = PriceCalculator(seq_number)
    
    print(calculator.format_output())