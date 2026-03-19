import json
import os
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI


class CorrectionState(TypedDict):
    """テキスト校正のステート管理"""
    input_text: str
    prompt_template: str
    user_prompt: str
    response_content: str
    result: dict


class TextCorrectionControllerLanGraph:
    """LangGraphを使用したテキスト校正コントローラークラス"""
    
    def __init__(self, prompt_file: str = "prompt.md"):
        """
        初期化
        
        Args:
            prompt_file: プロンプトテンプレートファイルのパス
        """
        self.prompt_file = prompt_file
        self.model = "gpt-5.1-chat-latest"
        self.system_prompt = "あなたは日本語校正の専門家です。JSON形式でのみ応答してください。"
        
        # LLMの初期化
        self.llm = ChatOpenAI(model=self.model)
        
        # グラフの構築
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """LangGraphのワークフロー構築"""
        graph = StateGraph(CorrectionState)
        
        # ノード定義
        graph.add_node("load_prompt", self._load_prompt_node)
        graph.add_node("create_prompt", self._create_prompt_node)
        graph.add_node("call_llm", self._call_llm_node)
        graph.add_node("parse_result", self._parse_result_node)
        
        # エッジ定義（フロー）
        graph.add_edge(START, "load_prompt")
        graph.add_edge("load_prompt", "create_prompt")
        graph.add_edge("create_prompt", "call_llm")
        graph.add_edge("call_llm", "parse_result")
        graph.add_edge("parse_result", END)
        
        return graph.compile()
    
    def _load_prompt_node(self, state: CorrectionState) -> CorrectionState:
        """
        プロンプトテンプレートを読み込むノード
        
        Args:
            state: 現在のステート
            
        Returns:
            更新されたステート
        """
        print(f"[DEBUG] Loading prompt from: {self.prompt_file}")
        try:
            print(f"[DEBUG] Loading prompt from: {self.prompt_file}")
            with open(self.prompt_file, "r", encoding="utf-8") as f:
                template = f.read()
            print(f"[DEBUG] Loaded template length: {len(template)}")
            state["prompt_template"] = template
        except FileNotFoundError as e:
            print(f"[ERROR] File not found: {e}")
            raise
        except Exception as e:
            print(f"[ERROR] Failed to load prompt: {e}")
            raise
        return state
    
    def _create_prompt_node(self, state: CorrectionState) -> CorrectionState:
        """
        ユーザープロンプトを作成するノード
        
        Args:
            state: 現在のステート
            
        Returns:
            更新されたステート
        """
        print(f"[DEBUG] Creating user prompt")
        template = state["prompt_template"]
        input_text = state["input_text"]
        user_prompt = template + f"\n\n{input_text}"
        state["user_prompt"] = user_prompt
        return state
    
    def _call_llm_node(self, state: CorrectionState) -> CorrectionState:
        """
        LLM APIを呼び出すノード
        
        Args:
            state: 現在のステート
            
        Returns:
            更新されたステート
        """
        print(f"[DEBUG] Calling LLM with user prompt length: {len(state['user_prompt'])}")
        user_prompt = state["user_prompt"]
        print(f"[DEBUG] Calling LLM with prompt length: {len(user_prompt)}")
        
        # Chat APIを使用してLLM呼び出し
        try:
            response = self.llm.invoke(
                [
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
            print(f"[DEBUG] LLM response length: {len(response.content)}")
            print(f"[DEBUG] LLM response: {response.content[:100]}...")
            state["response_content"] = response.content
        except Exception as e:
            print(f"[ERROR] LLM call failed: {e}")
            raise
        return state
    
    def _parse_result_node(self, state: CorrectionState) -> CorrectionState:
        """
        LLMの応答をパースするノード
        
        Args:
            state: 現在のステート
            
        Returns:
            更新されたステート
        """
        print(f"[DEBUG] Parsing LLM response")
        response_content = state["response_content"]
        print(f"[DEBUG] Response content: {response_content}")
        result = json.loads(response_content)
        state["result"] = result
        return state
    
    def correct_text(self, input_text: str) -> dict:
        """
        テキストを校正する（LangGraphワークフロー実行）
        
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
            Exception: LangGraph実行エラー
        """
        # 初期状態を作成
        initial_state: CorrectionState = {
            "input_text": input_text,
            "prompt_template": "",
            "user_prompt": "",
            "response_content": "",
            "result": {}
        }
        
        print(f"Initial State: {initial_state}")  # デバッグ用に初期ステートを出力

        # グラフを実行
        result_state = self.graph.invoke(initial_state)

        print(f"Final State: {result_state}")  # デバッグ用に最終ステートを出力
        
        # 結果を返す
        return result_state["result"]
