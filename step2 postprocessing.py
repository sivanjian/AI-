import pandas as pd
import os
from configs import out_dir, origin_output_file_name, structured_output_file_name


# 加载并处理CSV文件
csv_path = os.path.join(out_dir, origin_output_file_name)
df_model_out = pd.read_csv(csv_path)
result_df = df_model_out[['图片名称', '第二次模型输出', '第三次模型输出']]

# 定义分类词库
old_categories = {
    '视角': ["human eye-level perspective", "bird's eye view Angle", "local performance effect"],
    '时间和天气': ["morning", "early morning", "dusk", "night view", "snow view", "cloudy day", "rainy day"],
    '建筑高度': ["super high-rise", "high-rise", "multi-story", "low-rise", "building group"],
    '建筑类型': ["complex building group", "office", "hotel", "shopping mall", "school", "stadium", "hospital", 
                "residence", "museum", "industrial", "terminal building", "station", "tourist attraction", 
                "planning", "rural reconstruction", "library", "bridge"],
    '建筑风格': ["modern style", "postmodern style", "European style", "classical style", "Chinese style", 
                "Southeast Asian style", "minimalist style", "hypermodernism", "parametricism"],
    '第二类风格特点': ["straight line style", "curved style", "straight line with rounded corners style", "atypical style"],
    '空间类型': ["courtyard", "corridor", "foyer", "piazza", "terrace", "office"],
    '场所氛围': ["dynamic", "business", "lively", "solemn", "colorful", "elegant", "executive", "busy", "chill"],
    '材料': ["stone", "glass", "metal", "paint", "clean brick", "red brick", "concrete", "skin", "glass block", 
            "steel", "weathering steel"],
    '建筑构件': ["staircase", "elevator", "glass curtain wall", "handrail"],
    '其他显著要素': ["pedestrian", "trees", "turf", "plant cover", "reforest"],
    '全局质量提示词': ["8K resolution", "vray", "raw Photoshop", "best quality", "realistic", "photo-realistic", 
                    "masterpiece", "an extremely delicate and beautiful"]
}

categories = {
    '建筑高度': ["super high-rise", "high-rise", "multi-story", "low-rise", "building group"],
    '建筑类型': ["complex building group", "office", "hotel", "shopping mall", "school", "stadium", "hospital", "residence", "museum", "industrial", "terminal building", "station", "tourist attraction", "planning", "rural reconstruction", "library"],
    '立面材料': ["stone", "glass", "metal", "paint", "clean brick", "red brick", "concrete", "special skin"],
    '建筑风格': ["modern style", "postmodern style", "european style", "classical style", "chinese style", "southeast asian style", "minimalist style", "original ecology"],
    '建筑线条': ["straight line style", "curved style"],
    '结构形式': ["frame structure", "steel structure", "timber structure", "brick-concrete structure"],
    '节能环保': ["green building", "vertical greening", "solar power supply", "roof garden"],
    '规划类型': ["waterfront city", "park city", "industrial park", "Hub TOD", "residential community", "landscape park"],
    '环境气候': ["morning", "early morning", "dusk", "night view", "snow view", "cloudy day", "rainy day"],
    '图像视角': ["pedestrian perspective", "bird's eye view", "local perspective", "site plan"]
}

#--------------------------------------------------#
#              1、后处理-信息提取和入库
#--------------------------------------------------#
# 分割词汇生成处理后的DataFrame
processed_data = []
for _, row in result_df.iterrows():
    words = [word.strip() for word in row['第二次模型输出'].split(',')]
    processed_data.append([row['图片名称']] + words)

max_columns = max(len(row) for row in processed_data)
processed_df = pd.DataFrame(
    processed_data,
    columns=['图片名称'] + [f'词汇_{i}' for i in range(1, max_columns)]
)
# 分类整理数据
classified_data = []
for _, row in processed_df.iterrows():
    record = {'图片名称': row['图片名称']}
    matched_keywords = set()
    for category, keywords in categories.items():
        matched = []
        for kw in keywords:
            for col in processed_df.columns[1:]:  # 仅遍历词汇列
                cell = row[col]
                if pd.notna(cell) and kw.lower() in str(cell).lower():
                    matched.append(kw)
                    matched_keywords.add(kw)
                    break  # 避免重复匹配
        record[category] = ', '.join(matched) if matched else ''
    record['其他描述'] = ''  # 预留字段
    
    all_words = set()
    for col in processed_df.columns[1:]:
        cell = row[col]
        if pd.notna(cell):
            all_words.update(str(cell).strip().split(', '))
    
    # 将未匹配的词汇放入“其他描述”字段
    unmatched_words = all_words - matched_keywords
    record['其他描述'] = ', '.join(unmatched_words) if unmatched_words else ''
    
    classified_data.append(record)

# 生成并保存Excel
final_df = pd.DataFrame(classified_data)
output_path = os.path.join(out_dir, structured_output_file_name)
final_df.to_excel(output_path, index=False)

print(f"分类结果已保存至: {output_path}")

#--------------------------------------------------#
#                2、存储生图prompt
#--------------------------------------------------#
for index, row in df_model_out.iterrows():
    try:
        # 获取基础文件名（去除.jpg扩展名）
        base_name = os.path.splitext(row['图片名称'])[0]
        
        # 生成词组文件（第二次输出）
        with open(os.path.join(out_dir, f'{base_name}_phrases.txt'), 'w', encoding='utf-8') as f:
            f.write(row['第二次模型输出'])
        
        with open(os.path.join(out_dir, f'{base_name}_sentences.txt'), 'w', encoding='utf-8') as f:
            f.write(row['第三次模型输出'])

    except Exception as e:
        print(f"生成 {row['图片名称']} 文本文件时出错: {e}")


