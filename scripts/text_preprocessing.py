import pandas as pd
import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os  # 用於處理文件路徑

# --- 文件路徑定義 ---
current_script_directory = os.path.dirname(os.path.abspath(__file__))
excel_file_path = os.path.join(current_script_directory, 'online_shopping_10_cats.xlsx')
stopwords_file_path = os.path.join(current_script_directory, 'stopwords.txt')
font_path = os.path.join(current_script_directory, 'msjh.ttc')  # 假設是微軟正黑體且已複製
wordcloud_output_filename_template = os.path.join(current_script_directory, '..', 'images', 'wordcloud_{sentiment_name}.png')

# --- 0. 選擇要分析的情感標籤 ---
# 設置 TARGET_LABEL 來選擇要分析的情感類別
# 1 代表正面評價
# 0 代表負面評價
# None 代表分析所有評論
TARGET_LABEL = 0  # <<<<<<< 在這裡修改為您想分析的標籤 (0, 1, 或 None)

# 根據 TARGET_LABEL 確定文件名和標題後綴
if TARGET_LABEL == 1:
    sentiment_name_for_file = "positive"
    plot_title_suffix = " (Positive Reviews)"
elif TARGET_LABEL == 0:
    sentiment_name_for_file = "negative"
    plot_title_suffix = " (Negative Reviews)"
else:
    sentiment_name_for_file = "all"
    plot_title_suffix = " (All Reviews)"

wordcloud_output_filename = wordcloud_output_filename_template.format(sentiment_name=sentiment_name_for_file)

# --- 1. 加載 Excel 數據 ---
print(f"INFO: 正在從 '{excel_file_path}' 加載數據...")
try:
    df = pd.read_excel(excel_file_path)
    print(f"INFO: Excel 文件加載成功，共 {len(df)} 行數據。")

    # 期望的列名 - 您需要確保 Excel 中有這些列，並且大小寫完全匹配
    review_column_name = 'review'
    label_column_name = 'label'

    # 檢查必需的列是否存在
    if review_column_name not in df.columns:
        print(f"錯誤：Excel文件中沒有找到名為 '{review_column_name}' 的列。")
        print(f"可用的列名有: {df.columns.tolist()}")
        exit()

    if TARGET_LABEL is not None and label_column_name not in df.columns:
        print(f"錯誤：如果要按情感篩選，Excel文件中必須有名為 '{label_column_name}' 的列。")
        print(f"可用的列名有: {df.columns.tolist()}")
        exit()

    # 根據 TARGET_LABEL 篩選數據
    if TARGET_LABEL is not None:
        df_filtered = df[df[label_column_name] == TARGET_LABEL]
        if df_filtered.empty:
            print(f"警告：沒有找到 Label 為 {TARGET_LABEL} 的評論。腳本將退出。")
            exit()
        text_data_series = df_filtered[review_column_name]
        print(f"INFO: 已篩選出 Label 為 {TARGET_LABEL} 的 {len(df_filtered)} 條評論進行分析。")
    else:
        text_data_series = df[review_column_name]
        print(f"INFO: 將分析所有 {len(df)} 條評論。")

    text_data = " ".join(str(review) for review in text_data_series if pd.notna(review) and str(review).strip())

except FileNotFoundError:
    print(f"錯誤：找不到 Excel 文件 '{excel_file_path}'。請檢查路徑。")
    exit()
except KeyError as e:  # 如果上面檢查通過了，這裡理論上不應該再因為列名觸發 KeyError
    print(f"錯誤：讀取數據時發生鍵錯誤 (可能是在使用篩選後的DataFrame時列名問題): {e}")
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

# --- 3. 去除停用詞 ---
print("INFO: 正在去除停用詞...")
stopwords = set()
try:
    with open(stopwords_file_path, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip()
            if word:
                stopwords.add(word)
    if stopwords:
        print(f"INFO: 從 '{stopwords_file_path}' 加載了 {len(stopwords)} 個停用詞。")
    else:
        print(f"提示：停用詞文件 '{stopwords_file_path}' 為空或未找到有效停用詞。")
except FileNotFoundError:
    print(f"提示：未找到停用詞文件 '{stopwords_file_path}'，將不進行停用詞過濾。")

words = processed_text.split()
filtered_words = [word for word in words if
                  word not in stopwords and len(word.strip()) > 1 and not word.isnumeric()]
filtered_text = " ".join(filtered_words)

if not filtered_text.strip():
    print("錯誤：去除停用詞、短詞和數字後文本為空，無法生成詞雲。")
    exit()
else:
    print("INFO: 停用詞去除完成！")

# --- 4. 生成詞雲圖 ---
print(f"INFO: 正在使用字體 '{font_path}' 生成詞雲圖 {plot_title_suffix}...")
try:
    wordcloud_generator = WordCloud(
        font_path=font_path,
        width=1200,
        height=800,
        max_words=80,
        min_font_size=30,
        max_font_size=320,
        background_color='black',
        colormap='viridis',
        collocations=False,
    )

    wordcloud_image = wordcloud_generator.generate(filtered_text)
    print("INFO: 詞雲圖生成成功！")

    # --- 5. 顯示和保存詞雲圖 ---
    plt.figure(figsize=(16, 8))
    plt.imshow(wordcloud_image, interpolation='bilinear')
    plt.axis("off")
    plt.title(f"Word Cloud for Online Shopping Reviews{plot_title_suffix}", fontsize=20)
    plt.tight_layout(pad=0)

    try:
        plt.savefig(wordcloud_output_filename, dpi=300, bbox_inches='tight', pad_inches=0.1, facecolor='black')
        print(f"INFO: 詞雲圖已保存為 '{wordcloud_output_filename}'")
    except Exception as e:
        print(f"錯誤：保存詞雲圖時發生錯誤: {e}")

    plt.show()

except RuntimeError as e:
    if "font" in str(e).lower() or (font_path and font_path in str(e)):
        print(f"錯誤：無法加載或使用字體 '{font_path}'。")
        # ... (詳細的字體錯誤提示保持不變) ...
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