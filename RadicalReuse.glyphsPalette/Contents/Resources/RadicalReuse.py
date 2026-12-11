# -*- coding: utf-8 -*-
# 入口薄壳：真正的实现已分别编译进四个 .so：
#   license_gate*.so / rr_core*.so / rr_advanced*.so / rr_basic*.so
# 插件主类 RadicalReusePlugin 在 rr_basic 中组合（基础+拓展+授权）。
from rr_basic import *
from rr_basic import RadicalReusePlugin
