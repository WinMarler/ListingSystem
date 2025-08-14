# 全局常量配置文件
# 包含系统中使用的各种常量定义

# 支持的Listing类型
SUPPORTED_LISTING_TYPES = [
    "Single Product - Multiple Material Option",
    "Bundle Product - Multiple Material Option",
    "Joint Listing (Same Design for Different Model or Year)",
    "Multiple Listing",
    "Single Product - Single Material Option"  # 新增支持的 Listing Type
]

# 默认值配置
DEFAULT_PCS = 1  # 默认产品件数
DEFAULT_HOURS = 0  # 默认安装小时数
EMPTY_VALUE = ""  # 默认空值

# 文件路径配置
DEFAULT_EXCEL_FILE = "product.xls"
OUTPUT_EXCEL_FILE = "output.xlsx"

# 输出目录
TABLE_HTML_FOLDER = "table_html"
HTML_OUTPUT_FOLDER = "html_output"

# 价格计算相关常量
PRICE_DECIMAL_PLACES = 2  # 价格小数位数
WEIGHT_DECIMAL_PLACES = 2  # 重量小数位数