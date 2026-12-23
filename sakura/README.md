# 樱花粉圣诞树

打开页面后，粒子会从四周聚合成树，树顶星星点亮，光带从树底缠绕上升。左右滑动、移动鼠标或点箭头旋转，轻触夜空放烟花，点左下角可重播开场。禁用脚本时可通过 CSS 播放聚合动画，并使用箭头调整角度。

## 生成贺卡

在本目录中用 Python 3.8 或更高版本运行以下命令。只需要标准库。

    python3 Christmas.py --to "小雪" --sender "阿星"

用浏览器打开生成的 public/index.html。字体和粒子模型已嵌入页面。Cormorant Garamond 的授权声明随源码和生成的 HTML 一起提供。

## 发布到 Render

使用静态站点，选 sakura-christmas 分支，将根目录设为 sakura，构建命令为 python3 Christmas.py，发布目录为 public。根目录下的其他项目不参与此站点的构建。

构建时读取 CARD_TO 和 CARD_FROM，分别对应收件人和署名。两项文字会直接出现在网页中，任何能访问网址的人都能看到。修改后重新构建即可更新贺卡。
