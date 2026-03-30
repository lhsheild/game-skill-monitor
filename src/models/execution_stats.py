"""执行统计数据模型"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ExecutionStats:
    """执行统计"""

    script_id: str
    total_executions: int = 0
    successful_executions: int = 0
    failed_executions: int = 0
    average_execution_time_ms: float = 0.0
    actions_per_minute: float = 0.0
    last_execution: Optional[float] = None
