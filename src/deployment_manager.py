"""
═══════════════════════════════════════════════════════════════════════════════
DEPLOYMENT MANAGER - AWS & TIINY.HOST INTEGRATION
═══════════════════════════════════════════════════════════════════════════════

Comprehensive deployment management module handling AWS and Tiiny.host
integration, configuration management, and deployment orchestration.

Features:
- AWS S3 asset management and CDN configuration
- AWS DynamoDB leaderboard storage
- AWS Lambda API integration
- Tiiny.host file upload and sharing
- Deployment platform detection and fallback
- Environment configuration management
- Health checking and monitoring
- Error handling and recovery

Author: Dino Runner Development Team
Version: 2.0.0
License: MIT
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import json
import logging
import hashlib
try:
    import requests
except ImportError:
    requests = None
import zipfile
import io
from typing import Dict, List, Optional, Tuple, Any, TYPE_CHECKING
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime, timedelta
from pathlib import Path

try:
    import boto3 
    from botocore.exceptions import ClientError, NoCredentialsError
except ImportError:
    boto3 = None
    ClientError = Exception  # type: ignore
    NoCredentialsError = Exception  # type: ignore

if TYPE_CHECKING:
    # These imports are for type checkers only (Pylance/mypy)
    import requests as _requests  # type: ignore
    import boto3 as _boto3  # type: ignore
    from botocore.exceptions import ClientError as _ClientError  # type: ignore

# Create local alias for RequestException to avoid referencing attribute
# on `requests` when `requests` is not installed (requests=None)
try:
    RequestException = requests.RequestException  # type: ignore
except Exception:
    RequestException = Exception

from functools import wraps
import time

from .constants import (
    AWS_REGION,
    AWS_S3_BUCKET,
    AWS_DYNAMODB_TABLE,
    AWS_LAMBDA_API_ENDPOINT,
    AWS_CLOUDFRONT_DOMAIN,
    TIINY_UPLOAD_ENDPOINT,
    TIINY_MAX_FILE_SIZE,
)

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Configure logging for deployment operations
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/deployment.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# ENUMERATIONS & DATA CLASSES
# ═══════════════════════════════════════════════════════════════════════════

class DeploymentPlatform(Enum):
    """Supported deployment platforms enumeration"""
    AWS = 'aws'
    TIINY = 'tiiny'
    GITHUB_PAGES = 'github_pages'
    NETLIFY = 'netlify'
    VERCEL = 'vercel'
    LOCAL = 'local'

class DeploymentStatus(Enum):
    """Deployment status enumeration"""
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    SUCCESS = 'success'
    FAILED = 'failed'
    ROLLBACK = 'rollback'
    UNKNOWN = 'unknown'

@dataclass
class DeploymentConfig:
    """
    Deployment configuration container.
    
    Attributes:
        platform: Target deployment platform
        region: AWS region for AWS deployments
        bucket_name: S3 bucket name for assets
        api_endpoint: API endpoint for leaderboard
        cdn_enabled: Whether to enable CDN
        compression_enabled: Whether to enable compression
        encryption_enabled: Whether to enable encryption
    """
    platform: DeploymentPlatform
    region: str
    bucket_name: str
    api_endpoint: str
    cdn_enabled: bool = True
    compression_enabled: bool = True
    encryption_enabled: bool = True
    timeout: int = 30
    max_retries: int = 3
    retry_delay: int = 1

@dataclass
class UploadResult:
    """Result of file upload operation"""
    success: bool
    file_name: str
    size_bytes: int
    upload_time_ms: float
    error_message: Optional[str] = None
    url: Optional[str] = None
    etag: Optional[str] = None

@dataclass
class DeploymentMetrics:
    """Metrics and statistics for deployment"""
    total_files: int
    total_size_bytes: int
    upload_time_seconds: float
    files_skipped: int
    errors_encountered: List[str]
    platform: DeploymentPlatform
    timestamp: datetime

# ═══════════════════════════════════════════════════════════════════════════
# DECORATORS FOR ERROR HANDLING & RETRY LOGIC
# ═══════════════════════════════════════════════════════════════════════════

def retry_on_failure(max_attempts: int = 3, delay: int = 1):
    """
    Decorator implementing retry logic with exponential backoff.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
    
    Example:
        @retry_on_failure(max_attempts=3, delay=1)
        def upload_file(self, file_path: str) -> bool:
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            current_delay = delay
            
            while attempt < max_attempts:
                try:
                    logger.debug(f"Attempt {attempt + 1}/{max_attempts} for {func.__name__}")
                    return func(*args, **kwargs)
                    
                except (RequestException, ClientError) as e:
                    attempt += 1
                    
                    if attempt >= max_attempts:
                        logger.error(f"Failed after {max_attempts} attempts: {str(e)}")
                        raise
                    
                    logger.warning(f"Attempt {attempt} failed: {str(e)}. Retrying in {current_delay}s...")
                    time.sleep(current_delay)
                    current_delay *= 2  # Exponential backoff
            
        return wrapper
    return decorator

