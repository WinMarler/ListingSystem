"""
主入口文件
提供命令行界面用于生成单个产品的所有信息
"""

import logging
import argparse
import sys
import os

from data import check_listing_type
from data import get_filtered_data
from generators import generate_title, generate_description
from generators import generate_html_table
from generators import generate_page_title, generate_meta_description
from generators import process_price_data
from generators import generate_product_html

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="生成产品信息")
    parser.add_argument("seq_number", type=int, nargs="?", help="产品序号")
    parser.add_argument("-f", "--file", type=str, default=None, help="Excel 文件路径（可选）")
    args = parser.parse_args()

    seq_number = args.seq_number
    excel_file = args.file

    # 如果没通过命令行传入，就交互式获取
    if seq_number is None:
        try:
            seq_number = int(input("请输入序号: "))
        except ValueError:
            logger.error("输入错误，请输入一个有效的整数序号")
            return

    # 如果指定了文件路径，检查文件是否存在
    if excel_file and not os.path.isfile(excel_file):
        logger.error(f"文件 {excel_file} 不存在")
        return

    # 获取过滤后的数据。若没传 file，就只传序号，使用默认值
    if excel_file:
        df_filtered, listing_type = get_filtered_data(seq_number, excel_file)
    else:
        df_filtered, listing_type = get_filtered_data(seq_number)

    if df_filtered is None or not listing_type:
        print("====================")
        print("===== 错误信息 =====")
        print(f"序号 {seq_number} 未找到对应的产品信息")
        print("====================")
        return

    if not check_listing_type(listing_type):
        print("====================")
        print("===== 错误信息 =====")
        print(f"不支持的 Listing Type: {listing_type}，仅支持标准类型")
        print("====================")
        return

    # 生成标题和描述
    title = generate_title(seq_number).strip()
    description = generate_description(seq_number).strip()

    # 生成表格
    table_data = generate_html_table(seq_number)
    table = [line.strip() for line in table_data if line.strip()]

    # 生成价格信息
    price_results, weight_info = process_price_data(seq_number)

    # 生成 HTML
    html_output = generate_product_html(seq_number)

    # 输出到控制台
    print("====================")
    print("===== Title =====")
    print(f"Title : {title}")
    print("====================")
    print("===== Description =====")
    print(f"Description : {description}")
    print("====================")
    print("===== Table =====")
    for line in table:
        print(line)
    print("====================")
    print("===== Page Title =====")
    page_title = generate_page_title(seq_number).strip()
    print(f"Page Title : {page_title}")
    print("====================")
    print("===== Meta Description =====")
    meta_description = generate_meta_description(seq_number).strip()
    print(f"Meta Description : {meta_description}")
    print("====================")

    if price_results:
        print("===== Price Information =====")
        print("SKU : PRICE : COM")
        for result, comment in price_results:
            print(f"{result}{comment}\n")
        print("\n===== Weight Information =====")
        print(weight_info)
        print("====================")

    # 图片 URL
    print("===== Image URLs =====")
    try:
        image_urls = df_filtered['图片地址'].dropna().unique()
        if image_urls.size:
            image_info = "Image URLs: " + ", ".join(str(u) for u in image_urls)
        else:
            image_info = "Image URLs: None"
    except KeyError:
        logger.warning("列 '图片地址' 不存在，图片信息将设置为 None")
        image_info = "Image URLs: None"
    print(image_info)
    print("====================")

    # 写入 HTML 文件
    os.makedirs("html_output", exist_ok=True)
    print("===== HTML Generation =====")
    if html_output:
        output_path = f"html_output/seq{seq_number}.html"
        # 如果 html_output 是字符串，就写入文件
        if isinstance(html_output, str):
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_output)
        print(f"HTML 文件已生成，保存路径: {output_path}")
    else:
        print(f"HTML 文件生成失败，序号 {seq_number} 可能存在数据问题")
    print("====================")


if __name__ == "__main__":
    main()