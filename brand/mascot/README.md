# 源小榕 · 大榕书的共读伙伴

> 我是源小榕，开源的源，大榕书的榕。叫我小榕就好。
> 哪句话最难懂？咱们一起改改。

《开源通识读本》吉祥物 **源小榕** 从[大榕书](../README.md)封面的朱红新叶里走来。五片青叶和一片红叶对应读者常问的六个问题。披风展开像书页，小榕随身带的红书签用来记下值得一起改的地方。

## 选一枚领扣

| COSP 教学版 | 开放原子联名评审版 |
| :---: | :---: |
| <img src="Xiaorong-COSP.png" width="240" alt="小榕戴着六叶榕树领扣，捧书招手"> | <img src="Xiaorong-OpenAtom.png" width="240" alt="小榕戴着开放原子红色图形领扣，捧书招手"> |
| [透明 PNG](Xiaorong-COSP.png) · [分层 SVG](Xiaorong-COSP.svg) | [透明 PNG](Xiaorong-OpenAtom.png) · [分层 SVG](Xiaorong-OpenAtom.svg) |

课件、读书会和共读书签优先用左侧的[榕树图形](../identity/symbol.svg)版。右侧的领扣取自[开放原子标志](../partners/openatom.svg)，保留图形原色与比例，供本书联名评审。对外联名使用前，建议与基金会确认。机构标识的使用范围见[图版声明](../../book/v1.0/rights/使用说明.md)。

两张 PNG 均为 2240 × 2800 像素，背景透明。SVG 各有十个图层，第八层的 `badge-art` 组可独立编辑。请等比缩放，保留白色圆底与标志之间的留白。

## 在课堂上“添一叶”

[![小榕依次捧书阅读、托腮思考、向读者递出红叶。](proposal/classroom.png)](proposal/classroom.png)

以[第一章的示例修正](../../book/v1.0/卷首与第一章.md#p5)为例，带学生走过三步。

1. **读一读**　照着示例操作，在哪一步遇到了问题？
2. **想一想**　只改好自己电脑上的版本，下一位读者会看到吗？
3. **添一叶**　在[共读书签](../README.md#我来添一叶)上记下原句、改法和验证结果，交给同伴试读。

## 设计提案 v0.1

[立体概念图](proposal/portrait.png)与[课堂动作图](proposal/classroom.png)均由 AI 生成，供造型与动作参考。正式排版时领扣和小书上的标志以分层 SVG 为准。

三张可编辑版面依次为[角色介绍](proposal/01-portrait.svg)、[造型与领扣](proposal/02-design.svg)、[课堂示例](proposal/03-classroom.svg)。建议保留目录结构，用 Inkscape 打开。浏览器预览 SVG 时可能隐藏外链图像。

按[书稿构建说明](../../book/v1.0/README.md)准备 Python 依赖、字体和 Inkscape 后，从仓库根目录执行以下命令。可单独生成吉祥物素材，无需先构建书稿。

```sh
python tools/check_brand.py
python tools/mascot.py
```

[导出程序](../../tools/mascot.py)在 `build/mascot/` 下生成三页提案 PDF 和两套素材的 ZIP。修改角色 SVG 后，先核对导出的透明图，再用新图更新本目录的同名 PNG。
