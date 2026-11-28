# EOS 60D 的 M-Film 简体中文版本

适用 EOS 60D，佳能机身固件必须是 **1.1.1**。汉化以 M-Film **v0.2.4** 为底，重编译 60D 的 Film OS 模块并生成简体字库。卡包沿用上游的启动文件和胶片色彩表。

安装和恢复见 [中文随包说明](ml-dev/CAMERA-README.zh-CN.txt)。当前为实机待验证的测试包。

## 本地编译

需要 Git、curl、unzip、make、Arm GNU Toolchain 和 Python。使用与上游构建相近的 GCC 13.2.1，经 Apple Silicon 上的 xPack 13.2.1-1.1 构建。Python 3.12 以上用 setuptools 提供 Magic Lantern 构建脚本需要的 distutils。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install docutils==0.21.2 setuptools pillow fonttools
ARM_BINPATH=/path/to/arm-toolchain/bin PYTHON3="$PWD/.venv/bin/python" bash ml-dev/build_60d_zh.sh
```

首次运行会检出上游固定版本的 Magic Lantern，并下载、校验官方 60D 包和 Noto Sans SC。最终 ZIP 保存在根目录下的 `out/`。构建日志保存在 `ml-dev/out/zh-cn/`。
