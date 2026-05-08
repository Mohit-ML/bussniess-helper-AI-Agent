from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from agent.market import settings
from agent.decision import ConversationMemory
from agent.sentiment import BusinessTools


@dataclass
class AgentResponse:
    situation_analysis: str
    recommendations: list[str]
    execution_plan: list[str]
    risks: list[str]
    next_steps: list[str]
    tool_results: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "situation_analysis": self.situation_analysis,
            "recommendations": self.recommendations,
            "execution_plan": self.execution_plan,
            "risks": self.risks,
            "next_steps": self.next_steps,
            "tool_results": self.tool_results,
        }


class AutonomousBusinessAgent:
    def __init__(self, memory: ConversationMemory, tools: BusinessTools) -> None:
        self.memory = memory
        self.tools = tools
        self.llm = None
        if settings.openai_api_key:
            self.llm = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key)

    def _plan_goal(self, goal: str) -> list[str]:
        return [
            f"Clarify objective and constraints for: {goal}",
            "Collect relevant market, financial, and operational data",
            "Generate options and compare trade-offs",
            "Build execution timeline with measurable milestones",
            "Define risks and mitigation actions",
        ]

    def _heuristic_response(self, goal: str, context: str, tool_results: dict[str, Any]) -> AgentResponse:
        execution_plan = self._plan_goal(goal)
        return AgentResponse(
            situation_analysis=f"Goal received: {goal}. Context reviewed: {context[:350]}",
            recommendations=[
                "Prioritize ideas with clear target segment and urgent customer pain.",
                "Start with low-cost validation before scaling spend.",
                "Set weekly KPIs for demand, conversion, and cash flow.",
            ],
            execution_plan=execution_plan,
            risks=[
                "Market demand assumptions may be wrong.",
                "Cash burn can exceed runway if growth experiments are not gated.",
                "Execution delays may reduce first-mover advantage.",
            ],
            next_steps=[
                "Run one rapid customer validation sprint in 7 days.",
                "Create a simple P&L forecast for best/base/worst cases.",
                "Schedule a weekly strategy review and decision checkpoint.",
            ],
            tool_results=tool_results,
        )

    def _llm_response(self, goal: str, context: str, tool_results: dict[str, Any]) -> AgentResponse:
        system_prompt = (
            "You are a senior autonomous business AI agent that acts as business strategist, "
            "financial analyst, market researcher, and professional communication assistant. "
            "Return ONLY valid JSON with keys: situation_analysis (string), recommendations (array of strings), "
            "execution_plan (array of strings), risks (array of strings), next_steps (array of strings). "
            "No guaranteed predictions. Keep output practical and concise."
        )
        user_payload = {
            "goal": goal,
            "context": context,
            "recent_memory": self.memory.recent(8),
            "tool_results": tool_results,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=json.dumps(user_payload)),
        ]
        raw = self.llm.invoke(messages).content if self.llm else ""
        parsed = json.loads(raw)
        return AgentResponse(
            situation_analysis=parsed["situation_analysis"],
            recommendations=parsed["recommendations"],
            execution_plan=parsed["execution_plan"],
            risks=parsed["risks"],
            next_steps=parsed["next_steps"],
            tool_results=tool_results,
        )

    def _run_tools(
        self,
        search_query: str | None = None,
        stock_ticker: str | None = None,
        calculation: str | None = None,
    ) -> dict[str, Any]:
        output: dict[str, Any] = {}
        if search_query:
            output["web_search"] = self.tools.web_search(search_query)
        if stock_ticker:
            output["stock_data"] = self.tools.stock_data(stock_ticker)
        if calculation:
            output["calculation"] = self.tools.calculator(calculation)
        return output

    def run(
        self,
        goal: str,
        context: str = "",
        search_query: str | None = None,
        stock_ticker: str | None = None,
        calculation: str | None = None,
    ) -> dict[str, Any]:
        self.memory.add(role="user", content=goal, metadata={"context": context})
        tool_results = self._run_tools(search_query, stock_ticker, calculation)

        try:
            response = self._llm_response(goal, context, tool_results) if self.llm else self._heuristic_response(
                goal, context, tool_results
            )
        except Exception as exc:
            fallback = self._heuristic_response(goal, context, tool_results)
            fallback.situation_analysis += f" (Fallback mode due to model/tool parsing issue: {exc})"
            response = fallback

        self.memory.add(role="assistant", content=json.dumps(response.to_dict()), metadata={"goal": goal})
        return response.to_dict()

    def run_daily_autonomous_task(self) -> dict[str, Any]:
        daily_goal = (
            "Generate one actionable business growth idea, one financial health check focus, "
            "and one market watch item for today."
        )
        daily_context = "Autonomous daily strategy cycle."
        return self.run(
            goal=daily_goal,
            context=daily_context,
            search_query="latest small business trends and startup opportunities",
        )
