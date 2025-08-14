def calculate_price(price):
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

while True:
    input_string = input()
    if input_string.strip() == " ":
        break
    try:
        # 提取数字，去掉开头的 '='
        prices = [int(num) for num in input_string.lstrip('=').split('+')]
        # 计算升价后的价格
        adjusted_prices = [calculate_price(price) for price in prices]
        # 格式化输出
        result = " + ".join(str(p) for p in adjusted_prices)
        print(f"={result}")
    except ValueError:
        print("输入格式错误，请输入类似 '=1190+160+890' 的格式或 ' ' 退出")