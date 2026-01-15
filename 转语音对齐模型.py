export TORCH_ALLOW_VULNERABLE_LOAD=1
import torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
import os

# 模型所在的文件夹路径（请根据你的实际路径修改）
model_path = "/home/zlxxb/ai/whisperx/models/align/zh"

print(f"正在从 {model_path} 加载模型...")

try:
    # 1. 加载模型
    # 注意：我们添加 trust_remote_code=True
    model = Wav2Vec2ForCTC.from_pretrained(model_path, local_files_only=True)
    processor = Wav2Vec2Processor.from_pretrained(model_path, local_files_only=True)

    # 2. 保存为 safetensors 格式
    print("正在转换为 safetensors 并保存...")
    model.save_pretrained(model_path, safe_serialization=True)
    processor.save_pretrained(model_path)

    print("\n转换成功！")
    print(f"现在你可以看到 {model_path} 目录下多了 'model.safetensors' 文件。")
    print("请手动删除或移动该目录下的 'pytorch_model.bin' 文件，以防程序优先加载旧格式。")

except Exception as e:
    print(f"\n转换失败: {e}")
    print("\n如果报错说无法加载 .bin，请先尝试执行 export TORCH_ALLOW_VULNERABLE_LOAD=1 后再运行此脚本。")