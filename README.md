# ICS55 BGR · 1.2 V 带隙基准 · 0.1.0

`ics55_bgr` 是面向 [A-IP](https://github.com/XHTimmo/A-IP) 的常开、无时钟、5 bit 静态修调模拟硬宏。采用 3.3 V OD33、垂直 PNP、分段多晶硅电阻与三层 MOM。当前版本可供高阻参考输入和 SoC 集成评估，尚未完成流片签核。

**上电时请隔离后级。** 已观察到最高 1.652 V 的启动峰值，直接连接 1.2 V 薄氧器件有过压风险。断电后不得继续从输出抽取恒流。宏没有 `ready` 引脚、掉电钳位或大负载缓冲。9 条 PNP 接地 ERC 提示仍需复核。

![带隙温度包络与修调曲线](reports/summary.svg)

左图青色区域为逐角修调后的 135 条温扫包络，黄线为 TT、3.3 V。右图为 TT、27 °C 的非线性修调曲线。虚线为 1.2 V。

## 端口与接入

[SPICE](views/ics55_bgr.sp) · [原理图](views/xschem/ics55_bgr.sch) · [符号](views/xschem/ics55_bgr.sym) · [综合黑盒](models/ics55_bgr.v) · [仿真模型](models/ics55_bgr_mv.sv) · [验证说明](VERIFICATION.md)

| 端口 | 说明 |
|---|---|
| `vdd`、`g` | 3.0–3.6 V 模拟电源和地，标称 3.3 V。未验证 5 V 兼容性 |
| `vref` | 标称 1.200 V。建议接高阻缓冲输入，按 0.2–5 pF 验证启动。±100 nA 静态负载仅在典型条件评估 |
| `t0` 至 `t4` | 静态修调，`t0` 为最低位。每位接地或本域 `vdd`。禁止浮空、跨域直驱、掉电回灌 |

```spice
* 23 = 10111, TT example. Include process model sections separately.
.include views/ics55_bgr.sp
Xbg avdd 0 ref avdd avdd avdd 0 avdd ics55_bgr
Cload ref 0 1p
```

建议先用码 23，在 27 °C、3.3 V、高阻测量条件下遍历 0–31 码，选取最靠近 1.2 V 的代码，保存于外部非易失存储。实际硅片需要独立标定。各位旁路电阻，输出随码上升，步长不均匀。请在复位期间载入代码，留出电源稳定后 100 µs 的仿真预算，并经系统验证后再接通采样。独立 POR 需在基准未建立时仍能保持复位。若接 ADC，另配缓冲、保护和采样建立验证。

`ics55_bgr_mv` 以毫伏输入和整数毫伏查表，使用 [32 码 TT 数据](reports/trim.csv)。相邻码可能量化到同一毫伏。`valid` 是仿真端状态，电源或修调改变后重新计时。模型不模拟温漂、过冲、动态负载或失配。

## 电路和物理接口

`design.py` 通过 AnalogLib 组合 PMOS 偏置镜、并联 PMOS 差分对、NMOS 镜像负载及 1∶8 PTAT 阵列。电阻偏置独立于基准输出，低输出时 `wake/sense/start` 拉低第二级栅极，建立反馈后退出。反馈环使两个采样点趋于相等。忽略失调、基极电流和开关导通电阻时，支路电流约为 `ΔVBE/Rptat`，`Vmid ≈ VBE + I × Rone`，`Vref ≈ Vmid + Rfeed × (2I + Vmid/Rtrim)`。补偿电容跨接放大器内部节点与输出。温漂优化固定 PTAT 电阻比，5 bit 电阻串调整输出。

无 PAD 宏边界 348 × 173 µm（0.060204 mm²），104 个器件。PNP 中心单元外围放置八个并联单元；输入对、镜像负载和反馈电阻按对称顺序放置。布线寄生仍有不对称，详见后仿。八个 MET4 引脚从左侧接入。`interface.py` 从 GDS 检查引脚与金属覆盖，输出 LEF、JSON 和接口 Liberty。Liberty 不提供模拟传递或数字时序弧。电源线宽、IR/EM、护环、顶层噪声、闩锁和 PAD/ESD 需结合整片评估。

## 复现

建议从主库递归克隆。独立克隆时将 AnalogLib 放在同级目录，并按 `ANALOG_LIB_REV` 固定版本。

```sh
git clone --recurse-submodules https://github.com/XHTimmo/A-IP.git
cd A-IP/ics55_ecos_bgr
make test
```

`make test` 需要 Python 3.10+、GNU Make、Icarus Verilog 和 Yosys，核对电路视图、公开报告、模型和黑盒。模拟及物理重建需按 `local.mk.example` 配置本地工具。使用带有 `ics55_pr` 符号、ngspice 适配模型、KLayout PCell、PV 规则和 KPEX 的社区 ICS55 环境。Python 物理依赖见 AnalogLib 的 `requirements-physical.txt`。所有内部文件留在 `build/`。

| 命令 | 内容 |
|---|---|
| `make generate schematic` | 重建 SPICE 与 Xschem，校对重新导出的 104 个实例 |
| `make pvt ac tran` | 修调、温扫、交流与上电测试 |
| `make mc holdout` | 两批独立种子局部失配 |
| `make pv` | GDS、CDL、LEF、Liberty、块级 DRC、天线、LVS、ERC |
| `make pex` | 五角 RC 提取、拓扑检查、1 ps 降阶与再次检查 |
| `make post stress` | 温度、电源、启动后仿，完整网表对比、负载、噪声、掉电恢复和混合角检查 |
| `make -j3 JOBS=8 verify` | 重跑上述回归并在 `build/` 生成带 SHA-256 清单的授权内部包 |
| `python3 plot.py` | 测试后重画 `build/reports/summary.svg` |

公开原创内容采用 [Apache-2.0](LICENSE)。内部物理文件、依赖和使用范围见 [NOTICE.md](NOTICE.md)。
