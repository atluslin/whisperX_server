#!/usr/bin/env python
"""
模型下载脚本

用法:
    python download_models.py                    # 交互式选择
    python download_models.py --model large-v2   # 下载指定模型
    python download_models.py --all              # 下载所有模型
"""

import whisperx
import os
import sys
import argparse


def download_model(model_name: str, model_dir: str = "models") -> bool:
    """下载指定的 Whisper 模型"""
    print(f"\n{'='*60}")
    print(f"正在下载模型: {model_name}")
    print(f"保存位置: {os.path.abspath(model_dir)}/{model_name}")
    print(f"{'='*60}\n")

    try:
        # 创建模型目录
        os.makedirs(model_dir, exist_ok=True)

        # 下载模型
        model = whisperx.load_model(
            model_name,
            device="cpu",  # 下载时使用CPU即可
            download_root=model_dir
        )

        print(f"\n✓ 模型 {model_name} 下载完成！\n")

        # 释放内存
        del model
        return True

    except Exception as e:
        print(f"\n✗ 模型 {model_name} 下载失败: {e}\n")
        return False


def download_align_models(languages: list, model_dir: str = "models") -> bool:
    """下载对齐模型"""
    align_model_dir = os.path.join(model_dir, "align")
    os.makedirs(align_model_dir, exist_ok=True)

    success_count = 0
    for lang in languages:
        print(f"\n{'='*60}")
        print(f"正在下载 {lang} 对齐模型")
        print(f"{'='*60}\n")

        try:
            model, metadata = whisperx.load_align_model(
                language_code=lang,
                device="cpu",
                model_dir=align_model_dir
            )
            print(f"✓ {lang} 对齐模型下载完成！\n")
            del model
            success_count += 1
        except Exception as e:
            print(f"✗ {lang} 对齐模型下载失败: {e}\n")

    return success_count > 0


def interactive_mode(model_dir: str = "models"):
    """交互式选择模型"""
    print("\n" + "="*60)
    print("Whisper 模型下载工具")
    print("="*60)

    # 模型信息
    models_info = {
        "1": ("large-v3", "~3GB", "~10GB GPU", "最新版本，最高精度"),
        "2": ("large-v2", "~3GB", "~10GB GPU", "推荐使用，高精度"),
        "3": ("medium", "~1.5GB", "~5GB GPU", "中等精度，速度较快"),
        "4": ("small", "~500MB", "~2GB GPU", "快速转录，适合测试"),
        "5": ("base", "~150MB", "~1GB GPU", "最快速度，精度较低"),
    }

    print("\n可用的 Whisper 模型:\n")
    for key, (name, size, gpu, desc) in models_info.items():
        print(f"  [{key}] {name:12} - 大小: {size:8} GPU内存: {gpu:10} - {desc}")

    print("\n  [6] 下载所有模型")
    print("  [0] 退出")

    while True:
        choice = input("\n请选择要下载的模型 (可输入多个，用空格分隔，如 '2 3'): ").strip()

        if choice == "0":
            print("退出下载。")
            return

        choices = choice.split()
        selected_models = []

        for c in choices:
            if c == "6":
                selected_models = [info[0] for info in models_info.values()]
                break
            elif c in models_info:
                selected_models.append(models_info[c][0])
            else:
                print(f"无效选择: {c}")

        if selected_models:
            break

    # 询问是否下载对齐模型
    print("\n是否下载对齐模型（用于词级时间戳）?")
    print("  [1] 下载常用语言对齐模型 (中文、英文)")
    print("  [2] 不下载对齐模型（首次使用时会自动下载）")

    align_choice = input("\n请选择 [1/2]: ").strip()
    download_align = align_choice == "1"

    # 开始下载
    print(f"\n将下载 {len(selected_models)} 个模型到: {os.path.abspath(model_dir)}")
    confirm = input("确认开始下载? [y/N]: ").strip().lower()

    if confirm != 'y':
        print("取消下载。")
        return

    # 下载 Whisper 模型
    success_count = 0
    for model_name in selected_models:
        if download_model(model_name, model_dir):
            success_count += 1

    # 下载对齐模型
    if download_align:
        common_languages = ["zh", "en"]
        download_align_models(common_languages, model_dir)

    # 总结
    print("\n" + "="*60)
    print("下载完成！")
    print(f"成功: {success_count}/{len(selected_models)} 个模型")
    print(f"位置: {os.path.abspath(model_dir)}")
    print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="下载 WhisperX 模型")
    parser.add_argument(
        "--model",
        type=str,
        help="指定模型名称 (large-v3, large-v2, medium, small, base)"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="下载所有模型"
    )
    parser.add_argument(
        "--align",
        type=str,
        nargs="+",
        help="下载指定语言的对齐模型 (例如: zh en fr)"
    )
    parser.add_argument(
        "--dir",
        type=str,
        default="models",
        help="模型保存目录 (默认: models)"
    )

    args = parser.parse_args()

    # 命令行模式
    if args.model:
        download_model(args.model, args.dir)

    elif args.all:
        all_models = ["large-v3", "large-v2", "medium", "small", "base"]
        for model_name in all_models:
            download_model(model_name, args.dir)

    elif args.align:
        download_align_models(args.align, args.dir)

    # 交互模式
    else:
        interactive_mode(args.dir)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断，退出下载。")
        sys.exit(0)
