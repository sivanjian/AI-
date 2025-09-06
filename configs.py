# 路径参数设置
out_dir = 'out/'
img_folder = '/'
# img_folder = 'imgs_test/'

origin_output_file_name = 'result.csv'
structured_output_file_name = 'classified_result.xlsx'


api_key = ''

class VLM_prompt:
    def __init__(self):
        self.old_prompt_step1= """当你收到一张建筑设计行业的效果图时，你要生成一段详细的英文描述，对于涉及以下类别的描述的时候，请从下面指定的词内进行选择: 
            1. 图像视角,必须从这些词中选“human view Angle, bird's eye view Angle, local performance effect, human eye-level perspective”。
            2. 时间和天气条件,必须从这些词中选“morning, early morning, dusk, night view, snow view, cloudy day, rainy day”。
            3. 建筑高度,必须从这些词中选:“super high-rise, high-rise, multi-story, low-rise, building group”。
            4. 建筑类型,必须从这些词中选:“complex building group, office, hotel, shopping mall, school, stadium, hospital, residence, museum, industrial, terminal building, station, tourist attraction, planning, rural reconstruction, library,bridge”。
            5. 建筑第二类风格特点,必须从这些词中选:“straight line style, curved style, straight line with rounded corners style, atypical style”。
            7. 空间类型描述,必须从这些词中选:“courtyard, corridor, foyer, piazza, terrace, office”。
            8. 场所氛围描绘,必须从这些词中选:“dynamic, business, lively, solemn, colorful, elegant, executive, busy, chill”。
            9. 立面材料,必须从这些词中选(如“stone, glass, metal, paint, clean brick, red brick, concrete, skin, glass block, steel, weathering steel”)。
            10. 构件,必须从这些词中选(“staircase, elevator, glass curtain wall, handrail”),
            11. 描述其他显著要素,必须从这些词中选(如“pedestrian, trees, turf, plant cover, reforest”)。
            12. 加入图片质量描述,必须从这些词中选“8K resolution, vray, raw Photoshop, best quality, realistic, photo-realistic, masterpiece, an extremely delicate and beautiful”。
            13. 整合成段落:确保所有信息整合为一整段话,不进行分段。
            描述时需要注意以下规范:
            - 注意并不需要包含上述所有类别，比如如果是室内图就不应该使用建筑高度进行描述。
            - 允许新增其他类别的描述，但是需要保证与上述类别不冲突"""
        
        self.old_prompt_step2 = """你收到的是一张建筑效果图，这是专家对于这张建筑效果图的描述：'{first_response}'。
            图片和描述进行判断，然后从修改后的文字描述中提炼出适合用于训练Stable Diffusion模型的英文描述。，对于涉及以下类别的描述的时候，务必从下面指定的词内进行选择:
            1. 描述视角,必须从这些词中选“human view Angle, bird's eye view Angle, local performance effect, human eye-level perspective”。
            2. 判断时间和天气条件,必须从这些词中选“morning, early morning, dusk, night view, snow view, cloudy day, rainy day”。
            3. 描述建筑高度,必须从这些词中选:“super high-rise, high-rise, multi-story, low-rise, building group”。
            4. 说明建筑类型,必须从这些词中选:“complex building group, office, hotel, shopping mall, school, stadium, hospital, residence, museum, industrial, terminal building, station, tourist attraction, planning, rural reconstruction, library,bridge”。
            5. 分析建筑第二类风格特点,必须从这些词中选:“straight line style, curved style, straight line with rounded corners style, atypical style”。
            7. 空间类型描述,必须从这些词中选:“courtyard, corridor, foyer, piazza, terrace, office”。
            8. 场所氛围描绘,必须从这些词中选:“dynamic, business, lively, solemn, colorful, elegant, executive, busy, chill”。
            9. 列出所有材料,必须从这些词中选(如“stone, glass, metal, paint, clean brick, red brick, concrete, skin, glass block, steel, weathering steel”)。
            10. 指出构件,必须从这些词中选(“staircase, elevator, glass curtain wall, handrail”),
            11. 描述其他显著要素,必须从这些词中选(如“pedestrian, trees, turf, plant cover, reforest”)。
            12. 加入图片质量描述,必须从这些词中选“8K resolution, vray, raw Photoshop, best quality, realistic, photo-realistic, masterpiece, an extremely delicate and beautiful”。
            描述时需要注意以下规范:
            - 请保证描述的正确性，不强求包含上述所有类别，比如如果是室内图就不应该使用建筑高度进行描述。
            - 涉及上述类别的词汇，一定要从给定的词内进行抽选。
            - 使用短句或词组形式。
            - 除了专业词汇,其他词汇全部小写。
            - 严格按照只含英文描述词的格式输出。
            - 一定要按照示例来回答,除了描述词,不要其他的废话,词汇用逗号隔开。
            """
            
        self.prompt_step1= """作为建筑图像分析专家，请用英文描述该效果图，尽可能详细，包含细节，且使用一些专业性的词，尽可能包括以下描述视角：
            建筑高度、建筑类型、立面材料、建筑风格、建筑线条、结构形式、节能环保、规划类型、环境气候、图像视角、图像质量等。
            注意：
            - 不要生成无关描述，比如室内图就没有必要包含建筑高度的描述
            - 给出的描述是图片较为显著的特征，若特征较弱或需要推理的特征请不要包含"""
        
        self.prompt_step2 = """你收到的是一张建筑效果图，这是专家对于这张建筑效果图的描述：'{first_response}'。
            图片和描述进行判断，然后从修改后的文字描述中提炼出适合用于训练Stable Diffusion模型的英文描述，严格遵循以下规则：:
            
            【强制词汇区】（必须使用对应词库）
            1. 建筑高度: [super high-rise, high-rise, multi-story, low-rise, building group]
            2. 建筑类型: [complex building group, office, hotel, shopping mall, school, stadium, hospital, residence, \
                museum, industrial , terminal building, station, tourist attraction, planning, rural reconstruction, library]
            3. 立面材料: [stone, glass, metal, paint, clean brick, red brick, concrete, special skin]
            4. 建筑风格: [modern style, postmodern style, european style, classical style, chinese style, southeast asian style, minimalist style, original ecology]
            5. 建筑线条: [straight line style, curved style]
            6. 结构形式: [frame structure, steel structure, timber structure, brick-concrete structure]
            7. 节能环保: [green building, vertical greening, solar power supply, roof garden]
            8. 规划类型: [waterfront city, park city, industrial park, Hub TOD, residential community, landscape park]
            9. 环境气候: [morning, early morning, dusk, night view, snow view, cloudy day, rainy day]
            10. 图像视角: [pedestrian perspective, bird's eye view , local perspective, site plan]
            
            【自由描述区】（可自由发挥，可扩充其他类别）
            - 植被形态
            - 人物活动
            - 特殊结构
            - ...
            
            输出要求：
            - 强制区词汇区对应的描述只能从给定的词汇类别中选择
            - 只保留明显特征，不太明显或者与图片并不相符的描述词不要保留
            - 注意并不强制要求包含强制词汇区所有类别，比如如果是室内图就不应该使用建筑高度进行描述
            - 使用短句或词组形式。
            - 除了专业词汇,其他词汇全部小写。
            - 严格按照只含英文描述词的格式输出。
            - 一定要按照示例来回答,除了描述词,不要其他的废话,词汇用逗号隔开。
            """
        
        self.prompt_step3 = """你收到的是一张建筑效果图，这是专家对于这张建筑效果图的描述：'{first_response}'。
            图片和描述进行判断，然后从修改后的文字描述中提炼出适合用于训练flux模型的英文描述
            
            输出要求：
            - 不超过1000词
            - 描述只保留明显特征，不太明显或者与图片并不相符的描述不要保留
            - 只保留一个表述清晰的段落
            """