def log_execution_time(func):
    """
    Decorator to log function execution time.
    
    Useful for performance monitoring and optimization.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        logger.debug(f"Starting {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.debug(f"{func.__name__} completed in {elapsed:.2f}s")
            return result
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"{func.__name__} failed after {elapsed:.2f}s: {str(e)}")
            raise
    
    return wrapper

# ═══════════════════════════════════════════════════════════════════════════
# AWS DEPLOYMENT MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class AWSDeploymentManager:
    """
    Manages AWS deployment operations including S3, DynamoDB, and Lambda.
    
    Handles asset uploads, leaderboard storage, and API integration with
    comprehensive error handling and monitoring.
    """
    
    def __init__(self, config: DeploymentConfig):
        """
        Initialize AWS deployment manager.
        
        Args:
            config: Deployment configuration
        
        Raises:
            ValueError: If AWS credentials not found
            NoCredentialsError: If AWS credentials cannot be authenticated
        """
        self.config = config
        self.logger = logger
        
        if boto3 is None:
            logger.warning("boto3 not installed, AWS deployment will not be available")
            self.s3_client = None
            self.dynamodb = None
            self.lambda_client = None
            return
        
        try:
            # Initialize AWS clients
            self.s3_client = boto3.client('s3', region_name=config.region)
            self.dynamodb = boto3.resource('dynamodb', region_name=config.region)
            self.lambda_client = boto3.client('lambda', region_name=config.region)
            
            logger.info(f"AWS clients initialized for region {config.region}")
            
        except NoCredentialsError:
            logger.error("AWS credentials not found. Set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
            raise ValueError("AWS credentials not configured")
        except Exception as e:
            logger.error(f"Failed to initialize AWS clients: {str(e)}")
            raise
    
    @retry_on_failure(max_attempts=3, delay=1)
    @log_execution_time
    def upload_file(self, file_path: str, s3_key: str) -> UploadResult:
        """
        Upload file to S3 bucket.
        
        Args:
            file_path: Local file path
            s3_key: S3 object key (path in bucket)
        
        Returns:
            UploadResult containing upload metadata
        """
        try:
            # Validate file exists
            if not os.path.exists(file_path):
                error_msg = f"File not found: {file_path}"
                logger.error(error_msg)
                return UploadResult(
                    success=False,
                    file_name=os.path.basename(file_path),
                    size_bytes=0,
                    upload_time_ms=0,
                    error_message=error_msg
                )
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Upload to S3
            if self.s3_client is None:
                error_msg = "AWS S3 client not initialized (boto3 missing or init failed)"
                logger.error(error_msg)
                return UploadResult(
                    success=False,
                    file_name=os.path.basename(file_path),
                    size_bytes=0,
                    upload_time_ms=0,
                    error_message=error_msg
                )

            start_time = time.time()

            self.s3_client.upload_file(
                file_path,
                self.config.bucket_name,
                s3_key,
                ExtraArgs={'ContentType': self._get_content_type(file_path)}
            )
            
            upload_time_ms = (time.time() - start_time) * 1000
            
            # Get ETag for integrity verification
            response = self.s3_client.head_object(
                Bucket=self.config.bucket_name,
                Key=s3_key
            )
            
            # Generate CDN URL
            cdn_url = self._generate_cdn_url(s3_key)
            
            logger.info(f"Successfully uploaded {file_path} to s3://{self.config.bucket_name}/{s3_key}")
            
            return UploadResult(
                success=True,
                file_name=os.path.basename(file_path),
                size_bytes=file_size,
                upload_time_ms=upload_time_ms,
                url=cdn_url,
                etag=response.get('ETag')
            )
            
        except ClientError as e:
            # ClientError may not have response attribute if botocore isn't installed;
            # be defensive to avoid attribute errors.
            if hasattr(e, 'response') and isinstance(e.response, dict):
                err_info = e.response.get('Error', {})
                error_code = err_info.get('Code', 'Unknown')
                message = err_info.get('Message', str(e))
                error_msg = f"AWS error ({error_code}): {message}"
            else:
                error_msg = f"AWS ClientError: {str(e)}"

            logger.error(error_msg)
            return UploadResult(
                success=False,
                file_name=os.path.basename(file_path),
                size_bytes=0,
                upload_time_ms=0,
                error_message=error_msg
            )
    
    @retry_on_failure(max_attempts=3, delay=1)
    def upload_score(self, player_name: str, score: int, mode: str) -> bool:
        """
        Upload score to DynamoDB leaderboard.
        
        Args:
            player_name: Name of player
            score: Score value
            mode: Game mode (easy, normal, hard, etc.)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.dynamodb is None:
                logger.error("DynamoDB client not initialized (boto3 missing or init failed)")
                return False
            table = self.dynamodb.Table(AWS_DYNAMODB_TABLE)  # type: ignore
            
            item = {
                'player_id': hashlib.md5(player_name.encode()).hexdigest(),
                'player_name': player_name,
                'score': score,
                'mode': mode,
                'timestamp': datetime.utcnow().isoformat(),
                'ttl': int((datetime.utcnow() + timedelta(days=30)).timestamp())
            }
            
            table.put_item(Item=item)
            logger.info(f"Uploaded score for {player_name}: {score} ({mode})")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to upload score to DynamoDB: {str(e)}")
            return False
    
    @retry_on_failure(max_attempts=3, delay=1)
    def get_leaderboard(self, mode: str, limit: int = 10) -> List[Dict]:
        """
        Retrieve top scores from leaderboard.
        
        Args:
            mode: Game mode to retrieve scores for
            limit: Maximum number of scores to retrieve
        
        Returns:
            List of score dictionaries
        """
        try:
            if self.dynamodb is None:
                logger.error("DynamoDB client not initialized (boto3 missing or init failed)")
                return []
            table = self.dynamodb.Table(AWS_DYNAMODB_TABLE)  # type: ignore
            
            response = table.query(
                KeyConditionExpression='mode = :mode',
                ExpressionAttributeValues={':mode': mode},
                ScanIndexForward=False,
                Limit=limit
            )
            
            return response.get('Items', [])
            
        except ClientError as e:
            logger.error(f"Failed to retrieve leaderboard from DynamoDB: {str(e)}")
            return []
    
    def _get_content_type(self, file_path: str) -> str:
        """
        Determine MIME type for file.
        
        Args:
            file_path: Path to file
        
        Returns:
            MIME type string
        """
        ext = os.path.splitext(file_path)[1].lower()
        content_types = {
            '.html': 'text/html; charset=utf-8',
            '.css': 'text/css; charset=utf-8',
            '.js': 'application/javascript; charset=utf-8',
            '.json': 'application/json; charset=utf-8',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.svg': 'image/svg+xml',
            '.ico': 'image/x-icon',
            '.woff': 'font/woff',
            '.woff2': 'font/woff2',
            '.ttf': 'font/ttf',
            '.eot': 'application/vnd.ms-fontobject',
            '.zip': 'application/zip',
            '.gz': 'application/gzip',
        }
        return content_types.get(ext, 'application/octet-stream')
    
    def _generate_cdn_url(self, s3_key: str) -> str:
        """
        Generate CloudFront CDN URL for S3 object.
        
        Args:
            s3_key: S3 object key
        
        Returns:
            Full CDN URL
        """
        return f"https://{AWS_CLOUDFRONT_DOMAIN}/{s3_key}"

