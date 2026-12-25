# ZnSe RHEED · following Kikuchi lines through a full turn

[**Download the complete ZIP**](https://github.com/rheedkikuchi/ZnSe-Kikuchi/archive/refs/tags/v0.3.zip) · [Movie S1: full turn](https://github.com/rheedkikuchi/ZnSe-Kikuchi/raw/v0.3/S1-ZnSe-360.mp4) · [Movie S2: source](https://github.com/rheedkikuchi/ZnSe-Kikuchi/raw/v0.3/S2-ZnSe-tracks.mp4) · [Coordinates](tracks.csv)

![Frame 740, 3 h. Input, residual, six segments transferred from 1 h at matching azimuth.](preview.png)

**Some visible Kikuchi lines are missed.** Watch the unmarked middle panel before looking at the overlays on the right. The yellow dashed lines belong to the initial set (25 tracks); the solid cyan ones to the additional set (35). These are selected segments, not exhaustive human labels. No line recall can be inferred from the proportion of frames with overlays.

## View without installing software

Unzip the full archive and open **index.html** in a current browser. Use the arrow keys to step, switch languages with the top-right button, or play either MP4 directly. The viewer works offline. All frame numbers are zero-based. The movies retain every published frame in the indicated sessions, at 15 fps. These are preprocessed green-channel crops, not the original camera recordings.

- **S1 · 3 h, 1,087 frames, 360.0921°**. The specimen makes one full turn. Each 1 h frame is assigned to its nearest 3 h angle (circular distance ≤0.21°, largest observed mismatch 0.0621°). Its segment endpoints are copied unchanged. No new detection or image registration on 3 h. Four frames (0, 3, 4, 5) have no assigned 1 h frame. Another 205 have a match but no retained segment. The first and last frames therefore need not have identical overlays.
- **S2 · 1 h, 1,083 frames, 358.7903°**. The source scan has 1,747 segment positions on 878 frames. Compare 542 and 748 with frames 548 and 754 in S1. Frame 734 (S1: 740) has six retained segments. Frame 810 (S1: 816) has none.
- These are two recordings of the same specimen, P110521A. The 2 h scan was used in screening the additional set. This replay is not a cross-specimen test. The short junction example from the separate exploratory analysis is not added to these tracks.

## 中文说明

解压完整 ZIP，双击 **index.html**。先看中间未叠线的去背景图，再看右侧的黄虚线（初始 25 段）和青实线（新增 35 段）。**部分可见菊池线未被识别。** 空白帧不代表没有菊池线。按左右键逐帧查看，也可直接播放 MP4。

S1 保留 3 h 序列的全部 1,087 帧，累计 360.09°。叠线来自同一样品 1 h 的相近方位，坐标不变，未在 3 h 上重新寻线。S2 是提取线段的 1 h 序列，全部 1,083 帧，跨度 358.79°。两段均使用原数据集的预处理图，帧号从 0 开始。60 段轨迹并非 60 个独立晶面，878 帧有线也不代表召回率。

## Reproduce the overlays

Python 3.11, CPU. Run in a working copy; the last command replaces its rendered MP4 files. No model weights or private datasets are needed. The code reproduces visualization and angle pairing from frozen coordinates, not the upstream detector or training.

~~~sh
python -m pip install -r requirements.txt
python render.py --check
python render.py
~~~

- **frames_1h.npz**, **frames_3h.npz**: float32 intensity [frames,56,96] restored as 0.08064 z + 0.15267 from the standardized public tensor; angle in degrees from the dataset index, unfolded over 360°; source_frame is the upstream frame number (stride 4). No 120° folding. Session IDs P110521A_1h_306d and P110521A_3h_360d.
- **tracks.csv**: track ID, group, 1 h index, matched 3 h index, keyframe flag (1 = anchor, 0 = interpolated), x0,y0,x1,y1. Units: pixels, origin at the center of the top-left pixel, x right, y down. Overlay endpoints are identical in both sessions.
- **render.py**: clip intensity to [0,1], mix 25% input with 75% horizontal 5-pixel grayscale opening, then subtract a Gaussian background (σ = 4 pixels). Fixed linear windows: [0.05887074,1] for input and [−0.047,0.062] for both residual panels. Bilinear enlargement; H.264 video for viewing only. Use the arrays for measurements.
- **SHA256SUMS**: checksums for distributed data, images, code and movies. Re-encoding with another FFmpeg version can change movie bytes.

## Credit and reuse

Original data: Bartłomiej Turowski and Piotr Wojnar, [RHEED dataset: ZnSe on GaAs(111)A](https://doi.org/10.5281/zenodo.25519803), 2026. See also B. Turowski et al., [Material and chamber transferability of an unsupervised neural azimuth estimation framework calibrated with a single labeled RHEED video](https://arxiv.org/abs/2612.36811). Cite both the original dataset and its paper when using these images.

This project selected two sessions, inverted standardization, repackaged images and angles, derived and transferred track coordinates, and rendered the processed views. Data, annotated media and derived tracks: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Player and rendering code: [MIT](LICENSE). The source authors did not supply the added annotations. For these derived materials, cite **ZnSe-Kikuchi, v0.3**, https://github.com/rheedkikuchi/ZnSe-Kikuchi/tree/v0.3 .
