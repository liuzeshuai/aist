# 装机小助手

一个纯前端的电脑装机配置与预算估算项目，使用 HTML、CSS 和原生 JavaScript，无需安装依赖。

## 功能

- 按日常办公、游戏娱乐、内容创作快速生成配置
- 自由选择处理器、显卡、内存、硬盘、主板、电源和机箱
- 实时计算整机估算价格
- 一键复制配置清单
- 适配桌面和手机屏幕

## 运行

直接用浏览器打开 `index.html`。剪贴板功能建议通过本地静态服务器或 HTTPS 页面使用。

## 计算器脚本

`calculator.py` 是一个命令行计算器，支持四则运算（`+ - * /`）、整除（`//`）、取模（`%`）、乘方（`**`）、括号、位运算（`& | ^ << >> ~`）、数学常量（`pi`、`e`、`tau`）和常用数学函数。采用 AST 白名单求值，不会执行任意代码，并对超大结果做上限保护。

```bash
python calculator.py "1 + 2 * 3"       # 直接计算，结果 7
python calculator.py "(1 + 2) ** 3"    # 结果 27
python calculator.py "sqrt(2) ** 2"    # 使用数学函数，结果 2.0000000000000004
python calculator.py "pi * 2 ** 2"     # 使用常量，结果 12.566370614359172
python calculator.py "0xff + 0b1010"   # 十六进制/二进制字面量，结果 265
python calculator.py "1 << 8 | 3"      # 位运算，结果 259
```

可用函数：`abs` `round` `min` `max` `pow` `sqrt` `floor` `ceil` `log` `log10` `exp` `sin` `cos` `tan` `degrees` `radians`。

`calc_qwen.py` 是一个独立的精简实现，使用手写递归下降解析器（同样支持 `+ - * / // % **` 和括号，`**` 右结合），可作为学习解析器的小例子：

```bash
python calc_qwen.py "3 + 4 * 2"     # 结果 11
python calc_qwen.py "(3 + 4) * 2"   # 结果 14
python calc_qwen.py "2 ** 3 ** 2"   # 结果 512（右结合）
```

## 单位换算脚本

`converter.py` 是一个命令行单位换算工具，支持长度、重量和温度。

```bash
python converter.py 10 km m        # 长度，结果 10000 m
python converter.py 2.5 lb kg      # 重量，结果 1.133980925 kg
python converter.py 100 c f        # 温度，结果 212 f
python converter.py --list         # 列出所有支持的单位
```

## 待办事项脚本

`todo.py` 是一个命令行待办工具，数据保存在 `~/.todo.json`，支持截止日期、标签和完成状态。

```bash
python3 todo.py add "买牛奶" --due 2026-12-05 --tag 生活
python3 todo.py list            # 只看未完成
python3 todo.py list --all      # 包含已完成
python3 todo.py done 1
python3 todo.py clear --done-only
```

## 文本处理脚本

`text_utils.py` 提供几个常用的文本处理函数，可直接作为模块导入。

```python
from text_utils import slugify, truncate, to_snake_case

slugify("Hello World!")        # "hello-world"
truncate("abcdefghij", 5)      # "ab..."
to_snake_case("camelCase")     # "camel_case"
```

## 数值处理脚本

`num_utils.py` 提供进制转换和整数判断等常用函数，可直接作为模块导入。

```python
from num_utils import to_base, from_base, digit_sum, is_power_of_two

to_base(255, 16)       # "ff"
from_base("1010", 2)   # 10
digit_sum(12345)       # 15
is_power_of_two(64)    # True
```

## 密码生成器

`password_generator.py` 使用 `secrets` 模块生成随机密码，可控制字符类别、排除易混淆字符，并估算信息熵。

```bash
python3 password_generator.py                          # 一个 16 位密码
python3 password_generator.py -l 24 -n 3               # 三个 24 位密码
python3 password_generator.py --no-symbols -x          # 不含符号和易混淆字符
python3 password_generator.py -l 20 --entropy          # 同时显示估算熵值
```

## 测试

```bash
python -m unittest -v
```

## 说明

硬件型号与价格仅作演示和预算参考，购买前请核实兼容性、具体型号及实时价格。
