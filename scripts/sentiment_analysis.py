import pandas as pd
import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os

# --- 文件路徑定義 ---
current_script_directory = os.path.dirname(os.path.abspath(__file__))
excel_file_path = os.path.join(current_script_directory, '..', 'online_shopping_10_cats.xlsx')
font_path = os.path.join(current_script_directory, '..', 'msjh.ttc')
hotel_stopwords_file_path = os.path.join(current_script_directory, '..', 'config', 'stopwords2.txt')

# --- 針對特定分析的參數 ---
TARGET_CAT = "酒店"  # <--- 指定要分析的產品類別
# TARGET_LABEL = 1     # <--- 如果還想篩選酒店的正面評論，就取消註釋並設置 (1 正面, 0 負面)
TARGET_LABEL = 0  # <--- 目前設置為分析酒店的所有評論

# 為酒店分析指定一個新的停用詞文件 (如果需要)
# 如果您想用和之前一樣的 stopwords.txt，就還用 stopwords_file_path
hotel_stopwords_file_path = os.path.join(current_script_directory, 'stopwords2.txt')  # <--- 假設您為酒店創建了新的停用詞文件
# 或者，如果您就想用通用的 stopwords.txt:
# hotel_stopwords_file_path = os.path.join(current_script_directory, 'stopwords.txt')


# 根據目標確定文件名和標題
file_suffix = f"_{TARGET_CAT.lower()}"
title_suffix_cat = f" for {TARGET_CAT}"

if TARGET_LABEL == 1:
    file_suffix += "_positive"
    title_suffix_sentiment = " (Positive Reviews)"
elif TARGET_LABEL == 0:
    file_suffix += "_negative"
    title_suffix_sentiment = " (Negative Reviews)"
else:
    title_suffix_sentiment = " (All Reviews)"

wordcloud_output_filename = os.path.join(current_script_directory, '..', 'images', f'wordcloud{file_suffix}.png')
plot_title = f"Word Cloud{title_suffix_cat}{title_suffix_sentiment}"

# --- 1. 加載 Excel 數據 ---
print(f"INFO: 正在從 '{excel_file_path}' 加載數據...")
try:
    df = pd.read_excel(excel_file_path)
    print(f"INFO: Excel 文件加載成功，共 {len(df)} 行數據。")

    # 期望的列名 (請確保與您的Excel文件一致)
    review_column_name = 'review'  # 或者 'Review'
    cat_column_name = 'cat'  # 或者 'Cat'
    label_column_name = 'label'  # 或者 'Label'

    # 檢查必需的列是否存在
    if review_column_name not in df.columns or cat_column_name not in df.columns:
        print(f"錯誤：Excel文件中沒有找到 '{review_column_name}' 或 '{cat_column_name}' 列。")
        print(f"可用的列名有: {df.columns.tolist()}")
        exit()
    if TARGET_LABEL is not None and label_column_name not in df.columns:
        print(f"錯誤：如果要按情感篩選，Excel文件中必須有名為 '{label_column_name}' 的列。")
        exit()

    # 步驟 1: 先篩選出目標類別 '酒店'
    df_cat_filtered = df[df[cat_column_name] == TARGET_CAT]
    if df_cat_filtered.empty:
        print(f"錯誤：沒有找到關於 '{TARGET_CAT}' 的評論。")
        exit()
    else:
        print(f"INFO: 成功篩選出 {len(df_cat_filtered)} 條關於 '{TARGET_CAT}' 的評論。")

    # 步驟 2: 在已篩選的酒店評論基礎上，再按情感標籤篩選 (如果 TARGET_LABEL 不是 None)
    if TARGET_LABEL is not None:
        df_final_filtered = df_cat_filtered[df_cat_filtered[label_column_name] == TARGET_LABEL]
        if df_final_filtered.empty:
            print(f"警告：在 '{TARGET_CAT}' 類別中，沒有找到 Label 為 {TARGET_LABEL} 的評論。")
            exit()
        text_data_series = df_final_filtered[review_column_name]
        print(f"INFO: 已篩選出 '{TARGET_CAT}' 中 Label 為 {TARGET_LABEL} 的 {len(df_final_filtered)} 條評論進行分析。")
    else:
        text_data_series = df_cat_filtered[review_column_name]  # 分析該類別下的所有評論
        print(f"INFO: 將分析 '{TARGET_CAT}' 類別下的所有 {len(df_cat_filtered)} 條評論。")

    text_data = " ".join(str(review) for review in text_data_series if pd.notna(review) and str(review).strip())

