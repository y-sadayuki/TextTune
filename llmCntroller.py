import json
import os
from openai import OpenAI


class TextCorrectionController:
    """テキスト校正を処理するコントローラークラス"""
    
    def __init__(self, prompt_file: str = "prompt.md"):
        """
        初期化
        
        Args:
            prompt_file: プロンプトテンプレートファイルのパス
        """
        self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        self.model = "gpt-4o"
        self.prompt_file = prompt_file
        self.system_prompt = "あなたは日本語校正の専門家です。JSON形式でのみ応答してください。"
    
    def load_prompt_template(self) -> str:
        """
        プロンプトテンプレートをファイルから読み込む
        
        Returns:
            プロンプトテンプレート文字列
            
        Raises:
            FileNotFoundError: プロンプトファイルが見つからない場合
        """
        with open(self.prompt_file, "r", encoding="utf-8") as f:
            return f.read()
    
    def create_user_prompt(self, template: str, input_text: str) -> str:
        """
        テンプレートと入力テキストからユーザープロンプトを生成
        
        Args:
            template: プロンプトテンプレート
            input_text: 校正対象のテキスト
            
        Returns:
            完成したユーザープロンプト
        """
        return template + f"\n\n{input_text}"
    
    def correct_text(self, input_text: str) -> dict:
        """
        テキストを校正する
        
        Args:
            input_text: 校正対象のテキスト
            
        Returns:
            校正結果を含むJSON辞書
            {
                "original": "元のテキスト",
                "corrected": "校正後のテキスト",
                "changes": ["修正内容1", "修正内容2", ...]
            }
            
        Raises:
            FileNotFoundError: プロンプトファイルが見つからない場合
            json.JSONDecodeError: API応答がJSON形式でない場合
            Exception: OpenAI API呼び出しエラー
        """
        # プロンプトテンプレートを読み込む
        template = self.load_prompt_template()
        
        # ユーザープロンプトを作成
        user_prompt = self.create_user_prompt(template, input_text)
        
        # OpenAI APIを呼び出す
        response = self.client.chat.completions.create(
            model=self.model,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )
        
        # JSON応答をパース
        result = json.loads(response.choices[0].message.content)
        return result
