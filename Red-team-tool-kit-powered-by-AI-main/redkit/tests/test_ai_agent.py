import pytest
from unittest.mock import MagicMock, patch

from redkit.ai_agent import AIAgent
from redkit.plugin_manager import PluginManager
from redkit.config import load_config
from redkit.logger import setup_logger

# Mock the logger to prevent actual file writing during tests
@pytest.fixture(autouse=True)
def mock_logger():
    with patch('redkit.logger.logging.getLogger') as mock_get_logger:
        mock_logger_instance = MagicMock()
        mock_get_logger.return_value = mock_logger_instance
        yield mock_logger_instance

@pytest.fixture
def mock_plugin_manager():
    pm = MagicMock(spec=PluginManager)
    # Configure get_tools to return a dictionary of mock tools
    mock_tool_instance = MagicMock()
    mock_tool_instance.run.return_value = {"output": "mocked tool output"}
    pm.get_tools.return_value = {
        "nmap_tool": mock_tool_instance,
        "sqlmap_tool": mock_tool_instance,
        "echo_tool": mock_tool_instance,
    }
    return pm

@pytest.fixture
def ai_agent(mock_plugin_manager):
    return AIAgent(plugin_manager=mock_plugin_manager)

def test_ai_agent_initialization(ai_agent):
    assert ai_agent.plugin_manager is not None
    assert ai_agent.config is not None

def test_interact_with_llm_scan_objective(ai_agent):
    objective = "Perform a network scan"
    plan = ai_agent._interact_with_llm(objective)
    assert "plan" in plan
    assert len(plan["plan"]) == 1
    assert plan["plan"][0]["plugin"] == "nmap_tool"
    assert plan["plan"][0]["args"]["target"] == "127.0.0.1"

def test_interact_with_llm_sql_inject_objective(ai_agent):
    objective = "Find SQL injection vulnerabilities"
    plan = ai_agent._interact_with_llm(objective)
    assert "plan" in plan
    assert len(plan["plan"]) == 1
    assert plan["plan"][0]["plugin"] == "sqlmap_tool"

def test_interact_with_llm_echo_objective(ai_agent):
    objective = "Just echo something"
    plan = ai_agent._interact_with_llm(objective)
    assert "plan" in plan
    assert len(plan["plan"]) == 1
    assert plan["plan"][0]["plugin"] == "echo_tool"

def test_interact_with_llm_unknown_objective(ai_agent):
    objective = "Do something completely new"
    plan = ai_agent._interact_with_llm(objective)
    assert "plan" in plan
    assert len(plan["plan"]) == 1
    assert plan["plan"][0]["plugin"] == "echo_tool" # Falls back to echo_tool

def test_execute_objective_success(ai_agent, mock_plugin_manager):
    objective = "Perform a network scan"
    result = ai_agent.execute_objective(objective)

    assert result["status"] == "completed"
    assert len(result["results"]) == 1
    assert result["results"][0]["plugin"] == "nmap_tool"
    assert result["results"][0]["status"] == "success"
    assert result["results"][0]["result"] == {"output": "mocked tool output"}
    
    # Verify that the mock tool's run method was called
    mock_plugin_manager.get_tools.return_value["nmap_tool"].run.assert_called_once()

def test_execute_objective_plugin_not_found(ai_agent, mock_plugin_manager):
    # Temporarily modify the mock_plugin_manager to not return 'nmap_tool'
    mock_plugin_manager.get_tools.return_value = {}
    
    objective = "Perform a network scan"
    result = ai_agent.execute_objective(objective)

    assert result["status"] == "completed"
    assert len(result["results"]) == 1
    assert result["results"][0]["plugin"] == "nmap_tool"
    assert result["results"][0]["status"] == "error"
    assert "not found" in result["results"][0]["message"]

def test_execute_objective_plugin_execution_failure(ai_agent, mock_plugin_manager):
    # Configure the mock tool to raise an exception
    mock_plugin_manager.get_tools.return_value["nmap_tool"].run.side_effect = Exception("Tool failed")

    objective = "Perform a network scan"
    result = ai_agent.execute_objective(objective)

    assert result["status"] == "completed"
    assert len(result["results"]) == 1
    assert result["results"][0]["plugin"] == "nmap_tool"
    assert result["results"][0]["status"] == "error"
    assert "Tool failed" in result["results"][0]["message"]

def test_execute_objective_no_plan_from_llm(ai_agent):
    # Mock _interact_with_llm to return an empty plan
    with patch.object(ai_agent, '_interact_with_llm', return_value={"plan": []}):
        objective = "Objective with no plan"
        result = ai_agent.execute_objective(objective)
        assert result["status"] == "failed"
        assert "did not return a plan" in result["message"]
        assert result["results"] == []
