import tkinter as tk
from tkinter import messagebox
from openai import OpenAI
import os
import json

#正しいkeyを指定する
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def correct_text():
    input_text = text_input.get("1.0", tk.END).strip()

    if not input_text:
        return

    # prompt.mdを読み込む
    user_prompt = ""
    with open("prompt.md", "r", encoding="utf-8") as f:
        user_prompt = f.read()
    
    # テキストを追加
    user_prompt += f"\n\n{input_text}"

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": "あなたは日本語校正の専門家です。JSON形式でのみ応答してください。"
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )

        # JSON応答をパース
        result = json.loads(response.choices[0].message.content)
        
        # 出力テキストボックスをクリア
        output_text.delete("1.0", tk.END)
        changes_text.delete("1.0", tk.END)
        
        # 校正後のテキストを表示
        output_text.insert(tk.END, result.get('corrected', ''))
        
        # 修正箇所を表示
        changes = result.get('changes', [])
        if changes:
            changes_content = ""
            for i, change in enumerate(changes, 1):
                changes_content += f"{i}. {change}\n"
            changes_text.insert(tk.END, changes_content)

    except Exception as e:
        messagebox.showerror("エラー", str(e))

# コピー機能を追加する関数
def copy_to_clipboard():
    output_text_content = output_text.get("1.0", tk.END).strip()

    if not output_text_content:
        return

    root.clipboard_clear()
    root.clipboard_append(output_text_content)
    root.update()

# GUI
root = tk.Tk()
root.title("文字校正ツール")
root.resizable(False, False)
root.geometry("550x400")

# 入力欄
tk.Label(root, text="入力").pack()

input_container = tk.Frame(root)
input_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

input_frame = tk.Frame(input_container)
input_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

input_scrollbar = tk.Scrollbar(input_frame)
input_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

text_input = tk.Text(input_frame, height=8, width=60, yscrollcommand=input_scrollbar.set)
text_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
input_scrollbar.config(command=text_input.yview)

tk.Button(input_container, text="send", command=correct_text).pack(side=tk.LEFT, padx=5)

# 結果欄
tk.Label(root, text="結果").pack()

output_container = tk.Frame(root)
output_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

output_frame = tk.Frame(output_container)
output_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

output_scrollbar = tk.Scrollbar(output_frame)
output_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

output_text = tk.Text(output_frame, height=6, width=60, yscrollcommand=output_scrollbar.set)
output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
output_scrollbar.config(command=output_text.yview)

tk.Button(output_container, text="copy", command=copy_to_clipboard).pack(side=tk.LEFT, padx=5)

# 修正箇所欄
tk.Label(root, text="修正内容").pack()

changes_container = tk.Frame(root)
changes_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

changes_frame = tk.Frame(changes_container)
changes_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

changes_scrollbar = tk.Scrollbar(changes_frame)
changes_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

changes_text = tk.Text(changes_frame, height=6, width=60, yscrollcommand=changes_scrollbar.set)
changes_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
changes_scrollbar.config(command=changes_text.yview)

root.mainloop()