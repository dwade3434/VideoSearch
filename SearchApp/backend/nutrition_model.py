from typing import Any, Dict, List, Optional, Callable
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.callbacks import CallbackManagerForLLMRun
from pydantic import Field

class Nutrition_Model(BaseChatModel):
    model_name: str = Field(alias="model")
    api_key: Optional[str] = None
    tools: Optional[List[Callable]] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 512
    timeout: Optional[int] = 30
    max_retries: int = 2

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """Main chat generation logic with direct tool execution."""
        last_message = messages[-1].content.strip() if messages else ""
        response_text = ""

        # --- No tools provided ---
        if not self.tools:
            response_text = f"[{self.model_name}] No tools bound. Echo: {last_message}"
        else:
            # --- Simple heuristic for selecting a tool ---
            selected_tool = self._select_tool(last_message)

            if selected_tool:
                try:
                    # Use keyword-based argument detection
                    args = self._extract_args(last_message, selected_tool)
                    result = selected_tool.run(**args) if hasattr(selected_tool, "run") else selected_tool(**args)
                    response_text = f"[Tool: {selected_tool.name}] {result}"
                except Exception as e:
                    response_text = f"Error running tool {selected_tool.name}: {e}"
            else:
                response_text = f"No matching tool found for query: '{last_message}'"

        ai_message = AIMessage(content=response_text)
        generation = ChatGeneration(message=ai_message)
        return ChatResult(generations=[generation])

    # --- Simple tool selector based on description/keywords ---
    def _select_tool(self, user_input: str):
        if not self.tools:
            return None
        user_input_lower = user_input.lower()
        for tool in self.tools:
            if any(keyword in user_input_lower for keyword in tool.name.lower().split("_")):
                return tool
        return None

    # --- Extract arguments from the input text ---
    def _extract_args(self, user_input: str, tool):
        """Naive argument parser (customize this per tool signature)."""
        import re
        from inspect import signature

        args = {}
        sig = signature(tool)
        for param in sig.parameters:
            # Try to find words after the parameter name
            match = re.search(fr"{param}\s*:\s*([\w\s,]+)", user_input)
            if match:
                args[param] = match.group(1).strip()
            else:
                args[param] = user_input  # fallback: pass entire input
        return args

    def bind_tools(self, tools: List[Callable]):
        self.tools = tools
        return self

    @property
    def _llm_type(self) -> str:
        return "twelvelabs-tool-llm"

    @property
    def _identifying_params(self) -> Dict[str, Any]:
        return {"model_name": self.model_name}

