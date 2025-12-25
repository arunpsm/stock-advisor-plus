"""
Alert and Notification System
Manages alerts for trading signals, risk events, and system notifications
"""
import asyncio
import smtplib
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from enum import Enum
import json
import os

from src.data_models.signal_data import SignalData
from src.data_models.tick_data import TickData
from src.risk_management.risk_calculator import RiskMetrics
from src.risk_management.portfolio_manager import PortfolioPosition
from src.utils.logging_config import get_logger


class AlertType(Enum):
    """
    Types of alerts that can be generated
    """
    SIGNAL = "signal"
    RISK = "risk"
    PORTFOLIO = "portfolio"
    SYSTEM = "system"
    PRICE = "price"


class AlertSeverity(Enum):
    """
    Severity levels for alerts
    """
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Alert:
    """
    Data class for alert information
    """
    alert_type: AlertType
    severity: AlertSeverity
    symbol: str
    message: str
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None
    notified: bool = False


class NotificationService:
    """
    Service for sending notifications through various channels
    """
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.email_enabled = os.getenv('EMAIL_ENABLED', 'false').lower() == 'true'
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        self.phone_number = os.getenv('PHONE_NUMBER')  # For SMS
        self.twilio_sid = os.getenv('TWILIO_SID')
        self.twilio_token = os.getenv('TWILIO_TOKEN')
        self.twilio_phone = os.getenv('TWILIO_PHONE')
        
        # Check if we have required credentials for each notification method
        self.email_available = self.email_enabled and self.email_address and self.email_password
        self.sms_available = self.phone_number and self.twilio_sid and self.twilio_token and self.twilio_phone

    async def send_email(self, subject: str, body: str, to_email: str = None):
        """
        Send email notification
        """
        if not self.email_available:
            self.logger.warning("Email notifications not configured or enabled")
            return False
        
        try:
            if not to_email:
                to_email = self.email_address  # Send to the configured email address
            
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_address, self.email_password)
            
            text = msg.as_string()
            server.sendmail(self.email_address, to_email, text)
            server.quit()
            
            self.logger.info(f"Email notification sent: {subject}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False

    async def send_sms(self, message: str, to_number: str = None):
        """
        Send SMS notification using Twilio
        """
        if not self.sms_available:
            self.logger.warning("SMS notifications not configured or enabled")
            return False
        
        try:
            if not to_number:
                to_number = self.phone_number
            
            # Import Twilio here to avoid dependency issues if not configured
            from twilio.rest import Client
            
            client = Client(self.twilio_sid, self.twilio_token)
            
            message = client.messages.create(
                body=message,
                from_=self.twilio_phone,
                to=to_number
            )
            
            self.logger.info(f"SMS notification sent: {message.sid}")
            return True
        except ImportError:
            self.logger.error("Twilio library not installed. Run: pip install twilio")
            return False
        except Exception as e:
            self.logger.error(f"Failed to send SMS: {e}")
            return False

    async def send_notification(self, alert: Alert) -> bool:
        """
        Send notification based on alert type and severity
        """
        subject = f"[{alert.severity.value.upper()}] {alert.alert_type.value.title()} Alert: {alert.symbol}"
        body = f"""
Alert Type: {alert.alert_type.value.title()}
Symbol: {alert.symbol}
Severity: {alert.severity.value.title()}
Message: {alert.message}
Time: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

Details:
{json.dumps(alert.details, indent=2, default=str) if alert.details else 'No additional details'}
        """
        
        success = True
        
        # Send email notification
        if self.email_available:
            email_success = await self.send_email(subject, body)
            success = success and email_success
        
        # Send SMS notification for high severity alerts
        if self.sms_available and alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]:
            sms_success = await self.send_sms(f"[{alert.severity.value}] {alert.symbol}: {alert.message}")
            success = success and sms_success
        
        return success