# ... (FileNotFoundError, Exception 處理與之前類似) ...
except FileNotFoundError:
    print(f"錯誤：找不到 Excel 文件 '{excel_file_path}'。請檢查路徑。")
    exit()
except Exception as e:
    print(f"加載 Excel 數據時發生未知錯誤: {e}")
    exit()

if not text_data.strip():
    print("錯誤：文本數據為空，無法生成詞雲。")
    exit()
else:
    print(f"INFO: 成功提取文本數據，總長度約 {len(text_data)} 字符。")

# --- 2. 中文分詞 ---
print("INFO: 正在進行中文分詞...")
seg_list = jieba.cut(text_data, cut_all=False)
processed_text = " ".join(seg_list)
print("INFO: 分詞完成！")

# --- 3. 去除停用詞 (使用指定的停用詞文件) ---
print(f"INFO: 正在使用停用詞文件 '{hotel_stopwords_file_path}' 去除停用詞...")
current_stopwords = set()  # 改名以避免混淆
try:
    with open(hotel_stopwords_file_path, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip()
            if word:
                current_stopwords.add(word)
    if current_stopwords:
        print(f"INFO: 從 '{hotel_stopwords_file_path}' 加載了 {len(current_stopwords)} 個停用詞。")
    else:
        print(f"提示：停用詞文件 '{hotel_stopwords_file_path}' 為空或未找到有效停用詞。")
except FileNotFoundError:
    print(f"提示：未找到停用詞文件 '{hotel_stopwords_file_path}'，將不進行停用詞過濾。")

words = processed_text.split()
filtered_words = [word for word in words if
                  word not in current_stopwords and len(word.strip()) > 1 and not word.isnumeric()]
filtered_text = " ".join(filtered_words)

if not filtered_text.strip():
    print("錯誤：去除停用詞、短詞和數字後文本為空，無法生成詞雲。")
    exit()
else:
    print("INFO: 停用詞去除完成！")

# --- 4. 生成詞雲圖 ---
print(f"INFO: 正在使用字體 '{font_path}' 生成詞雲圖 '{plot_title}'...")
try:
    wordcloud_generator = WordCloud(
        font_path=font_path,
        width=1200,
        height=800,
        max_words=80,  # 您指定的
        min_font_size=30,  # 您指定的
        max_font_size=320,  # 您指定的
        background_color='black',
        colormap='viridis',
        collocations=False,
    )

    wordcloud_image = wordcloud_generator.generate(filtered_text)
    print("INFO: 詞雲圖生成成功！")

    # --- 5. 顯示和保存詞雲圖 ---
    plt.figure(figsize=(16, 9))  # 調整比例以匹配 width/height (1200/800 -> 1.5 -> 16:10.6 接近)
    plt.imshow(wordcloud_image, interpolation='bilinear')
    plt.axis("off")
    plt.title(plot_title, fontsize=20)
    plt.tight_layout(pad=0)

    try:
        plt.savefig(wordcloud_output_filename, dpi=300, bbox_inches='tight', pad_inches=0.1)  # 背景色由 WordCloud 控制
        print(f"INFO: 詞雲圖已保存為 '{wordcloud_output_filename}'")
    except Exception as e:
        print(f"錯誤：保存詞雲圖時發生錯誤: {e}")

    plt.show()

# ... (RuntimeError 和 Exception 處理與之前類似) ...
except RuntimeError as e:
    if "font" in str(e).lower() or (font_path and font_path in str(e)):
        print(f"錯誤：無法加載或使用字體 '{font_path}'。")
        print("請確保：")
        print(f"1. 字體文件 '{font_path}' 確實存在於指定的路徑。")
        print("2. 該字體文件是有效的中文字體 (如 .ttf, .otf 或 .ttc 格式)。")
        print("3. 您有權限讀取該文件。")
        print("建議將字體文件複製到與 Python 腳本相同的目錄下，或使用系統中已知可用的中文字體文件的【絕對路徑】。")
    else:
        print(f"生成詞雲時發生運行時錯誤: {e}")
    exit()
except Exception as e:
    print(f"生成詞雲時發生未知錯誤: {e}")
    exit()

print("INFO: 腳本執行完畢。")