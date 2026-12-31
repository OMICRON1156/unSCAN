<div align="center">

<img src="assets/app_icon.png" width="112" height="112" alt="unSCAN logo" />

# unSCAN

**把死板的扫描版 PDF 彻底“解冻”，顺手吐出一份干干净净的 Markdown**

[![Release](https://img.shields.io/github/v/release/OMICRON1156/unSCAN?label=最新版本&color=005fb8&style=flat-square)](https://github.com/OMICRON1156/unSCAN/releases/latest)
[![Platform](https://img.shields.io/badge/平台-Windows%20%7C%20macOS-555555?style=flat-square)](#-直接下载开箱即用)
[![Powered by](https://img.shields.io/badge/引擎-PaddleOCR%20API-2932e1?style=flat-square)](https://aistudio.baidu.com/)
[![License: WTFPL](https://img.shields.io/badge/协议-WTFPL-ff69b4?style=flat-square)](LICENSE)

*受够了某 B 字头和某 A 字头商用 OCR 软件？体积大得像座山、进度条慢得像蜗牛，还动不动弹窗催你续费？*  
*来试试 **unSCAN**：打开即用、颜值在线、靠 PaddleOCR 云端 API 狂飙提速，专治各种扫描版 PDF 不服。*

</div>

---

<div align="center">
  <img src="docs/screenshot-light.png" alt="unSCAN 浅色模式界面" width="49%" />
  <img src="docs/screenshot-dark.png" alt="unSCAN 深色模式界面" width="49%" />
</div>

---

## 这玩意儿能干嘛？

1. **给扫描件贴上精准隐形文字层（`*_OCR.pdf`）**：识别完之后，PDF 长得跟原书一模一样，但字全都能选中、能复制、能 Ctrl+F 搜索，而且光标严丝合缝贴着字走，不会选着选着就飘到外太空。原书自带的目录书签也会原封不动留着。
2. **顺手吐出一份清爽 Markdown（`*_OCR.md`）**：不是那种满屏页眉、页脚、乱序脚注的“电子垃圾”。unSCAN 会把版面、标题层级、表格甚至**原书印刷页码**都理顺，直接丢进 Notion、Obsidian 或者喂给 AI 总结，省心到起飞。
3. **白嫖友好，断电不慌**：借助 **PaddleOCR API** 跑识别，速度快到怀疑人生；大部头书籍自动按 **50 页切包 + 断点续传**，哪怕网断了、电脑关了，下次打开接着跑，绝不白花一页额度。支持塞多个 API Key 排队接力（按引擎独立记额，单包 300 秒无响应或遇瞬时频控自动冷却并切下一个 Key），今天刷光了就缩到托盘挂着机，**北京时间凌晨 00:00 额度归零、00:01 自动满血续跑**。

---

## 直接下载，开箱即用

不用装 Python，不用敲命令行，下载完双击安装就能直接开工：

| 你的电脑 | 下载哪个 | 说明 |
| :--- | :--- | :--- |
| **Windows 10 / 11** | [unSCAN-v0.2.1-Windows-x64-Setup.exe](https://github.com/OMICRON1156/unSCAN/releases/latest) | 中文安装向导，免管理员权限，自带桌面快捷方式与一键卸载（Win11 ARM 电脑也能直接跑） |
| **macOS（M系列芯片）** | [unSCAN-v0.2.1-macOS-AppleSilicon.dmg](https://github.com/OMICRON1156/unSCAN/releases/latest) | 打开后把图标拖进「应用程序」即可 |
| **macOS（英特尔芯片）** | [unSCAN-v0.2.1-macOS-Intel.dmg](https://github.com/OMICRON1156/unSCAN/releases/latest) | 打开后把图标拖进「应用程序」即可 |

> [!TIP]
> **首次打开被系统拦截了？别慌，正常现象！**
> - **Windows 弹出蓝色「Windows 已保护你的电脑」**：点 **「更多信息」→「仍要运行」** 就行。
> - **macOS 提示「无法验证开发者」或「已损坏，无法打开」**：把 `unSCAN.app` 拖进「应用程序」后，打开「终端」粘贴下面这行回车，一劳永逸解除封印：
>   ```bash
>   xattr -cr /Applications/unSCAN.app
>   ```
>
> 如果不放心的话，可以让你的 Coding Agent 检阅源码并自行编译。

---

## 三步上手，有手就行

1. **领一张免费“油卡”（API Key）**  
   去百度 AI Studio 的 [访问令牌页面](https://aistudio.baidu.com/account/accessToken) 复制你的 Access Token（有好几个号的话可以全复制出来）。打开 unSCAN 点右上角 **「设置 → API Key」**，一行一个粘贴进去点保存，顺手点下「测试全部」确认绿灯。  
   *放心：你的 Key 只老老实实躺在自己电脑本地，绝不上传第三方，连日志里都会自动打码。*
2. **把书甩进去**  
   把单个 PDF、一堆 PDF，甚至嵌套了好几层子目录的整个书库文件夹，**直接拖进左侧虚线框**。如果目录里已经有跑完的 `_OCR.pdf`、同名 `.md` 或自带文字层的 PDF，弹窗里可以直接勾选筛选条件并一键取消选中。
3. **点「开始 / 继续」，去泡杯茶**  
   开始处理后上方配置区会自动收起，给你腾出视野看进度；Windows 下还可以点击关闭按钮把窗口缩到右下角系统托盘安心挂机，跑完自动弹气泡通知。成品默认直接保存在**原 PDF 同目录**下（命名为 `原书名_OCR.pdf` 和 `原书名_OCR.md`），直接点击书名底下的文件夹路径就能一键定位。

---

## 界面上的开关都是干啥的？（说人话版）

| 选项 | 它是干嘛的？什么时候开？ |
| :--- | :--- |
| **PaddleOCR 识别引擎** | 默认 **`PP-StructureV3`**（全能主力，版面、表格、印刷页码通吃）。 |
| **输出文件格式** | 可选 **`同时输出 PDF 与 MD`**、**`仅输出双层 PDF`** 或 **`仅输出 Markdown`**。 |
| **统一页面尺寸** | 默认开启。专治扫描书“上一页 A4、下一页巴掌大”的强迫症，会自动把全书页面对齐成整齐尺寸；遇到横版跨页图会先正着识别，再把图和字一起顺时针旋转 90° 扶正。 |
| **强制覆盖现有文字层** | 默认关闭（原本就有文字的页自动跳过省额度）。如果手里这本网盘淘来的 PDF 自带一层错位乱码的“鬼畜文字层”，打开它就能无损扒掉重做。 |
| **CCITT压缩** | 默认关闭。**纯文字影印学术书 / 古籍史料瘦身神器**！保持原图清晰度不糊，把页面无损压成极小体积的纯黑白图像（带彩色插图的书别开这个，不然彩图会变黑白）。 |

**顺带几个好用小功能：**
- **任务队列筛选与恢复**：书太多时，可以按「全部 / 队列 / 完成 / 异常」切着看，正在跑的那本会自动置顶，已完成的自动沉底不挡眼。万一上次中途退出了，下次打开顶部会出现 **「恢复队列 / 恢复队列并直接开始 / 取消」** 接续未竟大业。
- **个性化外观与后台托盘**：打开右上角 **「设置」**，可以在「外观」里切换浅色/深色主题、挑选 4 套沉稳 Fluent 主题色（霁蓝 / 黛紫 / 琥珀 / 松绿）并自由微调亚克力浓度与背景光晕；Windows 端可在「常规」里设置关闭按钮缩到后台托盘与气泡提醒；在「缓存」里修改缓存目录或一键清空；在「关于」里随时检查 GitHub 新版本。

---

## 给折腾党：从源码运行

想自己改着玩？需要 Python 3.11+ 和 [uv](https://docs.astral.sh/uv/)：

```bash
git clone https://github.com/OMICRON1156/unSCAN.git
cd unSCAN
uv sync
uv run python run_app.py
```

---

## 致谢

- 特别感谢 **Gemini Neon**！从零开始陪着一起敲定架构，一路把一个脑洞变成了能真正天天用的小工具。
- Markdown 版面清洗与印刷页码提取的思路，脱胎并进化自兄弟或姐妹或任何性别友好型形容词项目 [OMICRON1156/pdf-academic-translator](https://github.com/OMICRON1156/pdf-academic-translator)。
- 感谢 PaddleOCR 团队提供强悍又大方的云端 OCR 接口。

---

## 开源协议

本项目采用 **[WTFPL](LICENSE)** 发布。
