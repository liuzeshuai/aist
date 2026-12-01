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

`calculator.py` 是一个命令行计算器，支持四则运算（`+ - * /`）、整除（`//`）、取模（`%`）、乘方（`**`）和括号。

```bash
python calculator.py "1 + 2 * 3"       # 直接计算，结果 7
python calculator.py "(1 + 2) ** 3"    # 结果 27
```

## 单位换算脚本

`converter.py` 是一个命令行单位换算工具，支持长度、重量和温度。

```bash
python converter.py 10 km m        # 长度，结果 10000 m
python converter.py 2.5 lb kg      # 重量，结果 1.133980925 kg
python converter.py 100 c f        # 温度，结果 212 f
python converter.py --list         # 列出所有支持的单位
```

## 测试

```bash
python -m unittest -v
```

## 说明

硬件型号与价格仅作演示和预算参考，购买前请核实兼容性、具体型号及实时价格。
