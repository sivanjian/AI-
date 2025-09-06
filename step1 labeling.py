import os
import base64
import pandas as pd
from openai import OpenAI
from PIL import Image
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
import concurrent
from tqdm import tqdm
import shutil
from configs import api_key, VLM_prompt, out_dir, origin_output_file_name, img_folder

vlm_prompt = VLM_prompt()

# 配置参数
output_file = os.path.join(out_dir, origin_output_file_name)
folder_path = img_folder

client = OpenAI(
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

def compress_image_memory(image_path, target_size=1 * 1024 * 1024):
    """压缩图片到内存，返回二进制数据"""
    with Image.open(image_path) as img:
        quality = 95
        output_buffer = BytesIO()
        img.save(output_buffer, format='JPEG', quality=quality, optimize=True)
        
        # 若仍大于目标大小，逐步降低质量
        while output_buffer.tell() > target_size and quality > 50:
            quality -= 5
            output_buffer = BytesIO()
            img.save(output_buffer, format='JPEG', quality=quality, optimize=True)
        
        output_buffer.seek(0)
        return output_buffer.getvalue()

def sanitize_filename(path):
    """将路径中的目录分隔符转换为下划线，并保留文件结构特征"""
    # 去除可能存在的文件扩展名
    base = os.path.splitext(path)[0]
    # 转换路径分隔符为下划线
    sanitized = base.replace(os.path.sep, '_').replace('/', '_').replace('\\', '_')
    return sanitized

def process_image(filename):
    """处理单张图片并返回结果"""
    try:
        img_path = os.path.join(folder_path, filename)
        # 复制图片
        sanitized_name = sanitize_filename(filename)
        target_name = f"{sanitized_name}.jpg"
        target_path = os.path.join(out_dir, target_name)
        shutil.copyfile(img_path, target_path)
        
        compressed_data = compress_image_memory(img_path)
        base64_image = base64.b64encode(compressed_data).decode('utf-8')
        
        # 第一次API调用
        completion_first = client.chat.completions.create(
            model="qwen-vl-max-2025-01-25",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                    {"type": "text", "text": vlm_prompt.prompt_step1}
                ]
            }]
        )
        first_response = completion_first.choices[0].message.content
        
        # 第二次API调用
        text_2 = vlm_prompt.prompt_step2.format(first_response=first_response)
        response_second = client.chat.completions.create(
            model="qwen-vl-max-2025-01-25",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                    {"type": "text", "text": text_2}
                ]
            }]
        )
        twice_response = response_second.choices[0].message.content
        
        # 第三次API调用
        text_3 = vlm_prompt.prompt_step3.format(first_response=first_response)
        response_third = client.chat.completions.create(
            model="qwen-vl-max-2025-01-25",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                    {"type": "text", "text": text_3}
                ]
            }]
        )
        third_response = response_third.choices[0].message.content
        
        return {
            '图片名称': target_name,
            '第一次模型输出': first_response,
            '第二次模型输出': twice_response,
            '第三次模型输出': third_response,
        }
    except Exception as e:
        print(f"处理 {target_name} 时出错: {e}")
        return None

def main():
    os.makedirs(out_dir, exist_ok=True)
    # 获取所有jpg文件
    file_list = []
    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.jpg'):
                rel_path = os.path.relpath(os.path.join(root, file), folder_path)
                file_list.append(rel_path)
    
    # 使用线程池并发处理
    results = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(process_image, filename) for filename in file_list]
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(file_list), desc="处理图片"):
            result = future.result()
            if result:
                results.append(result)
    
    # 批量写入CSV
    if results:
        df = pd.DataFrame(results)
        df.to_csv(output_file, index=False, encoding='utf_8_sig')
        print(f"结果已保存至 {output_file}")
    else:
        print("无有效结果可保存")

if __name__ == "__main__":
    main()