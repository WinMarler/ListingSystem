# 定义一个空列表用来保存修改后的价格数据
data = []

# 读取多行数据
while True:
    try:
        # 获取每行输入的数据
        line = input("请输入一行原始价格数据 (Price)，输入'stop'来停止: ")
        
        # 如果输入' '则跳出循环
        if line.lower() == ' ':
            break
        
        # 将输入的价格转换为浮动的浮点数890.00

        price = float(line.strip())  # 去除多余的空格
        
        # 初始化 Compare-at price（可以先设定为 Price 本身，后续再调整）
        compare_at_price = price
        
        # 根据价格范围调整 Compare-at price
        if price < 500:
            compare_at_price += 60
        elif 500 <= price < 1600:
            compare_at_price += 100
        elif 1600 <= price < 2800:
            compare_at_price += 200
        elif price >= 2800:
            compare_at_price += 350
        
        # 将调整后的 Compare-at price 转为整数并保存
        data.append({
            'Price': int(price),  # 价格转换为整数
            'Compare-at price': int(compare_at_price)  # 调整后的 Compare-at price 转为整数
        })
        
    except ValueError:
        print("输入无效，请确保输入是浮动的价格，并且输入是有效的数字！")

# 输出最终的整数列表
print("\n调整后的价格数据:")
for item in data:
    print(f"Price: {item['Price']}, Compare-at price: {item['Compare-at price']}")