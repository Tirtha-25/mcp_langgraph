import asyncio
import logging
import sys
from langchain_core.messages import HumanMessage
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.spinner import Spinner
from rich.live import Live
from orchestrator.graph import build_graph
from orchestrator.utils.mcp_client import get_mcp_tools
from orchestrator.state import GraphState
from shared.config import settings
logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s')
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('httpcore').setLevel(logging.WARNING)
console = Console()

def print_banner() -> None:
    console.print(Panel.fit("[bold cyan]🤖 AI Assistant[/bold cyan]\n[dim]Powered by OpenAI + LangGraph + FastMCP[/dim]\n[dim]Type 'exit' or 'quit' to stop.[/dim]", border_style='cyan'))

async def chat_loop() -> None:
    print_banner()
    async with get_mcp_tools() as tools:
        console.print(f'[green]✅ Connected to MCP server – {len(tools)} tools available[/green]\n')
        graph = build_graph(tools)
        conversation_messages: list = []
        while True:
            try:
                user_input = Prompt.ask('[bold yellow]You[/bold yellow]').strip()
            except (EOFError, KeyboardInterrupt):
                console.print('\n[dim]Goodbye![/dim]')
                break
            if not user_input:
                continue
            if user_input.lower() in {'exit', 'quit', 'bye'}:
                console.print('[dim]Goodbye![/dim]')
                break
            conversation_messages.append(HumanMessage(content=user_input))
            initial_state: GraphState = {'messages': conversation_messages, 'tool_calls_made': 0, 'last_tool_result': None, 'error': None, 'final_answer': None, 'metadata': {}}
            with Live(Spinner('dots', text='[dim]Thinking…[/dim]'), refresh_per_second=10):
                try:
                    result = await graph.ainvoke(initial_state)
                except Exception as e:
                    console.print(f'[red]❌ Error: {e}[/red]')
                    continue
            answer = result.get('final_answer')
            if not answer:
                for msg in reversed(result['messages']):
                    if hasattr(msg, 'content') and msg.content and (not getattr(msg, 'tool_calls', [])):
                        answer = msg.content
                        break
            if answer:
                console.print(Panel(Markdown(answer[0]['text'] if isinstance(answer, list) and len(answer) > 0 and isinstance(answer[0], dict) and ('text' in answer[0]) else str(answer)), title='[bold green]Assistant[/bold green]', border_style='green'))
                conversation_messages = list(result['messages'])
            else:
                console.print('[red]No answer generated.[/red]')
            console.print()

def main() -> None:
    try:
        asyncio.run(chat_loop())
    except KeyboardInterrupt:
        console.print('\n[dim]Interrupted.[/dim]')
        sys.exit(0)
if __name__ == '__main__':
    main()
