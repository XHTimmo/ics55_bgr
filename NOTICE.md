# 发布范围

公开原创内容采用 [Apache License 2.0](LICENSE)。`sim.py` 中的 MOM 数值缩放和 `interface.py` 的引脚提取、接口视图生成方法改编自 [ics55_ecos_por 3491f43](https://github.com/XHTimmo/ics55_ecos_por/tree/3491f43)，针对本宏的拓扑、版图边界和端口进行了修改。生成器使用 [AnalogLib](https://github.com/XHTimmo/ics55_ecos_analoglib) 的单元和工具。两个项目均采用 Apache-2.0。

`views/` 包含自研电路、器件接口引用与 Xschem 连接。外部 PDK、规则、仿真模型、工具、第三方符号、商用许可和本地模型适配副本不随仓库发布。请使用获授权的环境。

`build/` 和 `local.mk` 仅在本机使用。内部压缩包含工艺相关 GDS、CDL、提取网表和物理验证文件，限有对应授权的集成团队使用，不适用公开源码的分发授权。公开测试汇总不构成工艺方认证或硅片性能承诺。