class AlertManager:
    """
    Manages the creation and handling of alerts
    """
    
    def __init__(self, notification_service: NotificationService):
        self.notification_service = notification_service
        self.logger = get_logger(__name__)
        self.alerts: List[Alert] = []
        
        # Alert thresholds
        self.max_drawdown_threshold = float(os.getenv('MAX_DRAWDOWN_THRESHOLD', '0.15'))  # 15%
        self.volatility_threshold = float(os.getenv('VOLATILITY_THRESHOLD', '0.5'))  # 50%
        self.risk_per_trade_threshold = float(os.getenv('RISK_PER_TRADE_THRESHOLD', '0.02'))  # 2%
        
    def add_alert(self, alert: Alert):
        """
        Add an alert to the system
        """
        self.alerts.append(alert)
        self.logger.info(f"Alert added: {alert.message}")
        
    def create_signal_alert(self, signal: SignalData, severity: AlertSeverity = AlertSeverity.MEDIUM) -> Alert:
        """
        Create an alert for a trading signal
        """
        message = f"{signal.action} signal for {signal.symbol} at {signal.price}"
        details = {
            'action': signal.action,
            'price': signal.price,
            'confidence': signal.confidence,
            'position_size': signal.position_size,
            'indicators': signal.indicators
        }
        
        alert = Alert(
            alert_type=AlertType.SIGNAL,
            severity=severity,
            symbol=signal.symbol,
            message=message,
            timestamp=signal.timestamp,
            details=details
        )
        
        self.add_alert(alert)
        return alert
    
    def create_risk_alert(self, risk_metrics: RiskMetrics, severity: AlertSeverity = AlertSeverity.MEDIUM) -> Alert:
        """
        Create an alert for risk metrics
        """
        if risk_metrics.max_drawdown > self.max_drawdown_threshold:
            message = f"Max drawdown exceeded threshold: {risk_metrics.max_drawdown:.2%} (threshold: {self.max_drawdown_threshold:.2%})"
            severity = AlertSeverity.HIGH
        elif risk_metrics.volatility > self.volatility_threshold:
            message = f"Volatility exceeded threshold: {risk_metrics.volatility:.2%} (threshold: {self.volatility_threshold:.2%})"
            severity = AlertSeverity.MEDIUM
        else:
            message = f"Risk metrics for {risk_metrics.symbol}: Volatility={risk_metrics.volatility:.2%}, VaR={risk_metrics.value_at_risk:.2f}"
        
        details = {
            'volatility': risk_metrics.volatility,
            'value_at_risk': risk_metrics.value_at_risk,
            'max_drawdown': risk_metrics.max_drawdown,
            'sharpe_ratio': risk_metrics.sharpe_ratio,
            'stop_loss_price': risk_metrics.stop_loss_price,
            'take_profit_price': risk_metrics.take_profit_price
        }
        
        alert = Alert(
            alert_type=AlertType.RISK,
            severity=severity,
            symbol=risk_metrics.symbol,
            message=message,
            timestamp=risk_metrics.calculated_at or datetime.now(),
            details=details
        )
        
        self.add_alert(alert)
        return alert
    
    def create_portfolio_alert(self, position: PortfolioPosition, event: str, severity: AlertSeverity = AlertSeverity.MEDIUM) -> Alert:
        """
        Create an alert for portfolio events
        """
        message = f"Portfolio event for {position.symbol}: {event}"
        details = {
            'quantity': position.quantity,
            'entry_price': position.entry_price,
            'current_price': position.current_price,
            'unrealized_pnl': position.unrealized_pnl,
            'unrealized_pnl_pct': position.unrealized_pnl_pct,
            'stop_loss': position.stop_loss,
            'take_profit': position.take_profit
        }
        
        alert = Alert(
            alert_type=AlertType.PORTFOLIO,
            severity=severity,
            symbol=position.symbol,
            message=message,
            timestamp=datetime.now(),
            details=details
        )
        
        self.add_alert(alert)
        return alert
    
    def create_price_alert(self, tick: TickData, condition: str, severity: AlertSeverity = AlertSeverity.MEDIUM) -> Alert:
        """
        Create an alert for price events
        """
        message = f"Price alert for {tick.symbol}: {condition} at {tick.price}"
        details = {
            'price': tick.price,
            'volume': tick.volume,
            'timestamp': tick.timestamp,
            'condition': condition
        }
        
        alert = Alert(
            alert_type=AlertType.PRICE,
            severity=severity,
            symbol=tick.symbol,
            message=message,
            timestamp=tick.timestamp,
            details=details
        )
        
        self.add_alert(alert)
        return alert
    
    def check_price_alerts(self, tick: TickData, watchlist: Dict[str, Dict[str, float]] = None) -> List[Alert]:
        """
        Check if current price triggers any price-based alerts
        """
        if not watchlist or tick.symbol not in watchlist:
            return []
        
        alerts = []
        symbol_watch = watchlist[tick.symbol]
        
        # Check if price crossed a target
        if 'target_price' in symbol_watch:
            target_price = symbol_watch['target_price']
            if symbol_watch.get('alert_type') == 'above' and tick.price >= target_price:
                alert = self.create_price_alert(tick, f"Price crossed above target {target_price}", AlertSeverity.MEDIUM)
                alerts.append(alert)
            elif symbol_watch.get('alert_type') == 'below' and tick.price <= target_price:
                alert = self.create_price_alert(tick, f"Price crossed below target {target_price}", AlertSeverity.MEDIUM)
                alerts.append(alert)
        
        # Check for large price movements
        if 'previous_price' in symbol_watch:
            prev_price = symbol_watch['previous_price']
            change_pct = abs((tick.price - prev_price) / prev_price)
            if change_pct >= symbol_watch.get('change_threshold', 0.05):  # 5% change threshold
                direction = "increased" if tick.price > prev_price else "decreased"
                alert = self.create_price_alert(
                    tick, 
                    f"Price {direction} by {change_pct:.2%} in single tick", 
                    AlertSeverity.HIGH if change_pct >= 0.1 else AlertSeverity.MEDIUM  # 10%+ is critical
                )
                alerts.append(alert)
        
        return alerts
    
    def process_alerts(self, alerts: List[Alert], send_notifications: bool = True) -> List[bool]:
        """
        Process alerts by sending notifications
        """
        results = []
        for alert in alerts:
            if send_notifications:
                success = asyncio.create_task(self.notification_service.send_notification(alert))
                results.append(success)
                alert.notified = True
            else:
                results.append(True)  # Mark as processed even if not sent
        
        return results
    
    def get_alerts_by_type(self, alert_type: AlertType, limit: int = 50) -> List[Alert]:
        """
        Get alerts filtered by type
        """
        filtered_alerts = [alert for alert in self.alerts if alert.alert_type == alert_type]
        return filtered_alerts[-limit:]
    
    def get_alerts_by_symbol(self, symbol: str, limit: int = 50) -> List[Alert]:
        """
        Get alerts filtered by symbol
        """
        filtered_alerts = [alert for alert in self.alerts if alert.symbol == symbol]
        return filtered_alerts[-limit:]
    
    def get_recent_alerts(self, limit: int = 50) -> List[Alert]:
        """
        Get the most recent alerts
        """
        return self.alerts[-limit:]
    
    def clear_alerts(self):
        """
        Clear all alerts from memory
        """
        self.alerts.clear()
        self.logger.info("All alerts cleared")


