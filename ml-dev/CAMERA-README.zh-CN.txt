M-Film v0.2.4 简体中文测试版
=============================

适用机型：Canon EOS 60D
所需佳能原厂固件：1.1.1

本包基于 HNGSeries 的 M-Film v0.2.4（84370e411ae8e106e8a4df5f094150a162707bcb）。
2026-11-28 本地修改和编译，汉化 Film OS 的主页、胶卷架、取景、设置、暗房及成片界面。
胶卷商品名、工艺代码、实体按键名和底层诊断信息保留原文。
启动文件与胶片色彩表沿用上游 60D 发布包。

此版本尚未经真实 EOS 60D 验证。上游也将 0.2 系列在 60D 上的启动列为待确认。
第一次请用已备份的备用 SD 卡。开始前确认机身显示 1.1.1，并充满电。

首次准备存储卡
1. 将拍摄画质设置为 RAW 或 RAW+JPEG。可关闭佳能的拍后回看。
2. 备份卡里照片后，在相机内格式化备用 SD 卡，建议用 32 GB 或更小的卡。
3. 解压 ZIP，把 ZIP 中的内容复制到 SD 卡根目录。根目录应直接看到 ML 文件夹、
   autoexec.bin 和 ML-SETUP.FIR。安全推出卡，再插入关机的相机。
4. 开机，进入佳能菜单的固件版本，运行更新并按提示操作。这个步骤启用从卡启动。
5. 完成后按提示关机再开机。正常情况下会显示中文胶卷架。建议先拍少量 RAW，
   在暗房冲洗并确认能查看成片，再用于正式拍摄。

退出和恢复
如果卡插着开机时黑屏或红灯长亮，按上游说明取出电池和卡，再装回电池正常启动。
若要去掉从卡启动标志，按原始 M-FILM-README.txt 和 TESTING.md 的移除说明处理。

上游项目与完整说明
https://github.com/HNGSeries/mfilm-canon-film-simulation
https://github.com/HNGSeries/mfilm-canon-film-simulation/blob/v0.2.4/TESTING.md

对应修改源码和构建脚本在本地 m_film_cn 仓库。
程序许可证见 LICENSE.txt。色彩表及其他素材见 THIRD_PARTY.txt。
Noto Sans SC 字库授权见 NOTO-SANS-SC-OFL.txt。