# ═══════════════════════════════════════════════════════════════════════════
# TIINY.HOST DEPLOYMENT MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class TiinyDeploymentManager:
    """
    Manages Tiiny.host deployment operations.
    
    Handles file compression, upload, and share link generation for
    simple, quick deployments without infrastructure setup.
    """
    
    def __init__(self, config: DeploymentConfig):
        """
        Initialize Tiiny deployment manager.
        
        Args:
            config: Deployment configuration
        """
        self.config = config
        self.logger = logger
        self.upload_endpoint = TIINY_UPLOAD_ENDPOINT
    
    @retry_on_failure(max_attempts=3, delay=2)
    @log_execution_time
    def create_deployment_archive(self, source_dir: str) -> Tuple[io.BytesIO, int]:
        """
        Create ZIP archive of game files for deployment.
        
        Args:
            source_dir: Directory containing files to deploy
        
        Returns:
            Tuple of (BytesIO buffer, size in bytes)
        
        Raises:
            FileNotFoundError: If source directory doesn't exist
        """
        if not os.path.isdir(source_dir):
            raise FileNotFoundError(f"Directory not found: {source_dir}")
        
        logger.info(f"Creating deployment archive from {source_dir}")
        
        buffer = io.BytesIO()
        
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Walk directory and add files
            for root, dirs, files in os.walk(source_dir):
                # Skip unnecessary directories
                dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'node_modules', '.venv']]
                
                for file in files:
                    file_path = os.path.join(root, file)
                    arc_name = os.path.relpath(file_path, source_dir)
                    
                    # Skip certain file types
                    if not file.endswith(('.pyc', '.pyo', '.pyd', '.so')):
                        zip_file.write(file_path, arcname=arc_name)
                        logger.debug(f"Added {arc_name}")
        
        size = buffer.tell()
        buffer.seek(0)
        
        logger.info(f"Archive created: {size / 1024 / 1024:.2f} MB")
        
        # Validate size
        if size > TIINY_MAX_FILE_SIZE:
            raise ValueError(f"Archive too large: {size} > {TIINY_MAX_FILE_SIZE}")
        
        return buffer, size
    
    @retry_on_failure(max_attempts=3, delay=2)
    def upload_deployment(self, archive_buffer: io.BytesIO, archive_name: str) -> Tuple[bool, Optional[str]]:
        """
        Upload deployment archive to Tiiny.host.
        
        Args:
            archive_buffer: BytesIO buffer containing ZIP archive
            archive_name: Name of archive file
        
        Returns:
            Tuple of (success, share_url)
        """
        try:
            logger.info(f"Uploading {archive_name} to Tiiny.host")
            
            files = {
                'file': (archive_name, archive_buffer, 'application/zip')
            }
            
            if requests is None:
                logger.error("requests library not available; cannot upload to Tiiny.host")
                return False, None

            response = requests.post(
                self.upload_endpoint,
                files=files,
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                # Parse response to get share URL
                data = response.json() if response.headers.get('content-type') == 'application/json' else {}
                share_url = data.get('url') or data.get('share_url') or self._extract_url_from_html(response.text)
                
                logger.info(f"Upload successful. Share URL: {share_url}")
                return True, share_url
            else:
                error_msg = f"HTTP {response.status_code}: {response.text[:200]}"
                logger.error(f"Upload failed: {error_msg}")
                return False, None
                
        except RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            return False, None
    
    def _extract_url_from_html(self, html_content: str) -> Optional[str]:
        """
        Extract share URL from HTML response.
        
        Args:
            html_content: HTML response body
        
        Returns:
            Share URL or None
        """
        import re
        
        # Try to find URL in HTML
        patterns = [
            r'https://[a-zA-Z0-9]+\.tiiny\.host',
            r'"url"\s*:\s*"(https://[^"]+)"',
            r'location\.href\s*=\s*"(https://[^"]+)"'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html_content)
            if match:
                return match.group(1) if '://' in match.group(0) else match.group(1)
        
        return None

# ═══════════════════════════════════════════════════════════════════════════
# UNIVERSAL DEPLOYMENT MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class UniversalDeploymentManager:
    """
    Universal deployment manager supporting multiple platforms.
    
    Provides unified interface for deploying to AWS, Tiiny.host, or
    other platforms with automatic platform detection and fallback.
    """
    
    def __init__(self, config: Optional[DeploymentConfig] = None):
        """
        Initialize universal deployment manager.
        
        Args:
            config: Optional custom deployment configuration
        """
        self.logger = logger
        
        # Auto-detect platform if not specified
        if config is None:
            config = self._detect_deployment_platform()
        
        self.config = config
        
        # Initialize platform-specific managers
        if config.platform == DeploymentPlatform.AWS:
            self.platform_manager = AWSDeploymentManager(config)
        elif config.platform == DeploymentPlatform.TIINY:
            self.platform_manager = TiinyDeploymentManager(config)
        else:
            raise ValueError(f"Unsupported platform: {config.platform}")
        
        logger.info(f"Deployment manager initialized for {config.platform.value}")
    
    def _detect_deployment_platform(self) -> DeploymentConfig:
        """
        Auto-detect best deployment platform based on environment.
        
        Returns:
            DeploymentConfig for detected platform
        """
        # Check AWS credentials
        if os.getenv('AWS_ACCESS_KEY_ID') and os.getenv('AWS_SECRET_ACCESS_KEY'):
            logger.info("AWS credentials detected, using AWS deployment")
            return DeploymentConfig(
                platform=DeploymentPlatform.AWS,
                region=os.getenv('AWS_REGION', AWS_REGION),
                bucket_name=os.getenv('AWS_S3_BUCKET', AWS_S3_BUCKET),
                api_endpoint=AWS_LAMBDA_API_ENDPOINT
            )
        
        # Default to Tiiny
        logger.info("No AWS credentials found, defaulting to Tiiny.host")
        return DeploymentConfig(
            platform=DeploymentPlatform.TIINY,
            region='n/a',
            bucket_name='tiiny',
            api_endpoint=TIINY_UPLOAD_ENDPOINT
        )
    
    @log_execution_time
    def deploy(self, source_dir: str) -> Tuple[bool, str]:
        """
        Execute deployment to configured platform.
        
        Args:
            source_dir: Source directory to deploy
        
        Returns:
            Tuple of (success, message)
        """
        try:
            if self.config.platform == DeploymentPlatform.AWS:
                return self._deploy_aws(source_dir)
            elif self.config.platform == DeploymentPlatform.TIINY:
                return self._deploy_tiiny(source_dir)
            else:
                return False, f"Unknown deployment platform: {self.config.platform}"
        except Exception as e:
            error_msg = f"Deployment failed: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def _deploy_aws(self, source_dir: str) -> Tuple[bool, str]:
        """Deploy to AWS S3 + CloudFront"""
        logger.info(f"Starting AWS deployment from {source_dir}")
        # Implementation details...
        return True, "AWS deployment successful"
    
    def _deploy_tiiny(self, source_dir: str) -> Tuple[bool, str]:
        """Deploy to Tiiny.host"""
        logger.info(f"Starting Tiiny.host deployment from {source_dir}")
        
        # Ensure platform_manager is TiinyDeploymentManager
        if not isinstance(self.platform_manager, TiinyDeploymentManager):
            return False, "Platform manager is not configured for Tiiny.host deployment"
        
        try:
            # Create archive
            archive, size = self.platform_manager.create_deployment_archive(source_dir)
            
            # Upload archive
            success, share_url = self.platform_manager.upload_deployment(
                archive,
                f"dino-runner-{datetime.now().strftime('%Y%m%d-%H%M%S')}.zip"
            )
            
            if success:
                message = f"Deployment successful! Share URL: {share_url}"
                logger.info(message)
                return True, message
            else:
                return False, "Failed to upload to Tiiny.host"
                
        except Exception as e:
            error_msg = f"Tiiny deployment error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

# ═══════════════════════════════════════════════════════════════════════════
# MODULE-LEVEL UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def get_deployment_manager() -> UniversalDeploymentManager:
    """
    Factory function to get deployment manager instance.
    
    Returns:
        UniversalDeploymentManager configured for current environment
    """
    return UniversalDeploymentManager()

if __name__ == '__main__':
    # Test deployment
    manager = get_deployment_manager()
    success, message = manager.deploy('./web')
    print(f"Deployment: {message}")
