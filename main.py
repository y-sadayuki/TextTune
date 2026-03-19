import tkinter as tk
from tkinter import messagebox
from openai import OpenAI
import os

#正しいkeyを指定する
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def correct_text():
    input_text = text_input.get("1.0", tk.END).strip()

    if not input_text:
        #messagebox.showwarning("警告", "テキストを入力してください")
        return

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=f"次の文章を自然な日本語に校正してください:\n\n{input_text}"
        )

        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, response.output[0].content[0].text)

    except Exception as e:
        messagebox.showerror("エラー", str(e))

# コピー機能を追加する関数
def copy_to_clipboard():
    output_text_content = output_text.get("1.0", tk.END).strip()

    if not output_text_content:
        #messagebox.showwarning("警告", "コピーするテキストがありません")
        return

    root.clipboard_clear()
    root.clipboard_append(output_text_content)
    root.update()  # クリップボードを更新
    #messagebox.showinfo("情報", "テキストをコピーしました")

# GUI
root = tk.Tk()
root.title("文字校正ツール")
root.resizable(False, False)
root.geometry("490x320")

# 入力欄
tk.Label(root, text="入力").pack()

# 入力テキストとボタンを同じ行に配置
input_frame = tk.Frame(root)
input_frame.pack()

input_scrollbar = tk.Scrollbar(input_frame)
input_scrollbar.pack(side=tk.LEFT, fill=tk.Y)

text_input = tk.Text(input_frame, height=10, width=60, yscrollcommand=input_scrollbar.set)
text_input.pack(side=tk.LEFT)
input_scrollbar.config(command=text_input.yview)

tk.Button(input_frame, text="send", command=correct_text).pack(side=tk.LEFT, padx=5)

# 出力欄
tk.Label(root, text="結果").pack()

# 出力テキストとコピーボタンを同じ行に配置
output_frame = tk.Frame(root)
output_frame.pack()

output_scrollbar = tk.Scrollbar(output_frame)
output_scrollbar.pack(side=tk.LEFT, fill=tk.Y)

output_text = tk.Text(output_frame, height=10, width=60, yscrollcommand=output_scrollbar.set)
output_text.pack(side=tk.LEFT)
output_scrollbar.config(command=output_text.yview)

tk.Button(output_frame, text="copy", command=copy_to_clipboard).pack(side=tk.LEFT, padx=5)

root.mainloop()