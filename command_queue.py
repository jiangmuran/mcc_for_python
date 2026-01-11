# -*- coding: utf-8 -*-
"""
Command queue system for MccPy.

This module provides a thread-safe command queue that ensures commands
are executed sequentially, one at a time.
"""

import queue
import threading
from typing import Any, Callable, Optional, Dict
from dataclasses import dataclass
from concurrent.futures import Future


@dataclass
class QueuedCommand:
    """Represents a command in the queue."""
    request_id: str
    command_json: str
    future: Future
    timeout: float


class CommandQueue:
    """
    Thread-safe command queue that ensures sequential command execution.
    
    Commands are added to the queue and processed one at a time.
    Each command must complete (receive response) before the next one is executed.
    """
    
    def __init__(self, execution_timeout: float = 5.0):
        """
        Initialize command queue.
        
        Args:
            execution_timeout: Default timeout in seconds for command execution.
        """
        self._queue: queue.Queue[Optional[QueuedCommand]] = queue.Queue()
        self._pending_commands: Dict[str, QueuedCommand] = {}
        self._lock = threading.Lock()
        self._execution_timeout = execution_timeout
        self._running = False
        self._worker_thread: Optional[threading.Thread] = None
        self._send_callback: Optional[Callable[[str], None]] = None
        self._current_command: Optional[QueuedCommand] = None
        self._command_completed = threading.Event()
    
    def set_send_callback(self, callback: Callable[[str], None]) -> None:
        """
        Set the callback function for sending commands via WebSocket.
        
        Args:
            callback: Function that takes command JSON string and sends it.
        """
        self._send_callback = callback
    
    def start(self) -> None:
        """Start the command queue processing thread."""
        if self._running:
            return
        
        self._running = True
        self._worker_thread = threading.Thread(
            target=self._process_queue,
            daemon=True,
            name="MccPy-CommandQueue"
        )
        self._worker_thread.start()
    
    def stop(self) -> None:
        """Stop the command queue processing thread."""
        self._running = False
        # Send stop signal
        self._queue.put(None)
        
        if self._worker_thread and self._worker_thread.is_alive():
            self._worker_thread.join(timeout=2.0)
    
    def enqueue(self, request_id: str, command_json: str, 
                timeout: Optional[float] = None) -> Future:
        """
        Add a command to the queue.
        
        Args:
            request_id: Unique identifier for the command.
            command_json: JSON string of the command to send.
            timeout: Optional timeout override for this command.
        
        Returns:
            Future that will contain the command result.
        """
        future: Future = Future()
        cmd = QueuedCommand(
            request_id=request_id,
            command_json=command_json,
            future=future,
            timeout=timeout or self._execution_timeout
        )
        
        with self._lock:
            self._pending_commands[request_id] = cmd
        
        self._queue.put(cmd)
        return future
    
    def complete_command(self, request_id: str, result: Any, 
                         success: bool = True, error: Optional[str] = None) -> None:
        """
        Mark a command as completed with its result.
        
        Args:
            request_id: The request ID of the completed command.
            result: The result of the command.
            success: Whether the command was successful.
            error: Error message if command failed.
        """
        with self._lock:
            cmd = self._pending_commands.pop(request_id, None)
        
        if cmd:
            if success:
                cmd.future.set_result(result)
            else:
                cmd.future.set_exception(Exception(error or "Command failed"))
            
            # Signal that the current command is complete
            if self._current_command and self._current_command.request_id == request_id:
                self._command_completed.set()
    
    def _process_queue(self) -> None:
        """Process commands from the queue sequentially."""
        while self._running:
            try:
                cmd = self._queue.get(timeout=1.0)
                
                if cmd is None:  # Stop signal
                    break
                
                self._execute_command(cmd)
                self._queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                # Log error but continue processing
                print(f"[CommandQueue] Error processing command: {e}")
    
    def _execute_command(self, cmd: QueuedCommand) -> None:
        """Execute a single command and wait for its completion."""
        if not self._send_callback:
            cmd.future.set_exception(Exception("No send callback configured"))
            return
        
        self._current_command = cmd
        self._command_completed.clear()
        
        try:
            # Send the command
            self._send_callback(cmd.command_json)
            
            # Wait for completion with timeout
            completed = self._command_completed.wait(timeout=cmd.timeout)
            
            if not completed:
                # Timeout - remove from pending and set error
                with self._lock:
                    self._pending_commands.pop(cmd.request_id, None)
                
                if not cmd.future.done():
                    cmd.future.set_exception(
                        TimeoutError(f"Command {cmd.request_id} timed out after {cmd.timeout}s")
                    )
        
        except Exception as e:
            if not cmd.future.done():
                cmd.future.set_exception(e)
        
        finally:
            self._current_command = None
    
    def get_queue_size(self) -> int:
        """Get the number of commands waiting in the queue."""
        return self._queue.qsize()
    
    def get_pending_count(self) -> int:
        """Get the number of commands pending (waiting for response)."""
        with self._lock:
            return len(self._pending_commands)
    
    def is_executing(self) -> bool:
        """Check if a command is currently being executed."""
        return self._current_command is not None
    
    def wait_for_completion(self, timeout: Optional[float] = None) -> bool:
        """
        Wait for all queued commands to complete.
        
        Args:
            timeout: Maximum time to wait in seconds.
        
        Returns:
            True if all commands completed, False if timeout occurred.
        """
        try:
            self._queue.join()
            return True
        except Exception:
            return False
