"""
Validation functions for the users API to ensure data integrity and security.
"""
import re
from typing import Tuple, Union
from django.core.exceptions import ValidationError as DjangoValidationError


class APIValidationError(Exception):
    """Custom validation error for API responses"""
    pass


def validate_coordinates(lat: Union[str, int, float], lon: Union[str, int, float]) -> Tuple[float, float]:
    """
    Validate latitude and longitude coordinates.
    
    Args:
        lat: Latitude value (string, int, or float)
        lon: Longitude value (string, int, or float)
        
    Returns:
        Tuple of (lat, lon) as floats
        
    Raises:
        APIValidationError: If coordinates are invalid
    """
    try:
        lat_float = float(lat)
        lon_float = float(lon)
    except (TypeError, ValueError):
        raise APIValidationError("Coordinates must be valid numbers")
    
    # Check latitude bounds (-90 to 90)
    if not -90.0 <= lat_float <= 90.0:
        raise APIValidationError(f"Latitude must be between -90 and 90 degrees. Got: {lat_float}")
    
    # Check longitude bounds (-180 to 180)
    if not -180.0 <= lon_float <= 180.0:
        raise APIValidationError(f"Longitude must be between -180 and 180 degrees. Got: {lon_float}")
    
    return lat_float, lon_float


def validate_service_radius(radius: Union[str, int, float]) -> float:
    """
    Validate service radius.
    
    Args:
        radius: Service radius value
        
    Returns:
        Service radius as float
        
    Raises:
        APIValidationError: If radius is invalid
    """
    try:
        radius_float = float(radius)
    except (TypeError, ValueError):
        raise APIValidationError("Service radius must be a valid number")
    
    if radius_float <= 0:
        raise APIValidationError(f"Service radius must be positive. Got: {radius_float}")
    
    # Reasonable upper bound to prevent abuse (1000 km = 1000000 meters)
    if radius_float > 1000.0:
        raise APIValidationError(f"Service radius too large. Maximum allowed: 1000. Got: {radius_float}")
    
    return radius_float


def validate_user_name(name: Union[str, None]) -> str:
    """
    Validate and sanitize user name.
    
    Args:
        name: User name string
        
    Returns:
        Sanitized name string
        
    Raises:
        APIValidationError: If name is invalid
    """
    if not name:
        raise APIValidationError("Name is required")
    
    if not isinstance(name, str):
        raise APIValidationError("Name must be a string")
    
    # Strip whitespace and check length
    name = name.strip()
    
    if len(name) == 0:
        raise APIValidationError("Name cannot be empty")
    
    if len(name) > 255:
        raise APIValidationError(f"Name too long. Maximum length: 255 characters. Got: {len(name)}")
    
    # Check for potentially dangerous characters (basic SQL injection prevention)
    dangerous_patterns = [
        r"['\";]",  # SQL injection characters
        r"<script",  # XSS protection
        r"javascript:",  # XSS protection
        r"\x00",  # Null bytes
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, name, re.IGNORECASE):
            raise APIValidationError("Name contains invalid characters")
    
    return name


def validate_user_id(user_id: Union[str, int]) -> int:
    """
    Validate user ID.
    
    Args:
        user_id: User ID value
        
    Returns:
        User ID as integer
        
    Raises:
        APIValidationError: If user ID is invalid
    """
    try:
        user_id_int = int(user_id)
    except (TypeError, ValueError):
        raise APIValidationError("User ID must be a valid integer")
    
    if user_id_int <= 0:
        raise APIValidationError(f"User ID must be positive. Got: {user_id_int}")
    
    return user_id_int


def validate_partial_update_data(data: dict) -> dict:
    """
    Validate data for partial user updates (PATCH).
    
    Args:
        data: Dictionary of update data
        
    Returns:
        Dictionary of validated data
        
    Raises:
        APIValidationError: If any field is invalid
    """
    validated_data = {}
    
    if 'lat' in data and 'lon' in data:
        lat, lon = validate_coordinates(data['lat'], data['lon'])
        validated_data['lat'] = lat
        validated_data['lon'] = lon
    elif 'lat' in data or 'lon' in data:
        raise APIValidationError("Both latitude and longitude must be provided together")
    
    if 'service_radius' in data:
        validated_data['service_radius'] = validate_service_radius(data['service_radius'])
    
    if 'name' in data:
        validated_data['name'] = validate_user_name(data['name'])
    
    if not validated_data:
        raise APIValidationError("No valid fields provided for update")
    
    return validated_data