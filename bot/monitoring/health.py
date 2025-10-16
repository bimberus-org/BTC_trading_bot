"""
Health check system for trading bot
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class HealthStatus:
    """Health status of a component"""
    healthy: bool
    message: str
    last_check: datetime
    response_time_ms: Optional[float] = None
    details: Optional[Dict[str, Any]] = None


class HealthCheck:
    """Performs health checks on bot components"""
    
    def __init__(self):
        self.checks: Dict[str, HealthStatus] = {}
        self.last_full_check: Optional[datetime] = None
    
    async def check_all(
        self,
        exchange_client=None,
        database_manager=None,
        notification_manager=None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive health check
        
        Returns:
            Dict with overall status and component statuses
        """
        start_time = datetime.utcnow()
        
        # Check exchange connection
        if exchange_client:
            await self._check_exchange(exchange_client)
        
        # Check database
        if database_manager:
            await self._check_database(database_manager)
        
        # Check telegram
        if notification_manager:
            await self._check_telegram(notification_manager)
        
        # Check system resources
        await self._check_system()
        
        self.last_full_check = datetime.utcnow()
        
        # Determine overall health
        all_healthy = all(status.healthy for status in self.checks.values())
        
        duration_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return {
            'healthy': all_healthy,
            'timestamp': self.last_full_check.isoformat(),
            'checks': {name: asdict(status) for name, status in self.checks.items()},
            'check_duration_ms': duration_ms
        }
    
    async def _check_exchange(self, exchange_client):
        """Check exchange connection"""
        start = datetime.utcnow()
        
        try:
            # Try to get server time
            if hasattr(exchange_client, 'client') and exchange_client.client:
                server_time = await exchange_client.client.get_server_time()
                
                response_time = (datetime.utcnow() - start).total_seconds() * 1000
                
                self.checks['exchange'] = HealthStatus(
                    healthy=True,
                    message="Exchange connection healthy",
                    last_check=datetime.utcnow(),
                    response_time_ms=response_time,
                    details={
                        'server_time': server_time.get('serverTime'),
                        'connected': True
                    }
                )
            else:
                self.checks['exchange'] = HealthStatus(
                    healthy=False,
                    message="Exchange client not initialized",
                    last_check=datetime.utcnow()
                )
        except Exception as e:
            logger.error(f"Exchange health check failed: {e}")
            self.checks['exchange'] = HealthStatus(
                healthy=False,
                message=f"Exchange error: {str(e)[:100]}",
                last_check=datetime.utcnow()
            )
    
    async def _check_database(self, database_manager):
        """Check database connection"""
        start = datetime.utcnow()
        
        try:
            # Try a simple query
            with database_manager.get_session() as session:
                from bot.storage.models import BotState
                count = session.query(BotState).count()
                
                response_time = (datetime.utcnow() - start).total_seconds() * 1000
                
                self.checks['database'] = HealthStatus(
                    healthy=True,
                    message="Database connection healthy",
                    last_check=datetime.utcnow(),
                    response_time_ms=response_time,
                    details={
                        'states_count': count,
                        'connected': True
                    }
                )
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            self.checks['database'] = HealthStatus(
                healthy=False,
                message=f"Database error: {str(e)[:100]}",
                last_check=datetime.utcnow()
            )
    
    async def _check_telegram(self, notification_manager):
        """Check Telegram connection"""
        start = datetime.utcnow()
        
        try:
            if notification_manager.bot:
                # Get bot info
                me = await notification_manager.bot.get_me()
                
                response_time = (datetime.utcnow() - start).total_seconds() * 1000
                
                self.checks['telegram'] = HealthStatus(
                    healthy=True,
                    message="Telegram connection healthy",
                    last_check=datetime.utcnow(),
                    response_time_ms=response_time,
                    details={
                        'bot_username': me.username,
                        'bot_name': me.first_name,
                        'connected': True
                    }
                )
            else:
                self.checks['telegram'] = HealthStatus(
                    healthy=False,
                    message="Telegram bot not initialized",
                    last_check=datetime.utcnow()
                )
        except Exception as e:
            logger.error(f"Telegram health check failed: {e}")
            self.checks['telegram'] = HealthStatus(
                healthy=False,
                message=f"Telegram error: {str(e)[:100]}",
                last_check=datetime.utcnow()
            )
    
    async def _check_system(self):
        """Check system resources"""
        try:
            import psutil
            
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Consider unhealthy if:
            # - CPU > 90%
            # - Memory > 90%
            # - Disk > 95%
            
            issues = []
            if cpu_percent > 90:
                issues.append(f"High CPU: {cpu_percent:.1f}%")
            if memory.percent > 90:
                issues.append(f"High memory: {memory.percent:.1f}%")
            if disk.percent > 95:
                issues.append(f"High disk: {disk.percent:.1f}%")
            
            healthy = len(issues) == 0
            message = "System resources healthy" if healthy else ", ".join(issues)
            
            self.checks['system'] = HealthStatus(
                healthy=healthy,
                message=message,
                last_check=datetime.utcnow(),
                details={
                    'cpu_percent': cpu_percent,
                    'memory_percent': memory.percent,
                    'disk_percent': disk.percent,
                    'memory_available_gb': memory.available / (1024**3)
                }
            )
        except ImportError:
            # psutil not installed
            self.checks['system'] = HealthStatus(
                healthy=True,
                message="System check skipped (psutil not installed)",
                last_check=datetime.utcnow()
            )
        except Exception as e:
            logger.error(f"System health check failed: {e}")
            self.checks['system'] = HealthStatus(
                healthy=False,
                message=f"System check error: {str(e)[:100]}",
                last_check=datetime.utcnow()
            )
    
    def get_status(self) -> Dict[str, Any]:
        """Get current health status without running checks"""
        if not self.checks:
            return {
                'healthy': False,
                'message': 'No health checks performed yet',
                'checks': {}
            }
        
        all_healthy = all(status.healthy for status in self.checks.values())
        
        return {
            'healthy': all_healthy,
            'last_check': self.last_full_check.isoformat() if self.last_full_check else None,
            'checks': {name: asdict(status) for name, status in self.checks.items()}
        }
    
    def is_healthy(self) -> bool:
        """Quick check if all components are healthy"""
        if not self.checks:
            return False
        return all(status.healthy for status in self.checks.values())
    
    def get_unhealthy_components(self) -> list[str]:
        """Get list of unhealthy component names"""
        return [
            name for name, status in self.checks.items()
            if not status.healthy
        ]