class AlertEngine:
    """
    Main engine that monitors the system and generates alerts
    """
    
    def __init__(self):
        self.notification_service = NotificationService()
        self.alert_manager = AlertManager(self.notification_service)
        self.logger = get_logger(__name__)
        
        # Price watchlist for custom alerts
        self.price_watchlist = {}
        
        # Risk monitoring thresholds
        self.max_position_size_threshold = float(os.getenv('MAX_POSITION_SIZE_THRESHOLD', '0.1'))  # 10%
        self.max_portfolio_risk_threshold = float(os.getenv('MAX_PORTFOLIO_RISK_THRESHOLD', '0.2'))  # 20%
        
    def monitor_signal(self, signal: SignalData) -> List[Alert]:
        """
        Monitor a signal for potential alerts
        """
        alerts = []
        
        # Check position size
        if signal.position_size and signal.position_size > self.max_position_size_threshold:
            message = f"Position size {signal.position_size:.2%} exceeds threshold {self.max_position_size_threshold:.2%}"
            details = {
                'position_size': signal.position_size,
                'threshold': self.max_position_size_threshold,
                'symbol': signal.symbol
            }
            
            alert = Alert(
                alert_type=AlertType.RISK,
                severity=AlertSeverity.HIGH,
                symbol=signal.symbol,
                message=message,
                timestamp=signal.timestamp,
                details=details
            )
            alerts.append(alert)
            self.alert_manager.add_alert(alert)
        
        # Add the signal alert itself
        signal_alert = self.alert_manager.create_signal_alert(signal)
        alerts.append(signal_alert)
        
        return alerts
    
    def monitor_risk_metrics(self, risk_metrics: RiskMetrics) -> List[Alert]:
        """
        Monitor risk metrics for potential alerts
        """
        alerts = []
        
        # Check various risk thresholds
        if risk_metrics.max_drawdown > self.alert_manager.max_drawdown_threshold:
            alert = self.alert_manager.create_risk_alert(risk_metrics, AlertSeverity.CRITICAL)
            alerts.append(alert)
        elif risk_metrics.volatility > self.alert_manager.volatility_threshold:
            alert = self.alert_manager.create_risk_alert(risk_metrics, AlertSeverity.HIGH)
            alerts.append(alert)
        else:
            # Just log for monitoring purposes
            alert = self.alert_manager.create_risk_alert(risk_metrics, AlertSeverity.LOW)
            alerts.append(alert)
        
        return alerts
    
    def monitor_portfolio_position(self, position: PortfolioPosition) -> List[Alert]:
        """
        Monitor a portfolio position for potential alerts
        """
        alerts = []
        
        # Check if stop loss or take profit is hit
        if position.stop_loss and position.current_price <= position.stop_loss:
            alert = self.alert_manager.create_portfolio_alert(
                position, 
                f"Stop loss hit at {position.stop_loss}", 
                AlertSeverity.HIGH
            )
            alerts.append(alert)
        elif position.take_profit and position.current_price >= position.take_profit:
            alert = self.alert_manager.create_portfolio_alert(
                position, 
                f"Take profit hit at {position.take_profit}", 
                AlertSeverity.MEDIUM
            )
            alerts.append(alert)
        
        # Check for large unrealized losses
        if position.unrealized_pnl_pct < -0.1:  # 10% loss
            severity = AlertSeverity.HIGH if position.unrealized_pnl_pct < -0.15 else AlertSeverity.MEDIUM  # 15% loss is critical
            alert = self.alert_manager.create_portfolio_alert(
                position, 
                f"Large unrealized loss: {position.unrealized_pnl_pct:.2%}", 
                severity
            )
            alerts.append(alert)
        
        return alerts
    
    def monitor_price_tick(self, tick: TickData) -> List[Alert]:
        """
        Monitor a price tick for potential alerts
        """
        return self.alert_manager.check_price_alerts(tick, self.price_watchlist)
    
    def add_price_watch(self, symbol: str, target_price: float, alert_type: str = 'above'):
        """
        Add a price watch for a symbol
        """
        self.price_watchlist[symbol] = {
            'target_price': target_price,
            'alert_type': alert_type,
            'created_at': datetime.now()
        }
        self.logger.info(f"Added price watch for {symbol} at {target_price} ({alert_type})")
    
    def remove_price_watch(self, symbol: str):
        """
        Remove a price watch for a symbol
        """
        if symbol in self.price_watchlist:
            del self.price_watchlist[symbol]
            self.logger.info(f"Removed price watch for {symbol}")
    
    async def process_alerts(self, alerts: List[Alert], send_notifications: bool = True):
        """
        Process alerts by sending notifications
        """
        return self.alert_manager.process_alerts(alerts, send_notifications)