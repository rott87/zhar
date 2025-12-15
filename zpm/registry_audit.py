#!/usr/bin/env python3
"""
Registry Audit Logging System.

Provides:
- Audit logging for all registry operations
- Security event tracking
- Compliance logging
- Integration with ZPM security model
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from enum import Enum


class AuditEventType(Enum):
    """Audit event types."""
    # Package operations
    PACKAGE_PUBLISHED = "package-published"
    PACKAGE_DOWNLOADED = "package-downloaded"
    PACKAGE_DELETED = "package-deleted"
    PACKAGE_UPDATED = "package-updated"
    
    # Authentication
    USER_LOGIN = "user-login"
    USER_LOGOUT = "user-logout"
    USER_CREATED = "user-created"
    USER_DELETED = "user-deleted"
    
    # Security events
    SIGNATURE_VERIFIED = "signature-verified"
    SIGNATURE_FAILED = "signature-failed"
    UNTRUSTED_KEY = "untrusted-key"
    TRUST_KEY_ADDED = "trust-key-added"
    TRUST_KEY_REMOVED = "trust-key-removed"
    
    # Access control
    PERMISSION_DENIED = "permission-denied"
    UNAUTHORIZED_ACCESS = "unauthorized-access"
    
    # System events
    CONFIG_CHANGED = "config-changed"
    BACKUP_CREATED = "backup-created"
    BACKUP_RESTORED = "backup-restored"


class AuditLogLevel(Enum):
    """Audit log levels."""
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AuditLogger:
    """Audit logger for registry operations."""
    
    def __init__(self, audit_dir: Optional[Path] = None):
        """Initialize audit logger."""
        self.audit_dir = audit_dir or Path("registry") / "audit"
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        
        self.audit_log_file = self.audit_dir / "audit.log"
        self.security_log_file = self.audit_dir / "security.log"
    
    def log(
        self,
        event_type: AuditEventType,
        level: AuditLogLevel,
        message: str,
        user: Optional[str] = None,
        package_name: Optional[str] = None,
        package_version: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log audit event."""
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        log_entry = {
            "timestamp": timestamp,
            "level": level.value,
            "event_type": event_type.value,
            "message": message,
            "user": user,
            "package_name": package_name,
            "package_version": package_version,
            "metadata": metadata or {},
        }
        
        # Write to audit log
        with open(self.audit_log_file, "a") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        
        # Write to security log if security-related
        if level in [AuditLogLevel.WARN, AuditLogLevel.ERROR, AuditLogLevel.CRITICAL]:
            with open(self.security_log_file, "a") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
    
    def log_package_published(
        self,
        package_name: str,
        package_version: str,
        user: str,
        signature_verified: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log package publication."""
        message = f"Package {package_name}@{package_version} published by {user}"
        if signature_verified:
            message += " (signature verified)"
        
        self.log(
            event_type=AuditEventType.PACKAGE_PUBLISHED,
            level=AuditLogLevel.INFO,
            message=message,
            user=user,
            package_name=package_name,
            package_version=package_version,
            metadata={"signature_verified": signature_verified, **(metadata or {})},
        )
    
    def log_package_downloaded(
        self,
        package_name: str,
        package_version: str,
        user: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log package download."""
        message = f"Package {package_name}@{package_version} downloaded"
        if user:
            message += f" by {user}"
        
        self.log(
            event_type=AuditEventType.PACKAGE_DOWNLOADED,
            level=AuditLogLevel.INFO,
            message=message,
            user=user,
            package_name=package_name,
            package_version=package_version,
            metadata=metadata or {},
        )
    
    def log_signature_verified(
        self,
        package_name: str,
        package_version: str,
        public_key: str,
        user: Optional[str] = None,
    ) -> None:
        """Log signature verification."""
        self.log(
            event_type=AuditEventType.SIGNATURE_VERIFIED,
            level=AuditLogLevel.INFO,
            message=f"Signature verified for {package_name}@{package_version}",
            user=user,
            package_name=package_name,
            package_version=package_version,
            metadata={"public_key": public_key[:16] + "..."},  # Truncate key
        )
    
    def log_signature_failed(
        self,
        package_name: str,
        package_version: str,
        reason: str,
        user: Optional[str] = None,
    ) -> None:
        """Log signature verification failure."""
        self.log(
            event_type=AuditEventType.SIGNATURE_FAILED,
            level=AuditLogLevel.ERROR,
            message=f"Signature verification failed for {package_name}@{package_version}: {reason}",
            user=user,
            package_name=package_name,
            package_version=package_version,
            metadata={"reason": reason},
        )
    
    def log_untrusted_key(
        self,
        package_name: str,
        package_version: str,
        public_key: str,
        user: Optional[str] = None,
    ) -> None:
        """Log untrusted key warning."""
        self.log(
            event_type=AuditEventType.UNTRUSTED_KEY,
            level=AuditLogLevel.WARN,
            message=f"Untrusted key used for {package_name}@{package_version}",
            user=user,
            package_name=package_name,
            package_version=package_version,
            metadata={"public_key": public_key[:16] + "..."},
        )
    
    def log_user_login(self, username: str, method: str = "password") -> None:
        """Log user login."""
        self.log(
            event_type=AuditEventType.USER_LOGIN,
            level=AuditLogLevel.INFO,
            message=f"User {username} logged in via {method}",
            user=username,
            metadata={"method": method},
        )
    
    def log_permission_denied(
        self,
        username: str,
        permission: str,
        resource: Optional[str] = None,
    ) -> None:
        """Log permission denied."""
        self.log(
            event_type=AuditEventType.PERMISSION_DENIED,
            level=AuditLogLevel.WARN,
            message=f"Permission denied: {username} attempted {permission} on {resource or 'resource'}",
            user=username,
            metadata={"permission": permission, "resource": resource},
        )
    
    def log_unauthorized_access(
        self,
        resource: str,
        ip_address: Optional[str] = None,
    ) -> None:
        """Log unauthorized access attempt."""
        self.log(
            event_type=AuditEventType.UNAUTHORIZED_ACCESS,
            level=AuditLogLevel.ERROR,
            message=f"Unauthorized access attempt to {resource}",
            metadata={"resource": resource, "ip_address": ip_address},
        )
    
    def query_logs(
        self,
        event_type: Optional[AuditEventType] = None,
        level: Optional[AuditLogLevel] = None,
        user: Optional[str] = None,
        package_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Query audit logs."""
        results = []
        
        if not self.audit_log_file.exists():
            return results
        
        with open(self.audit_log_file, "r") as f:
            for line in f:
                if not line.strip():
                    continue
                
                try:
                    entry = json.loads(line)
                    
                    # Apply filters
                    if event_type and entry.get("event_type") != event_type.value:
                        continue
                    if level and entry.get("level") != level.value:
                        continue
                    if user and entry.get("user") != user:
                        continue
                    if package_name and entry.get("package_name") != package_name:
                        continue
                    
                    # Date filters
                    if start_date or end_date:
                        entry_date = datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00"))
                        if start_date and entry_date < start_date:
                            continue
                        if end_date and entry_date > end_date:
                            continue
                    
                    results.append(entry)
                    
                    if len(results) >= limit:
                        break
                        
                except json.JSONDecodeError:
                    continue
        
        return results

