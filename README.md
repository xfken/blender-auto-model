# Blender 自动建模

按文字描述或参考图制作产品概念模型。支持本地命令的智能体可调用 Blender，生成可编辑的分件模型和预览图。

## 安装提示词

复制这一句到支持从 GitHub 安装技能的智能体。

> 帮我安装 GitHub 上的 xfken/blender-auto-model 到技能库

如果智能体支持看图，可以上传一张产品图，选择「Blender 自动建模」并发送。智能体根据可见的轮廓、比例和配色选择模板或编写零件配方。脚本不直接读取图片，单张图不能精确还原背面和实际尺寸。需要特定尺寸时请一并说明。

也可以直接输入文字。

> 用 Blender 自动建模技能建一台 180 mm 高的手持相机，握把用象牙白，镜筒用黑色。保存可编辑工程和预览图。

## 使用条件

- 电脑上需要安装 Blender。本项目用 Blender 4.3.2 在 Windows 上运行过相机和台灯示例。
- 智能体需支持读取 SKILL.md、调用本地命令和写入项目文件夹。豆包端的安装与执行流程为模拟演示，未实测兼容性。
- 核心脚本使用 Blender 自带的 Python，无需单独安装 MCP 服务。
- 相机示例按组件生成网格。其他产品可用盒体、圆柱、轮廓挤出和倒角编写零件配方，见 [台灯示例](assets/desk-lamp.json)。生成结果是可编辑概念模型，不能复原任意三维模型的设计历史。多光标、蓝光和界面动画为视频演示效果，不随本技能导出。

## 在本地运行

从仓库根目录执行，确保 Blender 已加入 PATH，或者将 blender 换成本机可执行文件的路径。请使用新的输出目录。

~~~powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- --example camera --height 180 --out ./camera-output
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- --plan ./assets/desk-lamp.json --out ./lamp-output
~~~

输出目录中包含可编辑的 model.blend、透明背景的 preview.png 和列出尺寸与零件名称的 result.json。详细参数见 [SKILL.md](SKILL.md)。
