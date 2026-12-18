# Physical Intelligence π₁（pi1）深度调研与架构全景精解

中文独立技术专栏，资料整理于 2026-12-18。收录实机时域、消融、视觉语言基准、跨本体迁移四组数据，以及架构演进、竞品、Pi API 案例、八讲技术问答和来源索引。文中区分公开结果、按基座配置推导的张量形状及教学算例。

## 阅读

下载整个仓库并解压，保留文件的相对位置。直接双击 [index.html](index.html) 即可离线浏览，无需启动服务器或安装依赖。参考资料外链需要网络。

如已启用 GitHub Pages，打开仓库 **Settings → Pages** 显示的站点地址。可用页面目录跳转，也可在站点地址末尾加上 `#fig5`、`#qa` 或 `#lesson7` 分享指定内容。GitHub 仓库文件预览只展示源码，交互功能请在 Pages 或本地浏览器中使用。

## 五张原理图

| 内容 | 独立 HTML 与内嵌 SVG | 3200 × 1920 PNG |
| --- | --- | --- |
| 01　三专家架构与数据流 | [打开](01_mot_architecture_overview.html) | [原图](01_mot_architecture_overview.png) |
| 02　编码与向量序列 | [打开](02_multimodal_encoding_tokenization.html) | [原图](02_multimodal_encoding_tokenization.png) |
| 03　滚动 KV 与区块注意力 | [打开](03_rolling_kv_cache_and_attention_mask.html) | [原图](03_rolling_kv_cache_and_attention_mask.png) |
| 04　知识隔离与异步执行 | [打开](04_knowledge_insulation_and_async_execution.html) | [原图](04_knowledge_insulation_and_async_execution.png) |
| 05　张量维度与显存 | [交互版](05_tensor_shape_dataflow.html) | [原图](05_tensor_shape_dataflow.png) |

图 05 内悬停符号可查看解释并联动高亮，悬停张量框空白处可查看转换过程。点击固定，按 Esc 或点击空白解除。右上角可搜索全部 52 项，移动端也可点击变量或展开图下速查表。图 05 支持切换静态 PNG 和新标签页查看。第六讲可逐幕播放柠檬抓取示例。

## 重新构建

已提交浏览用成品，发布前无需在线构建。需要修改内容时编辑 [build.py](build.py)，从仓库根目录运行以下命令。

```sh
python3 build.py
```

脚本仅使用 Python 标准库，重写五组 HTML、PNG 和总览页。渲染默认使用 macOS 的 Google Chrome 和系统中文字体。其他环境请修改脚本顶部的 `chrome` 路径并保证安装中文字体。浏览器与字体版本可能影响像素结果。图 05 以 `?static=1` 渲染，导出的 PNG 不包含交互控件。

## 发布到 GitHub Pages

1. 将仓库根目录的 HTML、PNG、脚本和说明文件一并提交，保持文件名不变。
2. 在 **Settings → Pages → Build and deployment** 选择 **Deploy from a branch**。
3. 选择包含这些文件的分支及 **/ (root)**，保存并等待发布完成。
4. 访问 Pages 地址，确认图 05 加载并可切换模式。页面不使用外部字体、CDN、后端或模型服务。

本仓库提供图解与分析，不含模型权重、机器人控制程序或原始回合数据。数据与商标归各自权利人所有，原文链接见页面第四篇。
