"""
批量处理模块
支持批量生成多个产品的标题、描述、表格、价格和HTML
"""

import os
import sys
import pandas as pd
import concurrent.futures
import argparse
import logging
import time
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple, Union

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('batch_processor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# 导入生成器模块
try:
    from generators import (
        HeaderGenerator, MetadataGenerator, TableGenerator, 
        HtmlGenerator, PriceCalculator
    )
    from data import DataCache, check_listing_type
    from utils.formatters import format_text
    # 使用新的模块导入结构
    NEW_IMPORTS = True
except ImportError:
    logger.warning("无法导入新的模块结构，尝试导入旧的模块...")
    
    from generators import (
        generate_title, generate_description,
        generate_page_title, generate_meta_description,
        generate_html_table, generate_product_html,
        process_price_data
    )
    from data import check_listing_type, get_filtered_data
    from utils.formatters import format_text
    # 使用旧的导入结构
    NEW_IMPORTS = False

class BatchProcessor:
    """批量处理类，用于批量生成多个产品的内容"""
    
    def __init__(self, excel_file="product.xls"):
        """
        初始化批量处理器
        
        Args:
            excel_file: Excel文件路径
        """
        self.excel_file = excel_file
        self.results = []
        self.errors = []
        self.output_folder = "batch_output"
        
        # 确保输出目录存在
        os.makedirs(self.output_folder, exist_ok=True)
        os.makedirs(os.path.join(self.output_folder, "html"), exist_ok=True)
        os.makedirs(os.path.join(self.output_folder, "table"), exist_ok=True)
        
    def get_all_seq_numbers(self):
        """
        获取Excel文件中的所有序号
        
        Returns:
            list: 所有可用的序号列表
        """
        try:
            logger.info(f"从Excel文件 {self.excel_file} 中读取所有序号")
            # 尝试读取Excel文件
            df = pd.read_excel(self.excel_file, sheet_name=0)
            
            # 查找序号列（尝试找到名为"序号"或包含"序号"的列）
            seq_column = None
            for col in df.columns:
                if isinstance(col, str) and "序号" in col:
                    seq_column = col
                    break
            
            # 如果找不到序号列，则尝试使用第一列
            if seq_column is None:
                logger.warning("未找到序号列，使用第一列作为序号")
                seq_column = df.columns[0]
            
            logger.info(f"使用列 '{seq_column}' 作为序号列")
            
            # 获取序号列
            seq_numbers = df[seq_column].dropna().unique().tolist()
            
            # 确保所有序号都是整数
            seq_numbers = [int(seq) for seq in seq_numbers if isinstance(seq, (int, float)) and not pd.isna(seq)]
            
            logger.info(f"找到 {len(seq_numbers)} 个序号")
            return sorted(seq_numbers)
        except Exception as e:
            logger.exception(f"读取所有序号时出错: {e}")
            # 输出更详细的错误信息
            if isinstance(e, pd.errors.EmptyDataError):
                logger.error("Excel文件为空")
            elif isinstance(e, FileNotFoundError):
                logger.error(f"找不到文件: {self.excel_file}")
            elif isinstance(e, pd.errors.ParserError):
                logger.error("Excel文件格式错误")
            elif "No such file or directory" in str(e):
                logger.error(f"找不到文件: {self.excel_file}")
            else:
                logger.error(f"错误类型: {type(e).__name__}")
            return []
    
    def process_sequence(self, seq_number: int) -> Dict[str, Any]:
        """
        处理单个序号的产品
        
        Args:
            seq_number: 产品序号
            
        Returns:
            dict: 包含处理结果的字典
        """
        try:
            result = {
                "seq_number": seq_number,
                "success": False,
                "title": "",
                "description": "",
                "page_title": "",
                "meta_description": "",
                "table": "",
                "price_info": "",
                "weight_info": "",
                "html_path": "",
                "image_urls": [],
                "error": "",
                "time_taken": 0
            }
            
            start_time = time.time()
            
            # 获取过滤后的数据
            if NEW_IMPORTS:
                df_filtered, listing_type = DataCache.get_filtered_data(seq_number, self.excel_file)
            else:
                df_filtered, listing_type = get_filtered_data(seq_number, self.excel_file)
            
            if df_filtered is None or not listing_type:
                error_msg = f"序号 {seq_number} 未找到对应的产品信息"
                logger.warning(error_msg)
                result["error"] = error_msg
                return result
            
            if not check_listing_type(listing_type):
                error_msg = f"不支持的 Listing Type: {listing_type}"
                logger.warning(error_msg)
                result["error"] = error_msg
                return result
            
            # 生成标题和描述
            if NEW_IMPORTS:
                header_gen = HeaderGenerator(seq_number)
                title, description = header_gen.generate()
            else:
                title = generate_title(seq_number)
                description = generate_description(seq_number)
                
            result["title"] = title.strip()
            result["description"] = description.strip()
            
            # 生成元数据
            if NEW_IMPORTS:
                meta_gen = MetadataGenerator(seq_number)
                page_title, meta_description = meta_gen.generate()
            else:
                page_title = generate_page_title(seq_number)
                meta_description = generate_meta_description(seq_number)
                
            result["page_title"] = page_title.strip()
            result["meta_description"] = meta_description.strip()
            
            # 生成表格
            if NEW_IMPORTS:
                table_gen = TableGenerator(seq_number)
                table_data = table_gen.generate()
            else:
                table_data = generate_html_table(seq_number)
                
            # 保存表格
            table_path = os.path.join(self.output_folder, "table", f"table_{seq_number}.html")
            with open(table_path, "w", encoding="utf-8") as f:
                # 修复类型处理问题
                if isinstance(table_data, str):
                    f.write(table_data)
                else:
                    # 添加双重转换确保字符串类型
                    content = "\n".join(str(line) for line in table_data)
                    f.write(content)
            
            result["table"] = table_path
            
            # 生成价格信息（合并重量信息）
            if NEW_IMPORTS:
                price_calc = PriceCalculator(seq_number)
                price_results = price_calc.price_results
                weight_info = price_calc.weight_info
            else:
                price_results, weight_info = process_price_data(seq_number)
                
            price_info = []
            for res, comment in price_results:
                price_info.append(f"{res}{comment}")
                
            # 将重量信息添加到最后一行
            price_info.append(f"重量信息: {weight_info}") 
            result["price_info"] = "\n".join(price_info)
            
            # 生成HTML内容（新增body_html_context字段）
            if NEW_IMPORTS:
                html_gen = HtmlGenerator(seq_number)
                html_output = html_gen.generate()
            else:
                html_output = generate_product_html(seq_number)
            result["body_html_context"] = html_output  # 存储HTML源代码
            
            # 移除旧的html_path字段
            # 保留文件生成逻辑但不在报告中显示路径
            
            # 保存HTML
            html_path = os.path.join(self.output_folder, "html", f"product_{seq_number}.html")
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html_output)
                
            result["html_path"] = html_path
            
            # 获取图片URL
            try:
                image_urls = df_filtered['图片地址'].dropna().unique()
                result["image_urls"] = [str(url) for url in image_urls]
            except KeyError:
                result["image_urls"] = []
            
            # 设置成功标志
            result["success"] = True
            
            # 计算处理时间
            result["time_taken"] = time.time() - start_time
            
            logger.info(f"序号 {seq_number} 处理成功，用时 {result['time_taken']:.2f} 秒")
            return result
        
        except Exception as e:
            logger.exception(f"处理序号 {seq_number} 时出错: {e}")
            return {
                "seq_number": seq_number,
                "success": False,
                "error": str(e),
                "time_taken": time.time() - start_time
            }
    
    def process_batch(self, seq_numbers: List[int], max_workers: int = 4) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        批量处理多个序号
        
        Args:
            seq_numbers: 要处理的序号列表
            max_workers: 最大并行处理数量
            
        Returns:
            tuple: (成功列表, 失败列表)
        """
        logger.info(f"开始批量处理 {len(seq_numbers)} 个产品...")
        batch_start_time = time.time()
        
        self.results = []
        self.errors = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_seq = {executor.submit(self.process_sequence, seq): seq for seq in seq_numbers}
            
            for future in concurrent.futures.as_completed(future_to_seq):
                result = future.result()
                if result["success"]:
                    self.results.append(result)
                else:
                    self.errors.append(result)
        
        total_time = time.time() - batch_start_time
        logger.info(f"批量处理完成，总用时 {total_time:.2f} 秒")
        logger.info(f"成功: {len(self.results)}, 失败: {len(self.errors)}")
        
        # 生成报告
        self._generate_report()
        
        return self.results, self.errors
    
    def _generate_report(self):
        """生成处理报告，保存为Excel文件"""
        try:
            # 合并结果
            all_results = self.results + self.errors
            
            if not all_results:
                logger.warning("没有处理结果，无法生成报告")
                return
            
            # 转换为DataFrame
            df = pd.DataFrame(all_results)
            
            # 按序号排序
            df = df.sort_values("seq_number")
            
            # 调整列顺序并选择需要的字段
            df = df[[
                "seq_number", 
                "title", 
                "description", 
                "page_title", 
                "meta_description",
                "price_info", 
                "body_html_context",
                "image_urls"
            ]]
            
            # 处理图片URL为换行分隔的字符串
            df['image_urls'] = df['image_urls'].apply(lambda x: '\n'.join(x) if isinstance(x, list) else x)
            
            # 设置报告文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = os.path.join(self.output_folder, f"batch_report_{timestamp}.xlsx")
            
            # 保存报告
            df.to_excel(report_file, index=False)
            logger.info(f"处理报告已保存: {report_file}")
            
        except Exception as e:
            logger.exception(f"生成报告时出错: {e}")
    
    @staticmethod
    def parse_sequence_range(range_str: str) -> List[int]:
        """
        解析序号范围字符串，支持以下格式:
        - 单个数字: "123"
        - 范围: "100-200"
        - 列表: "100,101,102,150-155"
        
        Args:
            range_str: 序号范围字符串
            
        Returns:
            list: 包含所有序号的列表
        """
        seq_numbers = []
        
        if not range_str:
            return seq_numbers
        
        # 按逗号分隔
        parts = range_str.split(",")
        
        for part in parts:
            part = part.strip()
            
            # 处理范围 (例如 "100-200")
            if "-" in part:
                try:
                    start, end = map(int, part.split("-"))
                    seq_numbers.extend(range(start, end + 1))
                except ValueError:
                    logger.warning(f"无效的范围格式: {part}")
            
            # 处理单个数字
            else:
                try:
                    seq_numbers.append(int(part))
                except ValueError:
                    logger.warning(f"无效的序号: {part}")
        
        # 去重并排序
        return sorted(set(seq_numbers))

def main():
    """命令行入口函数"""
    parser = argparse.ArgumentParser(description="批量处理产品信息")
    parser.add_argument("--seq", "-s", type=str, help="要处理的序号范围，例如: '100-200' 或 '100,101,102,150-155'。不提供此参数将处理所有序号")
    parser.add_argument("--file", "-f", type=str, default="product.xls", help="Excel文件路径")
    parser.add_argument("--workers", "-w", type=int, default=4, help="最大并行处理数量")
    
    args = parser.parse_args()
    
    # 创建批处理器
    processor = BatchProcessor(excel_file=args.file)
    
    # 如果没有提供序号范围，则获取所有序号
    if not args.seq:
        seq_numbers = processor.get_all_seq_numbers()
        if not seq_numbers:
            logger.error("无法从Excel文件获取序号")
            return
    else:
        # 解析序号范围
        seq_numbers = BatchProcessor.parse_sequence_range(args.seq)
        
        if not seq_numbers:
            logger.error("未指定有效的序号范围")
            return
    
    # 执行批处理
    results, errors = processor.process_batch(seq_numbers, max_workers=args.workers)
    
    # 打印摘要
    print(f"\n===== 处理摘要 =====")
    print(f"总处理: {len(results) + len(errors)}")
    print(f"成功: {len(results)}")
    print(f"失败: {len(errors)}")
    
    if errors:
        print("\n===== 失败明细 =====")
        for err in errors:
            print(f"序号 {err['seq_number']}: {err['error']}")
    
    print(f"\n处理报告已保存至文件夹: {processor.output_folder}")

if __name__ == "__main__":
    main()